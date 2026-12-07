# Propulsion / 102

A static, four-page redesign of the supplied rocket-engine statistics project, with twelve independent 3D scenes (three per page).

## Run locally

From this directory, run:

```bash
python3 -m http.server 4173
```

Then open `http://localhost:4173`.

## Pages

- `index.html` — overview, machined launch vehicle, 3D mean/range chart, orbital Earth + satellite
- `engine.html` — turbopump assembly, cutaway combustion chamber/nozzle, injector faceplate
- `evidence.html` — 3D scatter, 3D mean/range columns, 3D histogram, 12-row paginated engine register
- `methods.html` — 3D probability columns, power surfaces, confidence-interval model, test assumptions and limitations

The 102 engine records and summary statistics are preserved in `assets/data.json`. To recalculate from `engines.csv`, install `requirements.txt` and run `python analysis.py`; it writes both `results.json` and the browser data bundle. Three.js r128 is vendored in `vendor/three.min.js` (MIT license header retained), so the WebGL scenes do not depend on a CDN. No database or backend is needed for this static research site.
