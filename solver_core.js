/*
  solver_core.js
  JavaScript port of bemidji_lnapl.py (Model, saturations, coupled_iteration,
  advance, run). Same equations and numbering as project_log.md.
  Linear solver: BiCGSTAB with ILU(0) on a fixed CSR pattern (Python uses a
  direct sparse solve). Used inside a Web Worker by bemidji_lnapl_model.html
  and by node for verification V4.
  Notation follows the multiphase and unsaturated flow references in docs Section 9 (see docs 2.6): porosity n
  (code name phi), pressure head psi = P/(rho_w g), capillary heads
  psi_C,ao = -psi_o and psi_C,ow = psi_o - psi_w, van Genuchten n_vG (code n_vg).
*/
(function (root) {
  "use strict";
  const G = 9.81, DAY = 86400.0, YEAR = 365.25 * DAY;

  // ---------- material relations, [2.4.3] to [2.5.2], [5.1.2] ----------
  function betaAo(bow) { return bow / (bow - 1.0); }
  // X: scaled capillary head beta * psi_C [m], n: van Genuchten n_vG
  function vg(X, alpha, n) {
    if (X <= 0) return 1.0;
    const m = 1.0 - 1.0 / n;
    return Math.pow(1.0 + Math.pow(alpha * X, n), -m);
  }
  function psiOStar(pw, bao) { return pw < 0 ? pw / bao : pw; }
  // returns [Sw, So]
  function sat(pw, po, p, alpha, bao) {
    const ps = psiOStar(pw, bao);
    const poe = po > ps ? po : ps;
    let Sbt = vg(bao * (-poe), alpha, p.n_vg);   // psi_C,ao = -psi_o, [2.4.1], [2.4.2]
    let Sbw = vg(p.beta_ow * (poe - pw), alpha, p.n_vg);
    if (Sbw > Sbt) Sbw = Sbt;
    const Sw = p.S_wr + (1 - p.S_wr) * Sbw, St = p.S_wr + (1 - p.S_wr) * Sbt;
    return [Sw, St - Sw];
  }
  // value and derivative of the van Genuchten function in one call
  function vgd(X, alpha, n, out) {
    if (X <= 0) { out[0] = 1; out[1] = 0; return; }
    const m = 1 - 1 / n, u = Math.pow(alpha * X, n), b = Math.pow(1 + u, -m);
    out[0] = b; out[1] = u > 0 && isFinite(u) ? -m * n * b / ((1 + 1 / u) * X) : 0;
  }
  // saturations and analytic partial derivatives, same branches as sat()
  // writes [Sw, So, dSw/dpw, dSw/dpo, dSo/dpw, dSo/dpo] into J
  const _t = new Float64Array(2), _w = new Float64Array(2);
  function satJac(pw, po, p, alpha, bao, J) {
    const n = p.n_vg, f = 1 - p.S_wr;
    let St, Sw, dtw, dto, dww, dwo;
    if (pw >= 0 && po < pw) { St = 1; Sw = 1; dtw = dto = dww = dwo = 0; }
    else if (pw < 0 && po < pw / bao) {            // oil-free, unsaturated (strictly below threshold)
      vgd(-pw, alpha, n, _t); St = Sw = _t[0]; dtw = dww = -_t[1]; dto = dwo = 0;
    } else {                                          // oil present
      vgd(bao * (-po), alpha, n, _t); vgd(p.beta_ow * (po - pw), alpha, n, _w);
      St = _t[0]; dto = -bao * _t[1]; dtw = 0;
      if (_w[0] <= St) { Sw = _w[0]; dww = -p.beta_ow * _w[1]; dwo = p.beta_ow * _w[1]; }
      else { Sw = St; dww = 0; dwo = dto; }
      if (pw < 0 && po <= pw / bao + 1e-12) {
        // exactly on the oil-free threshold (kink): average the oil-free and
        // oil-present one-sided derivatives, as a central difference would
        const dfree = -_t[1];   // at the threshold X_t = -pw, so _t holds VG(-pw)
        dww = 0.5 * (dww + dfree); dtw = 0.5 * (dtw + dfree); dwo *= 0.5; dto *= 0.5;
      }
    }
    J[0] = p.S_wr + f * Sw; J[1] = f * (St - Sw);
    J[2] = f * dww; J[3] = f * dwo; J[4] = f * (dtw - dww); J[5] = f * (dto - dwo);
  }
  function krWater(Sw, p) {
    const m = 1 - 1 / p.n_vg;
    let Sb = (Sw - p.S_wr) / (1 - p.S_wr); Sb = Sb < 0 ? 0 : Sb > 1 ? 1 : Sb;
    const t = 1 - Math.pow(1 - Math.pow(Sb, 1 / m), m);
    return Math.sqrt(Sb) * t * t;
  }
  function krOil(Sw, So, Sim, p) {
    const m = 1 - 1 / p.n_vg;
    let Sbw = (Sw - p.S_wr) / (1 - p.S_wr); Sbw = Sbw < 0 ? 0 : Sbw > 1 ? 1 : Sbw;
    const Sof = Math.max(So - Sim, 0) / (1 - p.S_wr);
    let Sbt = Sbw + Sof; if (Sbt > 1) Sbt = 1;
    const a = Math.pow(1 - Math.pow(Sbw, 1 / m), m);
    const b = Math.pow(1 - Math.pow(Sbt, 1 / m), m);
    const d = Math.max(a - b, 0);
    return Math.sqrt(Math.max(Sbt - Sbw, 0)) * d * d;
  }
  function landTrapped(Srev, Strmax) { return Srev / (1 - Srev * (1 - 1 / Strmax)); }

  // ---------- model setup ----------
  function buildModel(p, tiers, kField) {
    const nx = p.nx | 0, nz = p.nz | 0, N = nx * nz;
    const dx = p.Lx / nx, dz = (p.z_top - p.z_bot) / nz;
    const xc = new Float64Array(nx), zc = new Float64Array(nz);
    for (let i = 0; i < nx; i++) xc[i] = (i + 0.5) * dx;
    for (let j = 0; j < nz; j++) zc[j] = p.z_bot + (j + 0.5) * dz;
    const x = new Float64Array(N), z = new Float64Array(N);
    for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) { x[j * nx + i] = xc[i]; z[j * nx + i] = zc[j]; }
    // permeability
    const kc = new Float64Array(N);
    if (tiers.has(4) && kField) {
      const L = kField.log10k_m2, nzg = L.length, nxg = L[0].length;
      const Lxg = kField.x_m[1] - kField.x_m[0], Lzg = kField.z_m[1] - kField.z_m[0];
      let s = 0; const lk = new Float64Array(N);
      for (let c = 0; c < N; c++) {
        // same index rule as Python: searchsorted(xg, x) - 1 on cell centres
        let ii = Math.floor(x[c] / (Lxg / nxg) - 0.5); ii = Math.max(0, Math.min(nxg - 1, ii));
        let jj = Math.floor((z[c] - kField.z_m[0]) / (Lzg / nzg) - 0.5); jj = Math.max(0, Math.min(nzg - 1, jj));
        lk[c] = L[jj][ii]; s += lk[c];
      }
      const mean = s / N, shift = Math.log10(p.k) - mean;
      for (let c = 0; c < N; c++) kc[c] = Math.pow(10, lk[c] + shift);
    } else kc.fill(p.k);
    const Kx = new Float64Array(N), Kz = new Float64Array(N);
    for (let c = 0; c < N; c++) { Kx[c] = kc[c] * p.rho_w * G / p.mu_w; Kz[c] = Kx[c] / p.kx_kz; }
    let alpha;
    if (tiers.has(4) && kField) {
      let sl = 0; for (let c = 0; c < N; c++) sl += Math.log(kc[c]);
      const ka = Math.exp(sl / N); alpha = new Float64Array(N);
      for (let c = 0; c < N; c++) alpha[c] = p.alpha_vg * Math.sqrt(kc[c] / ka);
    } else { alpha = new Float64Array(N).fill(p.alpha_vg); }
    // faces
    const nf = (nx - 1) * nz + nx * (nz - 1);
    const fa = new Int32Array(nf), fb = new Int32Array(nf), Tf = new Float64Array(nf), dzf = new Float64Array(nf);
    let f = 0;
    for (let j = 0; j < nz; j++) for (let i = 0; i < nx - 1; i++) {
      const a = j * nx + i, b = a + 1; fa[f] = a; fb[f] = b;
      Tf[f] = (2 * Kx[a] * Kx[b] / (Kx[a] + Kx[b])) / (dx * dx); dzf[f] = 0; f++;
    }
    for (let j = 0; j < nz - 1; j++) for (let i = 0; i < nx; i++) {
      const a = j * nx + i, b = a + nx; fa[f] = a; fb[f] = b;
      Tf[f] = (2 * Kz[a] * Kz[b] / (Kz[a] + Kz[b])) / (dz * dz); dzf[f] = dz; f++;
    }
    const left = new Int32Array(nz), right = new Int32Array(nz);
    const TbL = new Float64Array(nz), TbR = new Float64Array(nz);
    for (let j = 0; j < nz; j++) {
      left[j] = j * nx; right[j] = j * nx + nx - 1;
      TbL[j] = Kx[left[j]] / (dx * dx / 2); TbR[j] = Kx[right[j]] / (dx * dx / 2);
    }
    const spill = []; let nsp = 0;
    for (let i = 0; i < nx; i++) if (xc[i] >= p.spill_x0 && xc[i] <= p.spill_x1) { spill.push((nz - 1) * nx + i); nsp++; }
    let iobs = 0, best = 1e9;
    for (let i = 0; i < nx; i++) { const d = Math.abs(xc[i] - p.x_obs); if (d < best) { best = d; iobs = i; } }
    return { p, tiers, nx, nz, N, dx, dz, xc, zc, x, z, kc, Kx, alpha, fa, fb, Tf, dzf, nf,
      left, right, TbL, TbR, spill: Int32Array.from(spill), spillWidth: nsp * dx, iobs,
      mob: p.mu_w / p.mu_o, rr: p.rho_o / p.rho_w, bao: betaAo(p.beta_ow) };
  }

  function boundaryHead(M, t) {
    const p = M.p; let dH = 0;
    if (M.tiers.has(3)) dH = p.wt_amp * Math.sin(2 * Math.PI * t / (p.wt_period_d * DAY));
    return [p.wt_z0 + dH, p.wt_z0 - p.wt_grad * p.Lx + dH];
  }
  function spillRate(M, t) {
    const p = M.p, ts = p.t_spill_d * DAY;
    if (t >= ts || M.spill.length === 0) return 0;
    return p.V_spill / (M.spillWidth * ts) / M.dz;
  }

  // ---------- CSR pattern for interleaved 2N system ----------
  function buildPattern(M) {
    const N = M.N, n2 = 2 * N;
    const nbr = Array.from({ length: N }, () => []);
    for (let f = 0; f < M.nf; f++) { nbr[M.fa[f]].push(M.fb[f]); nbr[M.fb[f]].push(M.fa[f]); }
    const rowPtr = new Int32Array(n2 + 1); const cols = [];
    for (let c = 0; c < N; c++) {
      const nb = nbr[c].slice().sort((a, b) => a - b);
      for (let ph = 0; ph < 2; ph++) {
        const r = 2 * c + ph; const rc = [];
        for (const q of nb) rc.push(2 * q + ph);
        rc.push(2 * c, 2 * c + 1);
        rc.sort((a, b) => a - b);
        for (const v of rc) cols.push(v);
        rowPtr[r + 1] = cols.length;
      }
    }
    const colIdx = Int32Array.from(cols);
    const diagPos = new Int32Array(n2);
    for (let r = 0; r < n2; r++) for (let k = rowPtr[r]; k < rowPtr[r + 1]; k++) if (colIdx[k] === r) diagPos[r] = k;
    // position lookup helper
    function pos(r, c) { for (let k = rowPtr[r]; k < rowPtr[r + 1]; k++) if (colIdx[k] === c) return k; return -1; }
    const posAB = new Int32Array(M.nf * 4); // [w a->b, w b->a, o a->b, o b->a]
    for (let f = 0; f < M.nf; f++) {
      const a = M.fa[f], b = M.fb[f];
      posAB[4 * f] = pos(2 * a, 2 * b); posAB[4 * f + 1] = pos(2 * b, 2 * a);
      posAB[4 * f + 2] = pos(2 * a + 1, 2 * b + 1); posAB[4 * f + 3] = pos(2 * b + 1, 2 * a + 1);
    }
    const crossWO = new Int32Array(N), crossOW = new Int32Array(N);
    for (let c = 0; c < N; c++) { crossWO[c] = pos(2 * c, 2 * c + 1); crossOW[c] = pos(2 * c + 1, 2 * c); }
    // ILU(0) helpers: for each row, diagonal pointer, upper part starts after diag
    return { n2, rowPtr, colIdx, diagPos, posAB, crossWO, crossOW,
      vals: new Float64Array(colIdx.length), lu: new Float64Array(colIdx.length) };
  }

  function ilu0(P) {
    const { n2, rowPtr, colIdx, diagPos, vals, lu } = P;
    lu.set(vals);
    const w = new Int32Array(n2).fill(-1);
    for (let i = 0; i < n2; i++) {
      for (let k = rowPtr[i]; k < rowPtr[i + 1]; k++) w[colIdx[k]] = k;
      for (let k = rowPtr[i]; k < diagPos[i]; k++) {
        const j = colIdx[k];
        const piv = lu[diagPos[j]];
        lu[k] = lu[k] / piv;
        const lik = lu[k];
        for (let kk = diagPos[j] + 1; kk < rowPtr[j + 1]; kk++) {
          const pp = w[colIdx[kk]]; if (pp >= 0) lu[pp] -= lik * lu[kk];
        }
      }
      for (let k = rowPtr[i]; k < rowPtr[i + 1]; k++) w[colIdx[k]] = -1;
      if (Math.abs(lu[diagPos[i]]) < 1e-300) lu[diagPos[i]] = 1e-300;
    }
  }
  function iluSolve(P, b, x) {
    const { n2, rowPtr, colIdx, diagPos, lu } = P;
    for (let i = 0; i < n2; i++) { let s = b[i]; for (let k = rowPtr[i]; k < diagPos[i]; k++) s -= lu[k] * x[colIdx[k]]; x[i] = s; }
    for (let i = n2 - 1; i >= 0; i--) { let s = x[i]; for (let k = diagPos[i] + 1; k < rowPtr[i + 1]; k++) s -= lu[k] * x[colIdx[k]]; x[i] = s / lu[diagPos[i]]; }
  }
  function matvec(P, x, y) {
    const { n2, rowPtr, colIdx, vals } = P;
    for (let i = 0; i < n2; i++) { let s = 0; for (let k = rowPtr[i]; k < rowPtr[i + 1]; k++) s += vals[k] * x[colIdx[k]]; y[i] = s; }
  }
  // Right-preconditioned BiCGSTAB. x holds the initial guess on entry.
  function bicgstab(P, b, x, tol, maxit) {
    const n = P.n2;
    const r = new Float64Array(n), r0 = new Float64Array(n), pv = new Float64Array(n), v = new Float64Array(n),
      s = new Float64Array(n), t = new Float64Array(n), ph = new Float64Array(n), sh = new Float64Array(n);
    ilu0(P);
    matvec(P, x, r); let bn = 0;
    for (let i = 0; i < n; i++) { r[i] = b[i] - r[i]; r0[i] = r[i]; bn += b[i] * b[i]; }
    bn = Math.sqrt(bn) || 1;
    let rho = 1, alpha = 1, omega = 1; v.fill(0); pv.fill(0);
    for (let it = 0; it < maxit; it++) {
      let rn = 0; for (let i = 0; i < n; i++) rn += r[i] * r[i];
      if (Math.sqrt(rn) / bn < tol) return it;
      let rho1 = 0; for (let i = 0; i < n; i++) rho1 += r0[i] * r[i];
      const beta = (rho1 / rho) * (alpha / omega); rho = rho1;
      for (let i = 0; i < n; i++) pv[i] = r[i] + beta * (pv[i] - omega * v[i]);
      iluSolve(P, pv, ph); matvec(P, ph, v);
      let r0v = 0; for (let i = 0; i < n; i++) r0v += r0[i] * v[i];
      alpha = rho / r0v;
      for (let i = 0; i < n; i++) s[i] = r[i] - alpha * v[i];
      let sn = 0; for (let i = 0; i < n; i++) sn += s[i] * s[i];
      if (Math.sqrt(sn) / bn < tol) { for (let i = 0; i < n; i++) x[i] += alpha * ph[i]; return it + 1; }
      iluSolve(P, s, sh); matvec(P, sh, t);
      let ts = 0, tt = 0; for (let i = 0; i < n; i++) { ts += t[i] * s[i]; tt += t[i] * t[i]; }
      omega = ts / tt;
      for (let i = 0; i < n; i++) { x[i] += alpha * ph[i] + omega * sh[i]; r[i] = s[i] - omega * t[i]; }
      if (!isFinite(omega) || omega === 0) return -1;
    }
    return -2;
  }

  // ---------- coupled iteration ----------
  function coupledIteration(M, P, pw, po, Swn, Son, dt, bc, Sim, out_pw, out_po, ws) {
    const p = M.p, N = M.N, phi = p.phi, c = phi / dt, bao = M.bao;
    const { Sw, So, dww, dwo, dow, doo, krw, kro, rhs, u } = ws;
    const J = ws.J;
    for (let i = 0; i < N; i++) {
      // (6) Coefficients at the guess [3.2.2]
      satJac(pw[i], po[i], p, M.alpha[i], bao, J);
      Sw[i] = J[0]; So[i] = J[1]; dww[i] = J[2]; dwo[i] = J[3]; dow[i] = J[4]; doo[i] = J[5] + p.eps_oil_storage;
      krw[i] = krWater(Sw[i], p); kro[i] = krOil(Sw[i], So[i], Sim[i], p) * M.mob;
    }
    // (7) Assemble: storage [3.2.1] then face fluxes with upstream kr [3.2.3] [4.2.1]
    const V = P.vals; V.fill(0);
    for (let i = 0; i < N; i++) {
      rhs[2 * i] = c * (dww[i] * pw[i] + dwo[i] * po[i] - Sw[i] + Swn[i]) + bc.src_w[i];
      rhs[2 * i + 1] = c * (dow[i] * pw[i] + doo[i] * po[i] - So[i] + Son[i]) + bc.src_o[i];
      V[P.diagPos[2 * i]] += c * dww[i]; V[P.diagPos[2 * i + 1]] += c * doo[i];
      V[P.crossWO[i]] += c * dwo[i]; V[P.crossOW[i]] += c * dow[i];
    }
    for (let f = 0; f < M.nf; f++) {
      const a = M.fa[f], b = M.fb[f];
      const pwa = pw[a] + M.z[a], pwb = pw[b] + M.z[b];
      const Tw = M.Tf[f] * (pwa >= pwb ? krw[a] : krw[b]);
      const poa = po[a] + M.rr * M.z[a], pob = po[b] + M.rr * M.z[b];
      const To = M.Tf[f] * (poa >= pob ? kro[a] : kro[b]);
      const gw = Tw * M.dzf[f], go = To * M.rr * M.dzf[f];
      rhs[2 * a] += gw; rhs[2 * b] -= gw; rhs[2 * a + 1] += go; rhs[2 * b + 1] -= go;
      V[P.diagPos[2 * a]] += Tw; V[P.diagPos[2 * b]] += Tw;
      V[P.diagPos[2 * a + 1]] += To; V[P.diagPos[2 * b + 1]] += To;
      V[P.posAB[4 * f]] -= Tw; V[P.posAB[4 * f + 1]] -= Tw;
      V[P.posAB[4 * f + 2]] -= To; V[P.posAB[4 * f + 3]] -= To;
    }
    for (const [cells, Tb, Hb] of bc.dir_w) for (let k = 0; k < cells.length; k++) {
      const cc = cells[k]; V[P.diagPos[2 * cc]] += Tb[k]; rhs[2 * cc] += Tb[k] * (Hb - M.z[cc]);
    }
    for (const [cells, Tb, Hb] of bc.dir_o) for (let k = 0; k < cells.length; k++) {
      const cc = cells[k]; V[P.diagPos[2 * cc + 1]] += Tb[k]; rhs[2 * cc + 1] += Tb[k] * (Hb - M.rr * M.z[cc]);
    }
    for (let i = 0; i < N; i++) { u[2 * i] = pw[i]; u[2 * i + 1] = po[i]; }
    // (8) Solve the linear system: BiCGSTAB with ILU(0)
    const its = bicgstab(P, rhs, u, p.lin_tol || 1e-9, 400);
    for (let i = 0; i < N; i++) { out_pw[i] = u[2 * i]; out_po[i] = u[2 * i + 1]; }
    return its;
  }

  function advance(M, P, pw, po, Swn, Son, dt, bc, Sim, ws, pred) {
    const p = M.p, N = M.N;
    // (5) First guess
    let a = Float64Array.from(pw), b = Float64Array.from(po);
    if (pred) {   // linear extrapolation of heads as the first Picard guess
      const r = Math.min(1, dt / pred.dt);
      for (let i = 0; i < N; i++) { a[i] += r * (pw[i] - pred.pw[i]); b[i] += r * (po[i] - pred.po[i]); }
    }
    const na = new Float64Array(N), nb = new Float64Array(N);
    for (let it = 1; it <= p.picard_max; it++) {
      // (6)-(8) coefficients, assemble, solve: see coupledIteration()
      const li = coupledIteration(M, P, a, b, Swn, Son, dt, bc, Sim, na, nb, ws);
      if (li < 0) return [pw, po, false, it];
      let err = 0, bad = false;
      // (9) Limit the head change and test convergence
      const dmax = p.max_head_change || 1.0;   // under-relaxation: limit head change per iteration [m]
      for (let i = 0; i < N; i++) {
        const dA = na[i] - a[i], dB = nb[i] - b[i];
        if (dA > dmax) na[i] = a[i] + dmax; else if (dA < -dmax) na[i] = a[i] - dmax;
        if (dB > dmax) nb[i] = b[i] + dmax; else if (dB < -dmax) nb[i] = b[i] - dmax;
        const st = psiOStar(na[i], M.bao); if (nb[i] < st) nb[i] = st;
        // oil head only counts where the cell holds oil in either iterate
        // (in oil-free cells psi_o sits on the clamp and its value is irrelevant)
        const oilNow = nb[i] > st + 1e-9, oilPrev = b[i] > psiOStar(a[i], M.bao) + 1e-9;
        const e = Math.max(Math.abs(na[i] - a[i]), (oilNow || oilPrev) ? Math.abs(nb[i] - b[i]) : 0); if (e > err) err = e;
        if (!isFinite(na[i]) || !isFinite(nb[i])) bad = true;
      }
      // saturation change between iterates (ws.Sw, ws.So hold S at the old iterate)
      let dSit = 0;
      if (!bad && err >= p.picard_tol) for (let i = 0; i < N; i++) {
        const s = sat(na[i], nb[i], p, M.alpha[i], M.bao);
        const d = Math.max(Math.abs(s[0] - ws.Sw[i]), Math.abs(s[1] - ws.So[i])); if (d > dSit) dSit = d;
      }
      a.set(na); b.set(nb);
      if (bad) return [pw, po, false, it];
      // converged on heads, or on saturations when a head stalls in a kink limit cycle
      if (err < p.picard_tol || (dSit < (p.picard_tol_S || 1e-5) && err < 1e-2)) return [a, b, true, it];
    }
    return [a, b, false, p.picard_max];
  }

  function waterTable(M, pw) {
    const out = new Array(M.nx).fill(null);
    for (let i = 0; i < M.nx; i++) for (let j = 0; j < M.nz - 1; j++) {
      const c0 = pw[j * M.nx + i], c1 = pw[(j + 1) * M.nx + i];
      if (c0 >= 0 && c1 < 0) { out[i] = M.zc[j] + M.dz * c0 / (c0 - c1); break; }
    }
    return out;
  }
  function round4(a) { return Array.from(a, v => Math.round(v * 1e4) / 1e4); }

  // ---------- run ----------
  function run(params, tierList, opts) {
    opts = opts || {};
    const p = Object.assign({}, params);
    const tiers = new Set(tierList || []);
    // (1) Set up grid and properties [2.2.3] [3.1.1]
    const M = buildModel(p, tiers, opts.kField);
    const P = buildPattern(M);
    const N = M.N, phi = p.phi;
    const ws = {}; for (const k of ["Sw", "So", "dww", "dwo", "dow", "doo", "krw", "kro"]) ws[k] = new Float64Array(N);
    ws.rhs = new Float64Array(2 * N); ws.u = new Float64Array(2 * N); ws.J = new Float64Array(6);
    // (2) Initial state: hydrostatic water, no oil [2.4.1]-[2.4.9]
    let pw = new Float64Array(N), po = new Float64Array(N);
    for (let c = 0; c < N; c++) { pw[c] = p.wt_z0 - p.wt_grad * M.x[c] - M.z[c]; po[c] = psiOStar(pw[c], M.bao); }
    let Sw = new Float64Array(N), So = new Float64Array(N);
    for (let c = 0; c < N; c++) { const s = sat(pw[c], po[c], p, M.alpha[c], M.bao); Sw[c] = s[0]; So[c] = s[1]; }
    let SoMax = Float64Array.from(So); const Str = new Float64Array(N);
    const SimRes = tiers.has(1) ? p.S_or : 0; const Sim = new Float64Array(N);
    let t = 0, dt = p.dt_init_s; const tEnd = p.t_end_yr * YEAR, ts = p.t_spill_d * DAY;
    const outYr = opts.out_times_yr || [p.t_spill_d / 365.25, 0.05, 0.1, 0.2, 0.5, 1].map((f, i) => i ? f * p.t_end_yr : f);   // end of release, then 5 to 100% of the run
    const outT = Array.from(new Set(outYr.map(o => Math.min(o * YEAR, tEnd)))).sort((a, b) => a - b);
    const snaps = [], hist = [];
    let oilIn = 0, nsteps = 0, ncut = 0, npic = 0; const t0 = Date.now();
    const srcW = new Float64Array(N), srcO = new Float64Array(N);
    let lastProg = 0, pred = null;
    while (t < tEnd - 1e-6) {
      if (opts.shouldStop && opts.shouldStop()) return { cancelled: true };
      // (3) Choose the time step (Section 3.3)
      const dtMax = (t < ts ? p.dt_max_spill_d : p.dt_max_d) * DAY;
      dt = Math.min(dt, dtMax, tEnd - t);
      if (t < ts) dt = Math.min(dt, ts - t);
      const nxt = outT.find(o => o > t + 1e-6); if (nxt !== undefined) dt = Math.min(dt, nxt - t);
      // (4) Boundary values at t + dt: immobile oil, side heads, spill source
      for (let c = 0; c < N; c++) Sim[c] = Math.max(SimRes, Str[c]);
      const [HL, HR] = boundaryHead(M, t + dt);
      srcO.fill(0); const sr = spillRate(M, t); for (const c of M.spill) srcO[c] = sr;
      const TbLk = new Float64Array(M.nz), TbRk = new Float64Array(M.nz);
      for (let j = 0; j < M.nz; j++) {
        const cl = M.left[j], cr = M.right[j];
        const psL = HL - M.z[cl], psR = HR - M.z[cr];
        const kinL = krWater(sat(psL, psiOStar(psL, M.bao), p, M.alpha[cl], M.bao)[0], p);
        const kinR = krWater(sat(psR, psiOStar(psR, M.bao), p, M.alpha[cr], M.bao)[0], p);
        TbLk[j] = M.TbL[j] * Math.max(kinL, krWater(Sw[cl], p));
        TbRk[j] = M.TbR[j] * Math.max(kinR, krWater(Sw[cr], p));
      }
      const bc = { src_w: srcW, src_o: srcO, dir_w: [[M.left, TbLk, HL], [M.right, TbRk, HR]], dir_o: [] };
      // (5)-(9) Picard loop, see advance()
      const [a, b, conv, its] = advance(M, P, pw, po, Sw, So, dt, bc, Sim, ws, pred);
      npic += its;
      let dS = 0; const SwN = new Float64Array(N), SoN = new Float64Array(N);
      if (conv) for (let c = 0; c < N; c++) {
        const s = sat(a[c], b[c], p, M.alpha[c], M.bao); SwN[c] = s[0]; SoN[c] = s[1];
        dS = Math.max(dS, Math.abs(SwN[c] - Sw[c]), Math.abs(SoN[c] - So[c]));
      }
      // (10) Check the step: halve dt and retry on failure
      if ((!conv || dS > 2 * p.dS_max) && dt > 1e-2) { dt *= 0.5; ncut++; continue; }
      if (!conv) throw new Error("no convergence at t = " + (t / DAY).toFixed(4) + " d");
      // (11) Accept the step
      for (const c of M.spill) oilIn += srcO[c] * dt * M.dx * M.dz;
      if (tiers.has(2)) for (let c = 0; c < N; c++) {
        if (SwN[c] > Sw[c] + 1e-6 && SoMax[c] > 1e-4) {
          const trap = Math.min(landTrapped(SoMax[c], p.S_trmax), SoMax[c]);
          if (trap > Str[c]) Str[c] = trap;
        }
      }
      for (let c = 0; c < N; c++) if (SoN[c] > SoMax[c]) SoMax[c] = SoN[c];
      pred = { pw: pw, po: po, dt: dt };
      pw = a; po = b; Sw = SwN; So = SoN; t += dt; nsteps++;
      if (its <= 6 && dS < p.dS_max) dt *= 1.5; else if (dS > p.dS_max) dt *= 0.7;
      // (12) Record oil mass and snapshots, loop to (3)
      let oil = 0; for (let c = 0; c < N; c++) oil += So[c]; oil *= phi * M.dx * M.dz;
      if (outT.some(o => Math.abs(t - o) < 1.0))
        snaps.push({ t_yr: t / YEAR, So: round4(So), Sw: round4(Sw), S_tr: round4(Str), wt: waterTable(M, pw) });
      if (nsteps % 10 === 0 || t >= tEnd - 1e-6) hist.push({ t_d: t / DAY, oil_m3_per_m: oil, oil_in_m3_per_m: oilIn });
      if (opts.progress && (Date.now() - lastProg > 150)) { lastProg = Date.now(); opts.progress(t / tEnd, nsteps); }
    }
    let oil = 0; for (let c = 0; c < N; c++) oil += So[c]; oil *= phi * M.dx * M.dz;
    const prof = []; for (let j = 0; j < M.nz; j++) prof.push(So[j * M.nx + M.iobs]);
    // (13) Output
    return {
      params: p, tiers: Array.from(tiers).sort(),
      grid: { nx: M.nx, nz: M.nz, dx: M.dx, dz: M.dz, xc: Array.from(M.xc), zc: Array.from(M.zc) },
      snapshots: snaps,
      profile_obs: { x: M.xc[M.iobs], z: Array.from(M.zc), So: prof },
      history: hist,
      mass_balance: { oil_injected_m3_per_m: oilIn, oil_in_domain_m3_per_m: oil,
        oil_error_frac: oilIn > 0 ? (oil - oilIn) / oilIn : 0 },
      stats: { steps: nsteps, cuts: ncut, picard_iters: npic, wall_s: (Date.now() - t0) / 1000 }
    };
  }

  // quick benchmark: time one linear iteration on the requested grid (for cost estimate)
  function benchmark(params) {
    const p = Object.assign({}, params);
    const M = buildModel(p, new Set(), null); const P = buildPattern(M); const N = M.N;
    const ws = {}; for (const k of ["Sw", "So", "dww", "dwo", "dow", "doo", "krw", "kro"]) ws[k] = new Float64Array(N);
    ws.rhs = new Float64Array(2 * N); ws.u = new Float64Array(2 * N); ws.J = new Float64Array(6);
    const pw = new Float64Array(N), po = new Float64Array(N);
    for (let c = 0; c < N; c++) { pw[c] = p.wt_z0 - M.z[c]; po[c] = psiOStar(pw[c], M.bao); }
    const Sw = new Float64Array(N), So = new Float64Array(N);
    for (let c = 0; c < N; c++) { const s = sat(pw[c], po[c], p, M.alpha[c], M.bao); Sw[c] = s[0]; So[c] = s[1]; }
    const bc = { src_w: new Float64Array(N), src_o: new Float64Array(N), dir_w: [], dir_o: [] };
    const na = new Float64Array(N), nb = new Float64Array(N), z0 = new Float64Array(N);
    for (let k = 0; k < 4; k++) coupledIteration(M, P, pw, po, Sw, So, 3600, bc, z0, na, nb, ws);   // JIT warm-up
    const t0 = performance.now();
    for (let k = 0; k < 8; k++) coupledIteration(M, P, pw, po, Sw, So, 3600, bc, z0, na, nb, ws);
    return (performance.now() - t0) / 8 / N; // ms per cell per Picard iteration
  }

  const api = { run, benchmark, sat, krWater, krOil, vg, betaAo, landTrapped, YEAR, DAY };
  if (typeof module !== "undefined" && module.exports) module.exports = api; else root.LNAPL = api;
})(typeof self !== "undefined" ? self : this);
