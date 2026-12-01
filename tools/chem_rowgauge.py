#!/usr/bin/env python3
"""chem_rowgauge.py -- the O(C) row gauge in lambda_h2 (H58).

WHY THIS EXISTS
---------------
Read `evaluate_dfthc_vectors` literally.  With

    X_rc   = sum_b w_rcb u_rb u_rb^T                  (r = bank, b = basis, c = copy)
    W_rc   = H2_I_rc - sum_b w_rcb                    (verified "offsets")

everything physical is a function of the pair (w, W):

    error_2 = || sum_rc X_rc (x) X_rc - tei - (S(x)I+I(x)S)/2 ||_F   -- w only
    h1'     = H1 - eta/2 S + beta1 I - sum_rc W_rc X_rc
    error_1 = || H1_THC(rows, h1') - H1_THC ||_F
    E_SOS   = ecore - N beta1 - (lambda_h1 - sum_j lambda_j) - 0.5 ||W||_F^2
    lambda_h2 = 0.25 * sum_rc ( ||w_rc||_1 + |H2_I_rc| )^2

Now let Q be ANY orthogonal C x C matrix per bank and send

    w[:, :, c]  ->  sum_c' Q[c,c'] w[:, :, c']      (i.e. w @ Q^T)
    H2_I[:, c]  ->  sum_c' Q[c,c'] H2_I[:, c']

Because Q^T Q = I:

    sum_c X_c (x) X_c        invariant          (error_2 fixed)
    sum_c W_c X_c            invariant          (h1', error_1, lambda_h1 fixed)
    ||W||_F                  invariant          (E_SOS, E_gap fixed)
    |H2_I_c|                 rotates as a vector (E_SOS fixed)

but

    lambda_h2 = 0.25 sum_c ( ||row_c(w)||_1 + |H2_I_c| )^2
              = 0.25 sum_c || row_c( [w^T | H2_I] ) ||_1^2

is NOT invariant.  So the score has a 9 * 46*45/2 = 9,315-dimensional
continuous flat direction in every term EXCEPT lambda_h2, and lambda_h2 is
worth 0.0835 * dLambda in lambda_eff
( d lambda_eff / d Lambda = E_gap / lambda_eff = 3.914898/46.9107 ).

This tool measures the gauge headroom exactly and then searches it by
Givens coordinate descent on the 46 rows of M_r = [w_r^T | H2_I_r]:

    floor        sum_c ||row_c||_1^2  >=  sum_c ||row_c||_2^2 = ||M_r||_F^2

Usage:
    chem_rowgauge.py --npz <tree>/submission.npz [--outdir DIR] [--sweeps 200]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path("/home/bandoc/Downloads/opencode")
VERIFIERS = ROOT / "work/toolchain/verifiers"
SHIPPED = ROOT / "work/trees/v158_invsqrt36/dfthcsos/submission.npz"
BROT = 7


def bootstrap():
    sys.path[:0] = [str(VERIFIERS), str(VERIFIERS / "dfthcsos")]
    from dfthcsos.scoreinfra import dfthc_math as DM
    from dfthcsos.scoreinfra import reference as REF

    ref = REF.load_reference(REF.check_fcidump())
    return DM, REF, ref


def load(path):
    with np.load(path) as z:
        d = {k: np.asarray(z[k]) for k in z.files}
    return d


def unpack(d, DM):
    """Return (u_all (A,76) normalised, w (R,B,C), W offsets (R,C))."""
    u_all = DM.reconstruct_u_vectors(
        d["angle_words"] / (1 << (BROT - 1)), d["tree_edges"]
    )
    u_all = u_all / np.linalg.norm(u_all, axis=1, keepdims=True)
    w = d["W"]
    offsets = d["H2_I"] - w.sum(axis=1)
    return u_all, w, offsets


def metrics(DM, ref, d, u_all, w, h2i, upper):
    S = np.asarray(DM.symmetric_from_lower(d["Hsym_lower"], 76), dtype=np.float64)
    beta_1 = float(d["H1_I"]) - 0.5 * float(np.trace(S))
    offsets = h2i - w.sum(axis=1)
    return DM.evaluate_dfthc_vectors(
        u_all, w, offsets, S, beta_1, ref, energy_upper=upper
    )


def l1_rows(M):
    return np.abs(M).sum(axis=1)


def pair_scan(r1, r2, h1, h2, grid=256):
    """Best Givens angle for the pair, exactly minimising a_c^2 + a_c'^2.

    t -> t + pi negates BOTH rows, which leaves the cost unchanged, so the
    full circle reduces to [0, pi); half of that is NOT enough because the
    two rows are not interchangeable.
    """
    t = np.linspace(0.0, np.pi, grid, endpoint=False)
    ct, st = np.cos(t), np.sin(t)
    p1 = np.abs(ct[:, None] * r1 + st[:, None] * r2).sum(axis=1)
    p2 = np.abs(-st[:, None] * r1 + ct[:, None] * r2).sum(axis=1)
    q1 = np.abs(ct * h1 + st * h2)
    q2 = np.abs(-st * h1 + ct * h2)
    f = (p1 + q1) ** 2 + (p2 + q2) ** 2
    i = int(np.argmin(f))
    return t[i], f[i]


def optimise_bank(M, sweeps=200, grid=256, tol=1e-12, seed=0):
    """Givens coordinate descent on sum_c ||row_c||_1^2 (M is C x D)."""
    M = np.array(M, dtype=np.float64)
    C = M.shape[0]
    rng = np.random.default_rng(seed)
    cur = float(np.sum(l1_rows(M) ** 2))
    best = (cur, M.copy())
    for sweep in range(sweeps):
        improved = False
        order = [(c, c2) for c in range(C) for c2 in range(c + 1, C)]
        rng.shuffle(order)
        for c, c2 in order:
            r1, r2 = M[c].copy(), M[c2].copy()
            h1, h2 = r1[-1], r2[-1]
            r1, r2 = r1[:-1], r2[:-1]
            a0 = (np.abs(r1).sum() + abs(h1)) ** 2 + (np.abs(r2).sum() + abs(h2)) ** 2
            t, f = pair_scan(r1, r2, h1, h2, grid=grid)
            # local refine around the grid point
            lo, hi = t - np.pi / grid, t + np.pi / grid
            t2 = np.linspace(lo, hi, 17)
            ct, st = np.cos(t2), np.sin(t2)
            p1 = np.abs(ct[:, None] * r1 + st[:, None] * r2).sum(axis=1)
            p2 = np.abs(-st[:, None] * r1 + ct[:, None] * r2).sum(axis=1)
            q1 = np.abs(ct * h1 + st * h2)
            q2 = np.abs(-st * h1 + ct * h2)
            f2 = (p1 + q1) ** 2 + (p2 + q2) ** 2
            j = int(np.argmin(f2))
            if f2[j] < f - 1e-15 and f2[j] < a0 - 1e-12:
                t = t2[j]
                ct, st = np.cos(t), np.sin(t)
                M[c] = np.concatenate([ct * r1 + st * r2, [ct * h1 + st * h2]])
                M[c2] = np.concatenate([-st * r1 + ct * r2, [-st * h1 + ct * h2]])
                improved = True
        new = float(np.sum(l1_rows(M) ** 2))
        if new < best[0] - tol:
            best = (new, M.copy())
        if not improved:
            break
    return best


def bank_matrices(w, h2i):
    """per bank: M_r = [w_r^T | H2_I_r]  (C x (B+1))."""
    R, B, C = w.shape
    return [np.concatenate([w[r].T, h2i[r][:, None]], axis=1) for r in range(R)]


def apply_bank(M, target_B):
    """Back to (w^T, H2_I) for one bank."""
    return M[:, :target_B], M[:, target_B]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--npz", default=str(SHIPPED))
    ap.add_argument("--outdir", default=None)
    ap.add_argument("--sweeps", type=int, default=200)
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args()

    DM, REF, ref = bootstrap()
    upper = float(REF.UPPER_ENERGY)
    d = load(a.npz)
    u_all, w, offsets = unpack(d, DM)
    h2i = d["H2_I"].astype(np.float64)
    base = metrics(DM, ref, d, u_all, w, h2i, upper)
    print(f"shipped  e1={1e3*base['error_1']:.6f} e2={1e3*base['error_2']:.6f} "
          f"Lam={base['Lambda']:.6f} Egap={base['E_gap']:.9f} lam={base['lambda_eff']:.9f}")

    Ms = bank_matrices(w, h2i)
    R, B, C = w.shape
    tot = 0.0
    floor = 0.0
    for r, M in enumerate(Ms):
        l1 = l1_rows(M)
        tot += float(np.sum(l1 ** 2))
        floor += float(np.sum(M ** 2))
        print(f"  bank {r}: sum a^2 = {np.sum(l1**2):10.4f}  rows L1 min/max = "
              f"{l1.min():8.4f}/{l1.max():8.4f}  ||M||_F^2 = {np.sum(M**2):10.4f}")
    lam_h2_now = 0.25 * tot
    print(f"lambda_h2 from rows = {lam_h2_now:.6f}   (verifier: "
          f"{base['Lambda'] - 0.0:.6f} includes lambda_h1)")
    print(f"floor sum a^2 = {floor:.4f} -> lambda_h2 >= {0.25*floor:.6f}")

    best_Ms = []
    best_tot = 0.0
    for r, M in enumerate(Ms):
        val, Mb = optimise_bank(M, sweeps=a.sweeps, seed=a.seed + r)
        best_Ms.append(Mb)
        best_tot += val
        print(f"  bank {r}: {np.sum(l1_rows(M)**2):10.4f} -> {val:10.4f} "
              f"({100*(val/np.sum(l1_rows(M)**2)-1):+.2f} %)")
    lam_h2_new = 0.25 * best_tot
    print(f"optimised lambda_h2 = {lam_h2_new:.6f} "
          f"({100*(lam_h2_new/lam_h2_now-1):+.3f} % vs rows baseline)")

    # rebuild (w, H2_I) and evaluate with the official code
    w_new = np.empty_like(w)
    h2i_new = np.empty_like(h2i)
    for r, M in enumerate(best_Ms):
        wt, h = apply_bank(M, B)
        w_new[r] = wt.T
        h2i_new[r] = h
    d2 = dict(d)
    d2["W"] = w_new
    d2["H2_I"] = h2i_new
    got = metrics(DM, ref, d2, u_all, w_new, h2i_new, upper)
    print(f"gauge    e1={1e3*got['error_1']:.6f} e2={1e3*got['error_2']:.6f} "
          f"Lam={got['Lambda']:.6f} Egap={got['E_gap']:.9f} lam={got['lambda_eff']:.9f}")
    LAM = 46.91065903646806
    ours = 249036492.05325943
    base_gm = 33.32780
    ratio = got["lambda_eff"] / base["lambda_eff"]
    dgm = base_gm * ((ratio) ** (-1 / 3) - 1)
    print(f"lambda_eff ratio {ratio:.6f} -> dGM {dgm:+.5f}")
    out = dict(bank_rows_baseline=tot, bank_rows_optimised=best_tot,
               floor=floor, lam_h2_rows=lam_h2_now, lam_h2_opt=lam_h2_new,
               base={k: float(base[k]) for k in ("error_1", "error_2", "Lambda", "E_gap", "lambda_eff")},
               gauge={k: float(got[k]) for k in ("error_1", "error_2", "Lambda", "E_gap", "lambda_eff")},
               dGM=dgm)
    if a.outdir:
        od = Path(a.outdir)
        od.mkdir(parents=True, exist_ok=True)
        (od / "rowgauge.json").write_text(json.dumps(out, indent=1))
        np.savez(od / "gauge.npz", **d2)
        print("wrote", od / "gauge.npz")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
