"""wells_compare.py: observed oil saturation at the six cored wells (USGS Panel 1 contour bands) against
model runs, 10 years after the spill.

Panel 1 image (assets/usgs_panel1_oil_section.jpg): x = 0 m at column 96, 7.25 px/m, 420 m at row 759, 40.8 px/m.
Contour bands: below 0.1 (white), 0.1 to 0.2, 0.2 to 0.3, 0.3 to 0.5, above 0.5 (black).
Each row is classified from samples 9 and 11 px (about 1.4 m) either side of the drawn well line, clear of the
thick bars that mark cored intervals. The black band needs three of four samples to agree, then a five-row
median removes contour lines. Band midpoints for the oil column: 0, 0.15, 0.25, 0.40, 0.55.

Usage: python wells_compare.py [batch_summary.json ...]
Writes data/panel1_wells_digitized.json, data/wells_comparison.json, figures/fig_wells.png.
"""
import base64, json, os, sys
import numpy as np
from PIL import Image
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

H = os.path.dirname(os.path.abspath(__file__))
WELLS = [("018", 11.1), ("017", 22.4), ("016", 33.4), ("015", 47.3), ("014", 65.1), ("013", 73.8)]
EDGES = [0.0, 0.1, 0.2, 0.3, 0.5, 1.0]
MID = [0.0, 0.15, 0.25, 0.40, 0.55]
X0, PXM, R420, PZM = 96, 7.25, 759, 40.8


def band_of_color(rgb):
    r, g, b = [int(v) for v in rgb]
    if r > 228 and g > 228 and b > 228: return 0
    if r > 215 and g > 215 and 140 <= b <= 228: return 1
    if 165 <= r <= 225 and 165 <= g <= 225 and b < 90: return 2
    if 100 <= r < 175 and 100 <= g < 175 and b < 95 and r - b > 40: return 3
    if r < 80 and g < 80 and b < 30 and r - b > 10: return 4      # oil-black fill has a little yellow
    if r < 40 and g < 40 and b < 40: return 4                      # pure black fill or line, resolved by majority and median
    return None


def digitize():
    im = np.asarray(Image.open(os.path.join(H, "assets", "usgs_panel1_oil_section.jpg")).convert("RGB"))
    out = {}
    for name, x in WELLS:
        cx = int(round(X0 + PXM * x)); rows = []
        z_hi = 432.0
        for y in range(int(R420 - PZM * (z_hi - 420)), R420 + 1):
            v = [band_of_color(im[y, cx + d]) for d in (-11, -9, 9, 11)]
            v = [a for a in v if a is not None]
            if v.count(4) < 3: v = [a for a in v if a != 4]
            rows.append((420 + (R420 - y) / PZM, max(set(v), key=v.count) if v else None))
        # sampled length: the drawn well line, from its top (land surface) to its lowest dark pixel
        # contiguous line through 425 m, gaps of up to 3 px allowed (the arrow and labels are not part of it)
        isd = lambda y: im[y, cx - 1:cx + 2].min() < 110
        y0 = int(R420 - PZM * 5); y_top = y_bot = y0
        g = 0
        while y_top > 0 and g <= 3: y_top -= 1; g = 0 if isd(y_top) else g + 1
        y_top += g; g = 0
        while y_bot < R420 and g <= 3: y_bot += 1; g = 0 if isd(y_bot) else g + 1
        y_bot -= g
        z_top_w, z_bot_w = 420 + (R420 - y_top) / PZM, 420 + (R420 - y_bot) / PZM
        rows = [(z, (bd if z_bot_w <= z <= z_top_w else 0)) for z, bd in rows]
        b = [r[1] for r in rows]
        for i in range(len(b)):                                   # fill gaps from the row above
            if b[i] is None: b[i] = b[i - 1] if i else 0
        med = [int(np.median(b[max(0, i - 2):i + 3])) for i in range(len(b))]
        out[name] = {"x_m": x, "z": [round(r[0], 3) for r in rows], "band": med, "sampled_m": [round(z_bot_w, 2), round(z_top_w, 2)]}
    return out


def model_bands(So):
    return np.digitize(So, EDGES[1:-1])


def column(z, So):
    z = np.asarray(z); dz = abs(z[1] - z[0]); return float(np.sum(So) * dz)


def at_wells(final_So, grid):
    nx, nz, dx = grid["nx"], grid["nz"], grid["dx"]
    F = np.asarray(final_So, float).reshape(nz, nx)
    zc = 420 + (np.arange(nz) + 0.5) * grid["dz"]
    res = {}
    for name, x in WELLS:
        i = min(nx - 1, int(x // dx)); res[name] = (zc, F[:, i])
    return res


def unq(b64):
    return np.frombuffer(base64.b64decode(b64), dtype=np.uint8) / 255.0


def load_runs(extra):
    runs = []
    fine = json.load(open(os.path.join(H, "animations", "run_core_fine.json")))
    runs.append(("Base model, 50 × 100", fine["snapshots"][-1]["So"], fine["grid"], "#0072B2", "-"))
    c23 = json.load(open(os.path.join(H, "animations", "run_c23.json")))
    runs.append(("Entrapment and fluctuation, 50 × 50", c23["snapshots"][-1]["So"], c23["grid"], "#CC79A7", "--"))
    cache = {c["id"]: c for c in json.load(open(os.path.join(H, "sensitivity_cache.json")))}
    if "tier4_base" in cache:
        c = cache["tier4_base"]; runs.append(("Heterogeneous permeability, 50 × 50", c["final"]["So"], c["grid"], "#E69F00", ":"))
    for f in extra:
        j = json.load(open(f))
        for c in j.get("cases", []):
            if c.get("error") or "final" not in c: continue
            runs.append((c.get("label") or c["id"], unq(c["final"]["So"]), c["grid"], None, "-"))
    return runs


def main(extra):
    obs = digitize()
    json.dump({"source": "USGS Panel 1 contour bands, digitized by wells_compare.py", "edges": EDGES, "wells": obs},
              open(os.path.join(H, "data", "panel1_wells_digitized.json"), "w"))
    runs = load_runs(extra)
    table = {"wells": [w[0] for w in WELLS], "observed_column_m": {}, "runs": []}
    for name, _ in WELLS:
        o = obs[name]; table["observed_column_m"][name] = round(column(o["z"], [MID[b] for b in o["band"]]), 3)
    for label, So, grid, col, ls in runs:
        aw = at_wells(So, grid); row = {"label": label, "column_m": {}, "band_agreement": {}}
        for name, _ in WELLS:
            zc, s = aw[name]; row["column_m"][name] = round(column(zc, s), 3)
            o = obs[name]; ob = np.interp(zc, o["z"], o["band"]).round().astype(int)
            mask = zc <= 430
            row["band_agreement"][name] = round(float(np.mean(model_bands(s[mask]) == ob[mask])), 2)
        table["runs"].append(row)
    json.dump(table, open(os.path.join(H, "data", "wells_comparison.json"), "w"), indent=1)
    # figure: one panel per well, observed bands shaded, model profiles as lines
    plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "DejaVu Serif"], "font.size": 9})
    fig, axs = plt.subplots(1, 6, figsize=(10, 4.2), sharey=True, facecolor="#FAF9F6")
    cyc = ["#009E73", "#56B4E9", "#D55E00", "#F0E442"]
    for k, (name, x) in enumerate(WELLS):
        ax = axs[k]; ax.set_facecolor("#FAF9F6"); o = obs[name]
        lo = [EDGES[b] for b in o["band"]]; hi = [EDGES[b + 1] if b > 0 else 0 for b in o["band"]]
        ax.fill_betweenx(o["z"], lo, hi, color="#5F5E5A", alpha=0.25, lw=0, label="Observed band")
        ci = 0
        for label, So, grid, col, ls in runs:
            zc, s = at_wells(So, grid)[name]
            if col is None: col = cyc[ci % len(cyc)]; ci += 1
            ax.plot(s, zc, color=col, ls=ls, lw=1.3, label=label)
        ax.set_title(f"{name} (x = {x} m)", fontsize=9); ax.set_xlim(0, 0.9); ax.set_ylim(420, 432)
        ax.set_xticks([0, 0.3, 0.6]); ax.grid(alpha=0.25, lw=0.5)
        if k == 0: ax.set_ylabel("Elevation (m above sea level)")
    fig.supxlabel("Oil saturation, $S_o$ (-)", fontsize=9, y=0.1)
    h, l = axs[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=min(5, len(l)), frameon=False, fontsize=8, bbox_to_anchor=(0.5, 0.0))
    fig.subplots_adjust(left=0.07, right=0.99, top=0.91, bottom=0.25, wspace=0.12)
    fig.savefig(os.path.join(H, "figures", "fig_wells.png"), dpi=200, facecolor="#FAF9F6")
    print(json.dumps(table, indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])
