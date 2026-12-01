#!/usr/bin/env python3
"""chem_loader_algebra.py — exact GF(2) algebra of the chemistry loader.

A loader is 82 cached features + n products + a linear rest:

    features  F = span{1, 11 address bits, 5 low quads, 68 bank ANDs,
                       6 low ANDs, 8 mixed}          (99 functions, dim 99)
    product   p = f . g,  f, g in span(F)             (ONE Toffoli each)
    rest      R: any XOR of features into each output (free CNOTs)

and the requirement for loader k is, for every output o,

    target_o  =  XOR_{i in mask_o} p_i   (mod F)          [mask_o = P['M'][i]]

so the products' images in the quotient U/F must SPAN the 30-dim target space
V/F.  This tool measures:

  * dim V, dim F, dim V/F                                  (the algebraic floor)
  * how many *single* products f.g land in V + F            (the usable pool)
  * the rank of their images in V/F                         (the minimal n)
  * a self-check that the shipped plan is reproduced exactly from (U,V,M,R)

Usage
-----
    work/toolchain/venv/bin/python work/tools/chem_loader_algebra.py \
        --tree work/trees/v158_invsqrt36/dfthcsos [--loader 2] [--max-features 99]
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))

import chem_loader_plan as CLP  # noqa: E402

NV = 1219
ADDR = np.arange(NV)
BANK, LOW = ADDR >> 4, ADDR & 15
QUADS = [(0, 1), (0, 2), (1, 2), (0, 3), (1, 3)]
LOW_ANDS = [((2,), 3), ((0, 1), 2), ((0, 1), 3), ((0, 2), 3), ((1, 2), 3), ((0, 1, 2), 3)]
OUTS = [o for o in range(35) if o % 7 != 6]


def as_int(bits) -> int:
    return int.from_bytes(np.packbits(np.asarray(bits, bool), bitorder='little').tobytes(), 'little')


class Basis:
    """Row-echelon basis over functions of the address (1219-bit ints)."""

    def __init__(self, vecs=()):
        self.b = {}
        self.dim = 0
        self.vecs = []
        for v in vecs:
            self.add(v)

    def reduce(self, v):
        while v:
            t = v.bit_length() - 1
            e = self.b.get(t)
            if e is None:
                return v
            v ^= e
        return 0

    def add(self, v):
        r = self.reduce(v)
        if not r:
            return False
        self.b[r.bit_length() - 1] = r
        self.dim += 1
        self.vecs.append(r)
        return True

    def contains(self, v):
        return self.reduce(v) == 0

    def copy(self):
        b = Basis()
        b.b = dict(self.b)
        b.dim = self.dim
        b.vecs = list(self.vecs)
        return b


def features_of(P):
    """The 99 feature functions of a static plan, in the emitter's name order."""
    gens = [sum(((x >> i) & 1) << x for x in range(77)) for i in range(7)]

    def pair(row):
        u = v = 0
        for i in row[:3]:
            u ^= gens[i] if i < 255 else 0
        for i in row[3:]:
            v ^= gens[i] if i < 255 else 0
        return u, v

    feats = [np.ones(NV, bool)]
    for i in range(11):
        feats.append(((ADDR >> i) & 1).astype(bool))
    for (x, y) in QUADS:
        feats.append((((LOW >> x) & 1) & ((LOW >> y) & 1)).astype(bool))
    nb = 66 if (P['early'] > 0) else 68
    for row in P['ands'][:nb]:
        u, v = pair(row)
        gens.append(u & v)
        uav = u & v
        feats.append(np.array([(uav >> b) & 1 for b in range(77)], bool)[BANK])
    lb = [((LOW >> i) & 1).astype(bool) for i in range(4)]
    for s, t in LOW_ANDS:
        u = np.ones(NV, bool)
        for x in s:
            u = u & lb[x]
        feats.append((u & lb[t]).astype(bool))
    nmix = 9 if (P['early'] > 0) else 8
    for g in range(nmix):
        c = P['cols'][0 if g < nmix - 4 else 1]
        feats.append(((LOW == c) & (np.asarray(P['B'][g], bool)[BANK])))
    return [as_int(f) for f in feats]


def word_table(W, k):
    t = np.zeros((35, NV), bool) if k < 0 else np.stack(
        [((W[:, 5 * k + j] >> i) & 1).astype(bool) for j in range(5) for i in range(7)])
    return t


def deltas(W, k):
    """The 30 output deltas of loader k: words_k xor words_{k-1}."""
    cur, prev = word_table(W, k), word_table(W, k - 1)
    return [as_int(cur[o] ^ prev[o]) for o in OUTS]


def plan_outputs(P, F, names_ok=True):
    """Reproduce a plan's output deltas from (U,V,M,R) — the semantic self-check."""
    prods = []
    for u, v in zip(P['U'], P['V']):
        fu = 0
        for i in np.nonzero(np.asarray(u))[0]:
            fu ^= F[i]
        fv = 0
        for i in np.nonzero(np.asarray(v))[0]:
            fv ^= F[i]
        prods.append(fu & fv)
    out = []
    for i in range(30):
        acc = 0
        for j, p in enumerate(prods):
            m = int(np.asarray(P['M'][j]).view(np.uint8).sum() if False else 0)
        out.append(acc)
    return prods


def mask_bits(m):
    m = np.asarray(m).astype(np.uint8).reshape(-1)
    return [i for i, b in enumerate(m) if b]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--notebook', type=pathlib.Path,
                    default=pathlib.Path('work/gens/goodpjw2008_chem_v42_2026-11-30/'
                                          'qcc-shorter-chemistry-loaders-lb-33-32786.ipynb'))
    ap.add_argument('--tree', type=pathlib.Path, required=True)
    ap.add_argument('--loader', type=int, default=2)
    ap.add_argument('--dump-json', type=pathlib.Path, default=None)
    args = ap.parse_args()

    ns = CLP.load_compiler(args.notebook.resolve())
    z = np.load(args.tree / 'submission.npz')
    W = np.asarray(z['angle_words'])

    # ---- diagnostics on the word table -------------------------------------
    cur = word_table(W, args.loader)
    prev = word_table(W, args.loader - 1)
    print('bit-5 of each word (the "low quad" carrier):')
    for j in range(5):
        x, y = QUADS[j]
        quad = ((LOW >> x) & 1) & ((LOW >> y) & 1)
        same = int(np.array_equal(cur[7 * j + 5], quad))
        d5 = int(np.count_nonzero(cur[7 * j + 5] ^ prev[7 * j + 5]))
        print(f'  word {j}: bit5 == quad? {bool(same)}   delta(bit5) nonzero at {d5} addresses'
              f'   delta(bit6) nonzero at {int(np.count_nonzero(cur[7*j+6] ^ prev[7*j+6]))}')

    # ---- features and targets ---------------------------------------------
    plan_k = args.loader
    P = ns['LOADER'].get(plan_k)
    if P is None or isinstance(P, bytes):
        plan_k = sorted(k for k, p in ns['LOADER'].items() if not isinstance(p, bytes))[0]
        P = ns['LOADER'][plan_k]
    F = features_of(P)
    bF = Basis(F)
    print(f'\nfeature pool: {len(F)} functions, span dim {bF.dim} (plan k={plan_k})')

    V = deltas(W, args.loader)
    bV = Basis(V)
    print(f'loader {args.loader}: dim V = {bV.dim} (30 outputs)')

    # ---- the shipped plan must reproduce the deltas from (U,V,M,R) ---------
    prods = []
    for u, v in zip(P['U'], P['V']):
        fu = fv = 0
        for i in np.nonzero(np.asarray(u))[0]:
            fu ^= F[i]
        for i in np.nonzero(np.asarray(v))[0]:
            fv ^= F[i]
        prods.append(fu & fv)
    acc = [0] * 30
    for j, p in enumerate(prods):
        for i in mask_bits(P['M'][j]):
            acc[i] ^= p
    for i in range(30):
        rr = 0
        for kk in np.nonzero(np.asarray(P['R'][i]))[0]:
            rr ^= F[kk]
        acc[i] ^= rr
    ok = all(acc[i] == V[i] for i in range(30))
    print(f'semantic self-check (shipped plan k={plan_k} reproduced from U,V,M,R): {ok}')
    if not ok:
        bad = [i for i in range(30) if acc[i] != V[i]]
        print(f'  mismatching outputs: {bad}')
        return 2

    # ---- the usable product pool ------------------------------------------
    bW = bF.copy()
    for v in V:
        bW.add(v)                       # W0 = F + V  (129-dim)
    print(f'\nW0 = F + V: dim {bW.dim}')

    # single products f.g with f, g INDIVIDUAL features (the cheapest pool)
    hit = []
    for i in range(len(F)):
        for j in range(i, len(F)):
            p = F[i] & F[j]
            if bW.contains(p):
                hit.append((i, j, p))
    print(f'pair products f_i . f_j inside W0: {len(hit)}')

    # their images in V/F: independent?
    bImg = Basis()
    for i, j, p in hit:
        bImg.add(bF.reduce(p))
    print(f'  their images span dim {bImg.dim} (need 30 for a 30-product loader)')

    out = dict(loader=args.loader, plan_k=plan_k, dim_F=bF.dim, dim_V=bV.dim,
               dim_W0=bW.dim, pair_hits=len(hit), pair_image_dim=bImg.dim,
               shipped_products=len(prods))
    if args.dump_json:
        args.dump_json.write_text(json.dumps(out, indent=1))
    print('\n' + json.dumps(out))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
