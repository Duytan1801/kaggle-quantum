#!/usr/bin/env python3
"""chem_qspan.py -- is the group-start target in the WIRED scheme's span, up to
the dead-word freedom?

The wired scheme that goodpjw2008 uses for ten of the fifteen batches caches 82
features, each an AND of two combinations of ADDRESS bits.  Its products
therefore span exactly the space of QUADRATIC functions of the 11 address bits
(65-dimensional on the 1,219 valid addresses), and a batch is loadable in that
scheme only if its word delta D_i lies in that space.

The five group-start batches do not.  The only freedom left is the DEAD-WORD
freedom: at an address whose orbital amplitude is zero the word value is
irrelevant, so the word table may be changed there (goodpjw2008's word
descent).  Hence the exact question:

    is  D_i  -  (its best quadratic approximation)  supported ONLY on the dead
    addresses of that batch?

If yes, the batch can be moved into the wired scheme by a word descent, and
the H48 lane is open.  If no, the 82-feature scheme is algebraically
impossible for that batch and the lane is closed for it.

This tool measures that exactly, for every batch and every output bit.

Usage: chem_qspan.py <tree-dir> [batch ...]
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


def monomial_masks(max_degree=2):
    x = [CE.fun((ADDR >> i) & 1) for i in range(NADDR)]
    out = [ALL] + x
    for i in range(NADDR):
        for j in range(i + 1, NADDR):
            out.append(x[i] & x[j])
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


def bits_of(f):
    return np.unpackbits(np.frombuffer(f.to_bytes((NV + 7) // 8, 'little'),
                                       dtype=np.uint8), bitorder='little')[:NV].astype(bool)


def amplitudes(npz):
    z = np.load(npz)
    W = np.asarray(z['angle_words'], dtype=np.float64)
    edges = z['tree_edges']
    AMP = np.zeros((NV, 75))
    vec = np.zeros((NV, 76))
    vec[:, 0] = 1.0
    for r, (p, c) in enumerate(edges):
        AMP[:, r] = np.abs(vec[:, p])
        th = np.pi * W[:, r] / 64
        pv, cv = vec[:, p].copy(), vec[:, c].copy()
        vec[:, p] = np.cos(th) * pv - np.sin(th) * cv
        vec[:, c] = np.sin(th) * pv + np.cos(th) * cv
    return AMP


def main() -> int:
    tree = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / 'work/trees/v153/dfthcsos')
    ks = [int(a) for a in sys.argv[2:]] or list(range(15))
    z = np.load(tree / 'submission.npz')
    W = np.asarray(z['angle_words'], dtype=np.int64)
    AMP = amplitudes(tree / 'submission.npz')
    dead_col = AMP < 1e-9
    piv, red = rank_and_reduce(monomial_masks(2))
    print(f'quadratic space: rank {len(piv)} on the valid addresses')
    print(f'{"k":>3s} {"dead addr":>10s} {"D_i in quad":>11s} {"residual only on dead":>22s} '
          f'{"residual support":>16s}')
    for k in ks:
        dead = dead_col[:, 5 * k:5 * k + 5].any(axis=1)
        inq = 0
        ok_dead = 0
        sup = []
        for j in range(5):
            col = 5 * k + j
            for i in range(7):
                bit = ((W[:, col] >> i) & 1).astype(bool)
                prev = (np.zeros(NV, bool) if k == 0
                        else ((W[:, col - 5] >> i) & 1).astype(bool))
                d = CE.fun(bit ^ prev)
                r = red(d)
                if r == 0:
                    inq += 1
                    sup.append(0)
                    continue
                rb = bits_of(r)
                sup.append(int(rb.sum()))
                if (rb & ~dead).sum() == 0:
                    ok_dead += 1
        print(f'{k:3d} {int(dead.sum()):10d} {inq:11d} {ok_dead:22d} '
              f'{int(np.median(sup)):16d}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
