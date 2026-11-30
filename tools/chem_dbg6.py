#!/usr/bin/env python3
"""chem_dbg6.py -- direct membership test: is a feature value quadratic in the address bits?"""
from __future__ import annotations

import pathlib
import sys

import numpy as np

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
sys.path.insert(0, str(ROOT / 'work/toolchain/kickmix'))
sys.path.insert(0, str(ROOT / 'work/tools'))
import chem_extract as CE                                  # noqa: E402

NV = 1219
ALL = CE.ALL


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
    k = int(sys.argv[2]) if len(sys.argv) > 2 else 11
    states = CE.chain_states(tree / 'submission.npz')
    ops, sel, wq, _f, _features, _products, _cb = CE.extract(tree, k, states)
    f = {}
    for i, q in enumerate(sel):
        f[q] = CE.fun((CE.ADDR >> i) & 1)
    for j, q in enumerate(wq):
        f[q] = CE.fun(states[k][j])
    x = [CE.fun((CE.ADDR >> i) & 1) for i in range(11)]
    qb = [ALL] + x + [x[i] & x[j] for i in range(11) for j in range(i + 1, 11)]
    piv = {}
    for b in qb:
        add_to(piv, b)
    print('quadratic space rank:', len(piv))
    n = 0
    ranks = []
    for t, a, c in ops:
        if t == 'CX':
            f[a[1]] = f.get(a[1], 0) ^ f.get(a[0], 0)
        elif t == 'X':
            f[a[0]] = f.get(a[0], 0) ^ ALL
        elif t == 'CCX':
            u, v = f.get(a[0], 0), f.get(a[1], 0)
            if a[2] >= 46:
                n += 1
                w = u & v
                res = reduce_with(piv, w)
                if n <= 8 or res == 0:
                    print(f'  birth {n}: residual in quadratic space = {res != 0} '
                          f'(residual sup {bits_of(res).sum() if res else 0})')
                if res == 0:
                    ranks.append(n)
                f[a[2]] = w
        elif t == 'HMR':
            f[a[0]] = 0
    print(f'features inside the quadratic space: {len(ranks)} of {n}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
