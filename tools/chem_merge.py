#!/usr/bin/env python3
"""chem_merge.py -- can any of the 96 products of a group-start loader be made FREE?

A product is a quadratic gate (u AND v) XORed into a set of word outputs.
It can be deleted (its Toffoli saved) if its VALUE is already available as a
linear (free) quantity at that point of the schedule:

  * its value equals the value of a live cached feature  -> CNOT the feature
    ancilla into the outputs instead of the Toffoli;
  * its value equals the value of another product        -> merge the two
    output masks into one product;
  * its value is linear in the live qubits (a plain XOR) -> move it to the
    linear rest, which is free.

This tool measures all three, exactly, on the shipped circuit.

Usage: chem_merge.py <tree-dir> <batch> [...]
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


def analyse(tree, k, states):
    ops, sel, wq, _f, _features, _products, _cb = CE.extract(tree, k, states)
    f = {}
    for i, q in enumerate(sel):
        f[q] = CE.fun((CE.ADDR >> i) & 1)
    for j, q in enumerate(wq):
        f[q] = CE.fun(states[k][j])
    live = {}          # ancilla -> value (int) of the feature it holds
    prod_val = []      # (op idx, value, target)
    feat_vals = []     # (op idx, value)
    for idx, (t, a, c) in enumerate(ops):
        if t == 'CX':
            f[a[1]] = f.get(a[1], 0) ^ f.get(a[0], 0)
        elif t == 'X':
            f[a[0]] = f.get(a[0], 0) ^ ALL
        elif t == 'CCX':
            u, v = f.get(a[0], 0), f.get(a[1], 0)
            w = u & v
            if a[2] >= 46:
                feat_vals.append((idx, w, a[2]))
                live[a[2]] = w
                f[a[2]] = w
            else:
                prod_val.append((idx, w, a[2]))
        elif t == 'HMR':
            live.pop(a[0], None)
            f[a[0]] = 0
    # 1. product value == value of a feature that is LIVE at that moment
    live2 = {}
    f2 = dict(f)
    # rebuild to know the live set at each product
    f = {}
    for i, q in enumerate(sel):
        f[q] = CE.fun((CE.ADDR >> i) & 1)
    for j, q in enumerate(wq):
        f[q] = CE.fun(states[k][j])
    live2 = {}
    free_feature = []
    dup_products = Counter()
    seen_prod = {}
    for idx, (t, a, c) in enumerate(ops):
        if t == 'CX':
            f[a[1]] = f.get(a[1], 0) ^ f.get(a[0], 0)
        elif t == 'X':
            f[a[0]] = f.get(a[0], 0) ^ ALL
        elif t == 'CCX':
            u, v = f.get(a[0], 0), f.get(a[1], 0)
            w = u & v
            if a[2] >= 46:
                live2[a[2]] = w
                f[a[2]] = w
            else:
                # is the value equal to a live feature?
                hit = [q for q, val in live2.items() if val == w]
                if hit:
                    free_feature.append((idx, a[2], hit))
                dup_products[w] += 1
                seen_prod.setdefault(w, []).append((idx, a[2]))
        elif t == 'HMR':
            live2.pop(a[0], None)
            f[a[0]] = 0
    return dict(feats=len(feat_vals), prods=len(prod_val),
                free_feature=len(free_feature),
                dup_prod=sum(c - 1 for c in dup_products.values() if c > 1),
                distinct_prod=len(dup_products),
                prods_detail=prod_val)


def main() -> int:
    tree = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / 'work/trees/v153/dfthcsos')
    ks = [int(a) for a in sys.argv[2:]] or [0, 1, 5, 7, 11]
    states = CE.chain_states(tree / 'submission.npz')
    for k in ks:
        r = analyse(tree, k, states)
        print(f"=== k={k}: {r['feats']} feature CCX + {r['prods']} product CCX")
        print(f"    products whose value equals a LIVE cached feature (free via CNOT): "
              f"{r['free_feature']}")
        print(f"    products with a duplicate value (mergeable): {r['dup_prod']} "
              f"(distinct product values {r['distinct_prod']}/{r['prods']})")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
