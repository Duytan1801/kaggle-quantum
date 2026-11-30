#!/usr/bin/env python3
"""chem_lam3.py -- where does lambda_h2 = 270 actually live, and how much room
is there in the factorisation (the `w` space)?

lambda_h2 = 0.25 sum_(rho c) ( |z_c| + L_c )^2,  L_c = sum_b |w_b|,
z_c = W_c + sum_b w_b.

Write it per rho:
    0.25 sum_c (|z_c| + L_c)^2 = 0.25 [ sum_c |z_c|^2 + 2 sum_c |z_c| L_c
                                       + sum_c L_c^2 ]
and compare the three parts with the "aggregate" bound: if the 46 blocks of a
rho could be merged into one parallel block X_rho = sum_c X_c (which would
leave the operator sum_c X_c (x) X_c unchanged ONLY if they are parallel),
the cost would collapse to 0.25 ||X_rho||_*^2.  The gap between the actual
sum_c L_c^2 and ||X_rho||_*^2 measures how much of lambda_h2 is the
"non-parallelity" of the c-decomposition -- i.e. how much room a better
factorisation has.

Usage: chem_lam3.py [tree-dir]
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
        else ROOT / 'work/trees/v154_gpw36/dfthcsos'
    inp = V.load_inputs(tree / 'submission.npz')
    with np.load(tree / 'submission.npz') as z:
        words = np.asarray(z['angle_words'])
        edges = np.asarray(z['tree_edges'])
    brot = int(sys.argv[2]) if len(sys.argv) > 2 else 7
    w = np.asarray(inp.w, dtype=np.float64)          # (R,B,C)
    W = np.asarray(inp.W, dtype=np.float64)          # (R,C)
    u_all = DM.reconstruct_u_vectors(words / (1 << (brot - 1)), edges)
    one_body, u_b_rho = DM.split_u_vectors(
        u_all / np.linalg.norm(u_all, axis=1, keepdims=True), w)
    X = DM.reconstruct_x(u_b_rho, w)
    X = np.tril(X) + np.swapaxes(np.tril(X, k=-1), -1, -2)
    R, B, C = w.shape
    s = w.sum(axis=1)
    L = np.abs(w).sum(axis=1)
    zc = W + s
    print(f'tree {tree}   shapes w {w.shape}')
    print(f'lambda_h2 total      : {0.25 * float(np.sum((np.abs(zc) + L) ** 2)):.4f}')
    print(f'  0.25 sum |z|^2      : {0.25 * float(np.sum(zc ** 2)):10.4f}')
    print(f'  0.25 sum L^2        : {0.25 * float(np.sum(L ** 2)):10.4f}')
    print(f'  0.5  sum |z| L      : {0.50 * float(np.sum(np.abs(zc) * L)):10.4f}  (cross)')
    print()
    print('per rho:  sum_c L_c^2 (x0.25) | ||X_rho||_*^2 (x0.25) | nuclear sum_c')
    tot_l2 = 0.0
    tot_agg = 0.0
    for r in range(R):
        blocks = X[r]
        nus = np.linalg.svd(blocks, compute_uv=False).sum(axis=1)
        agg = blocks.sum(axis=0)
        nu_agg = float(np.linalg.svd(agg, compute_uv=False).sum())
        a = 0.25 * float(np.sum(L[r] ** 2))
        b = 0.25 * nu_agg ** 2
        tot_l2 += a
        tot_agg += b
        print(f'  rho {r}: {a:9.4f}  {b:12.4f}   {nus.sum():9.4f}   '
              f'(parallel-equivalent would save {a - b:8.4f})')
    print(f'\n  sum over rho: actual {tot_l2:.4f}   parallel-ideal {tot_agg:.4f}   '
          f'room {tot_l2 - tot_agg:.4f} ({100 * (1 - tot_agg / tot_l2):.1f} %)')
    # how far is each block from the aggregate direction?
    print('\nblock alignment with the rho aggregate (cosine of the leading '
          'eigenvector):')
    for r in range(R):
        blocks = X[r]
        agg = blocks.sum(axis=0)
        u, s_, vt = np.linalg.svd(agg)
        lead = vt[0]
        cos = [abs(float(lead @ vtb[0])) for vtb in np.linalg.svd(blocks, full_matrices=False)[2]]
        print(f'  rho {r}: mean |cos| {np.mean(cos):.3f}  min {np.min(cos):.3f}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
