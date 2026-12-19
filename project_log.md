# LNAPL Spill Simulator: Project Log

Single source of truth for decisions, parameters, cross-references and style across all project files. Any change to a parameter name, symbol, unit, default, equation number, figure number, color or font is made here first, then propagated to every file listed in Section 1.

Log started: 2026-12-12

---

## 1. File map

| ID | File | Role | Status |
|---|---|---|---|
| F1 | `bemidji_lnapl.py` | Reference solver, verification cases, static figures, writes `defaults.json` and `reference_run.json` | Done (v1) |
| F2 | `index.html` | Interactive model page, in-browser solver (built from `model_template.html` by `build_pages.py`) | Done (v1) |
| F3 | `docs.html` | Documentation page (built from `docs_template.html`) | Done (v1) |
| F2a | `solver_core.js` | JavaScript port of F1, inlined into F2, also runs under node | Done (v1) |
| F11 | `sensitivity/` | `cases.json`, `run_sensitivity.js`, `analyze_sensitivity.py`, `runs/` | Done (v1) |
| F12 | `sensitivity_cache.json` | Compact final states of the sensitivity runs, read by F2 | Done (v1) |
| F13 | `data/panel3_curves_digitized.json`, `data/panel2_logk_grid.json`, `data/v4_check.json` | Digitized curves, k grid, V4 result | Done (v1) |
| F4 | `project_log.md` | This file | Active |
| F5 | `data/panel4_profiles_digitized.json` | Digitized oil saturation profiles, borehole 015 (observed and Essaid uniform-property simulation) | Done (v1) |
| F6 | `data/panel2_k_digitization_summary.txt` | Permeability class fractions and water table trace from Panel 2 | Done (v1) |
| F7 | `data/digitized_profiles_check.png` | Visual check of F5 against the poster | Done (v1) |
| F8 | `defaults.json` | Default parameter set, read by F1 and F2 | Done |
| F9 | `reference_run.json` | Python reference run used to cross-check F2 | Done |
| F10 | Technical Memorandum | Results-focused, written separately in Word (Times New Roman, black and white) | Not started |

Delivery: one folder. Published as one artifact (index.html, docs.html, sensitivity_cache.json) and sent as files.

---

## 2. Decision log

| ID | Date | Decision |
|---|---|---|
| D-01 | 2026-12-01 | Case study: 1979 Bemidji, MN crude oil pipeline spill, initial spill and redistribution (not remediation). |
| D-02 | 2026-12-12 | Deliverables: interactive HTML model, Python reference script, HTML documentation page, project log. Tech memo is separate and results-focused. Docs page is the "under the hood" description (how it works, purpose, limitations). |
| D-03 | 2026-12-12 | Solver runs in the browser. Python is the reference copy. The two are cross-checked on `reference_run.json`. |
| D-04 | 2026-12-12 | Formulation: two liquid phases (water, oil) with passive air at atmospheric pressure. Pressure-based equations, Picard iteration in mass-conservative form, adaptive time step. Replaces the earlier IMPES proposal, which cannot represent the unsaturated zone. |
| D-05 | 2026-12-12 | Material relations: Parker et al. (1987) scaled van Genuchten-Mualem, consistent with USGS Panel 3. |
| D-06 | 2026-12-12 | Anisotropy ratio kx/kz is an adjustable parameter, default 1. |
| D-07 | 2026-12-12 | Assumptions A1 to A8 and boundary conditions accepted as drafted (Section 4). |
| D-08 | 2026-12-12 | Essaid, Herkelrath and Hess (1993) not accessible. Data come from USGS poster Panels 2 and 4 (digitized) and literature. The 1993 paper is the model being reproduced, cited through the posters. |
| D-09 | 2026-12-12 | Tiered scope (Section 3). Tier 0 required, Tiers 1 to 4 attempted. Each tier is a switch in F1 and F2. |
| D-11 | 2026-12-12 | Coupled solve replaces sequential water-then-oil iteration (sequential failed to converge in the saturated two-phase zone). Python direct sparse solve, browser BiCGSTAB with ILU(0). |
| D-12 | 2026-12-12 | Panels 1 and 3 supplied. Site parameters re-derived: alpha 6.26 1/m, n 3.12, beta_ow 2.65, S_trmax 0.2 (Panel 3), model coordinates, spill footprint, water table (Panel 1). Domain 0 to 100 m (Panel 1 coordinates). |
| D-13 | 2026-12-12 | Documentation is a separate page in the same folder, linked both ways. USGS Panel 1 and 4 figures shown beside the model plots, Panels 2 and 3 on the docs page. |
| D-14 | 2026-12-12 | Run time reduction: analytic saturation Jacobian, extrapolated first Picard guess, 1 m per-iteration head limit (under-relaxation for dry cells), saturation-based convergence fallback for kink limit cycles, 25 x 25 preview grid. Looser tolerances tested and rejected (more time step cuts). |
| D-22 | 2026-12-15 | Presentation and writing: no course or class-project mentions on the pages, README or code headers (lecture notes stay as cited references). Every page shows an italic "Last revised" line under its title, taken from APP_VERSION. Page zoom (0.5 to 2.0) replaces text size, so figures scale with text, in a View menu with the color scheme. Documentation uses a vertical sticky contents list. Limitations in the docs apply to any site, case-specific limits live on the Case study tab. A case study explains, on theory, why the model departs from the observations. The technical memorandum is its own tab (memo.html), standard memo structure until the assignment template is supplied. |
| D-21 | 2026-12-15 | Page split: Documentation is theory and numerics only (sections 1 Purpose, 2 Governing equations, 3 Numerical method, 4 Numerical solution with 4.0 Algorithm flowcharts, 5 Added processes, 6 Limitations, 7 Function reference, 8 Files, 9 References, tags renumbered 3>2, 5>3, 6>4, 7>5). Case study page holds data and digitization, parameters, borehole comparison, calibration, sensitivity, grid, verification and validation (hand checks tagged [C.1] to [C.9]). Base model named Capillary-gravity flow (no dissolution, so no dissolved-phase transport or diffusion). Shared tab bar (nav.py). Improvements page lists future work (unit dropdowns first). GitHub repo victorslagle/lnapl-spill-simulator, changes pushed to main. |
| D-20 | 2026-12-15 | Licensing best practice: MIT for code, CC BY 4.0 for documentation text and figures, USGS material public domain, third-party notices in NOTICE.md. An AI-assisted code notice (written with Claude, still needs independent validation) sits at the top of every page, in the README and NOTICE.md, and stays until the model is independently validated. |
| D-19 | 2026-12-15 | GitHub layout: flat repository with built pages at the root so GitHub Pages serves it without a build step (branch main, folder root, .nojekyll). Repo name lnapl-spill-simulator. DEPLOY.md gives the steps. Open before going public: license (suggested MIT code, CC BY 4.0 text), 1979 photo source, course policy, author name. |
| D-18 | 2026-12-15 | Generalized as the LNAPL Spill Simulator. Bemidji is the case study (the term for validating the model against the USGS results). Case-study-only items (sensitivity, source and confidence tags, USGS panels, observed profile) are tracked on the case study page and shown on the model page only with Show case study data. Model complexity options renamed added physical processes (residual oil, oil entrapment, water table fluctuation, heterogeneous permeability). Docs equations renumbered one per tag: Section 3 now starts from the Lecture 25 multiphase equation [3.1.1], reduction 3.2 to the governing equations [3.2.5], BCs 3.3, capillary 3.4, kr 3.5, notation 3.6. Section 6 is Numerical solution (no HW9 framing). BINS mentions removed. Code comments and flowcharts renumbered. Snapshot times now end of release and 5, 10, 20, 50, 100% of t_end. |
| D-17 | 2026-12-15 | Notation matched to CE173 Lectures 25 (Movement of Separate Phase) and 26 (Unsaturated Flow): fluid index $i$, porosity $n$, pressure $P_i$ and pressure head $\psi_i$, total head $h = z + \psi$, capillary pressure $P_{C,ow}$, $P_{C,ao}$, moisture capacity $C = d\theta/d\psi$. van Genuchten n renamed $n_{vG}$. Panel 3 / Parker symbols kept only where the course defines none ($\beta$, $\bar S$, $S_{tr}$). Code names unchanged (`phi`, `n_vg`). Docs Section 3.0a derives [3.0.1] from the Lecture 25 equation and maps every symbol. |
| D-15 | 2026-12-12 | One-at-a-time sensitivity analysis on 12 parameters plus tier parameters (32 runs). Runs double as a cache for the page, stored in a separate JSON file (size grows linearly). |
| D-10 | 2026-12-12 | Run control (Section 9): slider ranges bounded to typical values, cost estimated before every run, cheap runs execute automatically, expensive runs require "Run simulation" with a warning. Solver runs in a Web Worker so the page cannot freeze. (User did not answer the progress bar question. Assumed: progress bar and Cancel button shown for any run longer than about 2 s.) |

---

## 3. Scope tiers

| Tier | Mechanism | Switch name | Target misfit | Status |
|---|---|---|---|---|
| 0 | Core: uniform properties, no hysteresis, steady water table | (always on) | Oil peak near water table, total oil at 015, benchmark against Essaid uniform run | Done |
| 1 | Residual oil in unsaturated zone, $S_{or}$ cutoff in $k_{ro}$ | `tier1_residual` | Oil saturation 0.1 to 0.3 above 424 m | Done |
| 2 | Hysteresis (drying/wetting curves, $\alpha_w = 1.3\alpha$) with Land oil entrapment | `tier2_hysteresis` | Entrapment | Done (entrapment only, no scanning curves) |
| 3 | Smear zone: sinusoidal water table fluctuation via side heads (requires Tier 2) | `tier3_fluctuation` | Trapped oil below water table (422.2 to 422.5 m) | Done |
| 4 | Heterogeneity: digitized Panel 2 k field, Miller-Miller scaling of $\alpha$ | `tier4_heterogeneity` | Irregular profile shape | Done |

---

## 4. Assumptions, boundary conditions, verification

Assumptions
- A1. 2D vertical cross-section along the sampled transect and regional flow direction, unit width out of plane. Spill specified as oil volume per meter of width.
- A2. Air phase continuous and at atmospheric pressure.
- A3. Incompressible fluids and matrix, isothermal.
- A4. Uniform properties over the domain (relaxed in Tier 4).
- A5. No hysteresis and no oil entrapment (relaxed in Tiers 1 to 3). Core model expected to under-predict oil retained in the unsaturated zone.
- A6. No dissolution, volatilization or biodegradation. Oil mass conserved.
- A7. Steady water table, constant regional gradient, no recharge (relaxed in Tier 3).
- A8. Oil enters through ground-surface cells across the spill width at constant rate for a set duration. Volume is the oil that infiltrated after surface cleanup.

Boundary and initial conditions
- BC1. Left and right: fixed hydrostatic water head setting the regional gradient. No oil flux. (Tier 3: head varies sinusoidally in time.)
- BC2. Bottom: no flow, both phases.
- BC3. Top: no flow except oil inflow at spill cells during release.
- IC1. Hydrostatic water, capillary equilibrium above the water table, no oil.

Verification
- V1. Saturated water-only transient flow against an analytic solution (as in HW 9).
- V2. Buckley-Leverett 1D oil-water displacement against the analytic front.
- V3. Global mass balance error reported for both phases on every run.
- V4. F2 (browser) against F9 (Python reference run), maximum saturation difference within a stated tolerance.

---

## 5. Equation register

Numbering is shared by F1 docstrings, F3 and F10.

| Eq. | Content |
|---|---|
| (1) | Darcy's law per fluid (Lecture 25 notation): $\mathbf{q}_i = -\frac{k\,k_{ri}}{\mu_i}(\nabla P_i + \rho_i g \nabla z)$, $i = w, o$ |
| (2) | Mass balance per fluid: $n\,\partial S_i/\partial t + \nabla\cdot\mathbf{q}_i = Q_i/V$ ($n$ porosity) |
| (3) | Capillary pressures (Lecture 25) with passive air: $P_{C,ao} = P_a - P_o = -P_o$, $P_{C,ow} = P_o - P_w$, heads $\psi_C = P_C/(\rho_w g)$ |
| (4) | Effective saturation: $\bar S = (S - S_{wr})/(1 - S_{wr})$ |
| (5) | Water retention: $\bar S_w = [1 + (\alpha \beta_{ow} \psi_{C,ow})^{n_{vG}}]^{-m}$, $m = 1 - 1/n_{vG}$ |
| (6) | Total liquid retention: $\bar S_t = [1 + (\alpha \beta_{ao} \psi_{C,ao})^{n_{vG}}]^{-m}$ |
| (7) | Scaling factors: $\beta_{ow} = \sigma_{aw}/\sigma_{ow}$, $\beta_{ao} = \sigma_{aw}/\sigma_{ao}$ |
| (8) | Water relative permeability (Mualem) |
| (9) | Oil relative permeability (Parker et al., 1987) |
| (10) | Interblock permeability, harmonic mean |
| (11) | Tier 1 effective oil saturation with $S_{or}$ cutoff |
| (12) | Tier 2 Land entrapment: $S_{tr} = S_o^{\max}/(1 + C S_o^{\max})$, $C = 1/S_{tr}^{\max} - 1$ |
| (13) | Tier 3 boundary head: $h(t) = h_0 + A \sin(2\pi t / T)$ |
| (14) | Tier 4 Miller-Miller scaling: $\alpha = (k/k_a)^{1/2}\alpha_a$ |
| (15) | Hydraulic conductivity from permeability: $K = k\rho_w g/\mu_w$ |

---

## 6. Parameter register

Source labels: T theoretical, D derived by calculation, L literature, R reported (USGS posters), A assumption. Code name is identical in F1, F2, F8. Units are SI in code. Ranges are the slider limits in F2.

| Symbol | Code name | Description | Units | Default | Range | Label | Source / note |
|---|---|---|---|---|---|---|---|
| $L_x$ | `Lx` | Domain length | m | 100 | fixed | R | Panel 1 coordinates (0 to 85 m shown), extended to 100 m |
| $z_{bot}, z_{top}$ | `z_bot`, `z_top` | Domain bottom, top elevation | m asl | 420, 430 | fixed | R | Panel 2 |
| $n_x, n_z$ | `nx`, `nz` | Grid cells | - | 50, 50 | 20 to 100 (preview 25, 25) | A | 2 m by 0.2 m cells |
| $k$ | `k` | Intrinsic permeability (geometric mean) | m² | 2.8e-12 | 1e-13 to 1e-10 (log slider) | D | Panel 2 color classes, mean log10 k = -11.55. Resolution about 0.5 log unit. Calibration parameter. |
| $k_x/k_z$ | `kx_kz` | Anisotropy ratio | - | 1 | 1 to 10 | A | D-06 |
| $n$ | `phi` | Porosity (course notation) | - | 0.38 | 0.25 to 0.45 | A | To verify against literature for Bemidji outwash |
| $\alpha$ | `alpha_vg` | van Genuchten alpha (air-water) | 1/m | 6.26 | 2 to 20 | D | Panel 3 air-water drying curve fit (RMSE 0.0014) |
| $n_{vG}$ | `n_vg` | van Genuchten n | - | 3.12 | 1.5 to 5 | D | Panel 3 fit |
| $S_{wr}$ | `S_wr` | Residual water saturation | - | 0 | 0 to 0.15 | R | Panel 2 states assumed zero |
| $\rho_w$ | `rho_w` | Water density | kg/m³ | 1000 | fixed | T | |
| $\mu_w$ | `mu_w` | Water viscosity | Pa·s | 1.0e-3 | fixed | L | about 20 °C |
| $\rho_o$ | `rho_o` | Oil density | kg/m³ | 850 | 800 to 950 | A | Light crude, to verify |
| $\mu_o$ | `mu_o` | Oil viscosity | Pa·s | 5e-3 | 1e-3 to 5e-2 | A | Light crude, to verify |
| $\beta_{ow}$ | `beta_ow` | Oil-water scaling factor, Eq. (7) | - | 2.65 | 1.5 to 4 | D | Panel 3 oil-water curve fit. Replaces separate interfacial tensions. |
| $\beta_{ao}$ | (derived) | Air-oil scaling, $1/\beta_{ao} + 1/\beta_{ow} = 1$ | - | 1.61 | - | T | Spreading closure |
| $z_{wt,0}$ | `wt_z0` | Water table elevation at x = 0 | m asl | 423.40 | 422 to 425 | D | Panel 1 trace |
| $i$ | `wt_grad` | Regional water table gradient | - | 0.0017 | 0 to 0.01 | D | Panel 1: 423.40 m at x = 0 to 423.26 m at x = 85 m |
| $V_s$ | `V_spill` | Infiltrated oil volume per meter width | m³/m | 8 | 0.5 to 30 | A | Calibration parameter |
| $x_0, x_1$ | `spill_x0`, `spill_x1` | Spill footprint on ground surface | m | 30, 52 | 0 to 100 | D | Panel 1, extent of oil above 424 m |
| $t_s$ | `t_spill_d` | Release duration | d | 10 | 1 to 60 | A | |
| $t_{end}$ | `t_end_yr` | Simulated time | yr | 10 yr | 1 to 12 yr | R | Field sampling about 10 years after spill |
| $S_{or}$ | `S_or` | Residual oil, unsaturated zone (Tier 1) | - | 0.15 | 0 to 0.3 | A | Target band 0.1 to 0.3 from Panel 4 |
| $\alpha_w/\alpha$ | `alpha_w_factor` | Wetting curve scaling (Tier 2) | - | 1.3 | fixed | R | Panel 3 |
| $S_{tr}^{\max}$ | `S_trmax` | Maximum trappable oil (Tier 2) | - | 0.2 | 0.05 to 0.4 | D | Panel 3, wetting curves start at Sw = 0.8 |
| $A$ | `wt_amp` | Water table fluctuation amplitude (Tier 3) | m | 0.5 | 0 to 1.5 | A | Deepest trapped oil about 1 m below oil peak |
| $T$ | `wt_period_d` | Fluctuation period (Tier 3) | d | 365 | 90 to 730 | A | Seasonal |
| | `max_head_change` | Head change limit per Picard iteration | m | 1.0 | fixed | A | Numerics (D-14) |
| | `picard_tol`, `picard_tol_S` | Picard tolerances, head and saturation | m, - | 1e-4, 1e-5 | fixed | A | Numerics |
| | `lin_tol` | Browser linear solver tolerance | - | 1e-9 | fixed | A | Numerics |

---

## 7. Data and reference register

| ID | Item | Use | Access |
|---|---|---|---|
| R-01 | Herkelrath, Essaid and Dillard, USGS poster Panel 2 of 4 (1998 web) | k map, water table, Krumbein-Monk and Arya-Paris methods, Miller-Miller scaling | PDF supplied by user |
| R-02 | Same poster, Panel 4 of 4 | Borehole 015 observed and simulated oil saturation profiles | PDF supplied by user |
| R-03 | Same poster, Panel 3 of 4 | Capillary curves (alpha, n, beta_ow, S_trmax fits), hysteresis and Land entrapment formulation | PDF supplied by user |
| R-03b | Same poster, Panel 1 of 4 | Observed oil saturation section, wells, land surface, water table | PDF supplied by user |
| R-04 | Essaid, H.I., Herkelrath, W.N., and Hess, K.M. (1993), WRR 29(6), 1753-1770, doi:10.1029/93WR00370 | Model being reproduced | Not accessible, cited via R-01, R-02 |
| R-05 | Dillard, L.A., Essaid, H.I., and Herkelrath, W.N. (1997), WRR 33(7), 1617-1632 | Heterogeneous model (Tier 4 context) | Not accessed |
| R-06 | Essaid, H.I., Bekins, B.A., Herkelrath, W.N., and Delin, G.N. (2011), Ground Water 49(5), 706-726, doi:10.1111/j.1745-6584.2009.00654.x | Site context | Not accessed |
| R-07 | Carsel, R.F., and Parrish, R.S. (1988), WRR 24(5) | van Genuchten defaults | Literature values |
| R-08 | Parker, J.C., Lenhard, R.J., and Kuppusamy, T. (1987), WRR 23(4) | Eqs. (5) to (9) | Literature |
| R-09 | Land, C.S. (1968), SPE Journal | Eq. (12) | Literature |
| R-10 | Celia, M.A., Bouloutas, E.T., and Zarba, R.L. (1990), WRR 26(7) | Mass-conservative Picard scheme | Literature |

Digitization notes
- Panel 4 profiles: elevation axis 430 m at pixel y = 14, 2 m per 82 px. Saturation 0 to 1 over 156 px from each column's axis. Traced from the outer edge of the fill.
- Panel 3: air-water curve traced by color (343 points), fitted by least squares. Oil-water upper curve fitted for beta_ow with alpha and n fixed.
- Panel 1: page rendered at 150 dpi, axes x = 0 at 185 px (8.675 px/m), z = 420 m at 981 px (48.75 px/m). Wells 018 11.1 m, 017 22.4, 016 33.4, 015 47.3, 014 65.1, 013 73.8.
- Panel 2 k map: each domain pixel matched to the nearest color bar swatch, color bar spans log10 k = -19 to -9 over x = 210 to 442 px. 91% of pixels matched (others are grid lines, text, the water table line).

---

## 8. Style guide (from R2 Waste Breakdown Sankey Tool)

HTML pages (F2, F3)
- Font: Georgia, 'Times New Roman', serif.
- Background #FAF9F6. Body text #2C2C2A. Muted text #5F5E5A.
- Control panel: background #F0EEE6, border 1px #D8D5C9, radius 6px, padding 14px 18px. Inputs border #B4B2A9, radius 3px.
- Control labels: 11px bold, uppercase, letter-spacing 0.03em, color #5F5E5A.
- h1 20px weight 600. Subtitle 12.5px italic #5F5E5A.
- Info icons: #0072B2 outlined circle, italic bold i, filled on hover (R2 style). Parameter and tier icons show a popover (what it does, default, source). Group header and card title icons link to the matching docs section.
- Each parameter row shows a restore arrow when its value differs from the default. "Restore all defaults" resets every parameter, tier and the preview grid.
- "Assumptions and notes" block at the bottom, 11px #5F5E5A, followed by a source line.
- Colors are resolved through a probe element in script (light-dark() values cannot be interpolated directly).
- Data colors: Okabe-Ito. Observed data #D55E00, model #0072B2, Essaid benchmark #009E73, water table #5F5E5A dashed. Extra series #E69F00, #56B4E9, #CC79A7, #F0E442.
- Oil saturation field colormap: sequential, white (S_o = 0) to #D55E00 (S_o = 1). Same map in F1 figures.
- Libraries by CDN only (d3 7.8.5 as in R2, KaTeX for equations in F3).

Python figures (F1)
- Serif font (Times New Roman), background #FAF9F6, same series colors as above.
- Axis labels with symbol and units, e.g. "Oil saturation, $S_o$ (-)", "Elevation (m above sea level)".

Text conventions (all files)
- No em dashes and no semicolons. Dash only in numeric ranges.
- SI units in code. UI may show days and years, conversions stated.
- Every parameter shown with its source label (T, D, L, R, A).
- Equation and figure numbers follow Section 5 and a figure register (to be added when figures exist).

Tech memo (F10)
- Word, Times New Roman, black and white only, equations as images sized to body text.

---

## 9. Run control policy (F2)

- Every slider range is bounded (Section 6) to physically typical values.
- Before each run, estimate cost as cells x estimated time steps x estimated Picard iterations, calibrated against measured runs.
- Below threshold: run automatically on parameter change (debounced).
- Above threshold: do not run. Show a warning with the estimated run time and a "Run simulation" button.
- Solver runs in a Web Worker so the page stays responsive. Progress bar and Cancel button for runs longer than about 2 s.
- Tiers 2 and 3 exceed the threshold at most settings (about 60 to 90 s).
- Preview checkbox forces a 25 x 25 grid (about 3 s).
- Settings that match a sensitivity case load instantly from sensitivity_cache.json (final state only).
- Estimates use a warmed-up benchmark at load, then a correction factor learned from each finished run (stored in the browser).

---

## 10. Change log

| Date | File | Change |
|---|---|---|
| 2026-12-12 | F4 | Log created with decisions D-01 to D-10, registers, style guide |
| 2026-12-12 | F5, F6, F7 | Panel 2 and Panel 4 digitized |
| 2026-12-12 | F13 | Panels 1 and 3 digitized, parameters re-derived (D-12) |
| 2026-12-12 | F1, F2a | Solver written, coupled formulation (D-11), speed and robustness changes (D-14) |
| 2026-12-12 | F2, F3 | Model and docs pages built |
| 2026-12-12 | F11, F12 | Sensitivity analysis and cache (D-15) |
| 2026-12-12 | F2 | "?" links replaced by "i" info icons, per-parameter restore arrows, "Restore all defaults" button, run time estimate recalibrated |
| 2026-12-12 | F2 | Info icons blue (R2 style) with hover descriptions for every parameter and tier, Background section (spill history, what the model does, how to use) |
| 2026-12-12 | F2 | v1.3: water table labeled with elevation, units on the color scale, info buttons solid blue, header doc links as "method ↗" text links, top bar with Calculation reference (click-for-the-math), Assumptions, Known issues, Revision notes, Checks (5 test cases, 7 result checks) |
| 2026-12-12 | F2 | v1.4: Model parameters header with source tag key, grid presets (Preview 25, Standard 50, Fine 100, live estimates) and time presets with guidance, range under every input, sliders plus number boxes for exploratory parameters (log for k and mu_o), docs link inside pinned info notes, per-group doc links and Preview checkbox removed, reference panels merged into one Model notes panel |
| 2026-12-12 | F2 | v1.5: Trapped oil view explains when it is empty (Tier 2 off, or field not stored for cached cases), color scale max 0.3 for that view |
| 2026-12-12 | F2 | v1.6: Tier 3 run time factor recalibrated from measured runs (was about 10 times low), Tier 3 runs excluded from the learned speed correction |
| 2026-12-12 | (analysis) | Grid aspect check: 50x50 (dx 2 m, dz 0.2 m) vs 100x50 changes oil at 015 by +1% and lens by -4%. 50x100 (dz 0.1 m) changes oil at 015 by -3.5%, peak So by +9.5%, lens by +4%. Vertical resolution controls accuracy, square cells not needed. Candidate default: refine dz rather than dx (O-6). |
| 2026-12-12 | F3 | Docs: Grid resolution and cell aspect ratio subsection added under Numerical method (truncation error argument, refinement table) |
| 2026-12-12 | F2 | v1.7: restore arrow space reserved (no input shift), slider scale labels and default marker, bordered parameter groups, conditions statement under the cross-section. Slider positions verified correct (k is log 0.1 to 100, midpoint 3.2) |
| 2026-12-12 | F2 | v1.8: High/Med/Low confidence labels on physical parameters (sliders unchanged, user chose label only), Planned work list in Model notes |
| 2026-12-12 | F2 | v1.9: Model parameters key split into three columns (source, confidence, controls), one line per symbol |
| 2026-12-12 | F2 | Parameter key uses flex wrap so Controls spans the full width when it drops to its own row |
| 2026-12-12 | (analysis) | Tier 1 at defaults holds all 8 m3/m in the unsaturated zone (none reaches the water table). Cause: residual retention capacity of the 6.6 m vadose zone at S_or 0.15 (6.6 x 0.38 x 0.15 = 0.38 m) exceeds the spill depth over the 22 m footprint (8/22 = 0.36 m), and the residual floor applies from first invasion. S_or 0.05 lets 3.7 of 8 m3/m reach the water table, 0.10 only 1.5. Fix pending user decision (O-8). |
| 2026-12-12 | F2, F3 | v1.10: Tier 1 residual issue in Known issues, Planned work and docs Limitations (decision deferred by user). v1.11: cross-section at Panel 1 scale (5.6x vertical exaggeration, 420 to 434 m, model top marked), 015 profile at Panel 4 column scale, linear k (0.5 to 15) and mu_o (1 to 20) sliders, Restore all defaults in the parameter header |
| 2026-12-12 | F2, F3 | v1.12: Tiers renamed to model complexity options (core model, Complexity 1 to 4) on the page, docs and sensitivity section (Python figure labels and internal ids unchanged). How to use under The spill. Effect bars (Strong, Moderate, Weak) from the OAT sensitivity. 015 table beside the profile. Links to USGS Panel 1 and 4 pages. Local Python runner added to Planned work, usage note in Known issues |
| 2026-12-12 | (analysis) | Sensitivity still valid for the uncalibrated defaults: no solver change since it ran, and the narrowed k and mu_o ranges still contain every case. Limits: local (one at a time around defaults), run at 50 x 50 where peak So is about 10% under-resolved, and the Complexity 1 case at S_or 0.15 already showed the residual stall (peak at 425.5 m). Rerun after calibration and the residual decision, locally. |
| 2026-12-15 | F2, F3 | v1.13: animations. Precomputed Complexity 2+3 (50 x 50) and core model (50 x 100) cases in animations/, play control and time slider, Animate this run (about 60 frames, skips the final-state cache), Download GIF through the downloads capability (declared), plain link for local copies. Docs: Code walkthrough section (HW9, diffusion1d.py and Lecture 22 mapping, stability argument, Picard, function map, shortcuts, animation method) |
| 2026-12-15 | F2 | Linear timeline (0 to end of run, current time marked) drawn into animated cross-sections and GIFs, because frames are log spaced. Complexity 2+3 run: 1191 s under node, 84 frames, anim file 955 KB, GIF 2.9 MB. Core fine: 82 s, 65 frames, 1.3 MB, GIF 2.2 MB |
| 2026-12-15 | F2, F3 | v1.14: color scheme button (Auto, Light, Dark) on model and docs pages, saved in localStorage key lnapl_theme, plots redraw |
| 2026-12-15 | F2 | v1.15: timeline label centered on the marker and clamped (was switching sides at mid-run, user report), GIFs regenerated. Added hover readout, dark mode power-curve color scale, A- and A+ (body zoom, lnapl_zoom), settings codes (bemidji1:c=..&id=value, also read from #hash), PNG and CSV exports through saveFile (downloads capability or link), keyboard animation control, focus outlines, reduced-motion handling, role=status, print stylesheet |
| 2026-12-15 | F2, F3, F4 | v1.16: results.html (from results_template.html, no build step): borehole 015 table incl. animation runs (C2+3 50x50 col 0.84, core 50x100 col 0.64), GIFs beside Panel 1, complexity table, tornado, grid, verification, what it means. Linked from model header and docs. Images served as files (figures/, assets/, animations/). Talk plan doc: Bemidji model: 10-minute talk plan (Claude Doc) |
| 2026-12-15 | F1-F4 | v1.17: BINS-style documentation (pattern from T. Chow's BINS.py, Drive folder BINS_v5_copy, no manual found). Docs sections numbered 1 to 13, equations tagged [s.u.n] (old (1)-(15) mapped: 1>3.1.1, 15>3.1.2, 2>3.2.1, 3>3.3.1, 4>3.3.2, 5-6>3.3.3, 7>3.3.4, new 3.3.5 threshold, 8>3.4.1, 9>3.4.2, 10>5.1.1, new 5.1.2, 5.2.1 Celia, new 5.2.2 C block, new 5.2.3 upstream, 6.x walkthrough, 11-14>7.1.1-7.1.4). Code comments use [s.u.n] and number algorithm steps (1)-(13) in run/advance/coupled_iteration (py and js). make_flowchart.py writes figures/fig_algorithm_flowchart.svg/.png and the themed inline copy placed on results.html#algorithm. Results page: one Assumptions section above the flowchart. Solver logic unchanged (comments only) |
| 2026-12-15 | F3, F4 | v1.18: BINS manual (Nov 23 2026, T. Chow) received. Manual has no flowchart; adopted its 'Called by / Calls' nesting idea. Algorithm now three titled charts with ISO 5807 symbols (terminator, I/O, process, predefined process, decision): levels (run > advance > coupled_iteration, counts 313 steps, 12 retries, 1,993 Picard passes), Chart A run() with explicit time scheme (backward Euler), Chart B advance() Picard loop. Boxes show step, equation tags, py and js function, docs section. make_flowchart.py writes figures/fig_algo_{levels,run,step}.{svg,png} and inline themed copies. Old single flowchart removed. Offered next: BINS-style function reference cards and component table in docs |
| 2026-12-15 | F1, F3 | v1.19: docs gained BINS-style labeled equation terms [3.2.2] water and [3.2.3] oil (storage, pressure-driven flow, gravity drainage, source), component table 6.5 (math, py, js, step), function reference cards as new section 12 (Files now 13, References 14), BINS manual cited (Goodfriend and Chow 2026). Getting started section skipped (model page How to use covers it). Nav links no longer shrink |
| 2026-12-15 | F2 | v1.20: Make GIF (was Download GIF) shows the GIF playing under the cross-section (object URL in #gifPreview) with optional Save GIF and Close. Results page GIFs confirmed loading |
| 2026-12-15 | F2 | v1.21: fix for the page opened from the folder (file://): fetch is blocked there, so data also ships as .js (make_datajs.py writes sensitivity_cache.js, animations/anim_*.js setting window.LNAPL_DATA). loadData() tries the script, falls back to fetch .json. Tested file:// and http: animation loads, GIF builds and plays. Known issue 'Cache needs the folder served' removed. Rerun make_datajs.py after any cache or animation change |
| 2026-12-15 | F1, F3 | v1.22: docs 3.0 PDE statement (two-phase Richards, mixed form, passive air, degenerate parabolic) with domain, BCs, IC tagged [3.0.1]-[3.0.4]. Section 10 renamed Verification and validation: 10.1 hand calcs H1-H9 with units vs model (H4 fringe height 0.192 hand vs 0.218 m model, grid effect), 10.2 validation summary, 10.3 automated checks. Results page verification links to 10.1. Planned work: Move to GitHub (user has no account yet, plan migration before moving) |
| 2026-12-15 | D-16, F2-F4 | DECISION (O-6 closed): reported results and calibration at 50 × 100 (dx 2, dz 0.1 m), page default stays 50 × 50, Fine preset now 50 × 100. Richardson [5.1.3]: extrapolated peak So 0.794, column 0.633 m, so 50 × 50 is ~11% and 5% off, 50 × 100 ~3% and 1%. Results headline now 0.64 m. Still to do: 50 × 200 core run to confirm second-order range, Complexity 2+3 at 50 × 100 (~1 h, run locally), calibration at 50 × 100 |
| 2026-12-15 | F2 | v1.24: Background split into blocks, location maps (US, Minnesota, site inset) from make_maps.js, label halos. Overlap check (svg_overlap_check.js) clean on all five SVG figures. |
| 2026-12-15 | D-17, F1-F4 | v1.25: notation matched to CE173 Lectures 25 and 26 (docs 3.0a, symbol table, references). Comments only in F1 and F2a. |
| 2026-12-15 | F2, F3, results | v1.26: numbered references with superscript cross-references and hover tooltips (cite.py, one list shared by all pages, first mention per section cited, build_pages.py now also builds results.html). |
| 2026-12-15 | D-18, F1-F4 | v1.27: LNAPL Spill Simulator rebrand and generalization (see D-18), 1979 aerial photo (courtesy USGS via MPR News) and site today paragraph, map inset text enlarged, map PNGs rendered with Chromium (cairosvg ignores paint-order halos), results profile figure redrawn on the Panel 4 elevation scale (make_profile_fig.py). |
| 2026-12-15 | F2, F3 | v1.28: Domain group (L_x, z_top, z_bot, x_obs) with geometry checks, plot axes follow the domain, docs domain written as (0, L_x) x (z_bot, z_top). Repository folder for GitHub prepared (D-19). |
| 2026-12-15 | D-22, F1-F4 | v1.32: Memo tab, View menu (zoom and color scheme), last revised line, intro reorder with smaller images, vertical docs contents, flowchart CSS variables added to docs, agnostic limitations, Figures 6 to 8 in one row at the same vertical scale (GIFs re-rendered with current process names), divergence section [C.10] to [C.12] and conclusions on the Case study tab, wrapped profile legend labels, writing sweep. |
| 2026-12-15 | D-22, F2, F3 | v1.33: left contents column on docs, case study, memo and improvements (make_toc in build_pages.py, styles in nav.py), full screen figure viewer, scroll highlight, back to top, heading links, skip link, favicon, Open Graph text, Picard explanation (docs 4.4, [4.4.1] to [4.4.3], modified Picard now [4.4.4]), Water table under Fluid properties, Memo tab cut to the outline of the assignment sections. Full memo draft kept in Project docs claude/bemidji/memo_full_draft.md. |
| 2026-12-15 | F2, F3 | v1.34: live full screen for the cross-section and profile cards (data-livefs, plots rescale), back to top on every page, uniform titles "LNAPL Spill Simulator: X", memo outline shortened, page-describing sentences removed. Reviewer name removed from the memo and from git history (force push). |
| 2026-12-15 | F2, results | v1.35: grid and time guidance as i notes, base model row in the process list, COLS Soil / Fluid+Spill / Domain+Water table / Time and grid. Base model animation rerun with seasonal frame times (run_frames.js, 59 s) so both animations share 84 frame times, GIFs re-rendered, column at 015 unchanged (0.64 m). |
| 2026-12-15 | F2, results | v1.36: batch runner (BATCH_LISTS validation1 and quick, file lists, summary format lnapl-batch-1, analyze_batch.py), input check (n 0.38 D97, rho_o 854 E93, beta_ow 2.74 and beta_ao 2.77 from H94 tensions, viscosity unverified), heterogeneity guard (KF extent 0-120 m, 420-430 m), six wells comparison (wells_compare.py, Panel 1 bands, band estimate 1.22 m at 015 against 0.92 m core). |
| 2026-12-15 | F2, results | v1.37: RunUI (bottom status bar, green check and red X notices, beforeunload warning) for single and batch runs. Browser batch validation1 (data/batch_validation1.json): column 0.664, 0.641, 0.639 m at nz 50, 100, 200, heterogeneous Fine 0.647 m, mass error below 4e-5. |
| 2026-12-18 | F2, F3, repo | v1.38: links to other pages open in a new tab during a run (run continues), status bar text on aborting, US map national outline (topo.mesh a===b), map height 704, labels moved off Lake Superior. Changelog from REVISIONS (CHANGELOG.md, docs Section 10), semantic version tags and GitHub releases (issue #1). |
| 2026-12-12 | (preferences) | Engineering Analysis Preferences updated: HTML info button, background, restore, heavy computation rules, Numerical models section, sensitivity expectations rule. Tools added: digitize_plot.py, oat_sensitivity.py, html_widgets.js. New Approaches folder: runtime_optimization.md, numerical_model_workflow.md |

---
| 2026-12-18 | site | v1.39.0: tabs Home, Documentation, Memo. Case study page moved to Documentation Section 9 (Model calibration and validation), results to the Memo. Improvements to Memo further work and GitHub issues #2 to #8. results.html and improvements.html are redirect stubs. Site search. README trimmed, build table moved to Documentation Section 8. Batch lists calib1 (27 runs) and het_anim (animated). results_template.html and improvements_template.html unused, kept until deletion is confirmed |
| 2026-12-18 | site | v1.40.0: calibration from 51 browser runs (data/batch_calibration1.json, 2.json, score_calibration.py). Base model cannot match 015 (unsaturated-zone oil). Calibrated: residual oil on, V_s 8, S_or 0.05, k 1.4e-12, mu_o 0.008: column 0.93, peak 0.56 at 423.45, mean above 424.2 0.12, RMSE 0.085, six-well band agreement 0.81 (oil body too narrow). Defaults not yet changed, waiting for the Calibrated runs list. Heterogeneous animation added. Batch: time left, whole-batch progress, loaded list selected and locked. Estimator: fluctuation factor 40*(25/nz)^0.6, heterogeneity x1.6 per iteration |
| 2026-12-18 | site | v1.41.0: defaults calibrated (residual oil on, k 1.4e-12, mu_o 8e-3, S_or 0.05, tag C, also in bemidji_lnapl.py DEFAULTS). Page opens on anim_cal_base. Animations cal_base, cal_het, cal_ef from data/batch_calibrated.json (calibrated + het 0.97 m column, peak 0.48. + entrapment and fluctuation 0.95 m, peak 0.33 at 423.15). Old animations (core_fine, c23, het_fine) unlisted, files kept. Sensitivity cache matched against sensitivity/cache_defaults.json (pre-calibration). Memo results 2x2 GIF grid, GIFs resampled to the 84-frame fluctuation timeline. Sections 9.4, 9.7, 9.8, 9.10 still pre-calibration |
| 2026-12-18 | site | v1.42.0: All processes run (tiers 1-4, calibrated, 34 min): column 0.97, peak 0.33 at 425.05, 015 RMS 0.111. Animation cal_all + GIF, Memo 2x2 GIFs + Panel 1 below. Panel 1 comparison table (docs 9.5, runs as rows, wells as columns, from make_saved_results.py -> data/panel1_comparison.json). Borehole 015 named the calibration standard, six wells the validation (docs 9.6, Memo). Saved results: data/saved/<list>.json for calib1, calib2, calibrated, calibrated_all (index in data/saved/index.json), shown with a green note when the list's cases match the current defaults. Batch table: 015 RMS error and wells with oil, sortable, best highlighted. Band agreement score dropped (misleading) |
| 2026-12-18 | site | v1.43.0: USGS Panel 4 heterogeneous runs digitized (digitize_panel4_sims.py: essaid_het_015 col 0.42 peak 0.89, essaid_het_hyst_015 col 0.59 peak 0.90). Our Panel 4 style figures (fig_profile_015.png, fig_profile_015_usgs.png). 015 RMS: USGS 0.14-0.15, base before calibration 0.132, calibrated 0.085-0.111 (fitted, in-sample). Docs 9.4 and Memo state the calibrated error is fit, not skill; validation is the six wells (2 of 6 reached, 5 before calibration). Memo GIFs stacked right |
| 2026-12-18 | site | v1.44.0: Documentation h2 sections are closed dropdowns (collapse_sections in build_pages.py, links and hashes open them). Docs and Memo content full width like Home (nav.py docgrid 240px + 1fr). Memo GIFs 2x2 at right, profile figures side by side. Stale pre-calibration text fixed (oil viscosity, spill volume, summary). make_gifs.py replaces the workspace-only GIF script. Deletion candidates awaiting confirmation: DEPLOY.md, animations/make_anim.js, animations/run_frames.js, animations/make_gif_playwright.py |
| 2026-12-18 | site | v1.45.0: Documentation 10 -> 8 sections: 3 Numerical method (old 3 and 4 merged, equations renumbered: cell balance 3.2.1, harmonic 3.2.2, upstream 3.2.3, time 3.3.x, Picard 3.4.1-4, coupled storage 3.4.5, C block 3.4.6, processes 4.1.x), 6 Code and files (function table, files, build), 7 Calibration and validation (7.1 data and inputs, 7.2 calibration, 7.3 borehole 015, 7.4 six wells, 7.5 verification and grid, 7.6 departures). Sensitivity section removed (two sentences in 7.2, Memo further work). Text about 7,400 words, from about 9,900. Memo GIFs 1-2 rebuilt with 84 distinct frames (merged duplicates made them drift). Deleted DEPLOY.md, animations/make_anim.js, run_frames.js, make_gif_playwright.py |

## 11. Open items

- O-1. Verify oil density, viscosity and porosity against open literature (still labeled A).
- O-3. Calibrate V_spill (and k, alpha) against the borehole 015 metrics. Docs section "Calibration targets" gives the sequence.
- O-5. Figure register: Fig. 1 Panel 3 fit, Fig. 2 Panel 2, Fig. 3 Panel 3, Fig. 4 V2 Buckley-Leverett, Fig. 5 sensitivity tornado (docs numbering). Memo figures to be numbered separately.
- O-6. Decide whether the Standard grid should move to finer vertical cells (for example 50 x 75), peak So still changes about 10% from dz 0.2 to 0.1 m.
- O-8. Tier 1 residual fix: options are separate vadose and saturated residuals, a history-dependent residual, or recalibrating V_spill with Tier 1 on.
- O-7. Note in tech memo that data came from USGS posters rather than R-04 directly.

---

## 12. Next steps (handoff, 2026-12-12)

State at handoff: model page v1.6 (artifact slug 1839c02f-c07c-4b81-a06d-d62a051a1b27), docs page with grid section, Checks 12/12 PASS, V1 to V4 PASS, sensitivity 33 cases cached, zip current. Preferences artifact (slug 3450623a-fa41-4cbd-a5e6-557d46a71dde) updated with tools and Approaches.

Ordered next steps:
1. Calibration (O-3). Fit V_spill first, then k, then alpha against the borehole 015 targets (observed oil column 0.92 m, peak So 0.59 at 423.4 m). Tier 0 currently gives 0.66 m and 0.71. Use the sensitivity tornado to pick the order.
2. Grid default (O-6): DECIDED 2026-12-15, 50 × 100 for reported results (D-16). Decide on 50 x 75 or 50 x 100 for Standard and a vertical-only Fine preset. Recompute the cache base cases if the default changes.
3. Estimator check. Confirm the v1.6 Tier 3 estimate on a real browser run with all four tiers (expect about 24 min shown). Tier 2 alone still uses an assumed x1.3.
4. Tech memo (results deliverable). Figures: cross-section at 10 yr, 015 profile vs Panel 4, mass history, tornado, tier comparison. Number memo figures separately from docs (O-5). Note the USGS poster data source (O-7).
5. Tier 1 residual model (O-8): user deferred the decision until the model sees more use. Documented in Known issues, Planned work and docs Limitations.
6. Literature check of the assumed oil properties and porosity (O-1).

6. Confidence indicator: done in v1.8 as labels only (user choice). Slider set unchanged.
7. Final cached showcase runs (cases not chosen yet, user will revisit). Listed under Planned work on the page. Freeze the solver and plotting first, then run at Standard or Fine, store all six snapshots, and record a solver hash in the cache so a later code change flags stale results.

9. Local Python runner (next major step, user decision 2026-12-12). Add a command-line mode to bemidji_lnapl.py: parameter file in, compact JSON out (snapshots, 015 profile, mass history, run stats). The user runs heavy jobs in their own environment and shares only the summary files. Candidates: Fine grid and all-option runs, GIF frames, sensitivity rerun after calibration, calibration sweeps, grid convergence, verification reruns, cached showcase runs.
10. GitHub migration (requested 2026-12-15): user to create an account, then lay out repo structure, Pages hosting, what stays out (large caches), and README before moving.
8. Spill animation: BUILT 2026-12-15 (v1.13). GIFs made with the page's own exporter through playwright (/tmp/gifmake.py pattern: open page, click animation, click Download GIF). Redo after calibration with animations/run_frames.js then make_anim.js. Original notes: Decided: plays in the page (play, pause, time scrubber on the cross-section) with GIF export. Not decided: whether the 015 profile or mass history animate alongside, and which cases are cached (tied to the showcase runs, after calibration). Cross-section evolving over time from cached runs, plus an option to build one from the current parameters with a run time warning. Notes: current runs store only 6 snapshots, an animation needs about 40 to 60 frames, log-spaced in time. Frames quantized to 8 bits cost about 2.5 KB each at 50 x 50, so about 150 KB per cached case. Frames can be recorded during any run at almost no extra cost, so the warning is the normal run time estimate plus a few seconds of encoding.

Offered, not confirmed by the user (ask before doing):
- Cache Fine-grid default runs for Tiers 0, 1 and 4 with all snapshots.
- Add a Residual oil (Tier 1) view to the cross-section.
- Delete the old preference assets bb1540b2536865eceed09c82c5f59b7f and 076815ed9e79e0f55d1a69b8c7988a95.

Rebuild procedure: edit model_template.html or docs_template.html, run build_pages.py, run style_check.py, check in playwright (Checks 12/12), publish index.html and docs.html to the artifact, copy to /tmp/pkg/bemidji_lnapl and rezip, write project_log.md to Project docs claude/bemidji/project_log.md.
