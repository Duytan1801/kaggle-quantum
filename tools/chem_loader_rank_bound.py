#!/usr/bin/env python3
"""chem_loader_rank_bound.py — a RIGOROUS lower bound on the ANGLE loader cost,
and the proof that the loader cost does NOT scale with the address count.

The question this settles
------------------------
H56 proposed buying chemistry cost by pruning `B` at fixed `R`,`C`: the shape
(9,46,46) has 490 addresses instead of 1,219, and a loader priced "per address"
at our measured 2.7104 Toffolis/address would fall from 3,304 to 1,325 per
pass, worth +8.65 GM.  This tool shows that model is wrong.

The bound
---------
A dfthcsos loader computes 30 live output bits as

    out_o(a) = (XOR of products)  XOR  (free GF(2) readout of the features)

with the address split as `a = 16*bank + low` (`bank` = row>>4, `low` = row&15,
so 1,219 rows = 77 banks x 16 low, 490 rows = 31 banks x 16 low).  A product is

    (u . features) & (v . features)

and every feature is either a constant, a single address bit, a function of the
low bits only, or a cached AND of two bank-linear forms (a function of the bank
bits only).  Hence u.f = A(bank) XOR alpha(low) and v.f = A'(bank) XOR
alpha'(low), and the product's value table M[bank, low] is

    A*A'  XOR  A*alpha'  XOR  alpha*A'  XOR  alpha*alpha'

i.e. an outer product of two bank vectors, two mixed outer products, and one
outer product of two low vectors: **rank(M) <= 4 over GF(2)**.

Therefore, for output `o` with GF(2) matrix rank r_o,

    4 * (products) >= sum_o r_o          =>   products >= sum_o r_o / 4

and the loader cost is `cached ANDs (82, one per ancilla wire, fixed by the
128-qubit cap) + products`.  So

    L >= 15 * (82 + sum_o r_o / 4)   Toffolis per pass,   for ANY plan.

Measured on our shipped (9,127,46) table: sum_o r_o = 413..480 per loader
(mean 14.55 per output of 30), so products >= 109 and the floor is 2,867/pass,
against the 3,304 we actually ship (products ~136) — the public plan is within
25 % of the bound.

The scaling test
----------------
The rank is a property of the TABLE, and it is **invariant in the bank count**:
77 banks -> 6,547 total rank, 31 banks -> 6,548, 16 banks -> 6,226.  The rank is
capped by the 16 low values, so truncating rows cannot reduce it.  Fewer
addresses therefore buy **no** products.  The best possible address-count gain
is 2*(3,304 - 2,867) = 874 Toffolis of T out of 13,108 = 6.7 % => +0.9 GM, and
that requires a plan AT the bound.

Where the shape lever really is
-------------------------------
`heurT` (official `heuristic_costs`) falls with the parameter count R*B*C and
`Q` falls with R,B,C: at (9,46,46) T goes 13,108 -> 10,842 (all of it heurT
6,500 -> 4,234) and Q 405 -> 386, i.e. 0.7883x = +2.75 GM at the SAME loader
cost.  Break-even loader cost for B=46 is 4,760/pass.

Usage:
  work/toolchain/venv/bin/python work/tools/chem_loader_rank_bound.py
Writes work/recon/chem_loader_rank.json.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path('/home/bandoc/Downloads/opencode')
WORDS = ROOT / 'work/trees/v202/dfthcsos/submission.npz'  # updated 2026-12-16: v158 tree pruned; v202 is the live anchor with the same family table
OUT = ROOT / 'work/recon/chem_loader_rank.json'
OUTS = [o for o in range(35) if o % 7 != 6]      # 30 live output bits
N_CACHE = 82                                     # 128 - 11 selection - 35 output
RANK_PER_PRODUCT = 4


def gf2_rank(m: np.ndarray) -> int:
    m = m.copy() % 2
    rows, cols = m.shape
    r = 0
    for c in range(cols):
        piv = next((i for i in range(r, rows) if m[i, c]), None)
        if piv is None:
            continue
        m[[r, piv]] = m[[piv, r]]
        for i in range(rows):
            if i != r and m[i, c]:
                m[i] ^= m[r]
        r += 1
        if r == rows:
            break
    return r


def per_loader_ranks(words: np.ndarray, n_bank: int):
    """sum_o rank(M_o) for each of the 15 loaders, on the first n_bank*16 rows."""
    nv = min(len(words), n_bank * 16)
    w = words[:nv]
    bank = np.arange(nv) >> 4
    low = np.arange(nv) & 15
    out = []
    for k in range(15):
        d = (w[:, 5 * k:5 * k + 5] if k == 0
             else (w[:, 5 * k:5 * k + 5] ^ w[:, 5 * (k - 1):5 * (k - 1) + 5]))
        s = 0
        for o in OUTS:
            m = np.zeros((n_bank, 16), np.uint8)
            m[bank, low] = ((d[:, o // 7] >> (o % 7)) & 1)
            s += gf2_rank(m)
        out.append(s)
    return out


def main() -> int:
    with np.load(WORDS, allow_pickle=False) as z:
        words = np.asarray(z['angle_words'], np.int64)
    print(f'table: {words.shape[0]} addresses x {words.shape[1]} words\n')

    scans = {}
    for n_bank, label in [(77, 'shipped 1,219 addresses (77 banks x 16)'),
                          (31, 'H56 B=46: 490 addresses (31 banks x 16)'),
                          (41, 'H56 B=96: 652 addresses (41 banks x 16)'),
                          (16, '250 addresses (16 banks x 16)')]:
        ranks = per_loader_ranks(words, n_bank)
        tot = int(sum(ranks))
        bound = sum(r / RANK_PER_PRODUCT for r in ranks) / len(ranks)
        floor = 15 * (N_CACHE + bound)
        scans[n_bank] = dict(label=label, per_loader=ranks, total_rank=tot,
                             mean_rank_per_output=tot / (15 * len(OUTS)),
                             product_lower_bound=bound,
                             loader_floor_per_pass=floor)
        print(f'{label}')
        print(f'  sum_o rank per loader: {ranks}')
        print(f'  total rank {tot:,}   mean {tot/(15*len(OUTS)):.2f} per output '
              f'(of {len(OUTS)})')
        print(f'  products >= {bound:.0f}/loader  =>  loader floor '
              f'{floor:,.0f}/pass   (shipped: 3,304, products ~136)\n')

    inv = (scans[31]['total_rank'] / scans[77]['total_rank'] - 1) * 100
    print(f'BANK-COUNT INVARIANCE: 77 -> 31 banks changes the total rank by '
          f'{inv:+.2f} %  (the 16 low values cap the rank)\n')

    # what the address lever can be worth at best, versus the shipped cost
    sys.path[:0] = [str(ROOT / 'work/toolchain/verifiers'),
                    str(ROOT / 'work/toolchain/kickmix')]
    from dfthcsos import verify as V  # noqa: E402

    LAM, OURS, N, J, BASE = 46.91065903646806, 249036492.05325943, 76, 5, 33.32780

    def price(R, B, C, brot, L):
        h = V.heuristic_costs(N, R, B, C, brot)
        jb = J * brot
        Q = (h['persistent_qubits'] + jb
             + max(h['temporary_qubits'], 128 - 11 - jb))
        T = 2 * L + h['toffoli']
        c = LAM * T * Q
        r = c / OURS
        return dict(Q=Q, heurT=h['toffoli'], T=T, cost=c, ratio=r,
                    gm=BASE * r ** (-1 / 3))

    rows = []
    for B in (127, 112, 96, 64, 48, 46):
        for L, tag in ((3304.0, 'ours'), (2867.0, 'rank_floor')):
            p = price(9, B, 46, 7, L)
            rows.append(dict(B=B, loader=L, tag=tag, **p))
    print('CORRECTED ladder at brot=7 (loader cost held, NOT address-scaled):')
    print(f'{"B":>4} {"Q":>4} {"heurT":>6} {"L":>6} {"T":>7} {"cost":>14} '
          f'{"x":>7} {"dGM":>7}')
    for r in rows:
        print(f'{r["B"]:>4} {r["Q"]:>4} {r["heurT"]:>6} {r["loader"]:>6.0f} '
              f'{r["T"]:>7.0f} {r["cost"]:>14,.0f} {r["ratio"]:>7.4f} '
              f'{r["gm"]-BASE:>+7.3f}')

    lo, hi = 1000.0, 12000.0
    for _ in range(80):
        mid = (lo + hi) / 2
        if price(9, 46, 46, 7, mid)['gm'] > BASE:
            lo = mid
        else:
            hi = mid
    print(f'\nbreak-even loader cost at B=46: L_crit = {lo:,.0f}/pass '
          f'(we ship 3,304; rank floor 2,867)')

    OUT.write_text(json.dumps(dict(
        table=str(WORDS), outs=len(OUTS), n_cache=N_CACHE,
        rank_per_product=RANK_PER_PRODUCT,
        scans={str(k): v for k, v in scans.items()},
        bank_count_invariance_pct=inv, ladder=rows, L_crit=lo), indent=2))
    print(f'\nwrote {OUT}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
