#!/usr/bin/env python3
"""chem_wtriv.py -- triviality scan of the WINDOW loaders (batches 1,5,7,11).

The window loader spends 144 CCX computing features (A steps) and 96 CCX
adding word products (W steps).  Two cheap wins are possible if a step is
degenerate:

  * an A step whose two factors include the CONSTANT ONE computes a LINEAR
    function of the live features -> it can be built from CNOTs (free) and
    the CCX disappears;
  * a W step whose two factors include the CONSTANT ONE adds a LINEAR
    function -> it can be folded into the output's linear rest (CNOTs, free)
    and the CCX disappears;
  * a step with a ZERO factor is pure waste.

Usage: chem_wtriv.py [batch ...]
"""
from __future__ import annotations

import pathlib
import sys

import numpy as np

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
sys.path.insert(0, str(ROOT / 'work/tools'))
import chem_v33 as V33                                     # noqa: E402

NV = 1219
ADDR = np.arange(NV)
ALL = (1 << NV) - 1
QUADS = [(0, 1), (0, 2), (1, 2), (0, 3), (1, 3)]


def bits(x: bytes):
    v = np.unpackbits(np.frombuffer(x, np.uint8), bitorder='little')
    return frozenset(np.nonzero(v[:128])[0].tolist()), bool(v[128])


def fun(f) -> int:
    return int.from_bytes(np.packbits(np.asarray(f, bool), bitorder='little').tobytes(), 'little')


def main() -> int:
    ks = [int(a) for a in sys.argv[1:]] or [1, 5, 7, 11]
    d = V33.decode()
    for k in ks:
        b = d['windows'][k]
        qfun = {}
        for i in range(11):
            qfun[i] = fun((ADDR >> i) & 1)
        for j, (x, y) in enumerate(QUADS):
            qfun[17 + 7 * j] = fun(((ADDR & 15) >> x) & 1 & ((ADDR & 15) >> y) & 1)

        def combo(mask):
            s, c = mask
            v = 0
            for q in s:
                v ^= qfun.get(q, 0)
            if c:
                v ^= ALL
            return v

        a_zero = a_one = w_zero = w_one = 0
        i = 0
        while b[i] != 3:
            if b[i] < 2:
                p = i + (2 if b[i] == 0 else 5)
                fu, fv = combo(bits(b[p:p + 17])), combo(bits(b[p + 17:p + 34]))
                if b[i] == 0:
                    if fu == 0 or fv == 0:
                        a_zero += 1
                    elif fu == ALL or fv == ALL:
                        a_one += 1
                    qfun[b[i + 1]] = fu & fv
                else:
                    if fu == 0 or fv == 0:
                        w_zero += 1
                    elif fu == ALL or fv == ALL:
                        w_one += 1
                i = p + 34
            else:
                qfun[b[i + 1]] = 0
                n = int.from_bytes(b[i + 40:i + 42], 'little')
                i += 42 + 2 * n
        print(f'k={k:2d}: A steps with zero factor {a_zero}, with ONE factor '
              f'(linear -> CNOT) {a_one} | W steps with zero factor {w_zero}, '
              f'with ONE factor (linear -> fold into rest) {w_one}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
