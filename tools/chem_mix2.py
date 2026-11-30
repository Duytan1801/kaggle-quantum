#!/usr/bin/env python3
"""chem_mix2.py -- is the baseline a GLOBAL optimum of the copy-remix orbit?

The remix O (per block, orthogonal) leaves error_1, error_2, E_gap and A
BIT-IDENTICAL and changes only

    lambda_h2 = 1/4 sum_(rho c) ( L'_c + |z'_c| )^2
    L'_c = ||O w[.,c]||_1 ,  z' = O (W + s)

Two objectives are compared:
  * TRUE   : with the L1 norm (what the verifier scores)
  * SURROG : with L'_c replaced by |s'_c| (the L1-free lower bound; it is
             attained only if O keeps every copy one-signed, i.e. only for
             permutations)

If the SURROG optimum is far below the baseline but the TRUE optimum is not,
the remix is dead: the L1 penalty of mixing copies eats the whole gain.
"""
from __future__ import annotations

import pathlib
import sys
import time

import numpy as np

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
sys.path.insert(0, str(ROOT / 'work/tools'))
import chem_mix as CM                                    # noqa: E402


def obj(md: CM.MixModel, O: np.ndarray, true: bool) -> float:
    """lambda_h2 for the remix O."""
    tot = 0.0
    for r in range(md.R):
        wp = np.einsum('bc,ck->bk', md.w[r], O[r], optimize=True)
        sp = wp.sum(axis=0)
        zp = O[r] @ md.W[r] + sp
        if true:
            Lp = np.abs(wp).sum(axis=0)
        else:
            Lp = np.abs(sp)
        tot += float(np.sum((np.abs(zp) + Lp) ** 2))
    return 0.25 * tot


def random_orth(R: int, C: int, rng) -> np.ndarray:
    O = np.empty((R, C, C))
    for r in range(R):
        A = rng.standard_normal((C, C))
        Q, Rm = np.linalg.qr(A)
        O[r] = Q * np.sign(np.diag(Rm))
    return O


def main() -> int:
    tree = pathlib.Path(sys.argv[1] if len(sys.argv) > 1
                        else 'work/trees/v154_gpw36/dfthcsos')
    secs = float(sys.argv[2]) if len(sys.argv) > 2 else 120.0
    md = CM.MixModel(tree)
    R, C = md.R, md.C
    rng = np.random.default_rng(12345)
    ident = np.tile(np.eye(C), (R, 1, 1))
    base_t = obj(md, ident, True)
    base_s = obj(md, ident, False)
    print(f'baseline  TRUE lambda_h2 = {base_t:.6f}   SURROG = {base_s:.6f}')

    # ---- random Haar search (true and surrogate) -------------------------
    t0 = time.time()
    best_t, best_s = base_t, base_s
    Ot, Os_ = ident.copy(), ident.copy()
    n = 0
    while time.time() - t0 < secs * 0.4:
        O = random_orth(R, C, rng)
        n += 1
        vt = obj(md, O, True)
        if vt < best_t:
            best_t, Ot = vt, O
        vs = obj(md, O, False)
        if vs < best_s:
            best_s, Os_ = vs, O
    print(f'random Haar {n} trials: TRUE best {best_t:.6f} '
          f'({100 * (best_t / base_t - 1):+.3f} %)  '
          f'SURROG best {best_s:.6f} ({100 * (best_s / base_s - 1):+.3f} %)')

    # ---- coordinate descent over 2-plane rotations, TRUE -----------------
    grid = np.linspace(-np.pi, np.pi, 129)
    O = ident.copy()
    for sweep in range(8):
        improved = False
        for r in range(R):
            wr = md.w[r]
            for i in range(C):
                for j in range(i + 1, C):
                    wi, wj = wr[:, i], wr[:, j]
                    ct, st = np.cos(grid), np.sin(grid)
                    Li = np.abs(ct[:, None] * wi[None, :]
                                - st[:, None] * wj[None, :]).sum(1)
                    Lj = np.abs(st[:, None] * wi[None, :]
                                + ct[:, None] * wj[None, :]).sum(1)
                    zi, zj = md.z[r, i], md.z[r, j]
                    f = ((np.abs(ct * zi - st * zj) + Li) ** 2
                         + (np.abs(st * zi + ct * zj) + Lj) ** 2)
                    k = int(np.argmin(f))
                    cur = ((abs(zi) + md.L[r, i]) ** 2
                           + (abs(zj) + md.L[r, j]) ** 2)
                    if f[k] < cur - 1e-12:
                        t = grid[k]
                        G = np.eye(C)
                        G[i, i] = G[j, j] = np.cos(t)
                        G[i, j] = -np.sin(t)
                        G[j, i] = np.sin(t)
                        O[r] = O[r] @ G
                        improved = True
        print(f'  2-plane sweep {sweep}: TRUE {obj(md, O, True):.6f} '
              f'[{time.time() - t0:.0f}s]')
        if not improved:
            break

    print(f'\nTRUE   best over all searches: {min(best_t, obj(md, O, True)):.6f}'
          f'   (baseline {base_t:.6f})')
    print(f'SURROG best (L1-free bound)   : {best_s:.6f}   (baseline {base_s:.6f})')
    print('\n=> the SURROG gain is the theoretical maximum the remix could buy;')
    print('   the TRUE gain is what the verifier would actually score.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
