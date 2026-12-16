# LNAPL Spill Simulator

Light nonaqueous phase liquid (LNAPL) infiltration and spreading in a 2D vertical cross-section, water and oil flowing with air at atmospheric pressure. The solver runs in the browser. The default parameters are a case study: the 1979 crude oil pipeline spill near Bemidji, Minnesota, checked against the USGS observations.

Victor Slagle, 2026.

> **AI-assisted code, validation in progress.** This simulator and its documentation were written with AI assistance (Claude, Anthropic) and reviewed by the author. The verification checks pass, but the model has not been independently validated. Check results against independent calculations or field data before relying on them. See `NOTICE.md`.

## Pages

| Page | What it is |
|---|---|
| `index.html` | The simulator: parameters, added physical processes, cross-section, profile, animations |
| `docs.html` | How it works: governing equations, numerical method and solution, algorithm, added processes, limitations, references |
| `results.html` | Case study (Bemidji): data, parameters, comparison with the USGS observations, calibration, sensitivity, grid, verification and validation |
| `memo.html` | Technical memorandum: methods, case study results, discussion and recommendations |
| `improvements.html` | Ways to improve the simulator |

Open `index.html` directly from the folder or from GitHub Pages. Data files are also shipped as `.js`, so the pages work from `file://` as well as when served.

## Running the Python reference

```
pip install -r requirements.txt
python bemidji_lnapl.py            # verification V1 to V3, default case, figures, defaults.json, reference_run.json
python bemidji_lnapl.py --verify   # verification only
python bemidji_lnapl.py --tiers 2 3
```

Long runs (fine grid, water table fluctuation, sensitivity sweeps) belong here rather than in the browser.

## Rebuilding the pages

| Step | Command |
|---|---|
| Pages from templates | `python build_pages.py` (index, docs, results, improvements). `nav.py` is the shared tab bar, `cite.py` the reference list |
| Flowcharts | `python make_flowchart.py` |
| Location maps | `npm install` then `npm run maps` |
| Borehole profile figure | `python make_profile_fig.py` |
| Data as .js for file:// | `python make_datajs.py` |
| Sensitivity runs | `npm run sensitivity` then `python sensitivity/analyze_sensitivity.py` |

Edit the `*_template.html` files, never the built pages. `cite.py` holds the numbered reference list shared by all pages.

## Files

| Path | Contents |
|---|---|
| `bemidji_lnapl.py` | Python reference solver and verification |
| `solver_core.js` | JavaScript port used by the pages (also runs under node) |
| `data/` | Digitized case study data (USGS Panels 2 to 4) |
| `figures/`, `assets/` | Generated figures, USGS panel images, site photo |
| `animations/` | Precomputed case study animations (GIF and frame data) |
| `sensitivity/` | One-at-a-time sensitivity study of the case study |
| `project_log.md` | Decisions, assumptions, equation and parameter registers, change log |

## Sources

Case study data: Herkelrath, W.N., Essaid, H.I., and Dillard, L.A. (1998), Estimating Multiphase Hydraulic Properties at a Crude-Oil Spill Site, USGS poster Panels 1 to 4. Benchmark: Essaid, H.I., Herkelrath, W.N., and Hess, K.M. (1993), Water Resources Research 29(6). 1979 aerial photograph courtesy USGS, via MPR News (2014). Full list in `docs.html` Section 14.

## License

Code: MIT (`LICENSE`). Documentation text and figures made for this project: CC BY 4.0. USGS data and images are public domain. Details and third-party notices in `NOTICE.md`.
