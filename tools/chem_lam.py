#!/usr/bin/env python3
"""chem_lam.py -- decompose the chemistry score factor lambda_eff.

    lambda_eff = sqrt(E_gap * (2*Lambda - E_gap))
    Lambda     = lambda_h1 + lambda_h2
    lambda_h1  = sum |eigenvalues(h1_prime)|
    lambda_h2  = 0.25 * sum_{r,c} ( sum_b |w_b[r,c]| + |W[r,c] + sum_b w_b[r,c]| )^2

E_gap is already AT the strict floor (3.914898), so the ONLY way to reduce
lambda_eff is to reduce Lambda (floor: 49.0; ours: 282.8).

This tool prints the split so we know which side to attack, plus the
per-(r,c) L1 profile that lambda_h2 is built from.

Usage: chem_lam.py [npz-dir]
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
    inp = V.load_inputs(tree / 'submission.npz')
    with np.load(tree / 'submission.npz') as z:
        edges = np.asarray(z['tree_edges'])
        words = np.asarray(z['angle_words'])
    brot = int(sys.argv[2]) if len(sys.argv) > 2 else 8
    w_b = np.asarray(inp.w)
    W = np.asarray(inp.W)
    S = np.asarray(inp.S)
    beta_1 = float(inp.beta_1)

    u_all = DM.reconstruct_u_vectors(words / (1 << (brot - 1)), edges)
    one_body, u_b_rho = DM.split_u_vectors(
        u_all / np.linalg.norm(u_all, axis=1, keepdims=True), w_b)
    X = DM.reconstruct_x(u_b_rho, w_b)
    X = np.tril(X) + np.swapaxes(np.tril(X, k=-1), -1, -2)
    oei = np.asarray(inp.ref['oei'])
    tei = np.asarray(inp.ref['tei'])
    h1_thc = oei - 0.5 * np.einsum('prrq->pq', tei)
    h1_prime = DM.build_h1_prime(h1_thc, S, beta_1, inp.ref['electrons'],
                                 W, X)
    ev = np.linalg.eigvalsh(h1_prime)
    lam_h1 = float(np.sum(np.abs(ev)))
    lam_h2 = float(DM.lambda_h2(w_b, W))
    print(f'npz                : {tree / "submission.npz"}')
    print(f'brot               : {brot}')
    print(f'num_orbitals       : {np.asarray(inp.ref["oei"]).shape[0]}')
    print(f'lambda_h1          : {lam_h1:.9f}   '
          f'(sum |eig(h1_prime)|; eig range '
          f'[{ev.min():.6f}, {ev.max():.6f}])')
    print(f'lambda_h2          : {lam_h2:.9f}')
    print(f'Lambda             : {lam_h1 + lam_h2:.9f}   (floor 49.0)')
    e_sos = float(inp.ref['ecore'] - inp.ref['electrons'] * beta_1
                  - (lam_h1 - float(np.sum(ev)))
                  - 0.5 * float(np.sum(W ** 2)))
    gap = float(inp.energy_upper - e_sos)
    print(f'E_gap              : {gap:.12f}   (floor 3.914898)')
    print(f'lambda_eff         : {np.sqrt(gap * (2 * (lam_h1 + lam_h2) - gap)):.9f}')
    # ---- the L1 profile that lambda_h2 is built from --------------------
    Xrc = np.abs(w_b).sum(axis=1) + np.abs(W + w_b.sum(axis=1))
    print(f'\nper-(r,c) L1 profile: shape {Xrc.shape}  '
          f'min {Xrc.min():.6f} max {Xrc.max():.6f} '
          f'mean {Xrc.mean():.6f}')
    print(f'  sum of squares   : {float((Xrc ** 2).sum()):.6f}  '
          f'-> lambda_h2 = 0.25 * that = {0.25 * float((Xrc ** 2).sum()):.6f}')
    q = np.quantile(Xrc, [0, 0.25, 0.5, 0.75, 0.9, 0.99, 1.0])
    print(f'  quantiles        : {np.round(q, 6).tolist()}')
    # what would lambda_eff be if lambda_h2 were scaled by a factor?
    print('\nlambda_eff if lambda_h2 -> x (lambda_h1 unchanged):')
    for x in (1.0, 0.75, 0.5, 0.25, 0.1):
        L = lam_h1 + lam_h2 * x
        le = np.sqrt(gap * (2 * L - gap))
        print(f'   lambda_h2 x {x:4.2f}: Lambda {L:10.4f}  lambda_eff {le:9.5f}  '
              f'chem cost {le * 13108 * 405:.4e}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
