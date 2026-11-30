#!/usr/bin/env python3
"""chem_zprod.py -- is there a ZERO-COST absorbing perturbation?

chem_zmatch.py proved that a perturbation delta (supported on the dead
addresses of a group-start batch's column) exists such that every downstream
loader can implement it: the group-start target D_k + delta is then inside the
wired product span, and the NEXT loader absorbs delta by applying D_{k+1} +
delta instead of D_{k+1}.

But absorbing delta costs the next loader extra Toffolis unless delta is
already in the span of that loader's EXISTING products.  This tool enumerates
the actual product functions of loader k+1 (recovered by function tracking)
and tests each of them as a candidate delta:

    * support(delta) subset of the dead addresses of column j of batch k,
    * q_k(delta) == q_k(D_k[j][i]) for some bit i   (so D_k + delta is in P_k).

A hit is a complete, zero-cost H48 construction handle: the group-start
loader is replaced by a wired one, the next loader is untouched, and the whole
15-loader set stays consistent.

Usage: chem_zprod.py <tree-dir> <group-start-batch> [<next-batch>] [<proxy>]
"""
from __future__ import annotations

import pathlib
import sys

import numpy as np

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
sys.path.insert(0, str(ROOT / 'work/toolchain/kickmix'))
sys.path.insert(0, str(ROOT / 'work/tools'))
import chem_extract as CE                                  # noqa: E402

sys.path.insert(0, str(ROOT / 'work/tools'))
from chem_zmatch import (annihilator, amplitudes, delta_of, feature_space,  # noqa: E402
                         parity, product_rows)


def bits_of(f):
    return np.unpackbits(np.frombuffer(f.to_bytes((1219 + 7) // 8, 'little'),
                                       dtype=np.uint8), bitorder='little')[:1219].astype(bool)


def main() -> int:
    tree = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / 'work/trees/v153/dfthcsos')
    tk = int(sys.argv[2]) if len(sys.argv) > 2 else 11
    nk = int(sys.argv[3]) if len(sys.argv) > 3 else tk + 1
    proxy = int(sys.argv[4]) if len(sys.argv) > 4 else 2
    states = CE.chain_states(tree / 'submission.npz')

    feats, nand = feature_space(tree, proxy, states)
    Z = annihilator(product_rows(feats))
    print(f'[proxy feature space = batch {proxy}: {nand} ANDs, complement dim {len(Z)}]', flush=True)

    AMP = amplitudes(tree / 'submission.npz')
    dead = AMP < 1e-9

    ops, sel, wq, f, features, products, cb = CE.extract(tree, nk, states)
    print(f'[absorber k={nk}] {len(products)} products, {len(features)} feature CCX', flush=True)

    # quotient images of D_k
    need = {}
    for j in range(5):
        for i in range(7):
            D = delta_of(tree, tk, j, i)
            q = tuple(parity(z, D) for z in Z)
            if any(q):
                need[(j, i)] = q
    print(f'[target k={tk}] bits with a non-zero quotient: {len(need)}/35', flush=True)

    hits = 0
    for pidx, p in enumerate(products):
        delta = p['u'] & p['v']
        if delta == 0:
            continue
        sup = bits_of(delta)
        for j in range(5):
            S = dead[:, 5 * tk + j]
            if not np.all(~sup | S):
                continue                      # not supported on dead addresses
            q = tuple(parity(z, delta) for z in Z)
            for (jj, i), qq in need.items():
                if jj == j and q == qq:
                    hits += 1
                    print(f'  HIT product #{pidx} (target word bit {i} of column {j}): '
                          f'support {int(sup.sum())} addresses, all dead in column {j}', flush=True)
    print(f'\n==> {hits} zero-cost absorbing perturbations found')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
