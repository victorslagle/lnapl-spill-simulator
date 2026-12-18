# LNAPL Spill Simulator

Light nonaqueous phase liquid (LNAPL) infiltration and spreading in a 2D vertical cross-section, water and oil flowing with air at atmospheric pressure. The solver runs in the browser. The default parameters are the 1979 crude oil pipeline spill near Bemidji, Minnesota, checked against the USGS observations.

**Live site:** https://victorslagle.github.io/lnapl-spill-simulator/

Victor Slagle, 2026.

> **AI-assisted code, validation in progress.** This simulator and its documentation were written with AI assistance (Claude, Anthropic) and reviewed by the author. The verification checks pass, but the model has not been independently validated. Check results against independent calculations or field data before relying on them. See `NOTICE.md`.

## Use

Open the live site, or open `index.html` from a downloaded copy (it also works from `file://`). Equations, numerics, calibration and validation are on the Documentation page, case study results on the Memo page.

## Build

Edit the `*_template.html` files, never the built pages, then run `python build_pages.py`. The build steps for figures, maps and data files are in Documentation Section 8.

## Repository

| Path | Contents |
|---|---|
| `index.html`, `docs.html`, `memo.html` | Built pages |
| `*_template.html`, `build_pages.py`, `nav.py`, `cite.py` | Page sources and build |
| `solver_core.js` | Solver used by the pages (also runs under node) |
| `data/`, `figures/`, `assets/`, `animations/`, `sensitivity/` | Case study data, figures, animations, sensitivity study |

Version history: `CHANGELOG.md` and the [releases](https://github.com/victorslagle/lnapl-spill-simulator/releases). Suggestions and bugs: [issues](https://github.com/victorslagle/lnapl-spill-simulator/issues).

## License

Code: MIT (`LICENSE`). Documentation text and figures made for this project: CC BY 4.0. USGS data and images are public domain. Sources and third-party notices in `NOTICE.md` and the Documentation references.
