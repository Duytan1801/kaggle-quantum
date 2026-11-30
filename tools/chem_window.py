#!/usr/bin/env python3
"""chem_window.py -- decode goodpjw2008's V33 "window" loaders (batches 1,5,7,11).

The window scheme is a tiny register machine:

    opcode 0 (A): compute a feature  -> CCX(qa, qb, ancilla)
    opcode 1 (W): add a word product -> CCX(qa, qb, out) + fan-out CXs
    opcode 3 (D): release a feature  -> HMR + CZ pairs

A W step carries the two 17-byte feature masks (u, v) and a 30-bit output
mask.  TWO QUESTIONS MATTER for H48:

  1. how many DISTINCT (u, v) pairs are there?  Products with the same pair
     and different output masks can be MERGED into one CCX with a wider fan-out
     (one product, many outputs) -- the plan format supports that directly
     (P['M'] is a 30-bit mask), so the wired scheme could reproduce the
     window loader with nP = #distinct pairs.
  2. which qubits do the features live on?  The plan's static feature basis is
     {1, 11 address bits, 5 QUADs, 68 bank ANDs, 6 low ANDs, 8 mixed}; the
     window's features are qubit masks, so we can ask whether each window
     feature is expressible in a plan-style bank.

Usage: chem_window.py [batch ...]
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


def bits(x: bytes):
    """-> (frozenset of qubit indices, bool constant)"""
    v = np.unpackbits(np.frombuffer(x, np.uint8), bitorder='little')
    return frozenset(np.nonzero(v[:128])[0].tolist()), bool(v[128])


def parse_window(b: bytes):
    """-> list of steps: ('A', ancilla, u, v) | ('W', mask, u, v) | ('D', ...)"""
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
            q, m = b[i + 1], int.from_bytes(b[i + 2:i + 6], 'little')
            n = int.from_bytes(b[i + 40:i + 42], 'little')
            steps.append(('D', q, m, n))
            i += 42 + 2 * n
    return steps


def main() -> int:
    ks = [int(a) for a in sys.argv[1:]] or [1, 5, 7, 11]
    d = V33.decode()
    for k in ks:
        b = d['windows'][k]
        steps = parse_window(b)
        nA = sum(1 for s in steps if s[0] == 'A')
        nW = sum(1 for s in steps if s[0] == 'W')
        nD = sum(1 for s in steps if s[0] == 'D')
        pairs = {}
        for s in steps:
            if s[0] == 'W':
                key = (s[2], s[3])
                pairs.setdefault(key, []).append(s[1])
        # how many outputs does each distinct pair feed?
        fan = []
        for key, masks in pairs.items():
            union = 0
            for m in masks:
                union |= m
            fan.append((bin(union).count('1'), len(masks)))
        fan.sort(reverse=True)
        print(f'--- window loader k={k}: {len(b)} bytes')
        print(f'    steps: A={nA} (compute)  W={nW} (word product)  D={nD} (release)')
        print(f'    CCX count = A + W = {nA + nW}')
        print(f'    DISTINCT (u,v) pairs = {len(pairs)}   '
              f'(if all could be planned: {82 + len(pairs)} CCX vs {nA + nW})')
        print(f'    outputs fed per distinct pair: max {fan[0][0] if fan else 0}, '
              f'mean {np.mean([f[0] for f in fan]):.2f}, '
              f'pairs with >1 mask: {sum(1 for f in fan if f[1] > 1)}')
        # which qubit indices appear as features?
        qset = set()
        for s in steps:
            if s[0] in ('A', 'W'):
                qset |= s[2][0] | s[3][0]
        print(f'    feature qubits used: {sorted(qset)}')
        consts = sum(1 for s in steps if s[0] in ('A', 'W') and (s[2][1] or s[3][1]))
        print(f'    steps using the constant bit: {consts}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
