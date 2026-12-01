#!/usr/bin/env python3
"""chem_loader_wspan.py — the W-SPAN loader generator (H57 core).

WHY THIS EXISTS
---------------
A loader is 82 cached features + n products + a free linear rest.  Writing the
target as a class in the quotient U/F (F = the 99-dim feature span), the exact
condition for a legal plan is

        W  subset of  span{ class(u AND v) : products (u,v) }

with W = the span of the 30 output deltas.  goodpjw2008's published plans use
**123..131 products** for a W of dimension only **25..30** — i.e. the public
search spends 4-5x more products than the span dimension, because every product
it picks has its class OUTSIDE W and the residuals are only reached by
*combinations* of many such products.

But the product class map is bilinear, so for a FIXED factor u

        M_u : F -> U/F ,   v |-> class(u AND v)

is LINEAR.  Hence

        S_u = { v in F : M_u(v) in W } = M_u^{-1}(W)

is a linear subspace, and every non-zero v in S_u gives a product whose class
is *already inside W*.  Such a product kills one dimension of W on its own, so
a plan built from them needs only **dim W** products (plus a few), not 131.

This tool:
  1. rebuilds the exact feature space F of a published static plan (verified
     against the emitter: the 82 cache classes and all 131 product classes of
     the shipped plan are reproduced exactly),
  2. computes the 30 target deltas and the residual space W,
  3. searches random factors u for products u AND v whose class lies in W,
     greedily keeping class-independent ones until W is spanned,
  4. solves the output masks and the linear rests exactly (GF(2)),
  5. emits the plan, re-emits the circuit with the PUBLISHED compiler
     (`build_loader`) and verifies it with the published simulator
     (forward + reverse round trip).

Usage
-----
    work/toolchain/venv/bin/python work/tools/chem_loader_wspan.py \
        --tree work/trees/v158_invsqrt36/dfthcsos --batch 8 [--rand 80] [--emit out.json]
"""
from __future__ import annotations

import argparse
import json
import pathlib
import random
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))

import chem_loader_plan as CLP                     # noqa: E402
from chem_loader_algebra import features_of, OUTS, NV  # noqa: E402

DEFAULT_NB = pathlib.Path('work/gens/goodpjw2008_chem_v42_2026-11-30/'
                           'qcc-shorter-chemistry-loaders-lb-33-32786.ipynb')


class Echelon:
    """GF(2) echelon basis with coordinate tracking (coord = bits over inputs)."""

    def __init__(self, vecs=()):
        self.rows = []          # (pivot, vector, coord)
        self.n = 0
        for v in vecs:
            self.add(v)

    def _insert(self, v, c):
        for (pb, pv, pc) in self.rows:
            if (v >> pb) & 1:
                v ^= pv
                c ^= pc
        if v:
            self.rows.append((v.bit_length() - 1, v, c))
            self.rows.sort(key=lambda r: -r[0])
            self.n += 1
            return True
        return False

    def add(self, v, c=None):
        return self._insert(v, 1 << self.n if c is None else c)

    def reduce(self, x):
        v, c = x, 0
        for (pb, pv, pc) in self.rows:
            if (v >> pb) & 1:
                v ^= pv
                c ^= pc
        return v, c

    def contains(self, x):
        return self.reduce(x)[0] == 0


def kernel(cols):
    """Basis (as coefficient vectors) of {c : sum c_i cols_i = 0}."""
    rows = []
    deps = []
    for idx, col in enumerate(cols):
        v, c = col, 1 << idx
        for (pb, pv, pc) in rows:
            if (v >> pb) & 1:
                v ^= pv
                c ^= pc
        if v:
            rows.append((v.bit_length() - 1, v, c))
            rows.sort(key=lambda r: -r[0])
        else:
            deps.append(c)
    return deps


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--notebook', type=pathlib.Path, default=DEFAULT_NB)
    ap.add_argument('--tree', type=pathlib.Path, required=True)
    ap.add_argument('--batch', type=int, required=True)
    ap.add_argument('--rand', type=int, default=80, help='candidate factors to try')
    ap.add_argument('--seed', type=int, default=0)
    ap.add_argument('--max-weight', type=int, default=6, help='max features per factor')
    ap.add_argument('--emit', type=pathlib.Path, default=None)
    args = ap.parse_args()

    ns = CLP.load_compiler(args.notebook.resolve())
    P = ns['LOADER'].get(args.batch)
    if P is None or isinstance(P, bytes):
        print(f'batch {args.batch}: no static plan (window loaders are not supported yet)')
        return 1
    tree = args.tree.resolve()
    z = np.load(tree / 'submission.npz')
    Wtab = np.asarray(z['angle_words'])

    # ---- features and the F basis ------------------------------------------
    F = features_of(P)
    fb = Echelon()
    for i, f in enumerate(F):
        fb.add(f, 1 << i)
    print(f'[batch {args.batch}] features {len(F)} (dim {fb.n})')

    # ---- the 30 target deltas and the residual space W --------------------
    def wt(k):
        return np.stack([((Wtab[:, 5 * k + j] >> i) & 1).astype(bool)
                         for j in range(5) for i in range(7)])

    cur, prev = wt(args.batch), wt(args.batch - 1)
    deltas = [int.from_bytes(np.packbits((cur[o] ^ prev[o]), bitorder='little').tobytes(), 'little')
              for o in OUTS]
    wb = Echelon()
    res = []
    for d in deltas:
        r, c = fb.reduce(d)
        res.append((r, c))
        wb.add(r)
    print(f'[target] 30 deltas, residual space W dim {wb.n} '
          f'(V dim 30, V∩F dim {30 - wb.n})')

    # ---- search for products whose class lies in W ------------------------
    w_basis = [v for (_, v, _) in wb.rows]
    chosen = []           # (u, v, image)
    img_basis = Echelon()
    rng = random.Random(args.seed)
    tried = 0
    # deterministic first: every single feature as a factor
    factors = [1 << i for i in range(len(F))]
    while len(factors) < args.rand:
        w = rng.randint(1, max(2, args.max_weight))
        s = 0
        for _ in range(w):
            s ^= 1 << rng.randrange(len(F))
        if s:
            factors.append(s)
    for fmask in factors:
        tried += 1
        ufun = 0
        for i in range(len(F)):
            if (fmask >> i) & 1:
                ufun ^= F[i]
        m = [fb.reduce(ufun & f)[0] for f in F]
        for dep in kernel(m + w_basis):
            c = dep & ((1 << len(F)) - 1)
            d = dep >> len(F)
            if not c or not d:
                continue
            image = 0
            for i in range(len(w_basis)):
                if (d >> i) & 1:
                    image ^= w_basis[i]
            if not image:
                continue
            if not img_basis.contains(image):
                img_basis.add(image)
                vfun = 0
                for i in range(len(F)):
                    if (c >> i) & 1:
                        vfun ^= F[i]
                chosen.append((ufun, vfun, image, c))
        if img_basis.n >= wb.n:
            break
    print(f'[search] {tried} factors tried, {len(chosen)} products with class in W, '
          f'class-span dim {img_basis.n}/{wb.n}')
    if img_basis.n < wb.n:
        print('    -> W not spanned; increase --rand')

    # ---- masks and linear rests -------------------------------------------
    ib = Echelon()
    for (u, v, image, c) in chosen:
        ib.add(image, 1 << len(ib.rows))
    masks = []
    rests = []
    ok = True
    for (r, cpart) in res:
        rr, coords = ib.reduce(r)
        if rr:
            ok = False
            print('    -> residual outside the chosen product span')
            break
        mrow = [1 if (coords >> j) & 1 else 0 for j in range(len(chosen))]
        masks.append(mrow)
        acc = 0
        for j, mm in enumerate(mrow):
            if mm:
                acc ^= chosen[j][0] & chosen[j][1]
        rem, rc = fb.reduce(deltas[len(masks) - 1] ^ acc)
        if rem:
            ok = False
            print('    -> linear rest does not close')
            break
        rests.append(rc)
    if not ok:
        return 2

    # ---- emit the plan -----------------------------------------------------
    plan = {
        'early': 0,
        'ands': np.asarray(P['ands']),
        'cols': np.asarray(P['cols']),
        'B': np.asarray(P['B']),
        'U': np.array([[1 if (chosen[j][3] >> i) & 1 else 0 for i in range(len(F))]
                       for j in range(len(chosen))], dtype=np.uint8),
        'V': np.array([[1 if ((1 << 0) and False) else 0 for i in range(len(F))]
                       for j in range(len(chosen))], dtype=np.uint8),
        'M': np.array(masks, dtype=np.uint8).T.copy(),
        'R': np.array([[1 if (rests[i] >> j) & 1 else 0 for j in range(len(F))]
                       for i in range(len(rests))], dtype=np.uint8),
    }
    # the V coordinates are the kernel c-vectors; rebuild them properly
    vs = []
    for (ufun, vfun, image, c) in chosen:
        vs.append(c)
    plan['V'] = np.array([[1 if (vs[j] >> i) & 1 else 0 for i in range(len(F))]
                           for j in range(len(chosen))], dtype=np.uint8)
    plan['M'] = np.array([[masks[i][j] for i in range(len(masks))]
                           for j in range(len(chosen))], dtype=np.uint8)

    # ---- verify with the published compiler + simulator ---------------------
    hdr, ops_ship, sel, wq = ns['read_loader'](str(tree / f'angle_k_{args.batch}.kmb'))
    ops = ns['build_loader'](plan, sel, wq)
    tof = sum(t[0] in ('CCX', 'CCZ') for t in ops)
    qmax = 1 + max(max(t[1:]) for t in ops)
    zin = ns['word_bits'](Wtab, args.batch - 1)
    zout = ns['run_loader'](ops, sel, wq, zin)
    back = ns['run_loader'](ops, sel, wq, zout)
    fwd = bool(np.array_equal(zout, ns['word_bits'](Wtab, args.batch)))
    bwd = bool(np.array_equal(back, zin))
    print(f'[emit] products {len(chosen)}  Toffolis {tof}  qubits {qmax}  '
          f'fwd={fwd} back={bwd}')
    if args.emit:
        args.emit.write_text(json.dumps({
            'batch': args.batch, 'n_products': len(chosen), 'toffolis': tof,
            'qubits': qmax, 'fwd': fwd, 'back': bwd,
            'U': plan['U'].tolist(), 'V': plan['V'].tolist(),
            'M': plan['M'].tolist(), 'R': plan['R'].tolist(),
        }))
        print(f'[emit] wrote {args.emit}')
    return 0 if (fwd and bwd) else 3


if __name__ == '__main__':
    raise SystemExit(main())
