# Rocket propulsion project - Probability & Statistics
# Question: does propellant type change an engine's specific impulse (Isp)?
import json
import numpy as np
import pandas as pd
from scipy import stats

df = pd.read_csv("engines.csv")
out = {"n_total": len(df)}

# 1. DESCRIPTIVE MEASURES for each propellant group
groups = []
for name, g in df.groupby("group"):
    isp = g["isp"]
    q1, q3 = isp.quantile(0.25), isp.quantile(0.75)
    iqr = q3 - q1
    low, high = q1 - 1.5 * iqr, q3 + 1.5 * iqr          # outlier fences
    outliers = g[(isp < low) | (isp > high)]["engine"].tolist()
    groups.append({"group": name, "n": len(g), "min": isp.min(), "q1": q1,
                   "median": isp.median(), "q3": q3, "max": isp.max(),
                   "mean": isp.mean(), "sd": isp.std(),
                   "cv": isp.std() / isp.mean() * 100, "outliers": outliers})
out["groups"] = groups

# 2. SHAPE: skewness and kurtosis
out["shape"] = {"isp_skew": stats.skew(df["isp"]), "isp_kurt": stats.kurtosis(df["isp"]),
                "thrust_skew": stats.skew(df["thrust_kn"]),
                "logthrust_skew": stats.skew(np.log10(df["thrust_kn"]))}

# 3. HYPOTHESIS TEST: Hydrolox vs Kerolox (H0: same mean Isp)
a = df[df["group"] == "Hydrolox"]["isp"]
b = df[df["group"] == "Kerolox"]["isp"]
sw_a, sw_b = stats.shapiro(a).pvalue, stats.shapiro(b).pvalue   # normality check
lev = stats.levene(a, b).pvalue                                  # equal variance check
equal = lev > 0.05                      # Student's t if variances are equal, else Welch
res = stats.ttest_ind(a, b, equal_var=equal)
ci = res.confidence_interval(0.95)
sp = np.sqrt(((len(a)-1)*a.var() + (len(b)-1)*b.var()) / (len(a)+len(b)-2))
d = (a.mean() - b.mean()) / sp                                   # Cohen's d (effect size)
dof = len(a) + len(b) - 2
nc = d * np.sqrt(len(a) * len(b) / (len(a) + len(b)))
tcrit = stats.t.ppf(0.975, dof)
power = 1 - stats.nct.cdf(tcrit, dof, nc) + stats.nct.cdf(-tcrit, dof, nc)
if np.isnan(power):                    # effect is so large that power is ~100%
    power = 1.0
out["test"] = {"mean_a": a.mean(), "mean_b": b.mean(), "diff": a.mean() - b.mean(),
               "sw_p_a": sw_a, "sw_p_b": sw_b, "levene_p": lev,
               "method": "Student's t-test" if equal else "Welch's t-test",
               "t": res.statistic, "p": res.pvalue, "df": float(res.df) if hasattr(res, "df") else dof,
               "d": d, "ci_low": ci.low, "ci_high": ci.high, "power": power,
               "type2": 1 - power, "alpha": 0.05}

# 4. PROBABILITY
hydro_share = (df["group"] == "Hydrolox").mean()
high = df[df["isp"] >= 400]
out["probs"] = {
    "p_high": len(high) / len(df),                                   # P(Isp >= 400)
    "p_hydro_given_high": (high["group"] == "Hydrolox").mean(),      # conditional
    "p_hydro": hydro_share,
    "binom_n": 10, "binom_p_ge5": 1 - stats.binom.cdf(4, 10, hydro_share),
    "p_normal_gt450": 1 - stats.norm.cdf(450, a.mean(), a.std())}    # Normal model

def clean(x):                                   # round numbers so the JSON stays tidy
    if isinstance(x, dict): return {k: clean(v) for k, v in x.items()}
    if isinstance(x, list): return [clean(v) for v in x]
    if isinstance(x, (float, np.floating)): return round(float(x), 4)
    return x
out = clean(out)
json.dump(out, open("results.json", "w"), indent=1)
# Keep the browser's 3D visualizations in sync with the reproducible analysis.
from pathlib import Path
Path("assets").mkdir(exist_ok=True)
engine_rows = [[str(r.engine), str(r.group), float(r.isp), float(r.thrust_kn)]
               for r in df.itertuples(index=False)]
with open("assets/data.json", "w") as f:
    json.dump({"engines": engine_rows, "stats": out}, f, separators=(",", ":"))
print(json.dumps(out, indent=1))
