"""make_profile_fig.py: borehole 015 profile figure drawn on the same elevation scale as USGS Panel 4,
so the two images line up when shown at the same height (results page).
Panel 4 image: 467 px tall, 430 m at row 14, 420 m at row 422 (40.8 px per m)."""
import json, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
H = os.path.dirname(os.path.abspath(__file__))
P4_H, R430, R420 = 467, 14, 422
plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "DejaVu Serif"], "font.size": 10})
ref = json.load(open(os.path.join(H, "reference_run.json")))
d = json.load(open(os.path.join(H, "data", "panel4_profiles_digitized.json")))
o, u = np.array(d["observed_015"]), np.array(d["essaid_uniform_015"])
fig = plt.figure(figsize=(5.6, P4_H / 100), dpi=200, facecolor="#FAF9F6")
bottom = (P4_H - R420) / P4_H; top = (P4_H - R430) / P4_H
ax = fig.add_axes([0.13, bottom, 0.40, top - bottom], facecolor="#FAF9F6")
ax.fill_betweenx(o[:, 0], 0, o[:, 1], color="#D55E00", alpha=0.35, step="mid", label="Observed")
ax.plot(u[:, 1], u[:, 0], color="#56B4E9", lw=1.2, label="USGS uniform simulation")
pr = ref["profile_obs"]
ax.plot(pr["So"], pr["z"], color="#5F5E5A", lw=1.0, ls=":", label="Base model, before calibration")
cal = {c["id"]: c for f in ("batch_calibrated.json", "batch_calibrated_all.json") for c in json.load(open(os.path.join(H, "data", f)))["cases"]}
for cid, col, ls, lab in [("cal_base_anim", "#0072B2", "-", "Calibrated model"), ("cal_het_anim", "#E69F00", "--", "+ heterogeneous permeability"),
                          ("cal_ef_anim", "#CC79A7", "-.", "+ entrapment and fluctuation"),
                          ("cal_all_anim", "#009E73", (0, (1, 1)), "All processes")]:
    p = cal[cid]["profile_obs"]; ax.plot(p["So"], p["z"], color=col, ls=ls, lw=1.5, label=lab)
ax.set_xlim(0, 1); ax.set_ylim(420, 430)
ax.set_xlabel("Oil saturation, $S_o$ (-)", labelpad=2); ax.set_ylabel("Elevation (m above sea level)")
ax.legend(frameon=False, fontsize=7.5, loc="upper left", bbox_to_anchor=(1.02, 1.0))
import sys; sys.path.insert(0, "/tmp/ptools")
try:
    from fig_overlap_check import check_overlaps; check_overlaps(fig)
except ImportError:
    pass
fig.savefig(os.path.join(H, "figures", "fig_profile_015.png"), dpi=200, facecolor="#FAF9F6")
print("figures/fig_profile_015.png", fig.get_size_inches() * 200)
