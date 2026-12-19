# Changelog

All notable changes to the LNAPL Spill Simulator. Versions follow semantic versioning (MAJOR.MINOR.PATCH): MINOR for new features and model changes, PATCH for fixes. Each version from v1.29.0 on has a git tag and a GitHub release.

## v1.46.1 (2026-12-18)

Changed: Memo file list one item per line and introduction figure layout fixed. Removed: Documentation summary box.

## v1.46.0 (2026-12-18)

Changed: Memo text revised by the author. Method rewritten with Table 1 (calibrated parameters) and Table 2 (borehole 015 at 10 years).

## v1.45.1 (2026-12-18)

Changed: figure positioning on the Memo tab.

## v1.45.0 (2026-12-18)

Changed: Documentation simplified from 10 to 8 sections. Numerical method and numerical solution merged (Section 3), function reference and files merged (Section 6), calibration and validation reorganized into data and inputs, calibration, borehole 015, six wells (validation), verification and grid, departures (Section 7). Equations renumbered with their sections. Removed: the sensitivity analysis section, now further work around the calibrated and measured parameters.

## v1.44.0 (2026-12-18)

Changed: Documentation sections are dropdowns, closed by default, opened by any link into them, with Open all and Close all. Documentation and Memo use the full page width like Home. Stale references to the pre-calibration defaults updated. Download summary renamed Download results. Added: make_gifs.py.

## v1.43.1 (2026-12-18)

Changed: Memo uses the full page width, animations in a 2 × 2 grid at the right, borehole 015 figures side by side under a title per figure (1993 USGS simulations, this model).

## v1.43.0 (2026-12-18)

Added: the two heterogeneous USGS simulations in Panel 4 digitized. Borehole 015 profiles laid out like Panel 4, one panel per run, for this model and the USGS runs (Documentation Section 9.4), with the fitted and unfitted runs separated. Changed: Memo animations stacked at the right.

## v1.42.0 (2026-12-18)

Added: All processes animation (calibrated, all four processes). Saved results: a built-in list that has been run shows its results and a download link without running it. Borehole 015 RMS error (calibration standard) and wells with oil (validation) columns in the calibration runs table, sortable, best run highlighted. Panel 1 comparison table (Documentation Section 9.5).

## v1.41.1 (2026-12-18)

Added: Calibrated, all processes list in the calibration runs. Removed: the three pre-calibration animations.

## v1.41.0 (2026-12-18)

Changed: the defaults are the calibrated case study (residual oil on, k 1.4 × 10⁻¹² m², μo 8 mPa·s, Sor 0.05, tag C), and the page opens on the calibrated run (Fine grid). Precomputed animations, Memo results, borehole 015 and six-well figures are the calibrated runs. Download summary is unavailable while a batch runs. Cancel and Stop are red while a run is active. The sensitivity cache stays valid for the settings it was computed at (the pre-calibration defaults).

## v1.40.0 (2026-12-18)

Added: calibration (Documentation Section 9.6, 51 browser runs): residual oil on, spill volume 8 m³/m, residual oil 0.05, permeability 1.4 × 10⁻¹² m², oil viscosity 8 mPa·s match the borehole 015 oil column, peak and unsaturated-zone oil. Heterogeneous permeability animation. Calibration set 2 and Calibrated runs lists. Time left in the bottom status bar. Changed: Batch runs renamed Model calibration and validation runs, a loaded list file shows as the selected list and the list is locked during a run, the status bar shows progress of the whole batch, the run time estimate for water table fluctuation refit to browser runs (it overestimated fine grids about eightfold).

## v1.39.0 (2026-12-18)

Changed: Import settings, Restore all defaults and Export settings moved into the parameters section, Show case study data beside Import settings, Checks beside the run status, a divider and Field label between the animation and field buttons, animated batch cases saved in the precomputed animation format, Model notes removed (its content is in the Documentation, the Memo and the changelog). Three tabs (Home, Documentation, Memo). The case study page became Documentation Section 9, Model calibration and validation, and its results moved to the Memo. The Improvements page items moved to the Memo further work and GitHub issues. Old links forward to the new locations. Added: site search in the tab bar, a calibration case list and animated cases in the batch runner.

## v1.38.1 (2026-12-18)

Changed: Memo tab holds the technical memorandum (cover letter, attachments, introduction, method, results, discussion and conclusions) with figures at the side. Fixed: case study discussion quotes the Fine grid peak oil saturation (0.77).

## v1.38.0 (2026-12-18)

Changed: while a run is active, the other pages open in a new browser tab so the run continues, and the status bar says that closing or reloading the page aborts the simulation. United States map outlined around the national border and coast. Added: changelog (CHANGELOG.md and Documentation Section 10) and version tags with GitHub releases.

## v1.37.0 (2026-12-15)

Added: status bar at the bottom of the page during runs, completion and failure notices, a warning before leaving the page during a run. Case study: 50 × 200 grid check and Fine grid heterogeneous run from a browser batch.

## v1.36.0 (2026-12-15)

Added: batch runs (case lists run in the browser, one summary file), input check against published site values, six cored wells comparison. Changed: porosity and oil density sourced from published values. Fixed: heterogeneous permeability disabled when the domain lies outside the case study field.

## v1.35.0 (2026-12-15)

Changed: grid and time guidance moved to i notes, base model listed with the processes, parameter columns balanced (Fluid properties with Spill, Domain with Water table). Fixed: Figures 6 and 7 on identical frame times (base model rerun at the fluctuation run frame times).

## v1.34.2 (2026-12-15)

Fixed: Figures 6 and 7 rebuilt on shared frame times and started together.

## v1.34.1 (2026-12-15)

Fixed: captions describe figure content only, layout explanations removed.

## v1.34.0 (2026-12-15)

Added: full screen for the cross-section and profile plots. Changed: page titles, back to top on every page, memo outline, page descriptions removed.

## v1.33.0 (2026-12-15)

Added: contents column at the left edge of the Documentation, Case study, Memo and Improvements pages, highlighting the section in view. Full screen button on every figure (Escape closes). Back to top button, link icons on section headings, skip to content link, site icon and link preview text. Documentation 4.4 explains Picard iteration [4.4.1] to [4.4.3]. Changed: Water table group under Fluid properties. Memo tab reduced to the outline of its sections.

## v1.32.0 (2026-12-15)

Added: Memo tab with the technical memorandum, a View menu (accessibility icon) with page zoom that scales text and figures together and the color scheme, and a last revised date under each page title. Changed: intro order is What the model does, Background, How to use it, with smaller photo and maps. Documentation has a vertical contents list, flowchart colors restored, and limitations that apply to any site. Case study: Figures 6 to 8 in one row at the same vertical scale, a section on why the model departs from the observations, and rewritten conclusions. Fixed: long profile legend labels wrap instead of being cut off.

## v1.31.0 (2026-12-15)

Changed: parameter groups renamed Soil properties and Fluid properties and laid out in one row (Domain, Spill and Water table stacked in one column). Info icons: a click always shows and pins that note. Ranges above 1000 shown as whole numbers.

## v1.30.0 (2026-12-15)

Changed: fixed tab bar on every page (Simulator, Documentation, Case study, Improvements) holding the text size (up to 200%) and color buttons. Background, What the model does and How to use it are separate boxes, photo beside the text, larger map text. USGS panels drawn at the same meters per pixel as the plots. Cross-section conditions list the physical processes in order, 0 Capillary-gravity flow (base) to 4. Settings export as CSV, TSV, TXT or JSON and import from those files, share link. Plot downloads as PNG, JPEG or SVG and data as CSV, TSV or JSON. Checks moved to the parameters header. Documentation keeps theory and numerics (with the algorithm flowcharts), case study data, parameters, calibration, sensitivity, verification and validation moved to the Case study page.

## v1.29.0 (2026-12-15)

Added: AI-assisted code notice at the top of the model, docs and results pages. Repository: MIT license, NOTICE.md with content and third-party licenses.

## v1.28.0 (2026-12-15)

Added: Domain group (section length, ground and base elevation, observation column), so any site geometry can be entered. Footprint, observation column and water table are kept inside the section before a run. The cross-section and profile axes follow the domain. Without case study data the unsaturated-zone mean uses the band from 0.8 m above the model water table to the ground.

## v1.27.0 (2026-12-15)

Changed: renamed LNAPL Spill Simulator, with Bemidji as the case study. Background (with maps and a 1979 site photo), What the model does (with assumptions) and How to use it as separate sections. Model complexity options are now added physical processes. Simulated time 0.5 to 50 yr with presets to 50 yr, snapshots at fixed fractions of the run. Show case study data switch and a Hide per USGS panel, panels aligned with the plots by elevation. Stored case study profiles can be overlaid. Oil mass plot and sensitivity bars removed (sensitivity stays on the case study page). Numbered italic figure captions.

## v1.26.0 (2026-12-15)

Added: numbered references (docs Section 14) and superscript citation numbers on the model, docs and results pages. Hover a number to see the full reference, click it to jump to the entry. One list (cite.py) keeps the numbers the same on every page.

## v1.25.0 (2026-12-15)

Changed: notation matched to the multiphase and unsaturated flow references. Porosity is n, van Genuchten n is n<sub>vG</sub>, capillary pressure P<sub>C</sub>. Docs Section 3.0a derives the model equation from the multiphase flow equation and maps every symbol. No change to results.

## v1.24.0 (2026-12-15)

Changed: Background split into four blocks (The spill, Where it is, What the model does, How to use it). Added: location maps, the United States with Minnesota shaded and Minnesota counties with Beltrami County shaded, Bemidji and the spill site in an inset, and a link to the USGS site photo.

## v1.23.0 (2026-12-15)

Changed: the Fine grid preset is 50 × 100 (2 m × 0.1 m cells), halving only the cell height, and is the grid for reported results and calibration. Standard 50 × 50 stays the default for exploring. Richardson extrapolation puts Standard about 11% and Fine about 3% from the converged peak oil saturation.

## v1.22.0 (2026-12-15)

Docs: Section 3.0 states the PDE (two-phase Richards equation, mixed form, passive air) with its domain, boundary and initial conditions [3.2.5] to [3.3.6]. Section 10 is now Verification and validation, with nine hand calculations from the assumptions compared with the model (H1 to H9) and a validation summary.

## v1.21.0 (2026-12-15)

Fixed: opened straight from the folder (double click, file://), the precomputed animations and the sensitivity cache did not load because browsers block reading local files. The data now also ships as .js files that load from a folder.

## v1.20.0 (2026-12-15)

Changed: Make GIF (was Download GIF) builds the GIF and plays it under the cross-section. Saving it is a separate Save GIF button.

## v1.19.0 (2026-12-15)

Docs: added labeled equation terms [3.2.6], [3.2.7], a component table (math, function, step) in 6.5 and function reference cards (Called by, Inputs, Outputs, Calls) in section 12.

## v1.18.0 (2026-12-15)

Changed: the algorithm is drawn as three titled charts with standard flowchart symbols on the Results page: how the loops nest, Chart A (one run, fully implicit time steps) and Chart B (one time step, Picard iteration). Boxes give step numbers, equation tags, function names and docs sections.

## v1.17.0 (2026-12-15)

Changed: equations are referenced by docs section, such as [3.4.4], [3.4.5], on this page, in the docs and in the code. Code comments number the algorithm steps (1) to (13), matching the flowchart on the Results page, which also gained one Assumptions section.

## v1.16.0 (2026-12-15)

Added: Results page (results.html) with the borehole 015 comparison, both animations beside Panel 1, model complexity options, sensitivity, grid resolution and verification. Linked from the header.

## v1.15.0 (2026-12-15)

Fixed: the timeline label in animations and GIFs jumped from one side of the marker to the other at mid-run. It now follows the marker. Added: hover readout on the cross-section (x, elevation, value), a dark mode color scale that keeps thin oil visible, A− and A+ text size, Copy and Load settings codes, PNG export of each plot and CSV export of the 015 profiles and metrics, keyboard control of animations (space, arrows), visible focus outlines, slower playback and no motion effects when the system asks for reduced motion, announced run status, and a print layout.

## v1.14.0 (2026-12-15)

Added: color scheme button (Auto, Light, Dark) in the header of the model and documentation pages, saved per browser. Plots redraw in the chosen scheme.

## v1.13.0 (2026-12-15)

Added: animations. Two precomputed cases (Complexity 2+3, base model on a 50 by 100 grid) play in the cross-section with a time slider. Animate this run saves about 60 frames from your own settings. Download GIF saves the cross-section, a linear 0 to 10 year timeline and the conditions line for every frame. Docs: code walkthrough relating the solver to HW9, diffusion1d.py and Lecture 22, with the run time shortcuts.

## v1.12.0 (2026-12-12)

Changed: Tiers renamed to model complexity options (base model, Complexity 1 to 4). How to use moved under The spill. The 015 metrics table sits beside the profile. Added: effect bars from the sensitivity analysis on each tested parameter, links to the USGS poster pages, a Planned work item to run heavy work in local Python and a Known issue on usage.

## v1.11.0 (2026-12-12)

Changed: the cross-section uses the same meters per pixel as USGS Panel 1 beside it (vertical exaggeration 5.6, 420 to 434 m, model top marked), and the 015 profile uses the same scale as one Panel 4 column. Permeability and oil viscosity sliders are linear, ranges 0.5 to 15 and 1 to 20 (they cover every sensitivity case). Added: Restore all defaults button in the Model parameters header.

## v1.10.0 (2026-12-12)

Documented: Complexity 1 at defaults keeps all oil above the water table (Known issues), decision on the residual model added to Planned work. Changed: Controls key spans the full width when it wraps.

## v1.9.0 (2026-12-12)

Changed: the Model parameters key is now a list with one line per symbol (source tags, confidence labels, controls) instead of one paragraph.

## v1.8.0 (2026-12-12)

Added: a confidence label (High, Med, Low) on every physical parameter, explained in the Model parameters header and in each info note, and a Planned work list in Model notes (validation, calibration, grid default, cached showcase runs, run time check, property check).

## v1.7.0 (2026-12-12)

Fixed: number boxes no longer shift when the restore arrow appears. Added: scale labels (minimum, midpoint, maximum) and a default marker under every slider, a box around each parameter group, and a conditions statement under the cross-section.

## v1.6.0 (2026-12-12)

Fixed: run time estimates for Complexity 3 were about 10 times too low (2.2 min shown, about 22 min actual for all four tiers). The Complexity 3 factor is now taken from the measured sensitivity runs and scales with amplitude, period and cells deep. Complexity 3 runs no longer change the learned browser speed, so one long run cannot skew later estimates.

## v1.5.0 (2026-12-12)

Fixed: the Trapped oil view showed an empty field with no explanation when Complexity 2 was off, and fell back to oil saturation for precomputed cases. It now says why the field is empty, and its color scale tops out at 0.3 for contrast.

## v1.4.0 (2026-12-12)

Added: Model parameters header with the source tag key, Grid presets (Preview, Standard, Fine, with live run time estimates) and Time presets with guidance, a range under every input, sliders with number boxes for exploratory parameters (log sliders for permeability and oil viscosity), documentation link inside each pinned info note. Removed: per-group and per-card documentation links, the Preview grid checkbox (now a preset). Changed: reference panels merged into one short Model notes panel.

## v1.3.0 (2026-12-12)

Added: Revision notes, Known issues, Calculation reference with click-for-the-math (click a dotted number), Assumptions panel, self-checks and test cases with a Checks indicator. Changed: info buttons solid blue with a light i, section links restyled, water table labeled on the cross-section with its elevation, units on the color scale.

## v1.2.0 (2026-12-12)

Added: Background section (spill history, what the model does, how to use), hover descriptions for every parameter and tier. Changed: info buttons blue (R2 style).

## v1.1.0 (2026-12-12)

Added: restore arrow on each changed input, Restore all defaults. Changed: question marks replaced by info icons, run time estimate recalibrated.

## v1.0.0 (2026-12-12)

First release: in-browser solver in a worker, cross-section, borehole 015 profile with metrics, oil mass history, USGS Panel 1 and 4 comparisons, preview grid, sensitivity cache.
