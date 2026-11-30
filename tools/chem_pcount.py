#!/usr/bin/env python3
"""chem_pcount.py -- RELAXED product count for a batch in the wired scheme.

This is the cheap upper bound on the number of products a wired-style plan
needs, computed with linear algebra only (no schedule search):

  * F  = the feature space of a wired batch (99 basis functions).
  * P  = span(F + {f_a AND f_b}) -- the functions the scheme can realise.
  * A target D (already corrected by the dead-word perturbation delta) is
    realised as  D = XOR_t (u_t AND v_t) XOR R,  R in F.  Since AND is
    bilinear, the coordinates of D mod F form a matrix whose BILINEAR RANK is
    the number of products needed.  A greedy over the 4950 pairwise ANDs of
    the F basis gives an explicit (relaxed) product list whose images span all
    the residuals; its length is an upper bound on the bilinear rank and hence
    on the Toffoli count of a real plan (the real plan must additionally obey
    the ancilla schedule, so it needs >= this many).

Calibration: the same procedure is run on a batch goodpjw2008 already solved
(k = 2,3,4,6,8,9,10,12,13,14 with real nP = 123..132).  The gap between the
relaxed count and the real nP is the schedule tax; the same tax applies to the
group-start batches.

Usage: chem_pcount.py <tree-dir> <feature-batch> <target-batch> [...]
"""
from __future__ import annotations

import pathlib
import sys
from collections import Counter

import numpy as np

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
sys.path.insert(0, str(ROOT / 'work/toolchain/kickmix'))
sys.path.insert(0, str(ROOT / 'work/tools'))
import chem_extract as CE                                  # noqa: E402

sys.path.insert(0, str(ROOT / 'work/tools'))
from chem_zmatch import (annihilator, amplitudes, delta_of, feature_space,  # noqa: E402
                         parity, product_rows)
from chem_zfree import solve_gf2                           # noqa: E402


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


def corrections(tree, gk, Z, dead, states):
    """delta for every (column, bit) of batch gk: makes D+delta inside P."""
    out = {}
    for j in range(5):
        S = [a for a in range(1219) if dead[a, 5 * gk + j]]
        for i in range(7):
            D = delta_of(tree, gk, j, i)
            rows, rhs = [], []
            for z in Z:
                r = 0
                for idx, a in enumerate(S):
                    if parity(z, 1 << a):
                        r |= 1 << idx
                rows.append(r)
                rhs.append(parity(z, D))
            ok, sol = solve_gf2(rows, rhs, len(S))
            delta = 0
            if ok:
                for idx, a in enumerate(S):
                    if (sol >> idx) & 1:
                        delta |= 1 << a
            out[(j, i)] = (delta, ok)
    return out


def main() -> int:
    tree = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / 'work/trees/v153/dfthcsos')
    fk = int(sys.argv[2])
    targets = [int(a) for a in sys.argv[3:]] or [11]
    states = CE.chain_states(tree / 'submission.npz')
    feats, nand = feature_space(tree, fk, states)
    Fp = {}
    for f in feats:
        add_to(Fp, f)
    basis = list(Fp.values())
    Pp = {}
    for r in product_rows(feats):
        add_to(Pp, r)
    Z = annihilator(list(Pp.values()))
    print(f'[feature k={fk}] {nand} ANDs, |F| = {len(Fp)}, dim P = {len(Pp)}, '
          f'complement dim {len(Z)}', flush=True)

    # candidate products: pairwise ANDs of the F basis
    cands = []
    seen = set()
    for a in range(len(basis)):
        fa = basis[a]
        for b in range(a, len(basis)):
            p = fa & basis[b]
            if p and p not in seen:
                seen.add(p)
                cands.append(p)
    print(f'[products] {len(cands)} distinct pairwise ANDs of the F basis', flush=True)
    img = [reduce_v(Fp, p) for p in cands]

    AMP = amplitudes(tree / 'submission.npz')
    dead = AMP < 1e-9

    for tk in targets:
        corr = corrections(tree, tk, Z, dead, states)
        nbad = sum(1 for (_, ok) in corr.values() if not ok)
        # residuals of the corrected targets
        res = []
        for j in range(5):
            for i in range(7):
                delta, ok = corr[(j, i)]
                D = delta_of(tree, tk, j, i)
                Dc = D ^ delta
                r = reduce_v(Fp, Dc)
                res.append(r)
        # is every corrected target inside P?
        outside = sum(1 for r in res if reduce_v(Pp, r) != 0)
        Wp = {}
        for r in res:
            if r:
                add_to(Wp, r)
        # greedy: choose candidate images that span Wp
        inW = [(idx, im) for idx, im in enumerate(img) if im and reduce_v(Wp, im) == 0]
        chosen = []
        A = {}
        cur = list(res)
        while any(cur):
            # pick the image that eliminates the most residuals
            cnt = Counter()
            for im in inW:
                key = im
                cnt[key] += sum(1 for r in cur if r == key)
            if not cnt:
                break
            best_im, _ = cnt.most_common(1)[0]
            idx = next(i for i, im in inW if im == best_im)
            chosen.append(cands[idx])
            add_to(A, best_im)
            cur = [reduce_v(A, r) for r in res]
        print(f'\n=== target k={tk}: {nbad}/35 corrections impossible; '
              f'{outside}/35 corrected targets still outside P')
        print(f'    residual space dim W = {len(Wp)}, candidate images inside W: {len(inW)}')
        print(f'    RELAXED product count = {len(chosen)}  '
              f'-> loader cost = {nand} + {len(chosen)} = {nand + len(chosen)}')
        print(f'    (real goodpjw nP for a solved wired batch is 123..132)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
