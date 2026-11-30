#!/usr/bin/env python3
"""chem_lam2.py -- how much room is left in lambda_h2?

    lambda_h2 = 0.25 * sum_{rho,c} ( ||w^(rho,.,c)||_1 + |w_B^(rho,c)| )^2

with w_B = W + sum_b w_b, and

    X^(rho,c) = sum_b w_b^(rho,c) u_b^(rho) u_b^(rho)^T + W^(rho,c) I

so the two-body operator is  sum_{rho,c} X^(rho,c) tensor X^(rho,c).

Bounds:
  * L1_c = ||w||_1 + |w_B| >= ||X_c||_* (nuclear norm) >= ||X_c||_F
    because each u_b u_b^T has nuclear norm 1.
  * sum_c ||X_c||_F^2 >= ||R||_F  (Cauchy-Schwarz on the tensor sum),
    where R is the FIXED target the blocks must reproduce.

So  lambda_h2 >= 0.25 * ||R||_F, and the gap between our value and that
bound is the available headroom.

Usage: chem_lam2.py [npz-dir] [brot]
"""
from __future__ import annotations

import pathlib
import sys

import numpy as np

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
sys.path.insert(0, str(ROOT / 'work/toolchain/verifiers'))
sys.path.insert(0, str(ROOT / 'work/toolchain/verifiers/dfthcsos'))
sys.path.insert(0, str(ROOT / 'work/toolchain/kickmix'))

import dfthcsos.verify as V                              # noqa: E402
from dfthcsos.scoreinfra import dfthc_math as DM         # noqa: E402


def main() -> int:
    tree = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 \
        else ROOT / 'work/trees/v153/dfthcsos'
    brot = int(sys.argv[2]) if len(sys.argv) > 2 else 7
    inp = V.load_inputs(tree / 'submission.npz')
    with np.load(tree / 'submission.npz') as z:
        edges = np.asarray(z['tree_edges'])
        words = np.asarray(z['angle_words'])
    w = np.asarray(inp.w)              # (R=9, B=127, C=46)
    W = np.asarray(inp.W)              # (R=9, C=46)
    S = np.asarray(inp.S)
    oei = np.asarray(inp.ref['oei'])
    tei = np.asarray(inp.ref['tei'])
    N = oei.shape[0]

    u_all = DM.reconstruct_u_vectors(words / (1 << (brot - 1)), edges)
    one_body, u_b_rho = DM.split_u_vectors(
        u_all / np.linalg.norm(u_all, axis=1, keepdims=True), w)
    X = DM.reconstruct_x(u_b_rho, w)                    # (R,C,N,N)

    # ---- the FIXED target the blocks must reproduce --------------------
    S4 = np.einsum('pq,rs->pqrs', S, np.eye(N)) + \
        np.einsum('pq,rs->pqrs', np.eye(N), S)
    R = tei + 0.5 * S4
    print(f'R = tei + (S(x)I + I(x)S)/2   Frobenius norm = {np.linalg.norm(R):.6f}')
    print(f'   (tei alone: {np.linalg.norm(tei):.6f}, '
          f'S part: {np.linalg.norm(0.5 * S4):.6f})')

    # ---- the actual blocks --------------------------------------------
    L1 = np.linalg.norm(w, ord=1, axis=1) + np.abs(W + w.sum(axis=1))
    fro = np.linalg.norm(X, axis=(2, 3))               # ||X_c||_F
    H2I = W + w.sum(axis=1)
    only_w = np.linalg.norm(w, ord=1, axis=1)
    print(f'\nSPLIT of lambda_h2:')
    print(f'  sum_b |w_b|      : mean {only_w.mean():.6f}  '
          f'sum of squares {float((only_w ** 2).sum()):.6f} '
          f'-> 0.25* = {0.25 * float((only_w ** 2).sum()):.6f}')
    print(f'  |H2_I|           : mean {np.abs(H2I).mean():.6f}  '
          f'sum of squares {float((np.abs(H2I) ** 2).sum()):.6f} '
          f'-> 0.25* = {0.25 * float((np.abs(H2I) ** 2).sum()):.6f}')
    cross = float((only_w * np.abs(H2I)).sum())
    print(f'  cross term 2*sum : {2 * cross:.6f} -> 0.25* = {0.25 * 2 * cross:.6f}')
    # sign structure of w
    neg = (w < 0).sum(axis=1)
    print(f'  w sign structure: blocks with all-same-sign coefficients: '
          f'{int(((neg == 0) | (neg == w.shape[1])).sum())}/{w.size // w.shape[1]}')
    print(f'  |H2_I| range: {np.abs(H2I).min():.6f} .. {np.abs(H2I).max():.6f}')
    print(f'  sum ||X_c||_F^2 = {float((fro ** 2).sum()):.6f}')
    print(f'  sum ||X_c||_F^4 = {float((fro ** 4).sum()):.6f}')
    print(f'  ||sum X_c (x) X_c||_F^2 = {np.linalg.norm(R) ** 2:.6f} '
          f'(target)')
    print(f'\nLOWER BOUND  lambda_h2 >= 0.25 * ||R||_F = '
          f'{0.25 * np.linalg.norm(R):.6f}')
    print(f'   (i.e. Lambda >= {0.25 * np.linalg.norm(R) + 12.94:.4f}, '
          f'lambda_eff >= {np.sqrt(3.914898 * (2 * (0.25 * np.linalg.norm(R) + 12.94) - 3.914898)):.4f}, '
          f'chem cost >= {np.sqrt(3.914898 * (2 * (0.25 * np.linalg.norm(R) + 12.94) - 3.914898)) * 13108 * 405:.5e})')
    print(f'   vs ours: lambda_h2 = {0.25 * float((L1 ** 2).sum()):.4f} '
          f'-> headroom factor '
          f'{0.25 * float((L1 ** 2).sum()) / max(0.25 * np.linalg.norm(R), 1e-9):.3f}x')
    # per-rho: how much does each rho contribute?
    print('\nper-rho contribution to lambda_h2 (0.25 * sum_c L1^2):')
    for r in range(L1.shape[0]):
        print(f'   rho={r}: {0.25 * float((L1[r] ** 2).sum()):10.5f}   '
              f'sum_c ||X||_F^2 = {float((fro[r] ** 2).sum()):10.5f}   '
              f'L1/Frob ratio {float(np.sum(L1[r] ** 2) / max(np.sum(fro[r] ** 2), 1e-12)):.3f}')
    # how many blocks are really needed?  effective rank of R in the X basis
    Xf = X.reshape(-1, N, N)
    print(f'\nsum_c ||X_c||_F^2 / ||R||_F = '
          f'{float((fro ** 2).sum()) / np.linalg.norm(R):.3f}  '
          f'(1.0 would mean a single dominant block)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
