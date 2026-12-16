#!/usr/bin/env python3
"""chem_h48_bilinear.py -- CORRECTED H48 product-count probe.

 chem_h48.py is BROKEN (RESEARCH_STATE line 2097): it enumerates only pairwise
 basis ANDs f_a & f_b and tests a SINGLE reduced image. Real loader products are
 general u & v with u,v arbitrary GF(2) combinations of the wired feature space F,
 whose image is a rank-1 combination  sum_{a,b} alpha_a beta_b M_{ab}  with
   M[a][b] = reduce_v(F, f_a & f_b).

 This tool searches for such rank-1 products greedily:
   - A starts as F; residual_i = reduce_v(A, delta_i).
   - For a random beta (subset of F basis), N[a] = XOR_{b in beta} M[a][b],
     which is LINEAR in alpha. Solve  sum_a alpha_a N[a] = residual  over GF(2)
     (Gaussian elimination on 1219-bit ints) -> a product whose image is exactly
     that residual. Add it to A, recompute residuals, repeat.

 Control: on a static loader with a known published plan (k=2, ~131 products)
 the correct model must report <= ~131; a wildly lower number means the model is
 over-permissive (e.g. arbitrary u,v in F are not all available as CCX inputs)
 and must be constrained before the number is cited.

 Usage: chem_h48_bilinear.py <tree> <feature-batch> <target-batch> ... [--tries N]
"""
from __future__ import annotations

import pathlib
import random
import sys
import time

import numpy as np

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
sys.path.insert(0, str(ROOT / 'work/toolchain/kickmix'))
sys.path.insert(0, str(ROOT / 'work/tools'))
import chem_extract as CE                                  # noqa: E402
from chem_h48 import add_to, reduce_v, feature_space, deltas, NV  # noqa: E402


def lin_solve(vectors, target):
    """Return bitmask alpha with XOR_{a:alpha_a=1} vectors[a] == target, or None.

    Gaussian elimination over GF(2); vectors are NV-bit Python ints.
    """
    piv = {}  # leading bit -> (reduced_vector, combo_mask)
    for idx, v in enumerate(vectors):
        v = int(v)
        combo = 1 << idx
        while v:
            b = v.bit_length() - 1
            row = piv.get(b)
            if row is None:
                piv[b] = (v, combo)
                break
            pv, pc = row
            v ^= pv
            combo ^= pc
    v = int(target)
    combo = 0
    while v:
        b = v.bit_length() - 1
        row = piv.get(b)
        if row is None:
            return None
        pv, pc = row
        v ^= pv
        combo ^= pc
    return combo


def find_rank1(target, A, M, tries, rng):
    """Find (alpha, beta) with image = target (mod A), or None.

    M[a] = list of reduced pairwise images M[a][b] (NV-bit ints), a,b in 0..n-1.
    For random beta, N[a] = XOR_{b in beta} M[a][b]; solve N.alpha = target.
    """
    n = len(M)
    for _ in range(tries):
        beta = rng.getrandbits(n)
        if beta == 0:
            continue
        N = []
        for a in range(n):
            v = 0
            bb = beta
            while bb:
                low = bb & -bb
                b = low.bit_length() - 1
                v ^= M[a][b]
                bb ^= low
            N.append(v)
        alpha = lin_solve(N, target)
        if alpha is not None:
            return alpha, beta
    return None


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    tries = 400
    for a in sys.argv[1:]:
        if a.startswith('--tries='):
            tries = int(a.split('=')[1])
    tree = args[0]
    fk = int(args[1])
    targets = [int(x) for x in args[2:]] or [fk]
    states = CE.chain_states(pathlib.Path(tree) / 'submission.npz')

    t0 = time.time()
    feats, nand = feature_space(tree, fk, states)
    Fp = {}
    for f in feats:
        add_to(Fp, f)
    basis = list(Fp.values())
    n = len(basis)
    print(f'[feature k={fk}] {nand} ANDs, |F| = {n}', flush=True)

    # Reduced pairwise images M[a][b] = reduce_v(F, f_a & f_b).
    M = []
    for fa in basis:
        row = []
        for fb in basis:
            p = fa & fb
            row.append(reduce_v(Fp, p) if p else 0)
        M.append(row)
    print(f'[images] {n}x{n} pairwise images built [{time.time()-t0:.0f}s]', flush=True)

    rng = random.Random(0xC0111E)
    for tk in targets:
        D = deltas(tree, tk)
        A = dict(Fp)
        cur = [reduce_v(A, d) for d in D]
        chosen = []
        while any(cur) and len(chosen) < 400:
            # target = the largest remaining reduced residual (bit-length proxy)
            nz = [r for r in cur if r]
            target = max(nz, key=lambda r: r.bit_length())
            sol = find_rank1(target, A, M, tries, rng)
            if sol is None:
                break
            alpha, beta = sol
            # verify image(alpha,beta) == target mod A
            img = 0
            aa = alpha
            while aa:
                la = aa & -aa
                a = la.bit_length() - 1
                bb = beta
                while bb:
                    lb = bb & -bb
                    b = lb.bit_length() - 1
                    img ^= M[a][b]
                    bb ^= lb
                aa ^= la
            assert reduce_v(A, img) == target, 'rank-1 image mismatch'
            chosen.append((alpha, beta))
            add_to(A, target)
            cur = [reduce_v(A, d) for d in D]
            if len(chosen) % 10 == 0 or not any(cur):
                print(f'  k={tk}: {len(chosen):3d} products, '
                      f'{sum(1 for r in cur if r)}/35 uncovered '
                      f'[{time.time()-t0:.0f}s]', flush=True)
        print(f'RESULT k={tk}: {len(chosen)} products, '
              f'{sum(1 for r in cur if r)}/35 uncovered, '
              f'est loader cost = {nand} + {len(chosen)} = {nand+len(chosen)}',
              flush=True)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
