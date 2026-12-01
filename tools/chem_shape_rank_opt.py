#!/usr/bin/env python3
"""chem_shape_rank_opt.py — SHARP rank-constrained shape optimisation.

`chem_rank_bound.py` gives the spectral floor; this tool adds the sharp
structural rank cap.  For a DF-THC shape (R,B,C) the factor is

    x = [x_1 | ... | x_R],      x_r = P_r w_r,
    P_r in R^{D x B}  (the B chosen leaf projectors),  w_r in R^{B x C},

so  rank(x_r) <= min(B, C)  and therefore

    rank(x) <= R * min(B, C)                      <-- the SHARP cap
    error_2 >= tail( R * min(B,C) )               <-- the sharp bound

(the earlier `R*C` cap is only valid when C <= B; it is loose otherwise).
Addresses are 76 + R*B, so the cap also gives

    addresses >= 76 + rank    (equality when B <= C).

Target: minimise cost = lambda * T * Q with
    L = 2.7104 * (76 + R*B)     (our measured 3,304 loader Toffolis / 1,219 addr)
    T = 2*L + heurT
    Q from the official verifier's heuristic_costs.

Two feasibility classes are reported:
  HARD       tail(rank) <= 20.000 mHa        (mathematically possible)
  PRACTICAL  tail(rank) <=  3.506 mHa        (rank headroom equal to ours:
                                              our fit uses 19.90/3.506 = 5.68x
                                              of the bound, so a shape with the
                                              same headroom should fit the same)

Usage: work/toolchain/venv/bin/python work/tools/chem_shape_rank_opt.py
"""
from __future__ import annotations

import json
import pathlib
import sys

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
sys.path.insert(0, str(ROOT / 'work/toolchain/verifiers'))
sys.path.insert(0, str(ROOT / 'work/toolchain/kickmix'))
sys.path.insert(0, str(ROOT / 'work/gens/anazemcev_viberteam_r6_2026-12-01/'
                           'chem_rebuild_source/rebuild_source'))

import numpy as np  # noqa: E402
from dfthcsos import verify as V  # noqa: E402

OUR_LAM = 46.91065903646806
OUR_COST = 249036492.05325943
OUR_L = 3304.0
OUR_ADDR = 1219.0
TOFF_PER_ADDR = OUR_L / OUR_ADDR
N_ORB = 76
J = 5
BUDGET = 0.020
OUR_TAIL = 3.506e-3
OUR_RANK = 414


def tails():
    import chemistry as C
    ctx = C.load_context(ROOT / 'work/toolchain/verifiers')
    dummy = {'U': np.zeros((1, 1, N_ORB)), 'W': np.zeros((1, 1, 1)), 'H2_I': np.zeros((1, 1))}
    h = np.asarray(C.packed_target(ctx, dummy), dtype=np.float64)
    lam = np.linalg.eigvalsh(h)[::-1]
    c = np.concatenate([np.cumsum((lam ** 2)[::-1])[::-1], [0.0]])
    return np.sqrt(c)


def q_and_heur(R, B, C, brot):
    heur = V.heuristic_costs(N_ORB, R, B, C, brot)
    jb = J * brot
    Q = (heur['persistent_qubits'] + jb
         + max(heur['temporary_qubits'], 128 - 11 - jb))
    return Q, heur


def main() -> int:
    tail = tails()
    print(f'ours (9,127,46,7): rank={OUR_RANK} tail={tail[OUR_RANK]*1000:.3f} mHa '
          f'addr={OUR_ADDR:.0f} L={OUR_L:.0f} cost={OUR_COST:,.0f}')
    print(f'sharp cap: rank <= R*min(B,C)  =>  addresses >= 76 + rank\n')

    rows = []
    for R in range(1, 13):
        for B in (48, 56, 64, 69, 76, 80, 88, 96, 104, 112, 120, 127, 134, 143, 152, 160):
            for C in range(40, 201, 1):
                rank = R * min(B, C)
                if rank < 290:
                    continue
                for brot in (6, 7, 8):
                    try:
                        Q, heur = q_and_heur(R, B, C, brot)
                    except Exception:
                        continue
                    addr = N_ORB + R * B
                    L = TOFF_PER_ADDR * addr
                    T = 2.0 * L + heur['toffoli']
                    cost = OUR_LAM * T * Q
                    rows.append(dict(shape=[R, B, C, brot], rank=rank,
                                     tail_mHa=float(tail[rank] * 1000),
                                     params=R * B * C, addr=addr, Q=Q,
                                     heurT=heur['toffoli'], L=round(L, 1),
                                     T=round(T, 1), cost=cost, ratio=cost / OUR_COST))

    hard = sorted((r for r in rows if r['tail_mHa'] <= BUDGET * 1000),
                  key=lambda r: r['cost'])
    prac = sorted((r for r in rows if r['tail_mHa'] <= OUR_TAIL * 1000),
                  key=lambda r: r['cost'])

    def show(title, rs, n=20):
        print(f'=== {title} ({len(rs)} shapes) ===')
        print(f'{"R":>3}{"B":>5}{"C":>4}{"brot":>5} {"rank":>5} {"tail":>7} '
              f'{"params":>8} {"addr":>5} {"Q":>5} {"heurT":>7} {"T":>8} '
              f'{"cost":>14} {"x ours":>7}')
        for r in rs[:n]:
            s = r['shape']
            print(f'{s[0]:>3}{s[1]:>5}{s[2]:>4}{s[3]:>5} {r["rank"]:>5} '
                  f'{r["tail_mHa"]:>7.2f} {r["params"]:>8} {r["addr"]:>5} '
                  f'{r["Q"]:>5} {r["heurT"]:>7} {r["T"]:>8.0f} {r["cost"]:>14,.0f} '
                  f'{r["ratio"]:>7.4f}')
        print()

    show('HARD (tail <= 20 mHa), cheapest first', hard)
    show('PRACTICAL (tail <= 3.506 mHa = our headroom), cheapest first', prac)
    show('brot=7 ONLY, practical, cheapest first',
         [r for r in prac if r['shape'][3] == 7])

    out = ROOT / 'work/recon/chem_shape_rank_opt.json'
    out.write_text(json.dumps(dict(
        ours=dict(shape=[9, 127, 46, 7], rank=OUR_RANK, tail_mHa=OUR_TAIL * 1000,
                  addr=OUR_ADDR, L=OUR_L, lam=OUR_LAM, cost=OUR_COST),
        toff_per_addr=TOFF_PER_ADDR, sharp_cap='R*min(B,C)',
        best_hard=hard[:60], best_practical=prac[:60],
        best_practical_brot7=[r for r in prac if r['shape'][3] == 7][:60]), indent=2))
    print(f'wrote {out}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
