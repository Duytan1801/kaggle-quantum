#!/usr/bin/env python3
"""chem_ands.py -- decode the structure of a V33 plan's 68 cached bank ANDs.

Each row of P['ands'] is six byte-indices into the growing bank library:

    row[0:3] -> u = XOR of gens[row[i]]      (255 = "skip")
    row[3:6] -> v = XOR of gens[row[i]]

`gens` starts as the 7 bank bits (gens[0..6]); row i defines
gens[7+i] = u AND v.  So a cached feature is a PRODUCT of two GF(2)
combinations of bank-only functions, and later rows may reuse earlier ones.

This tool prints the dependency structure so we can see HOW a solver builds
the bank (which is the part we would have to re-derive ourselves).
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
BANK = ADDR >> 4


def bank_bit(i):
    return np.array([(b >> i) & 1 for b in range(77)], bool)[BANK]


def main() -> int:
    ks = [int(a) for a in sys.argv[1:]] or [12]
    d = V33.decode()
    for k in ks:
        p = d['plans'][k]
        gens = [bank_bit(i) for i in range(7)]
        print(f'=== plan k={k}  nP={len(p["U"])}  cols={p["cols"]}')
        deg = []
        for r, row in enumerate(p['ands']):
            u = np.zeros(NV, bool)
            v = np.zeros(NV, bool)
            for i in row[:3]:
                if i != 255:
                    u ^= gens[i]
            for i in row[3:]:
                if i != 255:
                    v ^= gens[i]
            f = u & v
            gens.append(f)
            # ANF degree of the function in the 7 bank bits
            deg.append(anf_degree(f))
        # degree histogram
        h = {}
        for x in deg:
            h[x] = h.get(x, 0) + 1
        print(f'  cached AND degree histogram (in bank bits): {dict(sorted(h.items()))}')
        print(f'  first 12 rows (indices): {[list(map(int, r)) for r in p["ands"][:12]]}')
        print(f'  last 6 rows  (indices): {[list(map(int, r)) for r in p["ands"][-6:]]}')
        # how many rows use only the 7 bank bits?
        pure = sum(1 for r in p['ands'] if all(i < 7 or i == 255 for i in r))
        print(f'  rows whose factors use ONLY the 7 bank bits: {pure}/68')
        # how many distinct gens are referenced overall
        refs = set()
        for r in p['ands']:
            refs |= {int(i) for i in r if i != 255}
        print(f'  distinct gens referenced: {len(refs)} (max index {max(refs)})')
        # product factor sizes
        uu = [int(u.sum()) for u in p['U']]
        vv = [int(v.sum()) for v in p['V']]
        rr = [int(r.sum()) for r in p['R']]
        print(f'  |U| per product: min {min(uu)} max {max(uu)} mean {np.mean(uu):.1f}')
        print(f'  |V| per product: min {min(vv)} max {max(vv)} mean {np.mean(vv):.1f}')
        print(f'  |R| per output:  min {min(rr)} max {max(rr)} mean {np.mean(rr):.1f}')
        fan = [int(m.sum()) for m in p['M']]
        print(f'  outputs per product: min {min(fan)} max {max(fan)} mean {np.mean(fan):.1f}')
    return 0


def anf_degree(f: np.ndarray) -> int:
    """degree of a 77-vector function in the 7 bank bits (via ANF mobius)"""
    a = f.astype(np.uint8).copy()
    for i in range(7):
        step = 1 << i
        for j in range(0, 77, step * 2):
            a[j:j + step] ^= a[j + step:j + 2 * step]
    d = 0
    for x in range(77):
        if a[x]:
            d = max(d, bin(x).count('1'))
    return d


if __name__ == '__main__':
    raise SystemExit(main())
