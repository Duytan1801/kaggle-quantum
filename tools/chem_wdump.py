#!/usr/bin/env python3
"""chem_wdump.py -- structural dump of a V33 window loader.

Prints, for every A (feature) and W (product) step, the QUANTUM structure of
its two factor masks:
  * which qubits appear in u and in v (address bits 0..10, QUAD 17+7j,
    word-register 11+7j+i, or computed-feature ancillas),
  * the number of terms,
  * the live-window position (how many features are live at that point).

This is what tells us WHY the window loader needs 144 feature CCX and
whether a cheaper factorisation exists.

Usage: chem_wdump.py <batch> [maxsteps]
"""
from __future__ import annotations

import pathlib
import sys

import numpy as np

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
sys.path.insert(0, str(ROOT / 'work/tools'))
import chem_v33 as V33                                     # noqa: E402

ADDR_Q = set(range(11))
QUAD_Q = {17 + 7 * j for j in range(5)}
WORD_Q = {11 + 7 * j + i for j in range(5) for i in range(6)}


def bits(x: bytes):
    v = np.unpackbits(np.frombuffer(x, np.uint8), bitorder='little')
    return frozenset(np.nonzero(v[:128])[0].tolist()), bool(v[128])


def parse_window(b: bytes):
    steps = []
    i = 0
    while b[i] != 3:
        if b[i] < 2:
            p = i + (2 if b[i] == 0 else 5)
            u = bits(b[p:p + 17])
            v = bits(b[p + 17:p + 34])
            if b[i] == 0:
                steps.append(('A', b[i + 1], u, v))
            else:
                m = int.from_bytes(b[i + 1:i + 5], 'little')
                steps.append(('W', m, u, v))
            i = p + 34
        else:
            q = b[i + 1]
            m = int.from_bytes(b[i + 2:i + 6], 'little')
            n = int.from_bytes(b[i + 40:i + 42], 'little')
            steps.append(('D', q, m, n))
            i += 42 + 2 * n
    return steps


def describe(mask):
    s, c = mask
    parts = []
    addr = sorted(s & ADDR_Q)
    quad = sorted(s & QUAD_Q)
    word = sorted(s & WORD_Q)
    other = sorted(s - ADDR_Q - QUAD_Q - WORD_Q)
    if addr:
        parts.append(f'addr{addr}')
    if quad:
        parts.append(f'quad{quad}')
    if word:
        parts.append(f'word{word}')
    if other:
        parts.append(f'feat{other}')
    if c:
        parts.append('CONST1')
    return '+'.join(parts) if parts else 'ZERO'


def main() -> int:
    k = int(sys.argv[1]) if len(sys.argv) > 1 else 11
    lim = int(sys.argv[2]) if len(sys.argv) > 2 else 40
    d = V33.decode()
    steps = parse_window(d['windows'][k])
    live = set()
    print(f'=== window loader k={k}: {len(steps)} steps')
    nfeat = 0
    for idx, s in enumerate(steps):
        if s[0] == 'A':
            u, v = s[2], s[3]
            print(f'{idx:4d} A anc={s[1]:3d} |u|={len(u):2d} |v|={len(v):2d} '
                  f'u=[{describe(u)}] v=[{describe(v)}]  live={len(live)}')
            live.add(s[1])
            nfeat += 1
        elif s[0] == 'W':
            u, v = s[2], s[3]
            outs = bin(s[1]).count('1')
            print(f'{idx:4d} W out={outs:2d} |u|={len(u):2d} |v|={len(v):2d} '
                  f'u=[{describe(u)}] v=[{describe(v)}]  live={len(live)}')
        else:
            print(f'{idx:4d} D q={s[1]:3d} maskbits={bin(s[2]).count("1"):2d} '
                  f'n={s[3]}  live={len(live)}')
            live.discard(s[1])
        if idx >= lim:
            print('...')
            break
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
