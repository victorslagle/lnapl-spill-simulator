"""analyze_batch.py: summary table of a batch file saved by the Simulator page (Batch runs, format lnapl-batch-1).

Usage: python analyze_batch.py lnapl_batch_*.json
Prints per case: grid, processes, oil column and peak at x_obs, oil mass error, wall time. When the base model
was run at two vertical resolutions, prints the observed order of convergence of the oil column against the
50 x 50 cache value. For the six-well comparison run: python wells_compare.py lnapl_batch_*.json
"""
import json, math, os, sys

H = os.path.dirname(os.path.abspath(__file__))


def main(files):
    rows = []
    for f in files:
        j = json.load(open(f))
        print(f"{os.path.basename(f)}: {j.get('list')} ({j.get('app')}), {len(j['cases'])} cases")
        for c in j["cases"]:
            if c.get("error"):
                print(f"  {c['id']}: {c['error']}"); continue
            g, m = c["grid"], c["metrics"]
            rows.append((c["id"], g["nz"], c["tiers"], m["oil_column_m"]))
            print(f"  {c['id']:<14} {g['nx']}x{g['nz']:<4} processes {c['tiers'] or [0]}  column {m['oil_column_m']:.3f} m  "
                  f"peak {m['peak_So']:.3f} at {m['peak_z_m']:.2f} m  mass error {c['mass_balance']['oil_error_frac']:.1e}  {c['wall_s']:.0f} s")
    base = {nz: col for _, nz, t, col in rows if not t}
    cache = {c["id"]: c for c in json.load(open(os.path.join(H, "sensitivity_cache.json")))}
    if "base" in cache: base.setdefault(50, cache["base"]["metrics"]["col_015"])
    if all(k in base for k in (50, 100, 200)):
        a, b, c = base[50], base[100], base[200]
        p = math.log(abs(a - b) / abs(b - c)) / math.log(2) if abs(b - c) > 0 else float("nan")
        ext = c + (c - b) / (2 ** p - 1) if p == p and p > 0 else float("nan")
        print(f"Grid convergence (oil column, nz 50/100/200): {a:.3f}, {b:.3f}, {c:.3f} m, observed order {p:.2f}, extrapolated {ext:.3f} m")


if __name__ == "__main__":
    main(sys.argv[1:])
