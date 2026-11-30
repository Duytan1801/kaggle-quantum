#!/usr/bin/env python3
"""chem_cover2.py -- the decisive H48 measurement: how many PRODUCTS does the
wired scheme need for a (possibly dead-word-adjusted) target?

Correct cost model (the earlier greedy tools were wrong).  A wired loader writes

    D_i = R_i  XOR  (XOR of the products assigned to output i)

with R_i in F (free, the linear rest) and every product a single CCX
u AND v, u,v in F.  Since AND is bilinear, a product contributes one VECTOR
to the quotient V/F: its IMAGE  p = (u AND v) mod F.  The plan is legal iff
every residual  r_i = D_i mod F  lies in the span of the chosen product
images, and the Toffoli count is the number of products chosen.

So the exact question is a linear-algebra + pool question:
  * W  = span{ r_i }            (the space the products must cover),
  * POOL = { (u AND v) mod F }   (the images a single product can have),
  * nP = the smallest number of POOL vectors that span all 35 residuals.

For the wired batches goodpjw2008 ships, nP = 123..132 -- that is the
calibration: this tool must reproduce ~130 for batch 2 (control) and report
the number for the group-start batches.

For a group-start batch the target is first adjusted by the dead-word
perturbation delta (chem_zfree.py): delta is supported on the addresses where
the column's amplitude is dead, so the loaded word value there is irrelevant;
delta must additionally keep the downstream chain exact, which is why the
absorber (k+1) applies D_{k+1} + delta.

Usage:
    chem_cover2.py <tree-dir> <batch> [<feature-batch>] [--perturb]
    chem_cover2.py work/trees/v153/dfthcsos 2            # control
    chem_cover2.py work/trees/v153/dfthcsos 11 2 --perturb
"""
from __future__ import annotations

import pathlib
import sys
import time
from collections import Counter

import numpy as np

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
sys.path.insert(0, str(ROOT / 'work/toolchain/kickmix'))
sys.path.insert(0, str(ROOT / 'work/tools'))
import chem_extract as CE                                  # noqa: E402

sys.path.insert(0, str(ROOT / 'work/tools'))
from chem_zmatch import (annihilator, amplitudes, delta_of, feature_space,  # noqa: E402
                         parity, product_rows)
from chem_plant2 import solve_gf2                           # noqa: E402

NV = 1219
NADDR = 11
ALL = CE.ALL
ADDR = CE.ADDR
LOW = ADDR & 15
QUADS = [(0, 1), (0, 2), (1, 2), (0, 3), (1, 3)]
NB, NCOL = 15, 5


def add_to(piv, v):
    v = int(v)
    while v:
        b = v.bit_length() - 1
        row = piv.get(b)
        if row is None:
            piv[b] = v
            return True
        v ^= row
    return False


def reduce_v(piv, v):
    v = int(v)
    while v:
        b = v.bit_length() - 1
        row = piv.get(b)
        if row is None:
            return v
        v ^= row
    return 0


def delta_matrix(tree, k):
    z = np.load(pathlib.Path(tree) / 'submission.npz')
    W = np.asarray(z['angle_words'])
    out = []
    for j in range(NCOL):
        col = 5 * k + j
        for i in range(7):
            bit = ((W[:, col] >> i) & 1).astype(bool)
            prev = np.zeros(NV, bool) if k == 0 else ((W[:, col - 5] >> i) & 1).astype(bool)
            out.append(CE.fun(bit ^ prev))
    return out


def main() -> int:
    tree = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / 'work/trees/v153/dfthcsos')
    args = [a for a in sys.argv[2:]]
    perturb = '--perturb' in args
    args = [a for a in args if not a.startswith('--')]
    bk = int(args[0])
    fk = int(args[1]) if len(args) > 1 else bk
    states = CE.chain_states(tree / 'submission.npz')

    feats, nand = feature_space(tree, fk, states)
    Fp = {}
    for f in feats:
        add_to(Fp, f)
    basis = list(Fp.values())
    print(f'[feature space = batch {fk}] {nand} ANDs, |F| = {len(Fp)}', flush=True)

    D = delta_matrix(tree, bk)

    # --- optional dead-word perturbation ------------------------------------
    if perturb:
        AMP = amplitudes(tree / 'submission.npz')
        dead = AMP < 1e-9
        Z = annihilator(product_rows(feats))
        # absorber = batch bk+1 must be able to implement D + delta too
        if bk + 1 < NB:
            fa, _ = feature_space(tree, bk + 1, states)
            Za = annihilator(product_rows(fa))
        else:
            Za = []
        for j in range(NCOL):
            S = [a for a in range(NV) if dead[a, 5 * bk + j]]
            for i in range(7):
                rows, rhs = [], []
                for z in Z:
                    r = 0
                    for idx, a in enumerate(S):
                        if parity(z, 1 << a):
                            r |= 1 << idx
                    rows.append(r)
                    rhs.append(parity(z, D[5 * j + i]))
                for z in Za:
                    r = 0
                    for idx, a in enumerate(S):
                        if parity(z, 1 << a):
                            r |= 1 << idx
                    rows.append(r)
                    rhs.append(parity(z, delta_of(tree, bk + 1, j, i)))
                ok, sol = solve_gf2(rows, rhs, len(S))
                if ok:
                    d = 0
                    for idx, a in enumerate(S):
                        if (sol >> idx) & 1:
                            d |= 1 << a
                    D[5 * j + i] ^= d
        print('[perturbation] applied (chain-consistent dead-word perturbation)', flush=True)

    # --- residuals and their span -------------------------------------------
    res = [reduce_v(Fp, d) for d in D]
    Wp = {}
    for r in res:
        if r:
            add_to(Wp, r)
    print(f'[target k={bk}] {sum(1 for r in res if r)}/35 residuals outside F, '
          f'dim W = {len(Wp)}', flush=True)

    # --- the product pool ----------------------------------------------------
    t0 = time.time()
    pool = []
    seen = set()
    for a in range(len(basis)):
        fa = basis[a]
        for b in range(a, len(basis)):
            p = fa & basis[b]
            if p:
                img = reduce_v(Fp, p)
                if img and img not in seen:
                    seen.add(img)
                    pool.append(img)
    print(f'[pool] {len(pool)} distinct product images  [{time.time() - t0:.0f}s]', flush=True)

    inW = [p for p in pool if reduce_v(Wp, p) == 0]
    print(f'[pool] images lying in W: {len(inW)}', flush=True)
    if not inW:
        print('    -> NO product image lies in W: the wired scheme cannot cover this '
              'target with this feature space (algebraically impossible).')
        return 0

    # --- greedy: grow the span of chosen images until all residuals are covered
    A = {}
    chosen = []
    cur = list(res)
    img_index = {}
    for p in inW:
        img_index.setdefault(p, 0)
    while True:
        uncovered = [r for r in cur if r]
        if not uncovered:
            break
        cnt = Counter(cur)
        best = None
        for p in inW:
            if reduce_v(A, p) == 0:
                continue                      # already in the span
            gain = cnt.get(p, 0)
            # tie-break: a product that reduces the most residuals directly
            if best is None or gain > best[0]:
                best = (gain, p)
        if best is None:
            break
        _, p = best
        chosen.append(p)
        add_to(A, p)
        cur = [reduce_v(A, d) for d in D]
        if len(chosen) % 10 == 0:
            print(f'    {len(chosen):4d} products, {sum(1 for r in cur if r)}/35 uncovered '
                  f'[{time.time() - t0:.0f}s]', flush=True)
    print(f'  RESULT k={bk}: {len(chosen)} products, '
          f'{sum(1 for r in cur if r)}/35 uncovered, '
          f'loader cost = {nand} + {len(chosen)} = {nand + len(chosen)}', flush=True)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
