#!/usr/bin/env python3
"""chem_trivial.py -- are any of a plan's PRODUCTS trivial?

A product in the plan is  g = (u . features) AND (v . features), and the
emitter spends one CCX on it.  But:

  * if u or v is the ZERO function, the product is identically zero and the
    CCX is pure waste;
  * if u or v is the CONSTANT ONE function, the product equals the other
    factor, which is LINEAR in the features -- it can be folded into the
    linear rest R (CNOTs are free: the chemistry cost model counts only
    Toffolis) and the CCX disappears.

Either case is a free Toffoli saving on EVERY loader we re-emit.

Usage: chem_trivial.py [batch ...]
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


def fun(f) -> int:
    return int.from_bytes(np.packbits(np.asarray(f, bool), bitorder='little').tobytes(), 'little')


def bank_bit(i):
    return fun(np.array([(b >> i) & 1 for b in range(77)], bool)[BANK])


def build_features(p):
    """-> list of 99 feature functions (ints) for a V33 plan"""
    feats = [ALL]                                   # 0: constant
    for i in range(11):                             # 1..11: address bits
        feats.append(fun((ADDR >> i) & 1))
    for x, y in QUADS:                              # 12..16
        feats.append(fun((LOW >> x) & 1 & (LOW >> y)))
    # 17..84: the 68 cached bank ANDs
    gens = [bank_bit(i) for i in range(7)]
    for row in p['ands']:
        u = v = 0
        for i in row[:3]:
            if i != 255:
                u ^= gens[int(i)]
        for i in row[3:]:
            if i != 255:
                v ^= gens[int(i)]
        gens.append(u & v)
        feats.append(gens[-1])
    # 85..90: the 6 fixed low ANDs
    for s, t in LOW_ANDS:
        u = ALL
        for x in s:
            u &= fun((LOW >> x) & 1)
        feats.append(u & fun((LOW >> t) & 1))
    # 91..98: the 8 mixed features
    c1, c2 = p['cols']
    for g in range(8):
        col = c1 if g < 4 else c2
        bankmask = 0
        for b in range(77):
            if p['B'][g][b]:
                bankmask |= 1 << b
        feats.append(bankmask & fun(LOW == col))
    return feats


def combo(feats, mask) -> int:
    v = 0
    for i in np.nonzero(mask)[0]:
        v ^= feats[int(i)]
    return v


def main() -> int:
    ks = [int(a) for a in sys.argv[1:]] or sorted(V33.decode()['plans'])
    d = V33.decode()
    plans = d['plans']
    tot_zero = tot_one = 0
    for k in ks:
        p = plans[k]
        feats = build_features(p)
        nz = no = 0
        zero_list, one_list = [], []
        for idx, (u, v, m) in enumerate(zip(p['U'], p['V'], p['M'])):
            fu, fv = combo(feats, u), combo(feats, v)
            if fu == 0 or fv == 0:
                nz += 1
                zero_list.append(idx)
            elif fu == ALL or fv == ALL:
                no += 1
                one_list.append(idx)
        tot_zero += nz
        tot_one += no
        print(f'k={k:2d}: products {len(p["U"]):3d} | zero-factor (waste) {nz} '
              f'| one-factor (foldable into R) {no} | usable {len(p["U"]) - nz - no}')
        if zero_list:
            print(f'      zero-factor product indices: {zero_list}')
        if one_list:
            print(f'      one-factor product indices: {one_list}')
    print(f'\nTOTAL over {len(ks)} loaders: {tot_zero} zero-factor products '
          f'(pure waste) + {tot_one} one-factor products (foldable into the '
          f'free linear rest) = {tot_zero + tot_one} removable CCX')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
