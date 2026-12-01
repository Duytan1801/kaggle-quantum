#!/usr/bin/env python3
"""chem_loader_prune.py -- PRUNE the public plan's product set by GF(2) rank.

THE IDEA (new, this wake)
-------------------------
A loader computes, for each of its 30 outputs o,

        target_o  =  XOR_{p in mask_o} p   +   R_o ,        R_o in F

where F is the 99-dim feature span, p = u AND v is a *product* (1 Toffoli), and
R_o is a free linear rest.  Reducing mod F, the plan is legal iff the products'
CLASSES span the target class space W = span{ class(target_o) }.

The public plan (goodpjw2008 v42) uses 123..131 products for a target class
space of dimension only 23..30.  That is 4-5x more products than the span
bound needs -- so a MINIMAL SPANNING SUBSET of the *same* products must exist
and must reproduce the loader exactly (the leftover of every output is then in
F by construction, i.e. representable by R_o).

This tool:
  1. rebuilds the exact feature space F of a published static plan,
  2. computes each product's class (u AND v reduced mod F),
  3. greedily selects a minimal subset whose classes span W (exact GF(2)),
  4. solves the output masks and the linear rests exactly (GF(2)),
  5. re-emits the circuit with the PUBLISHED compiler (`build_loader`) and
     verifies it with the published simulator (forward + reverse round trip),
  6. reports the new Toffoli count.

Usage
-----
    work/toolchain/venv/bin/python work/tools/chem_loader_prune.py \
        --tree work/trees/v158_invsqrt36/dfthcsos --batch 8 [--emit out.json]
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))

import chem_loader_plan as CLP                     # noqa: E402
from chem_loader_algebra import features_of, OUTS  # noqa: E402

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


def word_table(W, k):
    if k < 0:
        return np.zeros((35, 1219), bool)
    return np.stack([((W[:, 5 * k + j] >> i) & 1).astype(bool)
                     for j in range(5) for i in range(7)])


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--notebook', type=pathlib.Path, default=DEFAULT_NB)
    ap.add_argument('--tree', type=pathlib.Path, required=True)
    ap.add_argument('--batch', type=int, required=True)
    ap.add_argument('--emit', type=pathlib.Path, default=None)
    args = ap.parse_args()

    ns = CLP.load_compiler(args.notebook.resolve())
    P = ns['LOADER'].get(args.batch)
    if P is None or isinstance(P, bytes):
        print(f'batch {args.batch}: no static plan')
        return 1
    tree = args.tree.resolve()
    W = np.asarray(np.load(tree / 'submission.npz')['angle_words'])

    # ---- features and the F basis (with coordinates) -----------------------
    F = features_of(P)
    fb = Echelon()
    for i, f in enumerate(F):
        fb.add(f, 1 << i)
    print(f'[batch {args.batch}] features {len(F)} (dim {fb.n})')

    # ---- the 30 target deltas ---------------------------------------------
    cur, prev = word_table(W, args.batch), word_table(W, args.batch - 1)
    deltas = [int.from_bytes(np.packbits(cur[o] ^ prev[o], bitorder='little').tobytes(),
                                'little') for o in OUTS]
    wb = Echelon()
    resid = []
    for d in deltas:
        r, c = fb.reduce(d)
        resid.append((r, c))
        wb.add(r)
    print(f'[target] 30 deltas, class space W dim {wb.n}')

    # ---- products of the public plan and their classes ---------------------
    prods = []
    for u, v in zip(P['U'], P['V']):
        fu = fv = 0
        for i in np.nonzero(np.asarray(u))[0]:
            fu ^= F[i]
        for i in np.nonzero(np.asarray(v))[0]:
            fv ^= F[i]
        prods.append(fu & fv)
    classes = [fb.reduce(p)[0] for p in prods]
    nz = sum(1 for c in classes if c)
    print(f'[public plan] {len(prods)} products, {nz} with a non-zero class, '
          f'class-span dim {Echelon(classes).n}')

    # ---- greedy minimal spanning subset -----------------------------------
    # order by "most used in the public plan" (a proxy for usefulness), then
    # greedily keep a product iff its class increases the span.
    used = [int(np.asarray(P['M'][j]).sum()) for j in range(len(prods))]
    order = sorted(range(len(prods)), key=lambda j: (-used[j], j))
    sel = Echelon()
    keep = []
    for j in order:
        c = classes[j]
        if c == 0:
            continue
        if not sel.contains(c):
            sel.add(c)
            keep.append(j)
        if sel.n >= wb.n:
            break
    print(f'[prune] kept {len(keep)} of {len(prods)} products, '
          f'class-span dim {sel.n}/{wb.n}')

    # ---- masks and linear rests -------------------------------------------
    # coordinates of the kept classes inside the selected basis
    masks = []
    rests = []
    ok = True
    for (r, _c) in resid:
        rr, coords = sel.reduce(r)
        if rr:
            ok = False
            print('    -> target class not in the selected span')
            break
        mrow = [1 if (coords >> t) & 1 else 0 for t in range(len(keep))]
        masks.append(mrow)
        acc = 0
        for t, j in enumerate(keep):
            if mrow[t]:
                acc ^= prods[j]
        rem, rc = fb.reduce(deltas[len(masks) - 1] ^ acc)
        if rem:
            ok = False
            print('    -> linear rest does not close')
            break
        rests.append(rc)
    if not ok:
        return 2

    # ---- build the plan dict ------------------------------------------------
    U = np.array([[1 if (np.asarray(P['U'][j])[i]) else 0 for i in range(len(F))]
                   for j in keep], dtype=np.uint8)
    V = np.array([[1 if (np.asarray(P['V'][j])[i]) else 0 for i in range(len(F))]
                   for j in keep], dtype=np.uint8)
    M = np.array([[masks[i][t] for i in range(len(masks))] for t in range(len(keep))],
                  dtype=np.uint8)
    R = np.array([[1 if (rests[i] >> j) & 1 else 0 for j in range(len(F))]
                   for i in range(len(rests))], dtype=np.uint8)
    plan = {'early': int(P['early']), 'ands': np.asarray(P['ands']),
            'cols': np.asarray(P['cols']), 'B': np.asarray(P['B']),
            'U': U, 'V': V, 'M': M, 'R': R}

    # ---- verify with the published compiler + simulator ---------------------
    hdr, ops_ship, selq, wq = ns['read_loader'](str(tree / f'angle_k_{args.batch}.kmb'))
    ops = ns['build_loader'](plan, selq, wq)
    tof = sum(t[0] in ('CCX', 'CCZ') for t in ops)
    qmax = 1 + max(max(t[1:]) for t in ops)
    zin = ns['word_bits'](W, args.batch - 1)
    zout = ns['run_loader'](ops, selq, wq, zin)
    back = ns['run_loader'](ops, selq, wq, zout)
    fwd = bool(np.array_equal(zout, ns['word_bits'](W, args.batch)))
    bwd = bool(np.array_equal(back, zin))
    ncx = sum(1 for t in ops if t[0] == 'CX')
    tof_ship = sum(1 for t in ops_ship if t[0] in ('CCX', 'CCZ'))
    print(f'[emit] products {len(keep)}  Toffolis {tof} (shipped {tof_ship})  '
          f'CX {ncx}  qubits {qmax}  fwd={fwd} back={bwd}')
    if args.emit:
        args.emit.write_text(json.dumps({
            'batch': args.batch, 'n_products': len(keep), 'toffolis': tof,
            'cx': ncx, 'qubits': qmax, 'fwd': fwd, 'back': bwd,
            'keep': keep, 'used_public': used,
            'U': U.tolist(), 'V': V.tolist(), 'M': M.tolist(), 'R': R.tolist(),
        }))
        print(f'[emit] wrote {args.emit}')
    return 0 if (fwd and bwd) else 3


if __name__ == '__main__':
    raise SystemExit(main())
