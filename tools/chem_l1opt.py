#!/usr/bin/env python3
"""chem_l1opt.py -- reduce lambda_h2 by re-expressing X^(rho,c) with an L1-minimal
coefficient vector (the circuit/loader side is untouched).

THE IDENTITY THAT MAKES THIS SAFE
---------------------------------
    X^(rho,c)  = sum_b w_b^(rho,c) u_b^(rho) u_b^(rho)^T        (reconstruct_x)
    W^(rho,c)  = H2_I^(rho,c) - sum_b w_b^(rho,c)                (native_inputs)
    Lambda     = lambda_h1 + 0.25 * sum_(rho,c) ( sum_b |w_b| + |W + sum_b w_b| )^2
                                                            == 0.25 * sum (sum_b|w_b| + |H2_I|)^2

Everything the verifier checks EXCEPT lambda_h2 depends on the pair
(X^(rho,c), W^(rho,c)):

  * error_2  <- X only            (reconstruct_h2)
  * h1_prime <- X and W           (build_h1_prime)
  * error_1  <- the 76 one-body vectors, X and W
  * E_gap / lambda_h1 <- h1_prime

So if we replace w_b by w'_b such that

    (i)  sum_b w'_b u_b u_b^T  == sum_b w_b u_b u_b^T     (same X)
    (ii) sum_b w'_b            == sum_b w_b               (same W, same H2_I)

then error_1, error_2, E_gap, lambda_h1 are BIT-IDENTICAL and only lambda_h2
moves.  The loaders (angle_words) and the whole circuit family are untouched.

Among all (i)+(ii) solutions we minimise sum_b |w'_b| -- an L1 program solved
exactly with an LP (HiGHS via scipy.optimize.linprog).

Usage:
    chem_l1opt.py probe  [n-blocks]      # measure the headroom on a few blocks
    chem_l1opt.py solve  [--write PATH]  # solve all 414 blocks, report + write npz
"""
from __future__ import annotations

import argparse
import pathlib
import sys
import time

import numpy as np
from scipy.optimize import linprog

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
sys.path.insert(0, str(ROOT / 'work/toolchain/verifiers'))
sys.path.insert(0, str(ROOT / 'work/toolchain/verifiers/dfthcsos'))
sys.path.insert(0, str(ROOT / 'work/toolchain/kickmix'))

import dfthcsos.verify as V                              # noqa: E402
from dfthcsos.scoreinfra import dfthc_math as DM         # noqa: E402

N = 76


def load(tree: pathlib.Path, brot: int = 7):
    inp = V.load_inputs(tree / 'submission.npz')
    with np.load(tree / 'submission.npz') as z:
        edges = np.asarray(z['tree_edges'])
        words = np.asarray(z['angle_words'])
        params = {k: np.array(z[k]) for k in z.files}
    w = np.asarray(inp.w)                    # (R,B,C)
    u_all = DM.reconstruct_u_vectors(words / (1 << (brot - 1)), edges)
    one_body, u_b_rho = DM.split_u_vectors(
        u_all / np.linalg.norm(u_all, axis=1, keepdims=True), w)
    # reproduce the verifier's normalisation exactly
    u = np.asarray(u_b_rho, dtype=np.float64)
    u = u / np.linalg.norm(u, ord=2, axis=2)[:, :, None]
    return inp, params, w, u, words, edges


def basis_matrix(u_rho: np.ndarray) -> np.ndarray:
    """A: (N(N+1)/2, B) with A[(p,q), b] = (u_b u_b^T)[p,q] for p<=q."""
    B = u_rho.shape[0]
    A = np.zeros((N * (N + 1) // 2, B))
    rows, cols = np.tril_indices(N)
    for b in range(B):
        ub = u_rho[b]
        A[:, b] = (ub[:, None] * ub[None, :])[rows, cols]
    return A


def l1_min_for_block(A: np.ndarray, x: np.ndarray, s: float, nlp=None):
    """min sum_b |w_b| s.t. A w = x, 1^T w = s.  Returns (w, l1, status)."""
    B = A.shape[1]
    # variables [w (B), t (B)];  |w_b| <= t_b
    c = np.concatenate([np.zeros(B), np.ones(B)])
    A_eq = np.zeros((A.shape[0] + 1, 2 * B))
    A_eq[:A.shape[0], :B] = A
    A_eq[A.shape[0], :B] = 1.0
    b_eq = np.concatenate([x, [s]])
    A_ub = np.zeros((B, 2 * B))
    A_ub[np.arange(B), B + np.arange(B)] = 1.0
    A_ub[np.arange(B), np.arange(B)] = 1.0
    bounds = [(None, None)] * B + [(0, None)] * B
    r = linprog(c, A_ub=A_ub, b_ub=np.zeros(B), A_eq=A_eq, b_eq=b_eq,
                bounds=bounds, method='highs')
    if not r.success:
        return None, None, r.message
    w = r.x[:B]
    return w, float(np.abs(w).sum()), 'ok'


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('mode', choices=['probe', 'solve'])
    ap.add_argument('--tree', default=str(ROOT / 'work/trees/v153/dfthcsos'))
    ap.add_argument('--n', type=int, default=3)
    ap.add_argument('--write', default='')
    args = ap.parse_args()
    tree = pathlib.Path(args.tree)
    inp, params, w, u, words, edges = load(tree)
    R, B, C = w.shape
    print(f'w shape (R,B,C) = {w.shape};  u shape = {u.shape}')
    H2I = np.asarray(inp.W) + w.sum(axis=1)      # recover the submitted H2_I
    L1cur = np.linalg.norm(w, ord=1, axis=1)
    print(f'current lambda_h2 = {0.25 * float(((L1cur + np.abs(H2I)) ** 2).sum()):.6f}')

    if args.mode == 'probe':
        rows, cols = np.tril_indices(N)
        for rho, c in [(0, 0), (2, 5), (8, 3)]:
            A = basis_matrix(u[rho])
            X = np.einsum('jp,jq,j->pq', u[rho], u[rho], w[rho, :, c])
            x = X[rows, cols]
            s = float(w[rho, :, c].sum())
            t0 = time.time()
            wp, l1, st = l1_min_for_block(A, x, s)
            print(f'  rho={rho} c={c}: current sum|w| = {L1cur[rho, c]:.6f} '
                  f'(sum w = {s:.6f})  -> L1-min {l1 if l1 is None else round(l1, 6)} '
                  f'[{st}] {time.time() - t0:.1f}s')
            if wp is not None:
                err = np.abs(A @ wp - x).max()
                print(f'      max |A w\' - x| = {err:.3e}   '
                      f'sum w\' = {wp.sum():.8f} (target {s:.8f})')
        return 0

    # ---------------- full solve ----------------
    wnew = np.zeros_like(w)
    L1new = np.zeros((R, C))
    t0 = time.time()
    for rho in range(R):
        A = basis_matrix(u[rho])
        rows, cols = np.tril_indices(N)
        for c in range(C):
            X = np.einsum('jp,jq,j->pq', u[rho], u[rho], w[rho, :, c])
            x = X[rows, cols]
            s = float(w[rho, :, c].sum())
            wp, l1, st = l1_min_for_block(A, x, s)
            if wp is None:
                print(f'  !! rho={rho} c={c} LP failed: {st}')
                wnew[rho, :, c] = w[rho, :, c]
                L1new[rho, c] = L1cur[rho, c]
            else:
                wnew[rho, :, c] = wp
                L1new[rho, c] = l1
        print(f'  rho {rho}: done  [{time.time() - t0:.1f}s]')
    lam_old = 0.25 * float(((L1cur + np.abs(H2I)) ** 2).sum())
    lam_new = 0.25 * float(((L1new + np.abs(H2I)) ** 2).sum())
    print(f'\nlambda_h2: {lam_old:.6f} -> {lam_new:.6f}  '
          f'(factor {lam_old / lam_new:.3f}x)')
    gap = 3.914898000017
    for lam in (lam_old, lam_new):
        L = lam + 12.938215919
        le = float(np.sqrt(gap * (2 * L - gap)))
        print(f'   lambda_h2={lam:.4f} -> Lambda={L:.4f} lambda_eff={le:.6f} '
              f'chem cost={le * 13108 * 405:.6e}')
    if args.write:
        out = pathlib.Path(args.write)
        newparams = dict(params)
        newparams['W'] = wnew
        # H2_I unchanged  ->  W^(rho,c) = H2_I - sum w' is unchanged because
        # the LP keeps sum_b w'_b = sum_b w_b.
        np.savez(out, **newparams)
        print(f'wrote {out}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
