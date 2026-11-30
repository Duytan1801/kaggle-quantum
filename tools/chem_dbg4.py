#!/usr/bin/env python3
"""chem_dbg4.py -- trace the cache schedule of a group-start loader.

Prints the CCX/HMR event stream with an id for every distinct feature VALUE,
so the birth/death pattern of the sliding cache is visible.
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


def bits_of(f):
    return np.unpackbits(np.frombuffer(f.to_bytes((NV + 7) // 8, 'little'),
                                       dtype=np.uint8), bitorder='little')[:NV].astype(bool)


def main() -> int:
    tree = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / 'work/trees/v153/dfthcsos')
    k = int(sys.argv[2]) if len(sys.argv) > 2 else 11
    lim = int(sys.argv[3]) if len(sys.argv) > 3 else 60
    states = CE.chain_states(tree / 'submission.npz')
    ops, sel, wq, f, features, products, cb = CE.extract(tree, k, states)
    ids = {}
    live = {}          # ancilla -> value id
    n_ev = 0
    for idx, (t, a, c) in enumerate(ops):
        if t == 'CX':
            f[a[1]] = f.get(a[1], 0) ^ f.get(a[0], 0)
        elif t == 'X':
            f[a[0]] = f.get(a[0], 0) ^ ALL
        elif t == 'CCX':
            u, v = f.get(a[0], 0), f.get(a[1], 0)
            w = u & v
            if w not in ids:
                ids[w] = len(ids)
            vid = ids[w]
            if a[2] >= 46:
                live[a[2]] = vid
                n_ev += 1
                if n_ev <= lim:
                    print(f'[{idx:6d}] BIRTH q{a[2]:3d} -> value#{vid:3d} (sup {bits_of(w).sum():4d})'
                          f'   live: {len(live)}')
            else:
                if n_ev <= lim:
                    print(f'[{idx:6d}] PROD  q{a[2]:3d} value#{vid:3d} (sup {bits_of(w).sum():4d})')
        elif t == 'HMR':
            q = a[0]
            if n_ev <= lim:
                print(f'[{idx:6d}] DEATH q{q:3d} (was value#{live.get(q, -1)})   live: {len(live) - 1}')
            live.pop(q, None)
            f[q] = 0
    print('distinct values:', len(ids))
    print('max simultaneous live features:', end=' ')
    # recompute the max live
    ids2 = {}
    live2 = {}
    mx = 0
    for t, a, c in ops:
        if t == 'CX':
            f[a[1]] = f.get(a[1], 0) ^ f.get(a[0], 0)
        elif t == 'X':
            f[a[0]] = f.get(a[0], 0) ^ ALL
        elif t == 'CCX':
            u, v = f.get(a[0], 0), f.get(a[1], 0)
            if a[2] >= 46:
                live2[a[2]] = (u & v)
                mx = max(mx, len(live2))
        elif t == 'HMR':
            live2.pop(a[0], None)
            f[a[0]] = 0
    print(mx)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
