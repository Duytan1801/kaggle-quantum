#!/usr/bin/env python3
"""chem_rank2.py -- how many PRODUCTS does the wired scheme need?  (exact model)

The wired scheme writes each output as

    D_i = R_i XOR (XOR of products),   R_i in F, product = u AND v, u,v in F.

Take a BASIS  f_1..f_m  of F (m = 99 for the wired batches) and expand

    D_i - R_i  =  sum_{a<=b} M_ab (f_a AND f_b).

A product u AND v with u = sum_a alpha_a f_a and v = sum_b beta_b f_b equals
sum_ab alpha_a beta_b (f_a AND f_b), i.e. the OUTER PRODUCT alpha beta^T.  So

    *** the number of products needed for D_i is the GF(2) RANK of M_i ***

(one rank-1 term per product).  This tool computes it.

The catch: the 4950 pairwise ANDs are linearly dependent (their span has
dimension 1118 modulo F), so the coefficient matrix M is not unique -- it is
determined only up to the kernel of the map
    phi: GF(2)^(m(m+1)/2) -> V/F,   e_{ab} |-> (f_a AND f_b) mod F.
Minimising the rank over that kernel coset is a genuine search (this is the
"planting search" of H48); this tool reports
  * the rank of the canonical (lexicographic) representative, and
  * the rank of the best representative found by random kernel sampling
    (a lower bound on what a search can reach, and an upper bound on the
    product count).

Calibration: goodpjw2008's SOLVED wired batches have real product counts
nP = 132,130,131,131,123,130,130,127,124,124 (k = 2,3,4,6,8,9,10,12,13,14),
so the method must return ranks in that ballpark for k = 2.

Usage: chem_rank2.py <tree-dir> <feature-batch> <target-batch> [--perturb] [--samples N]
"""
from __future__ import annotations

import pathlib
import sys
import time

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


def gf2_rank(rows):
    """GF(2) rank of a list of ints (each int = a row of bits)."""
    piv = {}
    r = 0
    for v in rows:
        v = int(v)
        while v:
            b = v.bit_length() - 1
            row = piv.get(b)
            if row is None:
                piv[b] = v
                r += 1
                break
            v ^= row
    return r


def main() -> int:
    tree = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / 'work/trees/v153/dfthcsos')
    args = [a for a in sys.argv[2:]]
    perturb = '--perturb' in args
    samples = 64
    for a in args:
        if a.startswith('--samples='):
            samples = int(a.split('=')[1])
    args = [a for a in args if not a.startswith('--')]
    fk = int(args[0])
    targets = [int(a) for a in args[1:]]
    states = CE.chain_states(tree / 'submission.npz')

    feats, nand = feature_space(tree, fk, states)
    Fp = {}
    for f in feats:
        add_to(Fp, f)
    basis = list(Fp.values())
    m = len(basis)
    print(f'[feature space = batch {fk}] {nand} ANDs, |F| = {m}', flush=True)

    # ---- the map phi: pairs -> V/F ------------------------------------------
    pairs = []
    for a in range(m):
        for b in range(a, m):
            pairs.append((a, b, basis[a] & basis[b]))
    print(f'[pairs] {len(pairs)} pairwise ANDs', flush=True)

    # Build the span of the pair images modulo F, keeping the coefficient
    # vector of each pivot, so that any target in the span can be solved.
    piv_val = {}      # leading bit -> value
    piv_coef = {}     # leading bit -> coefficient vector over pairs
    for idx, (a, b, p) in enumerate(pairs):
        v = reduce_v(Fp, p)
        c = 1 << idx
        while v:
            lb = v.bit_length() - 1
            if lb in piv_val:
                v ^= piv_val[lb]
                c ^= piv_coef[lb]
            else:
                piv_val[lb] = v
                piv_coef[lb] = c
                break
    dim_pf = len(piv_val)
    print(f'[phi] image dimension modulo F: {dim_pf}', flush=True)

    # kernel basis of phi (pairs that reduce to zero)
    kernel = []
    for idx, (a, b, p) in enumerate(pairs):
        v = reduce_v(Fp, p)
        c = 1 << idx
        while v:
            lb = v.bit_length() - 1
            if lb in piv_val:
                v ^= piv_val[lb]
                c ^= piv_coef[lb]
            else:
                break
        if v == 0:
            kernel.append(c)
    print(f'[phi] kernel dimension: {len(kernel)}', flush=True)

    def solve_coeff(target):
        """coefficient vector over pairs for target mod F, or None."""
        v = reduce_v(Fp, target)
        c = 0
        while v:
            lb = v.bit_length() - 1
            if lb not in piv_val:
                return None
            v ^= piv_val[lb]
            c ^= piv_coef[lb]
        return c

    def matrix_rank(coef):
        """GF(2) rank of the m x m matrix given by the pair coefficients."""
        rows = [0] * m
        idx = 0
        for a in range(m):
            for b in range(a, m):
                if (coef >> idx) & 1:
                    rows[a] |= 1 << b
                    if a != b:
                        rows[b] |= 1 << a
                idx += 1
        return gf2_rank(rows)

    AMP = amplitudes(tree / 'submission.npz')
    dead = AMP < 1e-9

    for tk in targets:
        D = delta_matrix(tree, tk)
        if perturb:
            Z = annihilator(product_rows(feats))
            if tk + 1 < NB:
                fa, _ = feature_space(tree, tk + 1, states)
                Za = annihilator(product_rows(fa))
            else:
                Za = []
            for j in range(NCOL):
                S = [a for a in range(NV) if dead[a, 5 * tk + j]]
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
                        rhs.append(parity(z, delta_of(tree, tk + 1, j, i)))
                    ok, sol = solve_gf2(rows, rhs, len(S))
                    if ok:
                        d = 0
                        for idx, a in enumerate(S):
                            if (sol >> idx) & 1:
                                d |= 1 << a
                        D[5 * j + i] ^= d
            print(f'[target k={tk}] chain-consistent dead-word perturbation applied', flush=True)

        tot_canon, tot_best, nout = 0, 0, 0
        t0 = time.time()
        rng = np.random.default_rng(12345)
        for j in range(NCOL):
            for i in range(7):
                c = solve_coeff(D[5 * j + i])
                if c is None:
                    nout += 1
                    continue
                rc = matrix_rank(c)
                tot_canon += rc
                best = rc
                for _ in range(samples):
                    z = 0
                    for kk in kernel:
                        if rng.integers(0, 2):
                            z ^= kk
                    rb = matrix_rank(c ^ z)
                    if rb < best:
                        best = rb
                tot_best += best
        print(f'\n=== target k={tk}: {nout}/35 outside the product space')
        print(f'    canonical representative rank sum : {tot_canon} '
              f'(loader {nand + tot_canon})')
        print(f'    best of {samples} random kernel reps: {tot_best} '
              f'(loader {nand + tot_best})   [{time.time() - t0:.0f}s]')
        print(f'    goodpjw2008 real nP for solved wired batches: 123..132')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
