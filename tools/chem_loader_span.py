#!/usr/bin/env python3
"""chem_loader_span.py — the ALGEBRA of the chemistry loader, measured exactly.

A loader (maoxin123/goodpjw2008 layout) is

    82 cached features  (68 bank ANDs + 6 low ANDs + 8 mixed)     [1 Toffoli each]
  + n products          (u . features)(v . features)              [1 Toffoli each]
  + a linear rest       (R: XOR of features into each output)     [free CNOTs]

so its cost is ``82 + n``.  Nothing in the construction forbids a product being
xored into *every* output (fan-out is free), so the real question is:

    what is the smallest n such that the 30 target functions lie in
    span{products} + span{features} ?

That is ``dim(V / F)`` where V is the span of the 30 targets and F is the span of
the 99 features.  This tool measures it exactly on the shipped table and, if the
product set is rich enough, emits a plan that hits it.

Usage
-----
    work/toolchain/venv/bin/python work/tools/chem_loader_span.py \
        --tree work/trees/v158_invsqrt36/dfthcsos [--loader 2] [--dump-json OUT]
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parents[1] / 'toolchain' / 'kickmix'))

import chem_loader_plan as CLP  # noqa: E402

NV = 1219


# ---------------------------------------------------------------- GF(2) tools
class Basis:
    """Row echelon over functions of the address, stored as Python ints."""

    def __init__(self):
        self.b = {}          # pivot bit -> (vec, coord)
        self.dim = 0

    def reduce(self, v, coord=0):
        while v:
            t = v.bit_length() - 1
            if t not in self.b:
                return v, coord
            pv, pc = self.b[t]
            v ^= pv
            coord ^= pc
        return 0, coord

    def add(self, v):
        """Add v to the span; return True if it was independent."""
        r, _ = self.reduce(v)
        if not r:
            return False
        self.b[r.bit_length() - 1] = (r, 1 << self.dim)
        self.dim += 1
        return True

    def contains(self, v):
        return self.reduce(v)[0] == 0


def as_int(bits: np.ndarray) -> int:
    return int.from_bytes(np.packbits(np.asarray(bits, bool), bitorder='little').tobytes(), 'little')


# ---------------------------------------------------------------- the features
def loader_features(P, cols_swap=False):
    """The 99 feature functions of a static plan, in the emitter's name order."""
    ADDR = np.arange(NV)
    BANK, LOW = ADDR >> 4, ADDR & 15
    gens = [sum(((x >> i) & 1) << x for x in range(77)) for i in range(7)]

    def pair(row):
        u = v = 0
        for i in row[:3]:
            u ^= gens[i] if i < 255 else 0
        for i in row[3:]:
            v ^= gens[i] if i < 255 else 0
        return u, v

    feats = [np.ones(NV, bool)]                      # 0: the constant
    for i in range(11):                              # 1..11: address bits
        feats.append(((ADDR >> i) & 1).astype(bool))
    for (x, y) in [(0, 1), (0, 2), (1, 2), (0, 3), (1, 3)]:   # 12..16: low quads
        feats.append((((LOW >> x) & 1) & ((LOW >> y) & 1)).astype(bool))
    nb = 66 if (P['early'] > 0) else 68
    bankf = []
    for row in P['ands'][:nb]:
        u, v = pair(row)
        gens.append(u & v)                           # later rows may reuse this AND
        uav = u & v
        bankf.append(np.array([(uav >> b) & 1 for b in range(77)], bool)[BANK])  # 17..17+nb-1
    feats += [f.astype(bool) for f in bankf]
    lb = [((LOW >> i) & 1).astype(bool) for i in range(4)]
    for s, t in [((2,), 3), ((0, 1), 2), ((0, 1), 3), ((0, 2), 3), ((1, 2), 3), ((0, 1, 2), 3)]:
        u = np.ones(NV, bool)
        for x in s:
            u = u & lb[x]
        feats.append((u & lb[t]).astype(bool))
    nmix = 9 if (P['early'] > 0) else 8
    for g in range(nmix):
        c = P['cols'][0 if g < nmix - 4 else 1]
        feats.append(((LOW == c) & ((np.asarray(P['B'][g], bool)[BANK]))).astype(bool))
    return feats


def feature_matrix(P):
    return [as_int(f) for f in loader_features(P)]


# ---------------------------------------------------------------- the targets
def targets(W, k):
    t = np.zeros((35, NV), bool) if k < 0 else np.stack(
        [((W[:, 5 * k + j] >> i) & 1).astype(bool) for j in range(5) for i in range(7)])
    OUTS = [o for o in range(35) if o % 7 != 6]
    return t[OUTS]


def span_dim(vs):
    b = Basis()
    for v in vs:
        if v:
            b.add(v)
    return b.dim


def residual_dim(basis, vs):
    b = Basis()
    b.b = dict(basis.b)
    b.dim = basis.dim
    for v in vs:
        b.add(v)
    return b.dim - basis.dim, b


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--notebook', type=pathlib.Path,
                    default=pathlib.Path('work/gens/goodpjw2008_chem_v42_2026-11-30/'
                                          'qcc-shorter-chemistry-loaders-lb-33-32786.ipynb'))
    ap.add_argument('--tree', type=pathlib.Path, required=True)
    ap.add_argument('--dump-json', type=pathlib.Path, default=None)
    args = ap.parse_args()

    ns = CLP.load_compiler(args.notebook.resolve())
    z = np.load(args.tree / 'submission.npz')
    W = np.asarray(z['angle_words'])
    print(f'W {W.shape}  (15 loaders x 5 words of 7 bits)')

    # a shipped static plan: k=2 (or the first available non-window plan)
    plan_k = sorted(k for k, p in ns['LOADER'].items() if not isinstance(p, bytes))[0]
    P = ns['LOADER'][plan_k]
    F = feature_matrix(P)
    bF = Basis()
    for v in F:
        bF.add(v)
    print(f'plan k={plan_k}: 99 features, span dim {bF.dim}')

    rows = []
    for k in range(15):
        V = targets(W, k)
        dV = span_dim([as_int(v) for v in V])
        dres, b = residual_dim(bF, [as_int(v) for v in V])
        rows.append(dict(k=k, dim_V=dV, dim_V_mod_F=dres))
        print(f'  loader {k:2d}: dim V = {dV:2d}   dim(V/F) = {dres:2d}'
              f'   => cost >= {82 + dres}')
    tot = sum(r['dim_V_mod_F'] for r in rows)
    print(f'\nsum over 15 loaders: {tot} products (lower bound at 82 features each)')
    print(f'  => L/pass >= {2 * (15 * 82 + tot):,}   (shipped 3,304)')
    if args.dump_json:
        args.dump_json.write_text(json.dumps(dict(plan_k=plan_k, rows=rows, total=tot), indent=1))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
