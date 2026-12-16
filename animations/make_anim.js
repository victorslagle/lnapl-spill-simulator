// Converts a full run (run_<name>.json) into the page's animation file anim_<name>.json:
// fields of every snapshot but the last stored as 0 to 255 in base64, the last kept at full precision for the checks
const fs = require('fs'); const [name, label] = process.argv.slice(2);
const r = JSON.parse(fs.readFileSync(`${__dirname}/run_${name}.json`));
const q = a => Buffer.from(Uint8Array.from(a, v => Math.max(0, Math.min(255, Math.round(v*255))))).toString('base64');
const n = r.snapshots.length;
r.snapshots = r.snapshots.map((s, i) => i === n-1 ? s : { q: 1, t_yr: s.t_yr, So: q(s.So), Sw: q(s.Sw), S_tr: q(s.S_tr), wt: s.wt.map(v => v == null ? null : +v.toFixed(3)) });
r.label = label;
fs.writeFileSync(`${__dirname}/anim_${name}.json`, JSON.stringify(r));
console.log(name, n, 'frames', (fs.statSync(`${__dirname}/anim_${name}.json`).size/1024).toFixed(0), 'KB');
