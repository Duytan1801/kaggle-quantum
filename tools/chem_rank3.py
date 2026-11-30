#!/usr/bin/env python3
"""chem_rank3.py -- chem_rank2.py with a CORRECT GF(2) quotient reduction.

Why this file exists
--------------------
`chem_rank2.py` (and `chem_pcount.py`) reduce vectors modulo the feature
space F with a "highest-bit-first" elimination that STOPS as soon as the
leading bit is not a pivot bit.  That leaves lower pivot bits in the
remainder, so `reduce_v` is not a linear quotient map:

    [reduce_v] pair residuals still carrying an F pivot bit: 409/4950
    [phi] INDEPENDENT GF(2) rank of pair residuals = 1185
           (but dim(V/F) = 1219 - 99 = 1120)   <-- impossible

Consequences measured on work/trees/v153/dfthcsos:

    chem_rank2.py ... 2 2        -> "30/35 outside the product space"
    chem_rank2.py ... 2 11       -> "35/35 outside the product space"

for batch k=2, which goodpjw2008 already SOLVED with nP = 132.  The tool
therefore fails its own calibration and cannot answer the H48 question.

This file does the same thing with a REDUCED (RREF) basis of F, so the
quotient map is exact:

  * `rref(piv)`      -- back-substitute so every pivot row has 0 in every
                        other pivot position;
  * `reduce_v(piv,v)`-- clear every pivot bit, highest first; the result is
                        the unique representative of v + span(F).

Everything else (feature space, product image, coefficient solve, bilinear
rank, kernel resampling, chain-consistent dead-word perturbation) is the
chem_rank2.py algorithm.

Usage: chem_rank3.py <tree-dir> <feature-batch> <target-batch> [...] [--perturb]
                      [--samples=N]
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
    """Insert v into an echelon basis keyed by leading bit.  Returns True if new."""
    v = int(v)
    while v:
        b = v.bit_length() - 1
        row = piv.get(b)
        if row is None:
            piv[b] = v
            return True
        v ^= row
    return False


def rref(piv):
    """Back-substitute a leading-bit echelon basis into reduced row echelon form.

    After this, every pivot row has a 0 in every pivot position other than its
    own, so eliminating pivot bits one at a time never re-introduces another
    pivot bit and the reduction is a genuine linear quotient map.
    """
    for b in sorted(piv):                      # ascending leading bit
        row = piv[b]
        for c in sorted(piv):                  # clear OTHER pivot bits
            if c != b and (row >> c) & 1:
                row ^= piv[c]
        piv[b] = row
    return piv


def reduce_v(piv, v):
    """Unique representative of v modulo the span of the (RREF) rows of piv."""
    v = int(v)
    for b in sorted(piv, reverse=True):
        if (v >> b) & 1:
            v ^= piv[b]
    return v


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


def annihilator_rref(rows, nv=NV):
    """Left null space of {rows}: {z : <z,w> = 0 for all w in rows}.

    `chem_zmatch.annihilator` (used by chem_plant2.py and chem_rank2.py) has a
    back-substitution bug: it adds e_p to z while iterating pivots in DESCENDING
    order, but e_p also changes <piv_col[q], z> for q < p whenever the
    echelon row piv_col[p] carries a bit at another pivot position q.  The
    orthogonality already established for the larger pivots is therefore
    destroyed.  Measured on the k=11 target: 725/4950 pair products were NOT
    orthogonal to the "annihilator" that routine returned.

    This version first puts the row space in REDUCED row echelon form (so each
    pivot row has a 0 in every other pivot position) and then back-substitutes;
    the result is exactly orthogonal to every row.
    """
    piv = {}
    for r in rows:
        v = int(r)
        while v:
            b = v.bit_length() - 1
            row = piv.get(b)
            if row is None:
                piv[b] = v
                break
            v ^= row
    for b in sorted(piv):                      # ascending leading bit
        row = piv[b]
        for c in sorted(piv):
            if c != b and (row >> c) & 1:
                row ^= piv[c]
        piv[b] = row
    pivots = sorted(piv)
    used = set(pivots)
    free = [c for c in range(nv) if c not in used]
    basis = []
    for fc in free:
        z = 1 << fc
        for p in reversed(pivots):
            if bin(piv[p] & z).count('1') & 1:
                z ^= 1 << p
        basis.append(z)
    return basis


def solve_gf2_fixed(rows, rhs, ncols):
    """Solve rows . x = rhs over GF(2).  Returns (solvable, solution bitmask).

    `chem_plant2.solve_gf2` / `chem_zmatch.solve_gf2` have a broken
    back-substitution: they iterate the pivots in DESCENDING order and compute
    the free-variable contribution from bits ABOVE the pivot bit, which are
    always zero in the reduced row.  The returned solution therefore does not
    satisfy the system (measured: 1-2 residual violations per solved system
    on the k=11 target).

    Correct order: piv[c] has leading bit c, so the equation is
        x_c + sum_{c2 < c, v_{c2}=1} x_{c2} = val,
    and x_c depends only on variables with SMALLER index -> iterate ASCENDING
    and read the contribution from the bits BELOW the pivot.  The result is
    verified against the original system before it is returned.
    """
    piv = {}
    for r, b in zip(rows, rhs):
        v, val = int(r), b
        while v:
            c = v.bit_length() - 1
            pr = piv.get(c)
            if pr is None:
                piv[c] = (v, val)
                break
            v ^= pr[0]
            val ^= pr[1]
        else:
            if val:
                return False, None
    sol = 0
    for c in sorted(piv):                       # ASCENDING
        v, val = piv[c]
        extra = 0
        for c2 in range(c):                     # bits BELOW the pivot
            if (v >> c2) & 1 and (sol >> c2) & 1:
                extra ^= 1
        if val ^ extra:
            sol |= 1 << c
    for r, b in zip(rows, rhs):                 # self-check
        if (bin(int(r) & sol).count('1') & 1) != b:
            return False, None
    return True, sol


def P_annihilator(tree, k, states):
    """Annihilator (2-dim) of the REALISABLE space P_k = span(F_k + products).

    P_k is the set of functions a wired plan can produce: an F-part plus a sum
    of products u AND v with u,v in F_k.  Its annihilator is the 2-dimensional
    space that characterises "realisable by this loader".

    NOTE: `annihilator(product_rows(feats))` (what chem_plant2.py uses) is the
    annihilator of the RAW product span R_k, which is a DIFFERENT codim-2
    space (F_k is not contained in R_k), so membership in R_k does NOT imply
    membership in P_k.  Measured on the k=11 target: 28/35 chain-corrected
    targets are in R_11 but outside P_11.
    """
    feats, _ = feature_space(tree, k, states)
    Fp = {}
    for f in feats:
        add_to(Fp, f)
    rref(Fp)
    basis = list(Fp.values())
    res = [reduce_v(Fp, basis[a] & basis[b])
           for a in range(len(basis)) for b in range(a, len(basis))]
    rows = list(Fp.values()) + res
    Z = annihilator_rref(rows)
    # self-check: the annihilator must be orthogonal to every row
    bad = sum(1 for r in rows if any(bin(r & z).count('1') & 1 for z in Z))
    if bad:
        print(f'[warn] P-annihilator for batch {k} is not orthogonal to '
              f'{bad}/{len(rows)} rows', flush=True)
    return Z, len(Fp), len(Z)


def main() -> int:
    tree = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / 'work/trees/v153/dfthcsos')
    args = list(sys.argv[2:])
    perturb = '--perturb' in args
    verbose = '--verbose' in args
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
    rref(Fp)
    basis = list(Fp.values())
    m = len(basis)
    print(f'[feature space = batch {fk}] {nand} ANDs, |F| = {m}, dim(V/F) = {NV - m}',
          flush=True)

    pairs = []
    for a in range(m):
        for b in range(a, m):
            pairs.append((a, b, basis[a] & basis[b]))
    print(f'[pairs] {len(pairs)} pairwise ANDs', flush=True)

    # ---- image of phi: pairs -> V/F ----------------------------------------
    piv_val = {}      # leading bit -> value
    piv_coef = {}     # leading bit -> coefficient vector over pairs
    for idx, (a, b, p) in enumerate(pairs):
        v = reduce_v(Fp, p)
        c = 1 << idx
        while v:
            lb = v.bit_length() - 1
            row = piv_val.get(lb)
            if row is None:
                piv_val[lb] = v
                piv_coef[lb] = c
                break
            v ^= row
            c ^= piv_coef[lb]
    rref(piv_val)
    # rref changes the rows; the coefficient vectors must follow.  Rebuild them.
    piv_val = {}
    piv_coef = {}
    for idx, (a, b, p) in enumerate(pairs):
        v = reduce_v(Fp, p)
        c = 1 << idx
        while v:
            lb = v.bit_length() - 1
            row = piv_val.get(lb)
            if row is None:
                piv_val[lb] = v
                piv_coef[lb] = c
                break
            v ^= row
            c ^= piv_coef[lb]
    dim_pf = len(piv_val)
    print(f'[phi] image dimension modulo F: {dim_pf} '
          f'(must be <= dim(V/F) = {NV - m})', flush=True)

    # kernel basis of phi (pairs whose image vanishes), as coefficient vectors
    kernel = []
    for idx, (a, b, p) in enumerate(pairs):
        v = reduce_v(Fp, p)
        c = 1 << idx
        while v:
            lb = v.bit_length() - 1
            row = piv_val.get(lb)
            if row is None:
                break
            v ^= row
            c ^= piv_coef[lb]
        if v == 0:
            kernel.append(c)
    kdim = gf2_rank(kernel)
    print(f'[phi] kernel: {len(kernel)} vectors, rank {kdim} '
          f'(expected {len(pairs) - dim_pf})', flush=True)

    def solve_coeff(target):
        v = reduce_v(Fp, target)
        c = 0
        while v:
            lb = v.bit_length() - 1
            if lb not in piv_val:
                return None
            v ^= piv_val[lb]
            c ^= piv_coef[lb]
        return c

    def matrix_rows(coef):
        """The m x m symmetric coordinate matrix of one output, as bit rows."""
        rows = [0] * m
        idx = 0
        for a in range(m):
            for b in range(a, m):
                if (coef >> idx) & 1:
                    rows[a] |= 1 << b
                    if a != b:
                        rows[b] |= 1 << a
                idx += 1
        return rows

    def matrix_rank(coef):
        return gf2_rank(matrix_rows(coef))

    def joint_rank(coefs):
        """Rank of the STACKED 35m x m matrix.

        A wired plan computes a set of products {u_t AND v_t} and each output
        uses a subset of them, so the joint coordinate matrix is
            sum_t (usage_t (x) alpha_t) beta_t^T,
        a sum of |T| rank-1 terms.  Hence the number of products is at least
        the rank of the stacked matrix -- and a decomposition of the stack is
        exactly a shared-product plan.
        """
        rows = []
        for c in coefs:
            rows.extend(matrix_rows(c))
        return gf2_rank(rows)

    AMP = amplitudes(tree / 'submission.npz')
    dead = AMP < 1e-9

    for tk in targets:
        D = delta_matrix(tree, tk)
        if perturb:
            Z, nf, zdim = P_annihilator(tree, fk, states)
            if tk + 1 < NB:
                Za, naf, zadim = P_annihilator(tree, tk + 1, states)
            else:
                Za, naf, zadim = [], 0, 0
            print(f'[target k={tk}] P-annihilator dims: target {zdim}, '
                  f'absorber {zadim} (features {nf} / {naf})', flush=True)
            nsolv = 0
            for j in range(NCOL):
                S = [a for a in range(NV) if dead[a, 5 * tk + j]]
                print(f'  col {j}: |dead set S| = {len(S)}', flush=True)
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
                        # RESEARCH_STATE (2026-11-28 wake, "Chain constraint,
                        # corrected"): the absorber loader k+1 must apply
                        # D_{k+1} + delta; since a solved wired batch already has
                        # D_{k+1} in P_{k+1}, the condition is simply
                        # delta in P_{k+1}, i.e. <z, delta> = 0 -- NOT
                        # <z, D_{k+1} + delta> = 0 (which is what
                        # chem_rank2.py / chem_plant2.py actually compute).
                        rhs.append(0)
                    ok, sol = solve_gf2_fixed(rows, rhs, len(S))
                    if ok:
                        d = 0
                        for idx, a in enumerate(S):
                            if (sol >> idx) & 1:
                                d |= 1 << a
                        D[5 * j + i] ^= d
                        nsolv += 1
                        if verbose:
                            resid = sum(1 for z in Z
                                        if parity(z, D[5 * j + i]))
                            inside = solve_coeff(D[5 * j + i]) is not None
                            print(f'    (j={j}, i={i}) solved; target-residual '
                                  f'violations {resid}; inside image {inside}',
                                  flush=True)
            print(f'[target k={tk}] chain-consistent dead-word perturbation: '
                  f'{nsolv}/35 solvable', flush=True)

        tot_canon, tot_best, nout = 0, 0, 0
        coefs = []
        t0 = time.time()
        rng = np.random.default_rng(12345)
        for j in range(NCOL):
            for i in range(7):
                c = solve_coeff(D[5 * j + i])
                if c is None:
                    nout += 1
                    coefs.append(None)
                    continue
                coefs.append(c)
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
        live = [c for c in coefs if c is not None]
        jcanon = joint_rank(live)
        # joint rank under the same random kernel resampling
        jbest = jcanon
        for _ in range(samples):
            z = 0
            for kk in kernel:
                if rng.integers(0, 2):
                    z ^= kk
            jbest = min(jbest, joint_rank([c ^ z for c in live]))
        print(f'\n=== target k={tk}: {nout}/35 outside the product space')
        print(f'    per-output rank sum, canonical     : {tot_canon} '
              f'(loader {nand + tot_canon})')
        print(f'    per-output rank sum, best of {samples}: {tot_best} '
              f'(loader {nand + tot_best})')
        print(f'    JOINT (shared-product) rank, canonical: {jcanon} '
              f'(loader {nand + jcanon})')
        print(f'    JOINT rank, best of {samples} kernel reps: {jbest} '
              f'(loader {nand + jbest})   [{time.time() - t0:.0f}s]')
        print(f'    goodpjw2008 real nP for solved wired batches: 123..132')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
