#!/usr/bin/env python3
"""chem_rank.py -- how redundant are the cached features of a group-start loader?

The 144 feature births of a sliding (group-start) loader are quadratic
functions of the ADDRESS bits (XOR of address bits AND XOR of address bits).
Their GF(2) rank as functions on the 1,219 valid addresses is the number of
features a MINIMAL cache would need: if the rank is far below the number of
births, the loader can be rebuilt on a basis of the same space.

Measured here:
  * the rank of all feature values;
  * the rank restricted to the bank-only (time-independent) features;
  * whether the features live in the space of quadratic polynomials in the
    11 address bits (dimension 1 + 11 + C(11,2) = 67);
  * the dimension of the space of QUADRATIC forms in the 7 bank bits (29).

Usage: chem_rank.py <tree-dir> <batch> [...]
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

NV = 1219
ALL = CE.ALL
BANK, LOW = CE.ADDR >> 4, CE.ADDR & 15


def bits_of(f):
    return np.unpackbits(np.frombuffer(f.to_bytes((NV + 7) // 8, 'little'),
                                       dtype=np.uint8), bitorder='little')[:NV].astype(bool)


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


def rank_of(vals):
    piv = {}
    r = 0
    for v in vals:
        if add_to(piv, v):
            r += 1
    return r, piv


def quad_basis():
    """values of {1, x_i, x_i x_j} for the 11 address bits, as int masks."""
    x = [CE.fun((CE.ADDR >> i) & 1) for i in range(11)]
    basis = [ALL] + x
    for i in range(11):
        for j in range(i + 1, 11):
            basis.append(x[i] & x[j])
    return basis


def analyse(tree, k, states):
    ops, sel, wq, _f, _features, _products, _cb = CE.extract(tree, k, states)
    f = {}
    for i, q in enumerate(sel):
        f[q] = CE.fun((CE.ADDR >> i) & 1)
    for j, q in enumerate(wq):
        f[q] = CE.fun(states[k][j])
    feats = []
    for t, a, c in ops:
        if t == 'CX':
            f[a[1]] = f.get(a[1], 0) ^ f.get(a[0], 0)
        elif t == 'X':
            f[a[0]] = f.get(a[0], 0) ^ ALL
        elif t == 'CCX':
            u, v = f.get(a[0], 0), f.get(a[1], 0)
            if a[2] >= 46:
                feats.append(u & v)
                f[a[2]] = u & v
        elif t == 'HMR':
            f[a[0]] = 0
    # split: bank-only (constant within each bank) vs low-dependent
    bankonly, lowdep = [], []
    for v in feats:
        b = bits_of(v)
        if all(len(set(b[b0::16].tolist())) == 1 for b0 in range(77)):
            bankonly.append(v)
        else:
            lowdep.append(v)
    r_all, piv_all = rank_of(feats)
    r_bo, _ = rank_of(bankonly)
    r_ld, _ = rank_of(lowdep)
    qb = quad_basis()
    r_quad, _ = rank_of(qb)
    # are all features inside the quadratic space?
    inquad = sum(1 for v in feats if reduce_with(piv_quad := rank_of(qb)[1], v) == 0)
    return dict(n=len(feats), rank=r_all, n_bo=len(bankonly), rank_bo=r_bo,
                n_ld=len(lowdep), rank_ld=r_ld, quad_dim=r_quad, in_quad=inquad,
                feats=feats)


def reduce_with(piv, v):
    v = int(v)
    while v:
        b = v.bit_length() - 1
        row = piv.get(b)
        if row is None:
            return v
        v ^= row
    return 0


def main() -> int:
    tree = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / 'work/trees/v153/dfthcsos')
    ks = [int(a) for a in sys.argv[2:]] or [0, 1, 5, 7, 11]
    states = CE.chain_states(tree / 'submission.npz')
    for k in ks:
        r = analyse(tree, k, states)
        print(f"=== k={k}: {r['n']} feature births, GF(2) rank {r['rank']} "
              f"(bank-only {r['n_bo']} -> rank {r['rank_bo']}; "
              f"low-dependent {r['n_ld']} -> rank {r['rank_ld']})")
        print(f"    quadratic space in the 11 address bits has dim {r['quad_dim']}; "
              f"features inside it: {r['in_quad']}/{r['n']}")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
