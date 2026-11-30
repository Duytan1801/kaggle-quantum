#!/usr/bin/env python3
"""chem_factors.py -- factor structure of a chemistry loader.

For every CCX in a loader we recover the two CONTROL FACTORS as XOR
combinations of "atoms":

  sel<i>    address bit i
  w<j>      word register bit j (the CURRENT value)
  f<n>      the n-th cached feature (as it was born)

This is the combinatorial skeleton of the loader: a feature birth is
(atom-set A, atom-set B) and costs one Toffoli; a product is
(XOR of atoms) AND (XOR of atoms) and costs one Toffoli.

Usage: chem_factors.py <tree-dir> <batch> [--json out.json]
"""
from __future__ import annotations

import json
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


class Expr:
    """XOR of atoms + a constant bit."""
    __slots__ = ('atoms', 'const')

    def __init__(self, atoms=frozenset(), const=False):
        self.atoms = frozenset(atoms)
        self.const = bool(const)

    def __xor__(self, other):
        return Expr(self.atoms ^ other.atoms, self.const ^ other.const)

    def key(self):
        return (tuple(sorted(self.atoms)), self.const)


def main() -> int:
    tree = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / 'work/trees/v153/dfthcsos')
    k = int(sys.argv[2]) if len(sys.argv) > 2 else 11
    out_json = None
    if '--json' in sys.argv:
        out_json = pathlib.Path(sys.argv[sys.argv.index('--json') + 1])

    states = CE.chain_states(tree / 'submission.npz')
    ops, sel, wq, _f, _features, _products, _cb = CE.extract(tree, k, states)

    expr = {}
    for i, q in enumerate(sel):
        expr[q] = Expr({f'sel{i}'})
    for j, q in enumerate(wq):
        expr[q] = Expr({f'w{j}'})
    val = {}
    for i, q in enumerate(sel):
        val[q] = CE.fun((CE.ADDR >> i) & 1)
    for j, q in enumerate(wq):
        val[q] = CE.fun(states[k][j])

    births = []       # dict(ancilla, u_atoms, v_atoms, u_const, v_const)
    prods = []
    fid = 0
    # atom -> feature id map: a feature's VALUE is an atom 'f<n>' once born
    feat_atom = {}
    live = {}         # ancilla -> atom name
    for idx, (t, a, c) in enumerate(ops):
        if t == 'CX':
            expr[a[1]] = expr[a[1]] ^ expr[a[0]]
            val[a[1]] = val.get(a[1], 0) ^ val.get(a[0], 0)
        elif t == 'X':
            expr[a[0]] = expr[a[0]] ^ Expr(const=True)
            val[a[0]] = val.get(a[0], 0) ^ ALL
        elif t == 'CCX':
            u, v = expr[a[0]], expr[a[1]]
            if a[2] >= 46:
                births.append(dict(idx=idx, anc=a[2], u=list(u.atoms), uc=u.const,
                                   v=list(v.atoms), vc=v.const,
                                   uval=val.get(a[0], 0), vval=val.get(a[1], 0)))
                expr[a[2]] = Expr({f'F{fid}'})
                val[a[2]] = val.get(a[0], 0) & val.get(a[1], 0)
                live[a[2]] = f'F{fid}'
                fid += 1
            else:
                prods.append(dict(idx=idx, tgt=a[2], u=list(u.atoms), uc=u.const,
                                  v=list(v.atoms), vc=v.const))
        elif t == 'HMR':
            live.pop(a[0], None)
            expr[a[0]] = Expr()
            val[a[0]] = 0
    # statistics
    print(f'=== k={k}: {len(births)} feature births, {len(prods)} products')
    batoms = Counter()
    for b in births:
        batoms[(len(b['u']), len(b['v']))] += 1
    print('  feature factor sizes (|u|,|v|) -> count:', dict(sorted(batoms.items())))
    patoms = Counter()
    for p in prods:
        patoms[(len(p['u']), len(p['v']))] += 1
    print('  product factor sizes (|u|,|v|) -> count:', dict(sorted(patoms.items())))
    # how many features are used by products (by atom id)
    used = Counter()
    for p in prods:
        for a in set(p['u']) | set(p['v']):
            if a.startswith('F'):
                used[a] += 1
    print('  features never used by a product:', sum(1 for b in births
                                                    if f"F{births.index(b)}" not in used))
    hist = Counter(used.values())
    print('  feature usage histogram (uses -> #features):', dict(sorted(hist.items())))
    # products whose factors are single atoms
    single = sum(1 for p in prods if len(p['u']) + len(p['v']) == 2)
    print('  products with 2 single-atom factors:', single)
    if out_json:
        out_json.write_text(json.dumps(dict(batch=k, births=births, products=prods), indent=1))
        print('  wrote', out_json)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
