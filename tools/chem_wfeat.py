#!/usr/bin/env python3
"""chem_wfeat.py -- analyse the window loader's features and products.

The window loader (goodpjw2008 V33, batches 1,5,7,11) is a sliding-window
program: 144 feature computations (A), 96 word products (W), 143 releases (D).

For H48 the decisive question is whether the window loader can be RE-EXPRESSED
as a *plan* (the wired scheme), because the plan costs

        82 (68 bank ANDs + 6 low ANDs + 8 mixed) + nP

while the window loader costs 144 + 96 = 240.  With only 96 distinct product
pairs, a plan would cost 82 + 96 = 178 -- a 62-CCX saving per loader.

A plan's factors u, v must be GF(2) COMBINATIONS of the plan's 99 static
features, so we need to know:

  * what the window's 144 computed features are as FUNCTIONS of the address,
  * whether they are bank-only / low-only / mixed,
  * the dimension of the span of all factor combinations the products use.

Usage: chem_wfeat.py [batch ...]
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
BANK, LOW = ADDR >> 4, ADDR & 15
ALL = (1 << NV) - 1
QUADS = [(0, 1), (0, 2), (1, 2), (0, 3), (1, 3)]
LOW_ANDS = [((2,), 3), ((0, 1), 2), ((0, 1), 3), ((0, 2), 3), ((1, 2), 3), ((0, 1, 2), 3)]


def bits(x: bytes):
    v = np.unpackbits(np.frombuffer(x, np.uint8), bitorder='little')
    return frozenset(np.nonzero(v[:128])[0].tolist()), bool(v[128])


def fun(f) -> int:
    return int.from_bytes(np.packbits(np.asarray(f, bool), bitorder='little').tobytes(), 'little')


def f_bit(i):
    return fun((ADDR >> i) & 1)


def f_low(i):
    return fun((LOW >> i) & 1)


class GF2:
    """tiny GF(2) span with integer masks"""

    def __init__(self):
        self.piv = {}

    def add(self, v: int) -> int:
        v = int(v)
        while v:
            b = v.bit_length() - 1
            row = self.piv.get(b)
            if row is None:
                self.piv[b] = v
                return v
            v ^= row
        return 0

    def reduce(self, v: int) -> int:
        v = int(v)
        while v:
            b = v.bit_length() - 1
            row = self.piv.get(b)
            if row is None:
                return v
            v ^= row
        return 0

    def contains(self, v: int) -> bool:
        return self.reduce(v) == 0

    def __len__(self):
        return len(self.piv)


def analyse(k: int):
    d = V33.decode()
    b = d['windows'][k]
    # ---- initial qubit functions --------------------------------------
    qfun = {}
    for i in range(11):
        qfun[i] = f_bit(i)
    for j, (x, y) in enumerate(QUADS):
        qfun[17 + 7 * j] = fun((LOW >> x) & 1 & (LOW >> y))
    # word qubits hold the incoming state: not needed for feature algebra
    OUTQ = []
    for j in range(5):
        for i in range(6):
            OUTQ.append(11 + 7 * j + i)

    def combo(mask):
        s, c = mask
        v = 0
        for q in s:
            v ^= qfun.get(q, 0)
        if c:
            v ^= ALL
        return v

    steps = []
    i = 0
    while b[i] != 3:
        if b[i] < 2:
            p = i + (2 if b[i] == 0 else 5)
            u = bits(b[p:p + 17])
            v = bits(b[p + 17:p + 34])
            if b[i] == 0:
                anc = b[i + 1]
                qfun[anc] = combo(u) & combo(v)
                steps.append(('A', anc, u, v))
            else:
                m = int.from_bytes(b[i + 1:i + 5], 'little')
                steps.append(('W', m, u, v))
            i = p + 34
        else:
            q = b[i + 1]
            m = int.from_bytes(b[i + 2:i + 6], 'little')
            steps.append(('D', q, m, None))
            qfun[q] = 0          # released
            n = int.from_bytes(b[i + 40:i + 42], 'little')
            i += 42 + 2 * n

    # ---- classify the computed features (AT CREATION TIME) --------------
    bank_only = low_only = mixed = other = 0
    feats = []
    qfun3 = {}
    for i in range(11):
        qfun3[i] = f_bit(i)
    for j, (x, y) in enumerate(QUADS):
        qfun3[17 + 7 * j] = fun((LOW >> x) & 1 & (LOW >> y))

    def combo3(mask):
        s, c = mask
        v = 0
        for q in s:
            v ^= qfun3.get(q, 0)
        if c:
            v ^= ALL
        return v

    for s in steps:
        if s[0] == 'A':
            f = combo3(s[2]) & combo3(s[3])
            qfun3[s[1]] = f
            if f == 0:
                continue
            feats.append(f)
            v = np.unpackbits(np.frombuffer(f.to_bytes((NV + 7) // 8, 'little'), np.uint8),
                              bitorder='little')[:NV]
            rows = np.zeros((77, 16), bool)
            rows.reshape(-1)[:NV] = v
            is_bank = all((rows[:, l] == rows[:, 0]).all() for l in range(16))
            is_low = all((rows[:, l] == rows[:, 0]).all() for l in range(16))
            if is_bank:
                bank_only += 1
            elif is_low:
                low_only += 1
            else:
                nz = [l for l in range(16) if rows[:, l].any()]
                if len(nz) <= 2:
                    mixed += 1
                else:
                    other += 1
        elif s[0] == 'D':
            qfun3[s[1]] = 0
    print(f'=== window loader k={k}')
    print(f'  computed features (A steps): bank-only {bank_only}, low-only {low_only}, '
          f'mixed(<=2 low cols) {mixed}, other {other}, distinct {len(set(feats))}')
    af = GF2()
    for f in feats:
        af.add(f)
    print(f'  span of the atomic computed features: dim {len(af)}')

    # ---- span of the factor combinations used by the W steps -----------
    # recompute the live-feature functions step by step (features are
    # released, so the span must be computed on the fly)
    qfun2 = {}
    for i in range(11):
        qfun2[i] = f_bit(i)
    for j, (x, y) in enumerate(QUADS):
        qfun2[17 + 7 * j] = fun((LOW >> x) & 1 & (LOW >> y))

    def combo2(mask):
        s, c = mask
        v = 0
        for q in s:
            v ^= qfun2.get(q, 0)
        if c:
            v ^= ALL
        return v

    fac = GF2()
    wsteps = []
    for s in steps:
        if s[0] == 'A':
            qfun2[s[1]] = combo2(s[2]) & combo2(s[3])
        elif s[0] == 'W':
            fu, fv = combo2(s[2]), combo2(s[3])
            fac.add(fu)
            fac.add(fv)
            wsteps.append((fu, fv, s[1]))
        else:
            qfun2[s[1]] = 0
    print(f'  span of the W-step factor functions: dim {len(fac)} '
          f'(plan basis has 99 slots: 1 + 11 addr + 5 QUAD + 68 bank AND + 6 low AND + 8 mixed)')

    # how many of the 96 products use factors from a SMALL common set?
    atom = {}
    for fu, fv, m in wsteps:
        for f in (fu, fv):
            atom[f] = atom.get(f, 0) + 1
    vals = sorted(atom.values(), reverse=True)
    print(f'  distinct factor functions used by the products: {len(atom)}; '
          f'usage counts (top 10): {vals[:10]}')

    # product functions: are they distinct? do masks overlap?
    prods = [(fu & fv, m) for fu, fv, m in wsteps]
    pg = GF2()
    for g, m in prods:
        pg.add(g)
    print(f'  product functions: {len(prods)} steps, distinct product functions {len(pg)}')
    # per-output coverage
    cover = [0] * 30
    for g, m in prods:
        for j in range(30):
            if m >> j & 1:
                cover[j] += 1
    print(f'  products per output: min {min(cover)} max {max(cover)} mean {np.mean(cover):.1f}')
    return dict(k=k, steps=steps, wsteps=wsteps, dim=len(fac), atoms=len(atom))


def main() -> int:
    ks = [int(a) for a in sys.argv[1:]] or [11]
    for k in ks:
        analyse(k)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
