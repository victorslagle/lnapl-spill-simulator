/*
  One-at-a-time sensitivity analysis (project_log.md, Section 12).
  Runs the JavaScript solver (identical to bemidji_lnapl.py, V4) for each
  parameter at a low and a high value, all others at defaults.
  Usage: node run_sensitivity.js <worker index> <number of workers>
  Writes sensitivity/runs/<case id>.json (compact results) per case.
*/
const fs = require('fs'), path = require('path');
const L = require('../solver_core.js');
const H = path.join(__dirname, '..');
const DEF = JSON.parse(fs.readFileSync(path.join(H, 'defaults.json')));
const KF = JSON.parse(fs.readFileSync(path.join(H, 'data', 'panel2_logk_grid.json')));
const CASES = require('./cases.json');
const [wi, nw] = [parseInt(process.argv[2] || 0), parseInt(process.argv[3] || 1)];
fs.mkdirSync(path.join(__dirname, 'runs'), { recursive: true });

function metrics(r) {
  const pr = r.profile_obs, dz = r.grid.dz;
  let col = 0, pk = 0, zp = null, vs = 0, nv = 0;
  pr.So.forEach((s, i) => { col += s * dz; if (s > pk) { pk = s; zp = pr.z[i]; } if (pr.z[i] > 424.2) { vs += s; nv++; } });
  const snap = r.snapshots[r.snapshots.length - 1], g = r.grid;
  const So = Array.isArray(snap.So[0]) ? snap.So.flat() : snap.So;
  let x0 = null, x1 = null, oilTot = 0;
  for (let i = 0; i < g.nx; i++) {
    let c = 0; for (let j = 0; j < g.nz; j++) c += So[j * g.nx + i] * dz;
    oilTot += c * g.dx;
    if (c > 0.05) { if (x0 === null) x0 = g.xc[i] - g.dx / 2; x1 = g.xc[i] + g.dx / 2; }
  }
  // deepest oil below the water table at 015
  const wt = snap.wt[Math.round(pr.x / g.dx - 0.5)];
  let zmin = null; pr.So.forEach((s, i) => { if (s > 0.02 && (zmin === null || pr.z[i] < zmin)) zmin = pr.z[i]; });
  return { col_015: col, peak_So: pk, peak_z: zp, vadose_So: nv ? vs / nv : 0,
    lens_length: x1 !== null ? x1 - x0 : 0, depth_below_wt: (wt != null && zmin != null) ? wt - zmin : null };
}

(process.env.REVERSE ? CASES.slice().reverse() : CASES).forEach((c, k) => {
  if (k % nw !== wi) return;
  const out = path.join(__dirname, 'runs', c.id + '.json');
  if (fs.existsSync(out)) return;
  const p = Object.assign({}, DEF, c.set);
  const r = L.run(p, c.tiers, { kField: KF });
  const m = metrics(r);
  const pr = r.profile_obs;
  const snap = r.snapshots[r.snapshots.length - 1];
  fs.writeFileSync(out, JSON.stringify({
    id: c.id, param: c.param, level: c.level, set: c.set, tiers: c.tiers, metrics: m,
    stats: r.stats, mass_error: r.mass_balance.oil_error_frac,
    // compact cache for the model page: final profile at 015 and final So field (3 decimals)
    profile: pr.So.map(v => +v.toFixed(3)), z: pr.z.map(v => +v.toFixed(3)),
    final: { t_yr: snap.t_yr, So: (Array.isArray(snap.So[0]) ? snap.So.flat() : snap.So).map(v => +v.toFixed(3)), wt: snap.wt },
    grid: { nx: r.grid.nx, nz: r.grid.nz, dx: r.grid.dx, dz: r.grid.dz }
  }));
  console.log(c.id, JSON.stringify(m), r.stats.wall_s + ' s');
});
