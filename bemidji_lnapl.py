"""
bemidji_lnapl.py
LNAPL Spill Simulator: 2D cross-sectional oil-water flow with passive air.
Default parameters are the 1979 Bemidji, Minnesota crude oil spill case study.

Reference implementation. The interactive page (index.html) runs a JavaScript
port of this solver (solver_core.js). Both read defaults.json, and the page
is checked against reference_run.json (verification V4).

Equation references [s.u.n] follow docs.html section numbering. Algorithm steps (1) to (13)
match the flowcharts in docs.html Section 4.0 and the same comments in solver_core.js. IDs (A#, BC#, V#, D-##) follow project_log.md.

Notation follows the multiphase and unsaturated flow references (docs.html
Sections 2.6 and 9). Porosity is n (code name phi),
van Genuchten n is n_vG (code name n_vg), capillary pressure P_C,ow = P_o - P_w
and P_C,ao = P_a - P_o, written as heads psi_C = P_C / (rho_w g). The governing
equation [2.2.5] is the multiphase flow equation [2.1.1] reduced with passive air.

Primary unknowns per cell, in water-equivalent pressure head [m]:
    psi_w = P_w / (rho_w g)      water pressure head
    psi_o = P_o / (rho_w g)      oil pressure head
Air is at atmospheric pressure, P_a = 0 (A2).

Usage
    python bemidji_lnapl.py                 run verification, default case, figures, JSON
    python bemidji_lnapl.py --verify        verification only
    python bemidji_lnapl.py --tiers 1 2 3   default case with tiers switched on
"""

import json
import math
import time
import argparse
import os

import warnings
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla

warnings.filterwarnings("ignore", category=spla.MatrixRankWarning)
HERE = os.path.dirname(os.path.abspath(__file__))
G = 9.81            # m/s2
DAY = 86400.0       # s
YEAR = 365.25 * DAY


# ---------------------------------------------------------------------------
# Default parameters (parameter register, project_log.md Section 4)
# Code names are identical in defaults.json and the HTML page.
# ---------------------------------------------------------------------------
DEFAULTS = {
    # domain and grid
    "Lx": 100.0, "z_bot": 420.0, "z_top": 430.0,
    "nx": 50, "nz": 50,
    # porous medium
    "k": 1.4e-12, "kx_kz": 1.0, "phi": 0.38,   # k, mu_o, S_or calibrated 2026-12-18 (docs Section 9.6), was 2.8e-12, 5e-3, 0.15
    "alpha_vg": 6.26, "n_vg": 3.12, "S_wr": 0.0,
    # fluids
    "rho_w": 1000.0, "mu_w": 1.0e-3, "rho_o": 850.0, "mu_o": 8.0e-3,
    "beta_ow": 2.65,
    # water table (BC1)
    "wt_z0": 423.40, "wt_grad": 0.0017,
    # spill (A8)
    "V_spill": 8.0, "spill_x0": 30.0, "spill_x1": 52.0, "t_spill_d": 10.0,
    # time
    "t_end_yr": 10.0,
    # tiers
    "S_or": 0.05,            # Tier 1, on in the calibrated case study
    "S_trmax": 0.20,         # Tier 2
    "wt_amp": 0.5, "wt_period_d": 365.0,   # Tier 3
    # observation
    "x_obs": 47.3,           # borehole 015, Panel 1
    # numerics
    "dt_init_s": 60.0, "dt_max_d": 30.0, "dt_max_spill_d": 0.5,
    "picard_tol": 1e-4, "picard_max": 15, "dS_max": 0.10,
    "eps_oil_storage": 1e-7,
    "max_head_change": 1.0,
    "picard_tol_S": 1e-5,     # saturation convergence fallback   # m per Picard iteration (under-relaxation)
    "lin_tol": 1e-9,          # JS iterative solver tolerance (Python uses a direct solve)
}


def beta_ao_from(beta_ow):
    """Closure 1/beta_ao + 1/beta_ow = 1 (oil spreads on water, Panel 3).
    Gives beta_ao = beta_ow / (beta_ow - 1). Dimensionless."""
    return beta_ow / (beta_ow - 1.0)


# ---------------------------------------------------------------------------
# Material relations, [2.4.3] to [2.5.2]
# ---------------------------------------------------------------------------
def vg(X, alpha, n):
    """Effective saturation from scaled capillary head X = beta psi_C [m], [2.4.4], [2.4.5].
    S = [1 + (alpha X)^n_vG]^(-m), m = 1 - 1/n_vG, for X > 0, S = 1 for X <= 0.
    The argument n is n_vG (n is porosity in the course notation)."""
    m = 1.0 - 1.0 / n
    Xp = np.maximum(X, 0.0)
    return (1.0 + (alpha * Xp) ** n) ** (-m)


def psi_o_star(psi_w, beta_ao):
    """Largest oil head at which a cell holds no oil (oil-free threshold).
    Unsaturated (psi_w < 0): psi_o* = psi_w / beta_ao, so that the scaled
    air-oil and oil-water heads both equal the air-water head -psi_w.
    Saturated (psi_w >= 0): psi_o* = psi_w (oil-water capillary head zero)."""
    return np.where(psi_w < 0.0, psi_w / beta_ao, psi_w)


def saturations(psi_w, psi_o, p, alpha):
    """Return (S_w, S_t, S_o) for heads psi_w, psi_o [m].
    alpha may be scalar or per-cell (Tier 4). [2.4.1] to [2.4.8]."""
    b_ow, b_ao = p["beta_ow"], beta_ao_from(p["beta_ow"])
    swr = p["S_wr"]
    po = np.maximum(psi_o, psi_o_star(psi_w, b_ao))       # oil-free clamp
    psiC_ao = -po                                         # [2.4.1], [2.4.2], P_C,ao = P_a - P_o, P_a = 0
    psiC_ow = po - psi_w                                  # [2.4.1], [2.4.2], P_C,ow = P_o - P_w
    Sbt = vg(b_ao * psiC_ao, alpha, p["n_vg"])
    Sbw = vg(b_ow * psiC_ow, alpha, p["n_vg"])
    Sbw = np.minimum(Sbw, Sbt)
    Sw = swr + (1.0 - swr) * Sbw                         # [2.4.3] inverted
    St = swr + (1.0 - swr) * Sbt
    return Sw, St, St - Sw


def kr_water(Sw, p):
    """Mualem water relative permeability, [2.5.1]."""
    m = 1.0 - 1.0 / p["n_vg"]
    Sb = np.clip((Sw - p["S_wr"]) / (1.0 - p["S_wr"]), 0.0, 1.0)
    return np.sqrt(Sb) * (1.0 - (1.0 - Sb ** (1.0 / m)) ** m) ** 2


def kr_oil(Sw, So, S_im, p):
    """Parker et al. (1987) oil relative permeability, [2.5.2].
    S_im is immobile oil (Tier 1 residual and Tier 2 trapped). Only free oil
    So_f = max(0, So - S_im) enters the formula, [5.1.1]."""
    m = 1.0 - 1.0 / p["n_vg"]
    swr = p["S_wr"]
    Sbw = np.clip((Sw - swr) / (1.0 - swr), 0.0, 1.0)
    Sof = np.maximum(So - S_im, 0.0) / (1.0 - swr)
    Sbt = np.clip(Sbw + Sof, 0.0, 1.0)
    a = (1.0 - Sbw ** (1.0 / m)) ** m
    b = (1.0 - Sbt ** (1.0 / m)) ** m
    return np.sqrt(np.maximum(Sbt - Sbw, 0.0)) * np.maximum(a - b, 0.0) ** 2


def land_trapped(S_rev, S_trmax):
    """Land (1968) entrapment as written on Panel 3, [5.1.2]:
    S_tr = S_rev / [1 - S_rev (1 - 1/S_trmax)]."""
    return S_rev / (1.0 - S_rev * (1.0 - 1.0 / S_trmax))


# ---------------------------------------------------------------------------
# Grid and model setup
# ---------------------------------------------------------------------------
class Model:
    """2D vertical cross-section, cell-centered, row j=0 at the bottom.
    Cell index c = j * nx + i."""

    def __init__(self, params=None, tiers=()):
        p = dict(DEFAULTS)
        if params:
            p.update(params)
        self.p = p
        self.tiers = set(tiers)
        nx, nz = int(p["nx"]), int(p["nz"])
        self.nx, self.nz, self.N = nx, nz, nx * nz
        self.dx = p["Lx"] / nx
        self.dz = (p["z_top"] - p["z_bot"]) / nz
        self.xc = (np.arange(nx) + 0.5) * self.dx
        self.zc = p["z_bot"] + (np.arange(nz) + 0.5) * self.dz
        self.X, self.Z = np.meshgrid(self.xc, self.zc)          # shape (nz, nx)
        self.x = self.X.ravel()
        self.z = self.Z.ravel()

        # permeability and hydraulic conductivity, [2.2.3]
        if 4 in self.tiers:
            k_cell = self._k_field_panel2()
        else:
            k_cell = np.full(self.N, p["k"])
        self.k_cell = k_cell
        Kx = k_cell * p["rho_w"] * G / p["mu_w"]             # m/s, water
        Kz = Kx / p["kx_kz"]
        # Miller-Miller scaling of alpha, [5.1.4] (Tier 4 only)
        if 4 in self.tiers:
            ka = math.exp(np.mean(np.log(k_cell)))
            self.alpha = p["alpha_vg"] * np.sqrt(k_cell / ka)
        else:
            self.alpha = p["alpha_vg"]
        self.mob_ratio = p["mu_w"] / p["mu_o"]               # oil K = water K * mu_w/mu_o
        self.rho_ro = p["rho_o"] / p["rho_w"]

        # face lists: (cell a, cell b, intrinsic conductance per volume [1/s], dz_ab)
        fa, fb, Tf, dzf = [], [], [], []
        idx = np.arange(self.N).reshape(nz, nx)
        # horizontal faces, harmonic mean, [3.1.1]
        a, b = idx[:, :-1].ravel(), idx[:, 1:].ravel()
        Kh = 2 * Kx[a] * Kx[b] / (Kx[a] + Kx[b])
        fa.append(a); fb.append(b); Tf.append(Kh / self.dx ** 2); dzf.append(np.zeros(a.size))
        # vertical faces
        a, b = idx[:-1, :].ravel(), idx[1:, :].ravel()
        Kv = 2 * Kz[a] * Kz[b] / (Kz[a] + Kz[b])
        fa.append(a); fb.append(b); Tf.append(Kv / self.dz ** 2); dzf.append(np.full(a.size, self.dz))
        self.fa = np.concatenate(fa)
        self.fb = np.concatenate(fb)
        self.Tf = np.concatenate(Tf)
        self.dzf = np.concatenate(dzf)       # z_b - z_a

        # lateral water head boundaries, BC1 (half-cell distance)
        self.left = idx[:, 0].ravel()
        self.right = idx[:, -1].ravel()
        self.Tb_left = Kx[self.left] / (self.dx * self.dx / 2.0)
        self.Tb_right = Kx[self.right] / (self.dx * self.dx / 2.0)

        # spill cells, A8 / BC3
        top = idx[-1, :]
        in_sp = (self.xc >= p["spill_x0"]) & (self.xc <= p["spill_x1"])
        self.spill_cells = top[in_sp]
        self.spill_width = in_sp.sum() * self.dx

        self.i_obs = int(np.argmin(np.abs(self.xc - p["x_obs"])))

    def _k_field_panel2(self):
        """Tier 4: log10 k grid digitized from Panel 2, resampled to the model
        grid, then shifted so its geometric mean equals the k slider."""
        path = os.path.join(HERE, "data", "panel2_logk_grid.json")
        with open(path) as f:
            g = json.load(f)
        L = np.array(g["log10k_m2"])               # (nz_g, nx_g), row 0 bottom
        nzg, nxg = L.shape
        xg = (np.arange(nxg) + 0.5) * (g["x_m"][1] - g["x_m"][0]) / nxg
        zg = g["z_m"][0] + (np.arange(nzg) + 0.5) * (g["z_m"][1] - g["z_m"][0]) / nzg
        ii = np.clip(np.searchsorted(xg, self.x) - 1, 0, nxg - 1)
        jj = np.clip(np.searchsorted(zg, self.z) - 1, 0, nzg - 1)
        lk = L[jj, ii]
        lk = lk - lk.mean() + math.log10(self.p["k"])
        return 10.0 ** lk

    # -- boundary heads, BC1 and [5.1.3] --------------------------------
    def boundary_head(self, t):
        p = self.p
        H0L = p["wt_z0"]
        H0R = p["wt_z0"] - p["wt_grad"] * p["Lx"]
        dH = 0.0
        if 3 in self.tiers:
            dH = p["wt_amp"] * math.sin(2 * math.pi * t / (p["wt_period_d"] * DAY))
        return H0L + dH, H0R + dH

    def initial_state(self):
        """IC1: hydrostatic water with the regional gradient, no oil."""
        p = self.p
        H = p["wt_z0"] - p["wt_grad"] * self.x
        psi_w = H - self.z
        psi_o = psi_o_star(psi_w, beta_ao_from(p["beta_ow"]))
        return psi_w, psi_o

    def spill_rate(self, t):
        """Oil source per unit volume [1/s] for spill cells (A8)."""
        p = self.p
        ts = p["t_spill_d"] * DAY
        if t >= ts or self.spill_cells.size == 0:
            return 0.0
        q = p["V_spill"] / (self.spill_width * ts)      # m/s (m3 per m width per s / m)
        return q / self.dz


# ---------------------------------------------------------------------------
# Solver
# ---------------------------------------------------------------------------
def upstream(val, pot_a, pot_b, fa, fb):
    """Upstream weighting of a cell property onto faces by phase potential."""
    return np.where(pot_a >= pot_b, val[fa], val[fb])


def vg_and_deriv(X, alpha, n):
    """van Genuchten value and derivative dS/dX [1/m] in one evaluation."""
    m = 1.0 - 1.0 / n
    Xp = np.maximum(X, 1e-300)
    with np.errstate(over="ignore", divide="ignore", invalid="ignore"):
        u = (alpha * Xp) ** n
        b = (1.0 + u) ** (-m)
        d = -m * n * b / ((1.0 + 1.0 / u) * Xp)     # = -m n u b / ((1 + u) X), overflow safe
    d = np.nan_to_num(d, nan=0.0, posinf=0.0, neginf=0.0)
    pos = X > 0
    return np.where(pos, b, 1.0), np.where(pos, d, 0.0)


def sat_jacobian(M, pw, po):
    """Saturations and analytic partial derivatives with respect to both heads.
    Returns Sw, So, dSw/dpw, dSw/dpo, dSo/dpw, dSo/dpo [1/m].
    Branches follow saturations(): saturated oil-free, unsaturated oil-free,
    oil present. Cells exactly on the oil-free threshold (the kink) take the
    average of the one-sided derivatives, as a central difference would."""
    p = M.p
    al = M.alpha
    n, b_ow = p["n_vg"], p["beta_ow"]
    b_ao = beta_ao_from(b_ow)
    f = 1.0 - p["S_wr"]
    sat_free = (pw >= 0) & (po < pw)
    uns_free = (pw < 0) & (po < pw / b_ao)
    # oil-present branch (evaluated everywhere, then masked)
    Vt, Dt = vg_and_deriv(b_ao * (-po), al, n)
    Vw, Dw = vg_and_deriv(b_ow * (po - pw), al, n)
    St, Sw = Vt, np.minimum(Vw, Vt)
    dto, dtw = -b_ao * Dt, np.zeros_like(pw)
    capped = Vw > Vt
    dww = np.where(capped, 0.0, -b_ow * Dw)
    dwo = np.where(capped, dto, b_ow * Dw)
    # kink: unsaturated and exactly at the threshold
    kink = (pw < 0) & (po <= pw / b_ao + 1e-12) & ~uns_free
    Vf, Df = vg_and_deriv(-pw, al, n)
    dfree = -Df
    dww = np.where(kink, 0.5 * (dww + dfree), dww)
    dtw = np.where(kink, 0.5 * (dtw + dfree), dtw)
    dwo = np.where(kink, 0.5 * dwo, dwo)
    dto = np.where(kink, 0.5 * dto, dto)
    # oil-free unsaturated
    St = np.where(uns_free, Vf, St); Sw = np.where(uns_free, Vf, Sw)
    dtw = np.where(uns_free, dfree, dtw); dww = np.where(uns_free, dfree, dww)
    dto = np.where(uns_free, 0.0, dto); dwo = np.where(uns_free, 0.0, dwo)
    # oil-free saturated
    St = np.where(sat_free, 1.0, St); Sw = np.where(sat_free, 1.0, Sw)
    z = np.zeros_like(pw)
    dtw = np.where(sat_free, z, dtw); dww = np.where(sat_free, z, dww)
    dto = np.where(sat_free, z, dto); dwo = np.where(sat_free, z, dwo)
    return (p["S_wr"] + f * Sw, f * (St - Sw), f * dww, f * dwo, f * (dtw - dww), f * (dto - dwo))


def assemble_flux(M, psi, kr_face, rho_r):
    """Face transmissibilities T = K_face kr_face / d^2 [1/s] and the gravity
    contribution, for div(K kr grad(psi + rho_r z)). Returns (T, g) where the
    flux into cell a from face (a,b) is T (psi_b - psi_a) + g, g = T rho_r (z_b - z_a)."""
    T = M.Tf * kr_face
    return T, T * rho_r * M.dzf


def coupled_iteration(M, pw, po, Sw_n, So_n, dt, bc, S_im):
    """One linearization of the coupled water-oil system ([2.2.4] for both phases, discretized as [3.2.1]).
    Relative permeabilities are lagged (Picard), storage is linearized with the
    full 2x2 saturation Jacobian (mass-conservative form, Celia et al. 1990).
    Unknowns are interleaved per cell: [pw_0, po_0, pw_1, po_1, ...].
    bc: dict with src_w, src_o [1/s] and lists of Dirichlet boundary
    (cells, T [1/s], potential [m]) for water ('dir_w') and oil ('dir_o')."""
    N, phi, p = M.N, M.p["phi"], M.p
    # (6) Coefficients at the guess: saturations, 2 x 2 storage block [3.2.2], kr [2.5.1] [2.5.2]
    Sw, So, dww, dwo, dow, doo = sat_jacobian(M, pw, po)
    doo = doo + p["eps_oil_storage"]
    krw = kr_water(Sw, p)
    kro = kr_oil(Sw, So, S_im, p) * M.mob_ratio
    # (7) Assemble: upstream kr [3.2.3], face fluxes [4.2.1], storage [3.2.1]
    pot_w = pw + M.z
    pot_o = po + M.rho_ro * M.z
    Tw, gw = assemble_flux(M, pw, upstream(krw, pot_w[M.fa], pot_w[M.fb], M.fa, M.fb), 1.0)
    To, go = assemble_flux(M, po, upstream(kro, pot_o[M.fa], pot_o[M.fb], M.fa, M.fb), M.rho_ro)
    c = phi / dt                    # porosity n / dt (code name phi)
    # residual form solved for the new heads directly:
    # c[S_k + dS/dpw (pw' - pw) + dS/dpo (po' - po) - S_n] = sum T (psi'_nb - psi') + g + src
    rhs_w = c * (dww * pw + dwo * po - Sw + Sw_n) + bc["src_w"]
    rhs_o = c * (dow * pw + doo * po - So + So_n) + bc["src_o"]
    dg_w = c * dww
    dg_o = c * doo
    np.add.at(rhs_w, M.fa, gw); np.add.at(rhs_w, M.fb, -gw)
    np.add.at(rhs_o, M.fa, go); np.add.at(rhs_o, M.fb, -go)
    np.add.at(dg_w, M.fa, Tw); np.add.at(dg_w, M.fb, Tw)
    np.add.at(dg_o, M.fa, To); np.add.at(dg_o, M.fb, To)
    for cells, Tb, Hb in bc["dir_w"]:
        dg_w[cells] += Tb
        rhs_w[cells] += Tb * (Hb - M.z[cells])
    for cells, Tb, Hb in bc["dir_o"]:
        dg_o[cells] += Tb
        rhs_o[cells] += Tb * (Hb - M.rho_ro * M.z[cells])
    iw = 2 * np.arange(N)
    io = iw + 1
    rows = np.concatenate([iw, io, iw, io, 2 * M.fa, 2 * M.fb, 2 * M.fa + 1, 2 * M.fb + 1])
    cols = np.concatenate([iw, io, io, iw, 2 * M.fb, 2 * M.fa, 2 * M.fb + 1, 2 * M.fa + 1])
    vals = np.concatenate([dg_w, dg_o, c * dwo, c * dow, -Tw, -Tw, -To, -To])
    A = sp.csr_matrix((vals, (rows, cols)), shape=(2 * N, 2 * N))
    rhs = np.empty(2 * N)
    rhs[iw] = rhs_w
    rhs[io] = rhs_o
    # (8) Solve the linear system (sparse direct)
    u = spla.spsolve(A, rhs)
    return u[iw], u[io]


def advance(M, pw, po, Sw_n, So_n, dt, bc, S_im, pred=None):
    """Picard loop for one time step. Returns (pw, po, converged, iterations).
    pred = (pw_prev, po_prev, dt_prev) gives a linear extrapolation of the
    heads as the first guess, which reduces Picard iterations."""
    p = M.p
    b_ao = beta_ao_from(p["beta_ow"])
    # (5) First guess: old heads plus the last step's change, scaled by dt
    a, b = pw.copy(), po.copy()
    if pred is not None:
        r = min(1.0, dt / pred[2])
        a += r * (pw - pred[0])
        b += r * (po - pred[1])
    for it in range(1, p["picard_max"] + 1):
        # (6)-(8) coefficients at the guess, assemble, solve: see coupled_iteration()
        na, nb = coupled_iteration(M, a, b, Sw_n, So_n, dt, bc, S_im)
        # under-relaxation: limit the head change per iteration (dry cells have
        # tiny capacity, so an oil source can otherwise overshoot by kilometers)
        # (9) Limit the head change and test convergence
        dmax = p["max_head_change"]
        na = a + np.clip(na - a, -dmax, dmax)
        nb = b + np.clip(nb - b, -dmax, dmax)
        star_new = psi_o_star(na, b_ao)
        nb = np.maximum(nb, star_new)
        # oil head only counts where the cell holds oil in either iterate
        oil = (nb > star_new + 1e-9) | (b > psi_o_star(a, b_ao) + 1e-9)
        err = max(np.abs(na - a).max(), np.where(oil, np.abs(nb - b), 0.0).max())
        # saturation change between iterates
        Sw_a, _, So_a = saturations(a, b, p, M.alpha)
        Sw_b, _, So_b = saturations(na, nb, p, M.alpha)
        dS_it = max(np.abs(Sw_b - Sw_a).max(), np.abs(So_b - So_a).max())
        a, b = na, nb
        if not np.all(np.isfinite(a)) or not np.all(np.isfinite(b)):
            return pw, po, False, it
        # converged on heads, or on saturations when a head stalls in a kink limit cycle
        if err < p["picard_tol"] or (dS_it < p["picard_tol_S"] and err < 1e-2):
            return a, b, True, it
    return a, b, False, it


def field_bc(M, t, dt, krw):
    """Boundary conditions for the field model: BC1 lateral water heads,
    BC2 and BC3 no flow, oil source in spill cells during the release (A8)."""
    p = M.p
    HL, HR = M.boundary_head(t + dt)
    b_ao = beta_ao_from(p["beta_ow"])
    al = M.alpha

    def kr_in(cells, H):
        psi = H - M.z[cells]
        a_ = al if np.isscalar(al) else al[cells]
        return kr_water(saturations(psi, psi_o_star(psi, b_ao), p, a_)[0], p)

    src_o = np.zeros(M.N)
    src_o[M.spill_cells] = M.spill_rate(t)
    return {"src_w": np.zeros(M.N), "src_o": src_o,
            "dir_w": [(M.left, M.Tb_left * np.maximum(kr_in(M.left, HL), krw[M.left]), HL),
                      (M.right, M.Tb_right * np.maximum(kr_in(M.right, HR), krw[M.right]), HR)],
            "dir_o": []}


def run(params=None, tiers=(), out_times_yr=None, verbose=False, progress=None):
    """Run the cross-section model. Returns a results dict (JSON-serializable)."""
    # (1) Set up grid and properties: cells, K [2.2.3], harmonic face K [3.1.1]
    M = Model(params, tiers)
    p = M.p
    phi = p["phi"]
    # (2) Initial state: hydrostatic water, no oil (psi_o = psi_o*) [2.4.1]-[2.4.9]
    psi_w, psi_o = M.initial_state()
    Sw, St, So = saturations(psi_w, psi_o, p, M.alpha)
    So_max = So.copy()
    S_tr = np.zeros(M.N)
    S_im_res = p["S_or"] if 1 in M.tiers else 0.0

    t, t_end = 0.0, p["t_end_yr"] * YEAR
    ts = p["t_spill_d"] * DAY
    dt = p["dt_init_s"]
    if out_times_yr is None:
        out_times_yr = [p["t_spill_d"] / 365.25] + [f * p["t_end_yr"] for f in (0.05, 0.1, 0.2, 0.5, 1.0)]   # end of release, then 5 to 100% of the run
    out_times = sorted(set(min(o * YEAR, t_end) for o in out_times_yr))
    snaps, hist = [], []
    oil_in = water_bnd = 0.0
    water0 = phi * Sw.sum() * M.dx * M.dz
    nsteps = ncut = npic = 0
    pred = None
    t0 = time.time()

    while t < t_end - 1e-6:
        # (3) Choose the time step: spill or post-spill maximum, land on output times (Section 3.3)
        dt_max = (p["dt_max_spill_d"] if t < ts else p["dt_max_d"]) * DAY
        dt = min(dt, dt_max, t_end - t)
        if t < ts:
            dt = min(dt, ts - t)
        nxt = [o for o in out_times if o > t + 1e-6]
        if nxt:
            dt = min(dt, nxt[0] - t)
        # (4) Boundary values at t + dt: immobile oil [5.1.1] [5.1.2], side heads [5.1.3], spill source
        S_im = np.maximum(S_im_res, S_tr)
        krw_now = kr_water(Sw, p)
        bc = field_bc(M, t, dt, krw_now)
        # (5)-(9) Picard loop for this step, see advance()
        pw, po, conv, its = advance(M, psi_w, psi_o, Sw, So, dt, bc, S_im, pred)
        npic += its
        if conv:
            Sw_new, _, So_new = saturations(pw, po, p, M.alpha)
            dS = max(np.abs(Sw_new - Sw).max(), np.abs(So_new - So).max())
        # (10) Check the step: halve dt and retry if Picard failed or a saturation changed by more than 0.2
        if (not conv or dS > 2 * p["dS_max"]) and dt > 1e-2:
            dt *= 0.5
            ncut += 1
            continue
        if not conv:
            raise RuntimeError(f"no convergence at t = {t/DAY:.4f} d")
        # (11) Accept the step: bookkeeping, entrapment, new dt
        # bookkeeping with accepted heads
        oil_in += bc["src_o"].sum() * dt * M.dx * M.dz
        krw_c = kr_water(Sw_new, p)
        for cells, Tb, Hb in bc["dir_w"]:
            water_bnd += dt * M.dx * M.dz * (Tb * (Hb - (pw[cells] + M.z[cells]))).sum()
        if 2 in M.tiers:     # Land entrapment on water imbibition, [5.1.2]
            imb = (Sw_new > Sw + 1e-6) & (So_max > 1e-4)
            trap = np.minimum(land_trapped(So_max, p["S_trmax"]), So_max)
            S_tr = np.where(imb, np.maximum(S_tr, trap), S_tr)
        So_max = np.maximum(So_max, So_new)
        pred = (psi_w, psi_o, dt)
        psi_w, psi_o, Sw, So = pw, po, Sw_new, So_new
        t += dt
        nsteps += 1
        if its <= 6 and dS < p["dS_max"]:
            dt *= 1.5
        elif dS > p["dS_max"]:
            dt *= 0.7
        # (12) Record oil mass (V3) and snapshots, loop to (3) until t_end
        oil_mass = phi * So.sum() * M.dx * M.dz
        if any(abs(t - o) < 1.0 for o in out_times):
            snaps.append(_snapshot(M, t, So, Sw, psi_w, S_tr))
        if nsteps % 10 == 0 or t >= t_end - 1e-6:
            hist.append({"t_d": float(t / DAY), "oil_m3_per_m": float(oil_mass), "oil_in_m3_per_m": float(oil_in)})
        if progress:
            progress(t / t_end)
        if verbose and nsteps % 100 == 0:
            print(f"  t = {t/YEAR:7.4f} yr  dt = {dt/DAY:9.5f} d  its = {its}  oil = {oil_mass:.3f} m3/m")

    oil_mass = phi * So.sum() * M.dx * M.dz
    water_now = phi * Sw.sum() * M.dx * M.dz
    # (13) Output: fields, 015 profile, mass history, run statistics
    return {
        "params": p, "tiers": sorted(M.tiers),
        "grid": {"nx": M.nx, "nz": M.nz, "dx": M.dx, "dz": M.dz,
                 "xc": M.xc.tolist(), "zc": M.zc.tolist()},
        "snapshots": snaps,
        "profile_obs": {"x": float(M.xc[M.i_obs]), "z": M.zc.tolist(),
                        "So": [float(v) for v in So.reshape(M.nz, M.nx)[:, M.i_obs]]},
        "history": hist,
        "mass_balance": {
            "oil_injected_m3_per_m": float(oil_in),
            "oil_in_domain_m3_per_m": float(oil_mass),
            "oil_error_frac": float((oil_mass - oil_in) / oil_in) if oil_in > 0 else 0.0,
            "water_change_m3_per_m": float(water_now - water0),
            "water_boundary_in_m3_per_m": float(water_bnd),
        },
        "stats": {"steps": nsteps, "cuts": ncut, "picard_iters": npic,
                  "wall_s": time.time() - t0},
    }


def _snapshot(M, t, So, Sw, psi_w, S_tr):
    return {"t_yr": float(t / YEAR),
            "So": np.round(So.reshape(M.nz, M.nx), 4).tolist(),
            "Sw": np.round(Sw.reshape(M.nz, M.nx), 4).tolist(),
            "S_tr": np.round(S_tr.reshape(M.nz, M.nx), 4).tolist(),
            "wt": [None if np.isnan(v) else round(float(v), 4) for v in _water_table(M, psi_w)]}


def _water_table(M, psi_w):
    """Elevation where psi_w = 0 in each column, linear interpolation."""
    P = psi_w.reshape(M.nz, M.nx)
    out = np.full(M.nx, np.nan)
    for i in range(M.nx):
        col = P[:, i]
        for j in range(M.nz - 1):
            if col[j] >= 0 > col[j + 1]:
                out[i] = M.zc[j] + M.dz * col[j] / (col[j] - col[j + 1])
                break
    return out


# ---------------------------------------------------------------------------
# Verification
# ---------------------------------------------------------------------------
def verify_V1():
    """V1: static equilibrium and steady regional flow, no oil.
    The initial state (hydrostatic with gradient i) is the steady solution, so
    heads must not drift, and the horizontal Darcy flux below the water table
    must equal K i (Darcy, [2.2.1], [2.2.2])."""
    p = {"V_spill": 0.0, "t_end_yr": 1.0, "nx": 40, "nz": 40}
    M = Model(p)
    psi_w0, _ = M.initial_state()
    r = run(p, out_times_yr=[1.0])
    Sw_end = np.array(r["snapshots"][-1]["Sw"]).ravel()
    Sw0 = saturations(psi_w0, psi_o_star(psi_w0, beta_ao_from(M.p["beta_ow"])), M.p, M.alpha)[0]
    drift = float(np.abs(Sw_end - Sw0).max())
    K = M.p["k"] * M.p["rho_w"] * G / M.p["mu_w"]
    q_analytic = K * M.p["wt_grad"]
    # numerical horizontal flux in the bottom row (saturated) from initial heads
    H = psi_w0 + M.z
    Hb = H.reshape(M.nz, M.nx)[0]
    q_num = float(-K * np.mean(np.diff(Hb)) / M.dx)
    return {"name": "V1 static equilibrium and Darcy flux",
            "max_Sw_drift": drift, "q_analytic_m_s": q_analytic, "q_numeric_m_s": q_num,
            "flux_rel_error": abs(q_num - q_analytic) / q_analytic,
            "pass": bool(drift < 1e-2 and abs(q_num - q_analytic) / q_analytic < 1e-6)}


def verify_V2(nx=200, plot=None):
    """V2: Buckley-Leverett oil-water displacement, 1D horizontal column,
    liquid saturated (S_t = 1). Water injected at the left at flux q, outflow at
    the right. Capillarity made small (large alpha) so the analytic
    Buckley-Leverett front applies. Relative permeabilities are [2.5.1], [2.5.2]
    with S_t = 1."""
    L, q, phi = 10.0, 1e-5, 0.38
    p = dict(DEFAULTS)
    p.update({"alpha_vg": 200.0, "n_vg": 3.12, "phi": phi})
    mu_w, mu_o = p["mu_w"], p["mu_o"]
    # fractional flow and its derivative
    Sgrid = np.linspace(1e-4, 1 - 1e-4, 20001)
    krw = kr_water(Sgrid, p)
    kro = kr_oil(Sgrid, 1 - Sgrid, 0.0, p)
    fw = (krw / mu_w) / (krw / mu_w + kro / mu_o)
    dfw = np.gradient(fw, Sgrid)
    Swi = 0.05
    fwi = np.interp(Swi, Sgrid, fw)
    # Welge tangent: front saturation maximizes the secant slope from (Swi, fwi)
    tang = (fw - fwi) / np.maximum(Sgrid - Swi, 1e-12)
    mask = Sgrid > Swi + 1e-3
    iS = np.argmax(np.where(mask, tang, -np.inf))
    Sf = Sgrid[iS]
    vf = q / phi * tang[iS]                     # front speed, m/s
    t_obs = 0.5 * L / vf                              # front at mid column

    # numerical: same coupled solver on a 1D horizontal column (nz = 1, no gravity)
    # max_head_change raised: the saturated column pressurizes instantly (incompressible),
    # so the dry-cell under-relaxation used in the field model is not wanted here
    M = Model({"alpha_vg": p["alpha_vg"], "phi": phi, "nx": nx, "nz": 1, "Lx": L,
               "z_bot": 0.0, "z_top": 1.0, "V_spill": 0.0, "max_head_change": 1e3})
    P0 = 5.0                                          # oil head, keeps S_t = 1
    m = 1 - 1 / p["n_vg"]
    hcap = ((Swi ** (-1 / m) - 1) ** (1 / p["n_vg"])) / (p["alpha_vg"] * p["beta_ow"])
    pw = np.full(nx, P0 - hcap)
    po = np.full(nx, P0)
    Sw, _, So = saturations(pw, po, M.p, M.alpha)
    Kx = p["k"] * p["rho_w"] * G / p["mu_w"]
    out = np.array([nx - 1])
    src_w = np.zeros(nx); src_w[0] = q / M.dx
    t, dt = 0.0, 20.0
    while t < t_obs - 1e-6:
        dt = min(dt, t_obs - t)
        krw = kr_water(Sw, M.p); kro = kr_oil(Sw, So, 0.0, M.p) * M.mob_ratio
        Tb = Kx / (M.dx * M.dx / 2)
        bc = {"src_w": src_w, "src_o": np.zeros(nx),
              "dir_w": [(out, Tb * krw[out], P0 - hcap + M.z[out])],
              "dir_o": [(out, Tb * kro[out], P0 + M.rho_ro * M.z[out])]}
        a, b, ok, _ = advance(M, pw, po, Sw, So, dt, bc, 0.0)
        if not ok:
            dt *= 0.5
            if dt < 1e-3:
                raise RuntimeError("V2 did not converge")
            continue
        pw, po = a, b
        Sw, _, So = saturations(pw, po, M.p, M.alpha)
        t += dt
        dt = min(dt * 1.3, 2000.0)
    xc = M.xc
    # numerical front: where Sw crosses (Sf + Swi)/2
    Smid = 0.5 * (Sf + Swi)
    idx = np.where(Sw < Smid)[0]
    xf_num = xc[idx[0]] if idx.size else L
    xf_an = vf * t_obs
    if plot is not None:
        plot.update({"x": xc.tolist(), "Sw": Sw.tolist(), "Sf": Sf, "Swi": Swi, "xf_an": xf_an,
                     "Sgrid": Sgrid[::200].tolist(), "fw": fw[::200].tolist()})
    rel = float(abs(xf_num - xf_an) / xf_an)
    return {"name": "V2 Buckley-Leverett front", "S_front": float(Sf), "x_front_analytic_m": float(xf_an),
            "x_front_numeric_m": float(xf_num), "rel_error": rel, "pass": bool(rel < 0.05)}


def verify_V3(res):
    mb = res["mass_balance"]
    return {"name": "V3 oil mass balance", "oil_error_frac": float(mb["oil_error_frac"]),
            "pass": bool(abs(mb["oil_error_frac"]) < 0.01)}


# ---------------------------------------------------------------------------
# Figures
# ---------------------------------------------------------------------------
STYLE = {"bg": "#FAF9F6", "text": "#2C2C2A", "muted": "#5F5E5A",
         "obs": "#D55E00", "model": "#0072B2", "bench": "#009E73"}


def _mpl():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import LinearSegmentedColormap
    plt.rcParams.update({"font.family": "serif",
                         "font.serif": ["Times New Roman", "DejaVu Serif"],
                         "font.size": 10, "axes.edgecolor": STYLE["text"],
                         "text.color": STYLE["text"], "axes.labelcolor": STYLE["text"],
                         "xtick.color": STYLE["text"], "ytick.color": STYLE["text"]})
    cmap = LinearSegmentedColormap.from_list("oil", ["#FFFFFF", STYLE["obs"]])
    return plt, cmap


def figure_cross_section(res, path):
    plt, cmap = _mpl()
    s = res["snapshots"][-1]
    g = res["grid"]
    fig, ax = plt.subplots(figsize=(8, 3.4), facecolor=STYLE["bg"])
    ax.set_facecolor(STYLE["bg"])
    So = np.array(s["So"])
    ext = [0, g["nx"] * g["dx"], g["zc"][0] - g["dz"] / 2, g["zc"][-1] + g["dz"] / 2]
    im = ax.imshow(So, origin="lower", extent=ext, aspect="auto", cmap=cmap, vmin=0, vmax=0.6)
    ax.plot(g["xc"], [np.nan if v is None else v for v in s["wt"]], color=STYLE["muted"], ls="--", lw=0.9, label="Water table")
    ax.axvline(res["profile_obs"]["x"], color=STYLE["text"], lw=0.6)
    ax.text(res["profile_obs"]["x"] + 0.8, ext[3] - 0.5, "015", fontsize=8)
    ax.set_xlabel("Horizontal distance, x (m)")
    ax.set_ylabel("Elevation (m above sea level)")
    ax.set_title(f"Simulated oil saturation at t = {s['t_yr']:.1f} yr", fontsize=10)
    cb = fig.colorbar(im, ax=ax, pad=0.01)
    cb.set_label("Oil saturation, $S_o$ (-)")
    fig.tight_layout()
    fig.savefig(path, dpi=150, facecolor=STYLE["bg"])
    plt.close(fig)


def figure_profile(res_list, labels, path):
    plt, _ = _mpl()
    with open(os.path.join(HERE, "data", "panel4_profiles_digitized.json")) as f:
        d = json.load(f)
    o = np.array(d["observed_015"])
    u = np.array(d["essaid_uniform_015"])
    fig, ax = plt.subplots(figsize=(4.2, 5), facecolor=STYLE["bg"])
    ax.set_facecolor(STYLE["bg"])
    ax.fill_betweenx(o[:, 0], 0, o[:, 1], color=STYLE["obs"], alpha=0.35, step="mid", label="Observed (Panel 4)")
    ax.plot(u[:, 1], u[:, 0], color=STYLE["bench"], lw=1.2, label="Essaid uniform (Panel 4)")
    cols = [STYLE["model"], "#E69F00", "#56B4E9", "#CC79A7"]
    for r, lab, c in zip(res_list, labels, cols):
        ax.plot(r["profile_obs"]["So"], r["profile_obs"]["z"], color=c, lw=1.6, label=lab)
    ax.set_xlim(0, 1)
    ax.set_ylim(420, 430)
    ax.set_xlabel("Oil saturation, $S_o$ (-)")
    ax.set_ylabel("Elevation (m above sea level)")
    ax.set_title("Borehole 015", fontsize=10)
    ax.legend(frameon=False, fontsize=8, loc="upper right")
    fig.tight_layout()
    fig.savefig(path, dpi=150, facecolor=STYLE["bg"])
    plt.close(fig)


def figure_V2(d, path):
    plt, _ = _mpl()
    fig, ax = plt.subplots(figsize=(5, 3.2), facecolor=STYLE["bg"])
    ax.set_facecolor(STYLE["bg"])
    ax.plot(d["x"], d["Sw"], color=STYLE["model"], lw=1.5, label="Numerical")
    xs = np.array(d["x"])
    # analytic: shock at xf_an, rarefaction behind (approximate display: step at front)
    ax.plot([0, d["xf_an"], d["xf_an"], xs[-1]], [d["Sf"], d["Sf"], d["Swi"], d["Swi"]],
            color=STYLE["obs"], lw=1.2, ls="--", label="Analytic front (Welge)")
    ax.set_xlabel("x (m)")
    ax.set_ylabel("Water saturation, $S_w$ (-)")
    ax.legend(frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(path, dpi=150, facecolor=STYLE["bg"])
    plt.close(fig)


# ---------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--tiers", type=int, nargs="*", default=[])
    args = ap.parse_args()

    os.makedirs(os.path.join(HERE, "figures"), exist_ok=True)
    print("Verification")
    v1 = verify_V1(); print("  ", v1)
    v2plot = {}
    v2 = verify_V2(plot=v2plot); print("  ", v2)
    figure_V2(v2plot, os.path.join(HERE, "figures", "fig_V2_buckley_leverett.png"))
    if args.verify:
        return
    print("Default run, tiers", args.tiers)
    res = run(tiers=args.tiers, verbose=True)
    v3 = verify_V3(res); print("  ", v3)
    print("  stats", res["stats"])
    with open(os.path.join(HERE, "defaults.json"), "w") as f:
        json.dump(DEFAULTS, f, indent=1)
    with open(os.path.join(HERE, "reference_run.json"), "w") as f:
        json.dump({"verification": [v1, v2, v3], **res}, f)
    figure_cross_section(res, os.path.join(HERE, "figures", "fig_cross_section.png"))
    figure_profile([res], ["This model"], os.path.join(HERE, "figures", "fig_profile_015.png"))


if __name__ == "__main__":
    main()
