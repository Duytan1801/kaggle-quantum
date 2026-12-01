#!/usr/bin/env python3
"""chem_reuse_probe.py -- can a GROUP-START loader be built as a STATIC plan?

WHY
---
Four of the fifteen chemistry loaders (k1, k5, k7, k11) are built by the
*sliding-window* construction `build_window`, which costs **240** Toffolis
(144 cached ANDs + 96 products).  The other ten are built by the *static*
construction `build_loader` and cost **205-213** (82 cached ANDs + 123-131
products).  If a static plan existed for the four window loaders, each would
drop by ~27-30 Toffolis, i.e. **-108 per pass**, i.e. **T = 2L + 6500** drops
by 216 and the chemistry cost drops ~1.84 %, worth **+0.205 GM**.

THE OBSTRUCTION, and why this probe is the right one
----------------------------------------------------
`chem_h48.py` answers this question WRONG (it only enumerates *pairwise basis*
ANDs `f_a AND f_b` and tests whether a single one's image lands in the
residual space; real plans use general products `u AND v` with u,v arbitrary
GF(2) combinations of F).  Its control (`chem_h48.py tree 2 2`) reports "0
products" for loader k=2 even though k=2 has a published 131-product static
plan, so its negatives are void.

This probe avoids the search entirely.  A published static plan stores its
products EXPLICITLY, as two 99-bit masks `(U[j], V[j])` per product, with
product j = (XOR of the features in U[j]) AND (XOR of the features in V[j]).
So we can ask the *exact* question:

    for a target loader tk, take a published static plan P (feature set F and
    product list), reduce tk's 30 output deltas mod F, and ask

      (a) does the plan's product set already span them?  (then tk costs
          82 + |products| -- the same price as the static loaders)
      (b) what is the SMALLEST SUBSET of the plan's products that spans them?
          (then tk costs 82 + that subset size)

A hit on (a) or (b) with size <= 132 turns a 240-Toffoli window loader into a
static loader of <= 214 Toffolis -- **the +0.05 GM per loader, and +0.20 GM
on all four, with the npz untouched.**

PRE-REGISTERED CRITERIA (written before the run)
------------------------------------------------
  SUCCESS : for at least one of {k1, k5, k7, k11}, a static plan's product set
            (or a subset of it) spans that loader's 30 deltas mod F with
            subset size <= 132  ->  loader <= 82 + 132 = 214 Toffolis.
  KILL    : for all four targets, every static plan's product set fails to span
            the residuals even with ALL of its products  ->  the static
            construction cannot express the group-start targets and the
            chemistry lane is closed at 3,304/pass.
  CONTROL : the probe must first reproduce a published static plan's own
            deltas from its own (U,V,M,R) -- if that self-check fails the tool
            is broken and its verdict is void (this is the mistake
            `chem_h48.py` made).

Usage
-----
    work/toolchain/venv/bin/python work/tools/chem_reuse_probe.py \
        --tree work/trees/v160_yalickj_inv/dfthcsos
"""
from __future__ import annotations

import argparse
import pathlib
import sys

import numpy as np

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
sys.path.insert(0, str(ROOT / 'work/tools'))

import chem_loader_plan as CLP           # noqa: E402
from chem_loader_algebra import (Basis, deltas, features_of,  # noqa: E402
                                 mask_bits)

STATIC = [2, 3, 4, 6, 8, 9, 10, 12, 13, 14]
WINDOW = [1, 5, 7, 11]


def plan_products(P, F):
    """The plan's products as 1219-bit functions, plus their (u,v) masks."""
    prods = []
    for u, v in zip(P['U'], P['V']):
        fu = fv = 0
        for i in np.nonzero(np.asarray(u))[0]:
            fu ^= F[i]
        for i in np.nonzero(np.asarray(v))[0]:
            fv ^= F[i]
        prods.append(fu & fv)
    return prods


def self_check(P, F, V):
    """The published plan must reproduce its own loader's deltas."""
    prods = plan_products(P, F)
    acc = [0] * len(V)
    for j, p in enumerate(prods):
        for i in mask_bits(P['M'][j]):
            acc[i] ^= p
    for i in range(len(V)):
        rr = 0
        for kk in np.nonzero(np.asarray(P['R'][i]))[0]:
            rr ^= F[kk]
        acc[i] ^= rr
    return acc == list(V)


def greedy_subset(images, targets, bF):
    """Smallest-ish subset of `images` whose span covers every target."""
    red = [bF.reduce(p) for p in images]
    red = [r for r in red if r]
    cur = [bF.reduce(t) for t in targets]
    chosen = []
    A = bF.copy()
    while any(cur):
        best = None
        bestcnt = 0
        for idx, r in enumerate(red):
            if r in chosen:
                continue
            gain = sum(1 for c in cur if A.reduce(c ^ r) == 0)
            if gain > bestcnt:
                bestcnt = gain
                best = (idx, r)
        if best is None:
            return None, len(chosen)
        idx, r = best
        chosen.append(idx)
        A.add(r)
        cur = [A.reduce(c) for c in cur]
    return chosen, len(chosen)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--notebook', type=pathlib.Path,
                    default=ROOT / 'work/gens/goodpjw2008_chem_v42_2026-11-30/'
                                  'qcc-shorter-chemistry-loaders-lb-33-32786.ipynb')
    ap.add_argument('--tree', type=pathlib.Path, required=True)
    ap.add_argument('--json', type=pathlib.Path, default=None)
    args = ap.parse_args()

    ns = CLP.load_compiler(args.notebook.resolve())
    z = np.load(args.tree / 'submission.npz')
    W = np.asarray(z['angle_words'])
    LOADER = ns['LOADER']

    print('=== CONTROL: reproduce each published static plan from (U,V,M,R) ===')
    feats = {}
    good_sources = []
    for ks in STATIC:
        P = LOADER.get(ks)
        if P is None or isinstance(P, bytes):
            print(f'  k={ks:<2d} : no static plan')
            continue
        F = features_of(P)
        feats[ks] = F
        bF = Basis(F)
        V = deltas(W, ks)
        ok = self_check(P, F, V)
        nprod = len(P['U'])
        print(f'  k={ks:<2d} : |F|={bF.dim:3d}  products={nprod:4d}  '
              f'self-check={"OK" if ok else "FAIL"}')
        if ok:
            good_sources.append(ks)
    if not good_sources:
        print('CONTROL FAILED: no published plan reproduces its own deltas -> '
              'the probe is broken, verdict is void.')
        return 2

    results = []
    print('\n=== PROBE: can a static plan express a group-start loader? ===')
    for kt in WINDOW:
        Vt = deltas(W, kt)
        print(f'\n--- target k={kt} ({len(Vt)} outputs) ---')
        best = None
        for ks in good_sources:
            P = LOADER[ks]
            F = feats[ks]
            bF = Basis(F)
            red_t = [bF.reduce(v) for v in Vt]
            bW = Basis([r for r in red_t if r])
            imgs = plan_products(P, F)
            # (a) the whole product set
            A = Basis([bF.reduce(p) for p in imgs])
            full_ok = all(A.contains(r) for r in red_t if r)
            # (b) the smallest subset
            chosen, n = greedy_subset(imgs, Vt, bF)
            tag = 'FULL-SPANS' if full_ok else 'no'
            print(f'   from plan k={ks:<2d} (nprod={len(imgs):4d}): '
                  f'full-set-spans={tag:<10s} greedy-subset={n if chosen else "NONE":>5} '
                  f'(dim W={bW.dim})')
            cand = (n if chosen is not None else 10**9, ks, chosen)
            if best is None or cand[0] < best[0]:
                best = cand
        if best and best[0] <= 132:
            print(f'   *** SUCCESS k={kt}: plan k={best[1]} with {best[0]} products '
                  f'-> loader cost {82 + best[0]} (vs 240 window) ***')
            results.append({'target': kt, 'source': best[1], 'n_products': best[0],
                            'loader_cost': 82 + best[0], 'verdict': 'success'})
        elif best and best[0] < 10**9:
            print(f'   k={kt}: best {best[0]} products -> loader {82 + best[0]} '
                  f'(> 132, criterion not met)')
            results.append({'target': kt, 'source': best[1], 'n_products': best[0],
                            'loader_cost': 82 + best[0], 'verdict': 'over-132'})
        else:
            print(f'   k={kt}: NO static plan spans the residuals -> KILL')
            results.append({'target': kt, 'source': None, 'n_products': None,
                            'verdict': 'kill'})

    print('\n=== VERDICT ===')
    if any(r['verdict'] == 'success' for r in results):
        tot = sum(r['loader_cost'] for r in results if r['verdict'] == 'success')
        print(f'  SUCCESS on {sum(1 for r in results if r["verdict"] == "success")} '
              f'loader(s); total static cost {tot} vs {240 * len(results)} window.')
        print('  Pre-registered criterion (subset size <= 132) MET.')
    else:
        print('  KILL: no static plan expresses the group-start targets with '
              '<= 132 products.')
    if args.json:
        args.json.write_text(__import__('json').dumps(results, indent=1))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
