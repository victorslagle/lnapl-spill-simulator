"""make_profile_fig.py: borehole 015 profiles laid out like USGS Panel 4 (one panel per simulation, observed at right),
on the same elevation scale as the Panel 4 image so the two figures line up at the same height.
Panel 4 image: 467 px tall, 430 m at row 14, 420 m at row 422 (40.8 px per m).
Writes figures/fig_profile_015.png (this model's calibrated runs) and figures/fig_profile_015_usgs.png
(the three digitized USGS simulations redrawn on the same axes)."""
import json, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

H = os.path.dirname(os.path.abspath(__file__))
P4_H, R430, R420 = 467, 14, 422
plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "DejaVu Serif"], "font.size": 10})
d = json.load(open(os.path.join(H, "data", "panel4_profiles_digitized.json")))
obs = np.array(d["observed_015"])
cal = {c["id"]: c for f in ("batch_calibrated.json", "batch_calibrated_all.json") for c in json.load(open(os.path.join(H, "data", f)))["cases"]}


def figure(panels, fname, fill, suptitle):
    n = len(panels) + 1
    HT = P4_H + 30   # 30 px of headroom for the title above the Panel 4 elevation scale
    fig = plt.figure(figsize=(1.35 * n + 0.75, HT / 100), dpi=200, facecolor="#FAF9F6")
    bottom = (P4_H - R420) / HT; top = (P4_H - R430) / HT
    left, w, gap = 0.55 / (1.35 * n + 0.75), 1.25 / (1.35 * n + 0.75), 0.10 / (1.35 * n + 0.75)
    for k, (title, z, s) in enumerate(panels + [("Observed,\nborehole 015", obs[:, 0], obs[:, 1])]):
        ax = fig.add_axes([left + k * (w + gap), bottom, w, top - bottom], facecolor="#FAF9F6")
        last = k == n - 1
        if not last:   # observed profile as a thin outline for reference
            ax.plot(obs[:, 1], obs[:, 0], color="#5F5E5A", lw=0.6, drawstyle="steps-mid", alpha=0.8)
        ax.fill_betweenx(z, 0, s, color="#D55E00" if last else fill, alpha=0.75, lw=0, step="mid")
        ax.axhline(423.4, color="#5F5E5A", lw=0.5, ls=":")
        ax.set_xlim(0, 1); ax.set_ylim(420, 430); ax.set_xticks([0, 0.5]); ax.set_xticks([1], minor=True)
        ax.tick_params(labelsize=8.5)
        if k: ax.set_yticklabels([])
        else: ax.set_ylabel("Elevation (m above sea level)", fontsize=9)
        ax.text(0.06, 0.02, title, transform=ax.transAxes, va="bottom", fontsize=8.5, linespacing=1.1)   # titles in the empty band below the oil
    fig.text(left + ((n - 1) * (w + gap) - gap) / 2, 0.985, suptitle, ha="center", va="top", fontsize=10.5, fontweight="bold")
    fig.text(left + (n * (w + gap) - gap) / 2, 0.005, "Oil saturation, $S_o$ (-)", ha="center", va="bottom", fontsize=9)
    fig.savefig(os.path.join(H, "figures", fname), dpi=200, facecolor="#FAF9F6")
    print("figures/" + fname, fig.get_size_inches() * 200)


ours = []
for cid, title in [("cal_base_anim", "Calibrated model\n(residual oil)"), ("cal_het_anim", "+ heterogeneous\npermeability"),
                   ("cal_ef_anim", "+ entrapment and\nfluctuation"), ("cal_all_anim", "All processes")]:
    p = cal[cid]["profile_obs"]; ours.append((title, np.array(p["z"]), np.array(p["So"])))
figure(ours, "fig_profile_015.png", "#0072B2", "This model, calibrated")
usgs = [(t, np.array(d[k])[:, 0], np.array(d[k])[:, 1]) for k, t in [("essaid_uniform_015", "Uniform mean\nproperties"),
        ("essaid_het_015", "Heterogeneity,\nno hysteresis"), ("essaid_het_hyst_015", "Heterogeneity\nand hysteresis")]]
figure(usgs, "fig_profile_015_usgs.png", "#CC79A7", "1993 USGS simulations")
