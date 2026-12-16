"""
analyze_sensitivity.py
Summarizes the one-at-a-time sensitivity runs (sensitivity/runs/*.json):
  - tornado figure per metric
  - table of changes with theory expectations and agreement
  - sensitivity_cache.json for the model page (compact final states)
  - sens_section.html, inserted into docs.html by build_pages.py
"""
import json, glob, os, math
import numpy as np

H = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(H)
runs = {}
for f in glob.glob(os.path.join(H, "runs", "*.json")):
    with open(f) as fh:
        r = json.load(fh)
    runs[r["id"]] = r

METRICS = [("col_015", "Integrated oil at 015, ∫S_o dz (m)", 2),
           ("peak_So", "Peak S_o at 015 (-)", 2),
           ("peak_z", "Peak elevation at 015 (m)", 2),
           ("vadose_So", "Mean S_o above 424.2 m (-)", 3),
           ("lens_length", "Lens length (m)", 0),
           ("depth_below_wt", "Oil depth below water table at 015 (m)", 2)]

LABELS = {"k": "Permeability k", "kx_kz": "Anisotropy kx/kz", "phi": "Porosity φ", "alpha_vg": "van Genuchten α",
          "n_vg": "van Genuchten n", "S_wr": "Residual water S_wr", "rho_o": "Oil density ρ_o",
          "mu_o": "Oil viscosity μ_o", "beta_ow": "Scaling β_ow", "V_spill": "Spill volume V_s",
          "t_spill_d": "Release duration", "wt_grad": "Water table gradient"}
RANGE = {"k": "0.5 to 15 ×10⁻¹² m²", "kx_kz": "1 to 5", "phi": "0.30 to 0.42", "alpha_vg": "4 to 10 1/m",
         "n_vg": "2.2 to 4.5", "S_wr": "0 to 0.08", "rho_o": "800 to 900 kg/m³", "mu_o": "2 to 20 mPa·s",
         "beta_ow": "2.0 to 3.5", "V_spill": "4 to 16 m³/m", "t_spill_d": "3 to 30 d", "wt_grad": "0 to 0.004"}

# Theory expectations, direction of change in each metric when the parameter goes up.
# +1 increase, -1 decrease, 0 little change expected. Reasoning in REASON.
EXPECT = {
    "V_spill": {"col_015": +1, "lens_length": +1, "peak_So": +1},
    "k": {"lens_length": +1, "col_015": -1, "vadose_So": -1},
    "mu_o": {"lens_length": -1, "col_015": +1, "vadose_So": +1},
    "phi": {"peak_So": -1, "col_015": -1},
    "alpha_vg": {"peak_z": -1, "lens_length": +1},
    "n_vg": {"peak_So": +1, "vadose_So": -1},
    "rho_o": {"depth_below_wt": +1},
    "beta_ow": {"depth_below_wt": +1},
    "kx_kz": {"vadose_So": +1},
}
REASON = {
    "V_spill": "More oil: thicker and longer lens. The dominant control on how much oil is present.",
    "k": "Higher conductivity lets oil drain and spread faster, so less is left above the water table and the lens spreads away from 015.",
    "mu_o": "Oil mobility scales with 1/μ_o. More viscous oil drains and spreads more slowly, so it stays closer to the spill.",
    "phi": "The same oil volume in more pore space gives lower saturations.",
    "alpha_vg": "Larger α means larger pores and a thinner capillary fringe, so the oil sits lower and spreads farther along the water table.",
    "n_vg": "Larger n gives a sharper retention curve, so oil drains more completely from the unsaturated zone and concentrates in the lens.",
    "rho_o": "Denser oil pushes down harder on the water, so the lens sinks deeper below the water table.",
    "beta_ow": "Larger β_ow means a weaker oil-water capillary barrier, so oil enters water-saturated pores more easily.",
    "kx_kz": "Lower vertical conductivity slows drainage through the unsaturated zone.",
}


def m(rid, key):
    r = runs.get(rid)
    return None if r is None else r["metrics"].get(key)


def main():
    base = runs["base"]["metrics"]
    params = list(LABELS.keys())
    rows = []
    for prm in params:
        lo, hi = m(f"{prm}_low", "col_015"), m(f"{prm}_high", "col_015")
        if lo is None and hi is None:
            continue
        ent = {"param": prm}
        for key, _, _ in METRICS:
            vlo = m(f"{prm}_low", key)
            vhi = m(f"{prm}_high", key)
            vlo = base[key] if vlo is None else vlo
            vhi = base[key] if vhi is None else vhi
            ent[key] = (vlo, vhi)
        rows.append(ent)

    # ranking by normalized swing on the two main metrics
    def swing(e, key):
        a, b = e[key]
        if a is None or b is None or base[key] in (None, 0):
            return 0.0
        return abs(b - a) / abs(base[key])
    for e in rows:
        e["score"] = swing(e, "col_015") + swing(e, "lens_length") + swing(e, "vadose_So")
    rows.sort(key=lambda e: -e["score"])

    # agreement with theory
    agree = []
    for e in rows:
        prm = e["param"]
        for key, exp in EXPECT.get(prm, {}).items():
            a, b = e[key]
            if a is None or b is None:
                continue
            d = b - a
            tol = 0.02 * max(abs(base[key] or 0), 1e-9)
            got = 0 if abs(d) <= tol else (1 if d > 0 else -1)
            agree.append((prm, key, exp, got, got == exp))

    # tornado figure
    import sys
    sys.path.insert(0, ROOT)
    import bemidji_lnapl as b
    plt, _ = b._mpl()
    keys = [METRICS[0], METRICS[4], METRICS[3], METRICS[1]]
    fig, axes = plt.subplots(1, len(keys), figsize=(12, 4.6), facecolor=b.STYLE["bg"], sharey=True)
    names = [LABELS[e["param"]] for e in rows]
    for ax, (key, lab, _) in zip(axes, keys):
        ax.set_facecolor(b.STYLE["bg"])
        b0 = base[key]
        for i, e in enumerate(rows):
            lo, hi = e[key]
            ax.barh(i, (lo - b0), left=b0, color=b.STYLE["model"], alpha=0.75, height=0.6)
            ax.barh(i, (hi - b0), left=b0, color=b.STYLE["obs"], alpha=0.75, height=0.6)
        ax.axvline(b0, color=b.STYLE["text"], lw=0.8)
        ax.set_title(lab, fontsize=9.5)
        ax.invert_yaxis() if ax is axes[0] else None
    axes[0].set_yticks(range(len(rows)))
    axes[0].set_yticklabels(names, fontsize=9)
    from matplotlib.patches import Patch
    fig.legend(handles=[Patch(color=b.STYLE["model"], alpha=.75, label="Parameter at low value"),
                        Patch(color=b.STYLE["obs"], alpha=.75, label="Parameter at high value")],
               loc="lower center", ncol=2, frameon=False, fontsize=9)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    os.makedirs(os.path.join(ROOT, "figures"), exist_ok=True)
    fig.savefig(os.path.join(ROOT, "figures", "fig_sensitivity_tornado.png"), dpi=150, facecolor=b.STYLE["bg"])
    plt.close(fig)

    # tier results
    tiers = []
    for rid, lab in [("base", "Tier 0 default"), ("tier1_base", "Tier 1, S_or 0.15"), ("S_or_low", "Tier 1, S_or 0.05"),
                     ("S_or_high", "Tier 1, S_or 0.25"), ("base_25", "Tier 0, 25 × 25 grid (reference for the rows below)"),
                     ("tier23_base_25", "Tiers 2+3, S_tr,max 0.2, A 0.5 m, 25 × 25"),
                     ("S_trmax_low_25", "Tiers 2+3, S_tr,max 0.1, 25 × 25"), ("S_trmax_high_25", "Tiers 2+3, S_tr,max 0.3, 25 × 25"),
                     ("wt_amp_low_25", "Tiers 2+3, A 0.25 m, 25 × 25"), ("wt_amp_high_25", "Tiers 2+3, A 1.0 m, 25 × 25"),
                     ("tier4_base", "Tier 4, Panel 2 k field")]:
        if rid in runs:
            tiers.append((lab, runs[rid]["metrics"], runs[rid]["stats"]["wall_s"]))

    # cache for the model page
    cache = []
    for rid, r in runs.items():
        cache.append({k: r[k] for k in ("id", "param", "level", "set", "tiers", "metrics", "stats",
                                         "mass_error", "profile", "z", "final", "grid")})
    with open(os.path.join(ROOT, "sensitivity_cache.json"), "w") as f:
        json.dump(cache, f, separators=(",", ":"))
    with open(os.path.join(H, "sensitivity_summary.json"), "w") as f:
        json.dump({"base": base, "rows": rows, "agreement": agree, "tiers": tiers}, f, indent=1)

    # HTML section for docs
    f2 = lambda v, d: "-" if v is None else (f"{v:.{d}f}")
    obs = {"col_015": 0.92, "peak_So": 0.59, "peak_z": 423.4, "vadose_So": 0.12}
    h = []
    h.append("<p>Each parameter was moved one at a time to a low and a high value across its plausible range, "
             "with all others at the defaults (Tier 0, 50 by 50 grid, 10 years). That is "
             f"{sum(1 for k in runs if k.endswith(('_low','_high')) and not k.startswith(('S_or','S_trmax','wt_amp')))} runs plus the base case. "
             "The runs are also the cache the model page reads, so any of these settings displays instantly.</p>")
    h.append('<figure><img src="__FIG_TORNADO__" alt="Tornado charts of parameter sensitivity for four metrics"><figcaption>Figure 5. '
             'Change in each metric when a parameter moves to its low (blue) or high (orange) value. Vertical line: base case. '
             'Parameters ranked by combined effect on integrated oil, lens length and unsaturated-zone oil.</figcaption></figure>')
    h.append('<div class="scroll"><table class="stack"><thead><tr><th>Rank</th><th>Parameter</th><th>Range</th>'
             '<th>∫S<sub>o</sub>dz at 015 (m)</th><th>Peak S<sub>o</sub></th><th>Lens length (m)</th><th>S<sub>o</sub> above 424.2 m</th></tr></thead><tbody>')
    for i, e in enumerate(rows):
        c = lambda key, d: f"{f2(e[key][0], d)} to {f2(e[key][1], d)}"
        h.append(f"<tr><td>{i+1}</td><td>{LABELS[e['param']]}</td><td>{RANGE[e['param']]}</td>"
                 f"<td>{c('col_015',2)}</td><td>{c('peak_So',2)}</td><td>{c('lens_length',0)}</td><td>{c('vadose_So',3)}</td></tr>")
    h.append(f"<tr><td></td><td><em>Base case</em></td><td></td><td>{base['col_015']:.2f}</td><td>{base['peak_So']:.2f}</td>"
             f"<td>{base['lens_length']:.0f}</td><td>{base['vadose_So']:.3f}</td></tr>")
    h.append(f"<tr><td></td><td><em>Observed (Panel 4)</em></td><td></td><td>{obs['col_015']:.2f}</td><td>{obs['peak_So']:.2f}</td>"
             f"<td>about 78 (Panel 1)</td><td>{obs['vadose_So']:.2f}</td></tr></tbody></table></div>")
    ok = sum(1 for a in agree if a[4])
    h.append(f"<h3>Does it match the theory?</h3><p>Before running, each parameter was given an expected direction of change "
             f"from the physics (table below). {ok} of {len(agree)} expectations held.</p>")
    h.append('<div class="scroll"><table class="stack"><thead><tr><th>Parameter up</th><th>Metric</th><th>Expected</th><th>Model</th><th>Agrees</th><th>Reasoning</th></tr></thead><tbody>')
    arrow = {1: "increase", -1: "decrease", 0: "little change"}
    for prm, key, exp, got, good in agree:
        lab = dict((k, l) for k, l, _ in METRICS)[key]
        h.append(f"<tr><td>{LABELS[prm]}</td><td>{lab}</td><td>{arrow[exp]}</td><td>{arrow[got]}</td>"
                 f"<td class=\"{'pass' if good else 'fail'}\">{'Yes' if good else 'No'}</td><td>{REASON.get(prm,'')}</td></tr>")
    h.append("</tbody></table></div>")
    if tiers:
        h.append('<h3>Mechanisms</h3><div class="scroll"><table class="stack"><thead><tr><th>Case</th><th>∫S<sub>o</sub>dz at 015 (m)</th>'
                 '<th>Peak S<sub>o</sub></th><th>Peak at (m)</th><th>S<sub>o</sub> above 424.2 m</th><th>Lens length (m)</th><th>Browser time (s)</th></tr></thead><tbody>')
        for lab, mt, w in tiers:
            h.append(f"<tr><td>{lab}</td><td>{mt['col_015']:.2f}</td><td>{mt['peak_So']:.2f}</td><td>{mt['peak_z']:.1f}</td>"
                     f"<td>{mt['vadose_So']:.3f}</td><td>{mt['lens_length']:.0f}</td><td>{w:.0f}</td></tr>")
        h.append("</tbody></table></div>")
    R = {e["param"]: e for e in rows}
    def g(prm, key, i):
        return R[prm][key][i] if prm in R else float("nan")
    fnd = f"""<h3>Findings</h3>
<ol>
<li><strong>Oil mobility controls the 10-year state, not capillarity.</strong> Permeability and oil viscosity are the two strongest parameters, and they act in mirror image because both enter only through the oil conductivity K μ<sub>w</sub>/μ<sub>o</sub>, Eq. (1). Across the k range the lens grows from {g('k','lens_length',0):.0f} m to {g('k','lens_length',1):.0f} m and the oil at 015 falls from {g('k','col_015',0):.2f} m to {g('k','col_015',1):.2f} m. This contradicts the pre-run expectation that the oil would be close to capillary-gravity equilibrium after 10 years: it is still spreading, so the result depends on the product of oil conductivity and time.</li>
<li><strong>Spill volume sets the amount.</strong> Doubling or halving V<sub>s</sub> moves the integrated oil at 015 from {g('V_spill','col_015',0):.2f} m to {g('V_spill','col_015',1):.2f} m and the lens from {g('V_spill','lens_length',0):.0f} m to {g('V_spill','lens_length',1):.0f} m.</li>
<li><strong>Calibration direction.</strong> The observed lens (about 78 m, Panel 1) is longer than the default ({base['lens_length']:.0f} m), and the observed oil at 015 (0.92 m) is larger than the default ({base['col_015']:.2f} m). Those need more oil and more mobility together, for example a larger V<sub>s</sub> with a larger k. Neither alone fits both.</li>
<li><strong>Retention shape matters for oil above the water table.</strong> Lowering n from 3.12 to 2.2 roughly doubles the oil left in the unsaturated zone ({g('n_vg','vadose_So',0):.3f}), but no Tier 0 setting reaches the observed 0.12. The unsaturated-zone oil needs a retention mechanism (Tier 1 or 2), as Essaid et al. concluded.</li>
<li><strong>Anisotropy slows drainage.</strong> k<sub>x</sub>/k<sub>z</sub> = 5 nearly doubles the unsaturated-zone oil ({g('kx_kz','vadose_So',1):.3f}) and shortens the lens, because the oil must drain vertically before it can spread.</li>
<li><strong>Weak parameters.</strong> α, β<sub>ow</sub>, ρ<sub>o</sub>, release duration, water table gradient and S<sub>wr</sub> change the metrics by a few percent. For α, β<sub>ow</sub> and ρ<sub>o</sub> this is partly resolution: they shift the oil peak by centimeters, below the 0.2 m cell height, so peak elevation cannot register the change. A finer grid near the water table would be needed to test those expectations properly. Release duration does not matter because the 10-day release is short compared with 10 years of redistribution.</li>
</ol>"""
    h.append(fnd)
    T = {lab: mt for lab, mt, w in tiers}
    def tm(prefix, key):
        for lab, mt in T.items():
            if lab.startswith(prefix): return mt[key]
        return float("nan")
    h.append(f"""<h3>What the mechanisms add</h3><ul>
<li><strong>Tier 1 (residual oil)</strong> reproduces the oil left in the unsaturated zone: S<sub>or</sub> = 0.15 gives {tm('Tier 1, S_or 0.15','vadose_So'):.2f} above 424.2 m against 0.12 observed. With the default spill volume, though, most of the oil is held there, the peak drops to {tm('Tier 1, S_or 0.15','peak_So'):.2f} and the lens shrinks to {tm('Tier 1, S_or 0.15','lens_length'):.0f} m. Matching both requires a larger spill volume, which is consistent with the calibration direction above.</li>
<li><strong>Tiers 2 and 3 (entrapment with a 0.5 m seasonal water table)</strong> keep oil near 015: the integrated oil rises from {tm('Tier 0, 25','col_015'):.2f} m to {tm('Tiers 2+3, S_tr,max 0.2','col_015'):.2f} m on the same grid, and the lens is shorter because trapped oil cannot keep spreading. They do not add oil to the unsaturated zone, so they explain the smear zone near the water table, not the oil higher up.</li>
<li><strong>Tier 4 (Panel 2 permeability field)</strong> changes the profile shape only modestly at this resolution (oil at 015 {tm('Tier 4','col_015'):.2f} m, unsaturated-zone oil {tm('Tier 4','vadose_So'):.3f}).</li>
</ul>""")
    with open(os.path.join(H, "sens_section.html"), "w") as f:
        f.write("\n".join(h))
    print("rows", len(rows), "agreement", ok, "/", len(agree), "tiers", len(tiers), "cache runs", len(cache))
    for e in rows:
        print(f"{e['param']:10s} score {e['score']:.2f}  col {e['col_015']}  len {e['lens_length']}  vad {e['vadose_So']}")
    for a in agree:
        print(a)


if __name__ == "__main__":
    main()
