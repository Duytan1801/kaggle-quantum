#!/usr/bin/env python3
"""chem_deg2.py -- algebraic degree of the chemistry word deltas (exact).

A loader for batch k must implement  D_i(a) = words_k(a) XOR words_{k-1}(a)
for 30 word bits i, as a function of the 11 address bits on the 1,219 valid
addresses.  The "wired" scheme that goodpjw2008 uses for ten of the fifteen
batches has only 82 cached features, each an AND of two combinations of
ADDRESS bits, i.e. its products span the space of QUADRATIC functions of the
address bits.  If a batch's target is not quadratic, the wired scheme cannot
express it at all, whatever the word table -- and the batch needs a deeper
cascade (which is exactly what the sliding group-start loaders do).

This tool answers, exactly, for every batch and every output bit:
  * the minimum degree d such that D_i lies in the span of all monomials of
    degree <= d in the 11 address bits, evaluated on the valid addresses.

Usage: chem_deg2.py <tree-dir> [batch ...]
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
NADDR = 11
ALL = CE.ALL
ADDR = CE.ADDR


def monomial_masks(max_degree):
    """values (as int masks over the 1219 addresses) of all monomials of
    degree <= max_degree in the 11 address bits."""
    x = [CE.fun((ADDR >> i) & 1) for i in range(NADDR)]
    out = [ALL]
    for i in range(NADDR):
        out.append(x[i])
    idx = list(range(NADDR))
    cur = [(i,) for i in idx]
    d = 1
    while d < max_degree:
        nxt = []
        for m in cur:
            for i in idx:
                if i > m[-1]:
                    nxt.append(m + (i,))
        for m in nxt:
            v = ALL
            for i in m:
                v &= x[i]
            out.append(v)
        cur = nxt
        d += 1
    return out


def rank_and_reduce(masks):
    piv = {}

    def add(v):
        v = int(v)
        while v:
            b = v.bit_length() - 1
            row = piv.get(b)
            if row is None:
                piv[b] = v
                return True
            v ^= row
        return False

    for m in masks:
        add(m)

    def red(v):
        v = int(v)
        while v:
            b = v.bit_length() - 1
            row = piv.get(b)
            if row is None:
                return v
            v ^= row
        return 0

    return piv, red


def main() -> int:
    tree = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / 'work/trees/v153/dfthcsos')
    ks = [int(a) for a in sys.argv[2:]] or list(range(15))
    z = np.load(tree / 'submission.npz')
    W = np.asarray(z['angle_words'], dtype=np.int64)
    # deltas per batch
    deltas = {}
    for k in ks:
        ds = []
        for j in range(5):
            col = 5 * k + j
            for i in range(7):
                bit = ((W[:, col] >> i) & 1).astype(bool)
                prev = (np.zeros(NV, bool) if k == 0
                        else ((W[:, col - 5] >> i) & 1).astype(bool))
                ds.append(CE.fun(bit ^ prev))
        deltas[k] = ds
    # monomial spaces by degree
    masks = {d: monomial_masks(d) for d in (2, 3, 4, 5, 6)}
    pivs = {}
    for d, ms in masks.items():
        pivs[d] = rank_and_reduce(ms)
        print(f'degree <= {d}: {len(ms)} monomials, rank {len(pivs[d][0])} on the valid addresses')
    print()
    for k in ks:
        degs = []
        for v in deltas[k]:
            deg = None
            for d in (2, 3, 4, 5, 6):
                if pivs[d][1](v) == 0:
                    deg = d
                    break
            degs.append(deg if deg is not None else '>6')
        print(f'k={k:2d}: delta degrees {dict(sorted(Counter(map(str, degs)).items()))}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
