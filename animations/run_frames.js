// Runs one case with many output times and writes frames JSON (fields quantized to 0-255, base64)
// usage: node run_frames.js <name> <nx> <nz> <tiers comma or ''> <spacing log|seasonal>
const L = require('../solver_core.js'), fs = require('fs');
const [name, nx, nz, tiersArg, spacing] = process.argv.slice(2);
const p = { ...JSON.parse(fs.readFileSync(__dirname + '/../defaults.json')), nx: +nx, nz: +nz };
const tiers = tiersArg ? tiersArg.split(',').map(Number) : [];
let out = [];
const logT = (a, b, n) => Array.from({length:n}, (_, i) => Math.exp(Math.log(a) + (Math.log(b)-Math.log(a))*i/(n-1)));
if (spacing === 'seasonal') {           // log over the first 3 months, then every 2 months so seasonal swings show
  out = logT(1/365.25, 0.25, 20).concat(Array.from({length: 59}, (_, i) => 0.25 + (i+1)*(p.t_end_yr-0.25)/59));
} else out = logT(1/365.25, p.t_end_yr, 60);
out = Array.from(new Set(out.concat([p.t_spill_d/365.25, 0.5, 1, 2, 5, p.t_end_yr]).map(v => +v.toFixed(6)))).sort((a,b)=>a-b);
const q = a => Buffer.from(Uint8Array.from(a, v => Math.max(0, Math.min(255, Math.round(v*255))))).toString('base64');
const t0 = Date.now();
const r = L.run(p, tiers, { out_times_yr: out, progress: (f, n) => { if (Math.random() < 0.02) process.stderr.write(`${name} ${(100*f).toFixed(1)}% steps ${n} ${((Date.now()-t0)/1000).toFixed(0)} s\n`); } });
const res = { name, params: r.params || p, tiers, grid: r.grid, stats: r.stats, history: r.history, mass_balance: r.mass_balance,
  profile_obs: r.profile_obs, wall_s: (Date.now()-t0)/1000,
  frames: r.snapshots.map(s => ({ t_yr: s.t_yr, So: q(s.So), S_tr: q(s.S_tr), wt: s.wt.map(v => v==null?null:+v.toFixed(3)) })) };
fs.writeFileSync(__dirname + `/frames_${name}.json`, JSON.stringify(res));
// full-precision result too, for the page (same shape as a browser run)
fs.writeFileSync(__dirname + `/run_${name}.json`, JSON.stringify(r));
console.log(name, 'done', res.wall_s.toFixed(0), 's', res.frames.length, 'frames');
