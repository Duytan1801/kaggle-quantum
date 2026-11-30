#!/usr/bin/env python3
"""chem_zero.py -- how many cached features are ZERO (pure padding)?

The plan's `ands` array has a FIXED width (68 rows).  The emitter computes
every one of them with a CCX (`cache(up(u), up(v))`), even when u AND v is the
zero function -- in which case the ancilla stays 0, the feature is useless,
and the CCX is pure waste that the official verifier still counts.

If the solver padded its bank with zero rows, every loader is paying for
them.  This tool reports, per plan, how many rows are zero and whether the
zeros are trailing padding.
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
    ks = [int(a) for a in sys.argv[1:]] or sorted(V33.decode()['plans'])
    d = V33.decode()
    plans = d['plans']
    tot_zero = tot_rows = 0
    for k in ks:
        p = plans[k]
        gens = [bank_bit(i) for i in range(7)]
        zero_flags = []
        for row in p['ands']:
            u = np.zeros(NV, bool)
            v = np.zeros(NV, bool)
            for i in row[:3]:
                if i != 255:
                    u ^= gens[int(i)]
            for i in row[3:]:
                if i != 255:
                    v ^= gens[int(i)]
            f = u & v
            gens.append(f)
            zero_flags.append(not f.any())
        nzero = sum(zero_flags)
        # trailing?
        trail = 0
        for z in reversed(zero_flags):
            if z:
                trail += 1
            else:
                break
        tot_zero += nzero
        tot_rows += len(zero_flags)
        # would dropping them change the products?  (a product factor that
        # includes a zero feature contributes nothing)
        used = set()
        for u, v in zip(p['U'], p['V']):
            used |= set(np.nonzero(u)[0].tolist())
            used |= set(np.nonzero(v)[0].tolist())
        for r in p['R']:
            used |= set(np.nonzero(r)[0].tolist())
        and_idx = set(range(17, 85))
        dead_used = sum(1 for z, idx in zip(zero_flags, range(17, 85))
                        if z and idx in used)
        print(f'k={k:2d}: zero bank-AND rows {nzero}/68 (trailing {trail}), '
              f'zero rows referenced by products/R: {dead_used}, '
              f'-> saving {nzero} CCX' + ('  (all trailing padding)' if trail == nzero else ''))
    print(f'\nTOTAL: {tot_zero}/{tot_rows} cached bank ANDs are the ZERO function '
          f'-> {tot_zero} wasted CCX over {len(ks)} loaders '
          f'({tot_zero * 2} of the T = 2*sum(CCX) + 6500 budget)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
