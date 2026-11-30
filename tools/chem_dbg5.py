#!/usr/bin/env python3
"""chem_dbg5.py -- check the atom expression of a feature against its value."""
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


def main() -> int:
    tree = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / 'work/trees/v153/dfthcsos')
    k = int(sys.argv[2]) if len(sys.argv) > 2 else 11
    states = CE.chain_states(tree / 'submission.npz')
    ops, sel, wq, _f, _features, _products, _cb = CE.extract(tree, k, states)
    # expressions
    expr = {}
    val = {}
    for i, q in enumerate(sel):
        expr[q] = (frozenset({f'sel{i}'}), False)
        val[q] = CE.fun((CE.ADDR >> i) & 1)
    for j, q in enumerate(wq):
        expr[q] = (frozenset({f'w{j}'}), False)
        val[q] = CE.fun(states[k][j])
    n = 0
    for idx, (t, a, c) in enumerate(ops):
        if t == 'CX':
            au, ac = expr[a[0]]
            bu, bc = expr[a[1]]
            expr[a[1]] = (au ^ bu, ac ^ bc)
            val[a[1]] = val.get(a[1], 0) ^ val.get(a[0], 0)
        elif t == 'X':
            au, ac = expr[a[0]]
            expr[a[0]] = (au, not ac)
            val[a[0]] = val.get(a[0], 0) ^ ALL
        elif t == 'CCX':
            u, v = val.get(a[0], 0), val.get(a[1], 0)
            w = u & v
            if a[2] >= 46:
                n += 1
                if n <= 6:
                    eu, ec = expr[a[0]]
                    ev, ecl = expr[a[1]]
                    print(f'--- birth {n} at op {idx}: ancilla q{a[2]}')
                    print(f'    u atoms: {sorted(eu)} const={ec}')
                    print(f'    v atoms: {sorted(ev)} const={ecl}')
                    print(f'    tracker value sup={bits_of(w).sum()}  '
                          f'u sup={bits_of(u).sum()} v sup={bits_of(v).sum()}')
                    # rebuild u from atoms
                    ru = 0
                    for at in eu:
                        if at.startswith('sel'):
                            ru ^= CE.fun((CE.ADDR >> int(at[3:])) & 1)
                        else:
                            ru ^= val.get(int(at[1:]) if at.startswith('F') else 0, 0)
                    if ec:
                        ru ^= ALL
                    print(f'    rebuilt u == tracker u: {ru == u}')
                expr[a[2]] = (frozenset({f'F{n - 1}'}), False)
                val[a[2]] = w
        elif t == 'HMR':
            expr[a[0]] = (frozenset(), False)
            val[a[0]] = 0
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
