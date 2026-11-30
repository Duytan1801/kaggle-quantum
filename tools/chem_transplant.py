#!/usr/bin/env python3
"""chem_transplant.py -- can a SOLVED batch's product set represent another
batch's targets?

THE PLAN ALGEBRA (validated on batch 12 by chem_dbg.py: 30/30 outputs exact)

    f_i  =  r_i  XOR  SUM_{p : i in M_p} g_p ,      r_i in V,
    g_p  =  (U_p . F) AND (V_p . F),                 V = span(F)

so `red(f_i)` must lie in the span of the reduced products of the products
that feed output i.  The FEATURE BANK (the 68 cached bank ANDs + the 8 mixed
bank sets) and the PRODUCTS are independent choices:

  * bank + products of a solved batch b give a 99-dim feature space V_b and a
    product dictionary P_b (|P_b| = 123..131),
  * a NEW batch k can be re-solved in V_b with the SAME products (only the
    masks M and the linear rests R change),
  * the cost is 82 + (number of products that are actually used).

If batch 11's 30 residuals all lie in the span of ONE solved batch's
products, the loader costs 82+127 = 209 CCX instead of the window loader's
240 -- a 31-CCX win, with NO new solver needed.

Usage: chem_transplant.py [target-batch ...]
"""
from __future__ import annotations

import pathlib
import sys
import time

import numpy as np

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
sys.path.insert(0, str(ROOT / 'work/tools'))
import chem_v33 as V33                                     # noqa: E402
import chem_solve as CS                                    # noqa: E402


class Comb:
    """GF(2) span that tracks which basis rows were used (for coefficients)."""

    def __init__(self, rows=()):
        self.piv = {}          # pivot bit -> (row, combination mask)
        for i, r in enumerate(rows):
            self.add(r, 1 << i)

    def add(self, v: int, comb: int = 0):
        v = int(v)
        while v:
            b = v.bit_length() - 1
            e = self.piv.get(b)
            if e is None:
                self.piv[b] = (v, comb)
                return v
            v ^= e[0]
            comb ^= e[1]
        return 0

    def solve(self, v: int):
        """-> combination mask (over the rows added) or None"""
        v = int(v)
        comb = 0
        for b in sorted(self.piv, reverse=True):
            if (v >> b) & 1:
                v ^= self.piv[b][0]
                comb ^= self.piv[b][1]
        return None if v else comb


def main() -> int:
    tks = [int(a) for a in sys.argv[1:]] or [11]
    npz = str(ROOT / 'work/trees/v153/dfthcsos/submission.npz')
    d = V33.decode()
    plans = d['plans']
    banks = {}
    for b, p in plans.items():
        feats = CS.build_features(p)
        V = CS.Span(feats)
        prods = []
        for u, v in zip(p['U'], p['V']):
            prods.append(CS.combo(feats, u) & CS.combo(feats, v))
        banks[b] = (feats, V, prods)
        print(f'bank of solved batch {b:2d}: V dim {len(V)}, products {len(prods)}')

    for k in tks:
        tg = CS.deltas(npz, k)
        print(f'\n=== target batch k={k}: {len(tg)} output functions')
        for b, (feats, V, prods) in banks.items():
            t0 = time.time()
            red = [V.reduce(t) for t in tg]
            C = Comb([V.reduce(g) for g in prods])
            sol = []
            for i, r in enumerate(red):
                c = C.solve(r)
                sol.append(c)
            ok = sum(1 for c in sol if c is not None)
            used = 0
            if ok == len(sol):
                used = sum(1 for j in range(len(prods))
                           if any(sol[i] >> j & 1 for i in range(len(sol)) if sol[i] is not None))
            incid = [bin(c).count('1') for c in sol if c is not None]
            print(f'  donor batch {b:2d}: representable {ok}/{len(sol)} outputs; '
                  f'products used {used}; per-output products '
                  f'{min(incid) if incid else 0}..{max(incid) if incid else 0} '
                  f'(mean {np.mean(incid) if incid else 0:.1f}); '
                  f'loader cost 82+{used}={82 + used} CCX  [{time.time() - t0:.1f}s]')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
