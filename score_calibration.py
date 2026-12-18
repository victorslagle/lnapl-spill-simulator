"""score_calibration.py: scores batch result files against borehole 015 (Panel 4) and the six cored wells (Panel 1).

Usage: python score_calibration.py data/batch_calibration1.json data/batch_calibration2.json
Per run: oil column, peak saturation and elevation, mean oil saturation above 424.2 m, RMS error against the
observed 015 profile, and band agreement at the six wells. Sorted by RMS error.
"""
import json, os, sys
import numpy as np
import wells_compare as W

H = os.path.dirname(os.path.abspath(__file__))


def main(files):
    P = json.load(open(os.path.join(H, 'data', 'panel4_profiles_digitized.json')))
    ob = np.array(P['observed_015']); ob = ob[np.argsort(ob[:, 0])]
    wobs = json.load(open(os.path.join(H, 'data', 'panel1_wells_digitized.json')))['wells']
    rows = []
    for f in files:
        for c in json.load(open(f))['cases']:
            if c.get('error'): continue
            po = c['profile_obs']; z = np.array(po['z']); s = np.array(po['So']); m = c['metrics']; p = c['params']
            rmse = float(np.sqrt(np.mean((s - np.interp(z, ob[:, 0], ob[:, 1])) ** 2)))
            aw = W.at_wells(W.unq(c['final']['So']), c['grid']); ag = []
            for name, _ in W.WELLS:
                zc, sw = aw[name]; b = np.interp(zc, wobs[name]['z'], wobs[name]['band']).round().astype(int); mk = zc <= 430
                ag.append(np.mean(W.model_bands(sw[mk]) == b[mk]))
            rows.append((c['id'], c['tiers'], p['V_spill'], p['k'], p['mu_o'], p['S_or'] if 1 in c['tiers'] else 0,
                         m['oil_column_m'], m['peak_So'], m['peak_z_m'], float(s[(z > 424.2) & (z <= 430)].mean()), rmse, float(np.mean(ag))))
    rows.sort(key=lambda r: r[10])
    print(f"{'run':<28}{'proc':<10}{'V':>4}{'k':>9}{'mu':>7}{'Sor':>6}{'col':>7}{'peak':>6}{'z_pk':>8}{'S>424':>7}{'RMSE':>7}{'wells':>7}")
    for r in rows:
        print(f"{r[0][:27]:<28}{str(r[1] or [0]):<10}{r[2]:>4}{r[3]:>9.1e}{r[4]:>7}{r[5]:>6}{r[6]:>7.3f}{r[7]:>6.2f}{r[8]:>8.2f}{r[9]:>7.3f}{r[10]:>7.3f}{r[11]:>7.2f}")


if __name__ == '__main__':
    main(sys.argv[1:])
