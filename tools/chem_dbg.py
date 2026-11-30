#!/usr/bin/env python3
"""chem_dbg.py -- check the plan algebra on a solved batch, output by output."""
from __future__ import annotations

import pathlib
import sys

import numpy as np

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
sys.path.insert(0, str(ROOT / 'work/tools'))
import chem_v33 as V33                                     # noqa: E402
import chem_solve as CS                                    # noqa: E402


def main() -> int:
    k = int(sys.argv[1]) if len(sys.argv) > 1 else 12
    npz = sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'work/trees/v153/dfthcsos/submission.npz')
    d = V33.decode()
    p = d['plans'][k]
    feats = CS.build_features(p)
    tg = CS.deltas(npz, k)
    for i in range(30):
        applied = 0
        for u, v, m in zip(p['U'], p['V'], p['M']):
            if m[i]:
                applied ^= (CS.combo(feats, u) & CS.combo(feats, v))
        r = CS.combo(feats, p['R'][i])
        total = applied ^ r
        diff = total ^ tg[i]
        V = CS.Span(feats)
        inV = V.contains(diff)
        print(f'  output {i:2d}: applied==target? {total == tg[i]}  '
              f'diff bits {bin(diff).count("1"):4d}  diff in feature span: {inV}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
