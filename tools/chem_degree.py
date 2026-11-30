#!/usr/bin/env python3
"""chem_degree.py -- algebraic degree of the chemistry word deltas.

Each loader must implement D_i(a) = words_k(a) XOR words_{k-1}(a) for 30 word
bits i, as a function of the 11 address bits.  A quadratic gate (Toffoli) can
raise the algebraic degree by at most one, so the ANF degree of D_i is a
cheap structural measure of how deep the loader's cascade has to be.

We fill the 13 invalid (bank, low) cells with 0 and take the full ANF over
2^11 points (a don't-care completion, so the degree is an upper bound on the
true one).

Usage: chem_degree.py <tree-dir> [batch ...]
"""
from __future__ import annotations

import pathlib
import sys

import numpy as np

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
sys.path.insert(0, str(ROOT / 'work/toolchain/kickmix'))
sys.path.insert(0, str(ROOT / 'work/tools'))
import chem_extract as CE                                  # noqa: E402

NV = 1219
N = 2048
ADDR = np.arange(NV)


def anf(fbits):
    """ANF (Möbius transform) of a function given on 2^11 points."""
    a = fbits.astype(np.uint8).copy()
    for i in range(11):
        step = 1 << i
        idx = np.arange(N)
        sel = np.nonzero((idx & step) != 0)[0]
        a[sel] ^= a[sel ^ step]
    return a


def degree(a):
    """max degree of the monomials present in an ANF array."""
    idx = np.nonzero(a)[0]
    if len(idx) == 0:
        return 0
    # monomial index: bit i set -> variable x_i
    deg = np.zeros(len(idx), dtype=int)
    for i in range(11):
        deg += ((idx >> i) & 1)
    return int(deg.max())


def main() -> int:
    tree = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / 'work/trees/v153/dfthcsos')
    ks = [int(a) for a in sys.argv[2:]] or list(range(15))
    z = np.load(tree / 'submission.npz')
    W = np.asarray(z['angle_words'], dtype=np.int64)
    for k in ks:
        degs = []
        for j in range(5):
            col = 5 * k + j
            for i in range(7):
                bit = ((W[:, col] >> i) & 1).astype(np.uint8)
                prev = (np.zeros(NV, np.uint8) if k == 0
                        else ((W[:, col - 5] >> i) & 1).astype(np.uint8))
                d = bit ^ prev
                full = np.zeros(N, np.uint8)
                full[:NV] = d
                degs.append(degree(anf(full)))
        # also the degree of the raw word function (not the delta)
        wdegs = []
        for j in range(5):
            col = 5 * k + j
            for i in range(7):
                bit = ((W[:, col] >> i) & 1).astype(np.uint8)
                full = np.zeros(N, np.uint8)
                full[:NV] = bit
                wdegs.append(degree(anf(full)))
        print(f'k={k:2d}: delta degrees {dict(sorted(Counter(degs).items()))} '
              f'max {max(degs)} | word degrees max {max(wdegs)}')
    return 0


from collections import Counter    # noqa: E402


if __name__ == '__main__':
    raise SystemExit(main())
