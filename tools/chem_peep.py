#!/usr/bin/env python3
"""chem_peep.py -- peephole analysis of the GROUP-START chemistry loaders.

The five unwired loaders (k = 0,1,5,7,11) cost 240-245 Toffolis each because
they cannot use goodpjw's 82-feature "wired" scheme: they need more cached
features than the 82 ancillas can hold, so they slide a cache window through
the products (each feature birth = 1 Toffoli, each product = 1 Toffoli).

This tool recovers, by INCREMENTAL function tracking on the shipped circuit:

  * every feature birth (CCX into an ancilla) and every product (CCX into a
    word register), as GF(2) functions over the 1,219 valid addresses;
  * how many feature values are distinct, and how often a value is REBORN
    (i.e. the schedule released it and had to compute it again);
  * the live-set size (how close the schedule runs to the 82-ancilla limit);
  * degenerate features/products (equal or constant factors => linear, free).

Usage: chem_peep.py <tree-dir> [batch ...]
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
BANK, LOW = CE.ADDR >> 4, CE.ADDR & 15


def is_const(f):
    return f == 0 or f == ALL


def bits_of(f):
    return np.unpackbits(np.frombuffer(f.to_bytes((NV + 7) // 8, 'little'),
                                       dtype=np.uint8), bitorder='little')[:NV].astype(bool)


def bank_only(f):
    """True if the function is constant inside every bank."""
    b = bits_of(f)
    return all(len(set(b[b0::16].tolist())) == 1 for b0 in range(77))


def analyse(tree, k, states):
    ops, sel, wq, f, _features, _products, _cb = CE.extract(tree, k, states)
    f = {}
    for i, q in enumerate(sel):
        f[q] = CE.fun((CE.ADDR >> i) & 1)
    for j, q in enumerate(wq):
        f[q] = CE.fun(states[k][j])
    vids = {}
    live = {}              # ancilla -> value id
    births = []            # (op index, value id, ancilla)
    products = []          # (op index, value id, target, mask-ish)
    maxlive = 0
    eq_feat = const_feat = 0
    deg_prod = 0
    used = Counter()       # value id -> number of product uses
    for idx, (t, a, c) in enumerate(ops):
        if t == 'CX':
            f[a[1]] = f.get(a[1], 0) ^ f.get(a[0], 0)
        elif t == 'X':
            f[a[0]] = f.get(a[0], 0) ^ ALL
        elif t == 'CCX':
            u, v = f.get(a[0], 0), f.get(a[1], 0)
            w = u & v
            if w not in vids:
                vids[w] = len(vids)
            vid = vids[w]
            if a[2] >= 46:
                births.append((idx, vid, a[2], w))
                live[a[2]] = vid
                maxlive = max(maxlive, len(live))
                if u == v:
                    eq_feat += 1
                if is_const(u) or is_const(v):
                    const_feat += 1
            else:
                products.append((idx, vid, a[2], w))
                used[vid] += 1
                if u == v or is_const(u) or is_const(v):
                    deg_prod += 1
        elif t == 'HMR':
            live.pop(a[0], None)
            f[a[0]] = 0
    n_birth = len(births)
    distinct_birth = len(set(v for _, v, _, _ in births))
    # a rebirth: the same value id born again after having been released
    seen = set()
    rebirth = 0
    for _, v, _, _ in births:
        if v in seen:
            rebirth += 1
        seen.add(v)
    return dict(ccx=sum(1 for t, a, c in ops if t == 'CCX'),
                births=n_birth, products=len(products),
                distinct_birth=distinct_birth, rebirth=rebirth,
                maxlive=maxlive, eq_feat=eq_feat, const_feat=const_feat,
                deg_prod=deg_prod, births_detail=births, products_detail=products,
                used=used)


def main() -> int:
    tree = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / 'work/trees/v153/dfthcsos')
    ks = [int(a) for a in sys.argv[2:]] or [0, 1, 5, 7, 11]
    states = CE.chain_states(tree / 'submission.npz')
    for k in ks:
        r = analyse(tree, k, states)
        print(f"=== k={k}: {r['ccx']} CCX | feature births {r['births']} "
              f"(distinct values {r['distinct_birth']}, REBIRTHS {r['rebirth']}) "
              f"| products {r['products']} | max live {r['maxlive']}/82")
        print(f"    degenerate features: equal factors {r['eq_feat']}, "
              f"constant factor {r['const_feat']}; degenerate products {r['deg_prod']}")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
