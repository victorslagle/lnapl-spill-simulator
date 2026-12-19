"""make_saved_results.py: saved results of the built-in calibration and validation lists, and the Panel 1 comparison table.

Writes data/saved/<list>.json and .js (one per list in data/saved/index.json: list key, source batch file, run date)
with what the page needs to show a list's results without running it: parameters, metrics, borehole 015 profile,
final oil saturation field. Also writes data/panel1_comparison.json, the six-well table in Documentation Section 9.5.
Scores: borehole 015 RMS error (the calibration standard, Panel 4 core profile), oil column at the six cored wells
against the Panel 1 band estimates, wells with oil (column above 0.02 m).
"""
import json, os
import numpy as np
import wells_compare as W

H = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(os.path.join(H, 'data', 'panel4_profiles_digitized.json')))
OB = np.array(P['observed_015']); OB = OB[np.argsort(OB[:, 0])]
OC = json.load(open(os.path.join(H, 'data', 'wells_comparison.json')))['observed_column_m']


def score(c):
    po = c['profile_obs']; z = np.array(po['z']); s = np.array(po['So'])
    aw = W.at_wells(W.unq(c['final']['So']), c['grid'])
    cols = {n: round(W.column(*aw[n]), 3) for n, _ in W.WELLS}
    return {'rmse_015': round(float(np.sqrt(np.mean((s - np.interp(z, OB[:, 0], OB[:, 1])) ** 2))), 4),
            'well_columns': cols, 'wells_with_oil': sum(v > 0.02 for v in cols.values()),
            'mean_column_error': round(float(np.mean([abs(cols[n] - OC[n]) for n, _ in W.WELLS])), 3)}


def main():
    sd = os.path.join(H, 'data', 'saved'); os.makedirs(sd, exist_ok=True)
    index = json.load(open(os.path.join(sd, 'index.json')))
    for key, e in index.items():
        j = json.load(open(os.path.join(H, e['file'])))
        out = {'list': j['list'], 'app': j['app'], 'started': j['started'], 'finished': j.get('finished'), 'file': e['file'], 'cases': []}
        for c in j['cases']:
            if c.get('error'): out['cases'].append({k: c.get(k) for k in ('id', 'label', 'tiers', 'error')}); continue
            out['cases'].append({'id': c['id'], 'label': c['label'], 'tiers': c['tiers'], 'params': c['params'], 'grid': c['grid'],
                                 'wall_s': c['wall_s'], 'metrics': c['metrics'], 'mass_balance': c['mass_balance'], **score(c)})
        txt = json.dumps(out, separators=(',', ':'))
        open(os.path.join(sd, key + '.json'), 'w').write(txt)
        open(os.path.join(sd, key + '.js'), 'w').write(f'window.LNAPL_DATA = window.LNAPL_DATA || {{}};\nwindow.LNAPL_DATA["saved_{key}"] = {txt};\n')
        print('data/saved/' + key, len(out['cases']), 'cases')
    rows = []
    for f, cid, label, group in [
            ('data/batch_validation1.json', 'base_fine', 'Base model', 'Before calibration'),
            ('data/batch_validation1.json', 'het_fine', '+ heterogeneous permeability', 'Before calibration'),
            ('data/batch_heterogeneous_precal.json', 'het_ef_fine_anim', '+ heterogeneous permeability + entrapment and fluctuation', 'Before calibration'),
            ('data/batch_calibrated.json', 'cal_base_anim', 'Calibrated model (residual oil)', 'Calibrated'),
            ('data/batch_calibrated.json', 'cal_het_anim', '+ heterogeneous permeability', 'Calibrated'),
            ('data/batch_calibrated.json', 'cal_ef_anim', '+ entrapment and fluctuation', 'Calibrated'),
            ('data/batch_calibrated_all.json', 'cal_all_anim', 'All processes', 'Calibrated')]:
        c = next(c for c in json.load(open(os.path.join(H, f)))['cases'] if c['id'] == cid)
        rows.append({'group': group, 'label': label, 'tiers': c['tiers'], 'column_015': round(c['metrics']['oil_column_m'], 3),
                     'peak_015': round(c['metrics']['peak_So'], 3), **score(c)})
    json.dump({'observed_column_m': OC, 'wells': [n for n, _ in W.WELLS], 'rows': rows},
              open(os.path.join(H, 'data', 'panel1_comparison.json'), 'w'), indent=1)
    print('data/panel1_comparison.json', len(rows), 'runs')


if __name__ == '__main__':
    main()
