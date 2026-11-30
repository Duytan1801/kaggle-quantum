#!/usr/bin/env python3
"""chem_used.py -- which cached features does a V33 plan actually USE?

A V33 plan carries 68 cached bank ANDs, 6 fixed low ANDs and 8 mixed
features.  The emitter computes ALL of them unconditionally
(`for row in P['ands'][:nb]: ... cache(...)`), so every unused cached
feature is a wasted CCX.

Feature index layout (non-early plan, nf = 99):
     0        constant
     1..11    the 11 address bits (selection register)
    12..16    the 5 QUAD features
    17..84    the 68 cached bank ANDs          <- solver chosen
    85..90    the 6 fixed low ANDs
    91..98    the 8 mixed features             <- solver chosen

The products use U/V masks over those 99 slots; the linear rest R uses them
too.  Any cached feature that appears in NEITHER is dead weight: the loader
can be re-emitted without it and the circuit gets one CCX cheaper.

Usage: chem_used.py [batch ...]
"""
from __future__ import annotations

import sys

import numpy as np

ROOT = __import__('pathlib').Path('/home/bandoc/Downloads/opencode')
sys.path.insert(0, str(ROOT / 'work/tools'))
import chem_v33 as V33                                     # noqa: E402

IDX_CONST = 0
IDX_SEL = range(1, 12)
IDX_QUAD = range(12, 17)
IDX_AND = range(17, 85)
IDX_LOW = range(85, 91)
IDX_MIX = range(91, 99)


def main() -> int:
    ks = [int(a) for a in sys.argv[1:]] or sorted(V33.decode()['plans'])
    d = V33.decode()
    plans = d['plans']
    tot_ands = tot_used_ands = 0
    for k in ks:
        p = plans[k]
        nf = 100 if p['early'] else 99
        used = set()
        for u, v in zip(p['U'], p['V']):
            used |= set(np.nonzero(u)[0].tolist())
            used |= set(np.nonzero(v)[0].tolist())
        for r in p['R']:
            used |= set(np.nonzero(r)[0].tolist())
        # in the swap layout two extra slots appear (e1 duplicated)
        used = {u for u in used if u < nf}
        ands = sorted(set(range(17, 85)) & used)
        mix = sorted(set(range(91, 99)) & used)
        low = sorted(set(range(85, 91)) & used)
        unused_and = len(range(17, 85)) - len(ands)
        tot_ands += len(range(17, 85))
        tot_used_ands += len(ands)
        print(f'k={k:2d} nP={len(p["U"]):3d} early={p["early"]} cols={p["cols"]}: '
              f'bank ANDs used {len(ands)}/68 (unused {unused_and}), '
              f'low ANDs used {len(low)}/6, mixed used {len(mix)}/8')
        if unused_and:
            print(f'      unused bank-AND indices: '
                  f'{sorted(set(range(17, 85)) - set(ands))}')
    print(f'\nTOTAL bank ANDs: {tot_used_ands}/{tot_ands} used '
          f'({tot_ands - tot_used_ands} wasted CCX across {len(ks)} loaders)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
