#!/usr/bin/env python3
"""chem_dbg3.py -- inspect the feature computations of a group-start loader."""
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
    states = CE.chain_states(tree / 'submission.npz')
    ops, sel, wq, f, features, products, cb = CE.extract(tree, k, states)
    print('ops:', len(ops), 'sel:', sel, 'wq:', wq)
    n = 0
    seen = Counter()
    for idx, (t, a, c) in enumerate(ops):
        if t == 'CCX':
            u, v = f.get(a[0], 0), f.get(a[1], 0)
            w = u & v
            seen[w] += 1
            if a[2] >= 46:
                n += 1
                if n <= 12:
                    print(f'  [{idx:5d}] feature q{a[2]:3d} = f{a[0]:3d} & f{a[1]:3d}  '
                          f'sup|={bits_of(w).sum():4d}  |u|={bits_of(u).sum():4d} '
                          f'|v|={bits_of(v).sum():4d}  same={u == v}')
    print('feature CCX:', n, 'distinct feature values:', len(seen))
    # which qubit indices are used as controls?
    ctrl = Counter()
    for t, a, c in ops:
        if t == 'CCX':
            ctrl[a[0]] += 1
            ctrl[a[1]] += 1
    print('control qubits:', sorted(ctrl.items())[:30])
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
