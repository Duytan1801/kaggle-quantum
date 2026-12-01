#!/usr/bin/env python3
"""chem_rank_shape_scan.py — shape scan constrained by the RIGOROUS rank bound.

`chem_rank_bound.py` proves every DF-THC factorization obeys

    error_2 >= tail(R*C) = sqrt(sum_{k > R*C} lambda_k^2)

so a shape can only be feasible if R*C is large enough.  Measured on the
official target (D = 2926, ||h||_F = 12.184185):

    tail(240) = 42.345 mHa      tail(276) = 24.890 mHa
    tail(290) = 20.000 mHa      <-- hard floor L*
    tail(414) =  3.506 mHa      <-- our shipped shape (9,127,46)

Our fit lands at error_2 = 19.90 mHa with tail(414) = 3.51 mHa, i.e. the
fit wastes a factor 5.67 of the rank headroom.  Treating that factor as
shape-independent gives the PRACTICAL requirement

    tail(R*C) <= 20 mHa / 5.67 = 3.53 mHa   =>   R*C >= 414.

The design lever: at FIXED rank R*C and FIXED parameter count R*B*C, the
address count is

    76 + R*B = 76 + (R*B*C)/C ,

so **raising C shrinks the address count at no rank or parameter cost**.
Our (9,127,46) has 1,219 addresses; (6,127,69) has 838 at the identical
rank 414 and identical 52,578 parameters.

Cost model (official verifier for Q/heurT; loader linear in addresses at our
measured 3,304/1,219 = 2.71 Toffolis per address):

    L    = 2.71 * (76 + R*B)          # loader Toffolis per pass
    T    = 2*L + heurT
    cost = lambda_eff * T * Q

Usage: work/toolchain/venv/bin/python work/tools/chem_rank_shape_scan.py
"""
from __future__ import annotations

import json
import pathlib
import sys

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
sys.path.insert(0, str(ROOT / 'work/toolchain/verifiers'))
sys.path.insert(0, str(ROOT / 'work/toolchain/kickmix'))

from dfthcsos import verify as V  # noqa: E402

OUR_LAM = 46.91065903646806
OUR_COST = 249036492.05325943
OUR_L = 3304.0
OUR_ADDR = 1219.0
TOFF_PER_ADDR = OUR_L / OUR_ADDR          # 2.7104
N_ORB = 76
J = 5
BUDGET = 0.020

RANK_JSON = ROOT / 'work/recon/chem_rank_bound.json'

# per-brot public-best loader Toffolis per pass (from the public catalogue)
L_BEST_BROT = {6: 2940.0, 7: 3304.0, 8: 4022.0, 9: 4400.0, 10: 4800.0}


def tail_table():
    """Rebuild the tail() function from the stored spectrum summary.

    We only stored a few points, so recompute from the target instead: it is a
    2 s eigendecomposition and keeps this tool self-contained.
    """
    import numpy as np

    sys.path.insert(0, str(ROOT / 'work/gens/anazemcev_viberteam_r6_2026-12-01/'
                               'chem_rebuild_source/rebuild_source'))
    import chemistry as C

    ctx = C.load_context(ROOT / 'work/toolchain/verifiers')
    dummy = {'U': np.zeros((1, 1, N_ORB)), 'W': np.zeros((1, 1, 1)), 'H2_I': np.zeros((1, 1))}
    h = np.asarray(C.packed_target(ctx, dummy), dtype=np.float64)
    lam = np.linalg.eigvalsh(h)[::-1]
    c = np.concatenate([np.cumsum((lam ** 2)[::-1])[::-1], [0.0]])
    return np.sqrt(c)


def q_and_heur(R, B, C, brot):
    heur = V.heuristic_costs(N_ORB, R, B, C, brot)
    angles_persistent = J * brot
    angles_temporary = 128 - 11 - angles_persistent
    Q = (heur['persistent_qubits'] + angles_persistent
         + max(heur['temporary_qubits'], angles_temporary))
    return Q, heur


def main() -> int:
    tail = tail_table()
    print(f'ours: lam={OUR_LAM:.6f} L={OUR_L:.0f}/pass addr={OUR_ADDR:.0f} '
          f'cost={OUR_COST:,.0f}  rank={9*46} tail={tail[9*46]*1000:.3f} mHa')

    rows = []
    for R in (4, 5, 6, 7, 8, 9, 10, 11, 12):
        for C in range(40, 101, 1):
            rank = R * C
            if rank < 290:
                continue
            for B in (96, 104, 112, 120, 127, 134, 143, 152, 160):
                for brot in (6, 7, 8):
                    try:
                        Q, heur = q_and_heur(R, B, C, brot)
                    except Exception:
                        continue
                    addr = N_ORB + R * B
                    L = TOFF_PER_ADDR * addr
                    T = 2.0 * L + heur['toffoli']
                    rows.append(dict(
                        shape=[R, B, C, brot], rank=rank,
                        tail_mHa=float(tail[rank] * 1000),
                        params=R * B * C, addr=addr, Q=Q,
                        heurT=heur['toffoli'], L=round(L, 1), T=round(T, 1),
                        cost_at_our_lam=OUR_LAM * T * Q,
                        ratio_vs_ours=OUR_LAM * T * Q / OUR_COST,
                    ))

    hard = [r for r in rows if r['tail_mHa'] <= BUDGET * 1000]
    prac = [r for r in rows if r['rank'] >= 414]

    def show(title, rs, n=18):
        print(f'\n=== {title} ({len(rs)} shapes) ===')
        print(f'{"R":>3}{"B":>5}{"C":>4}{"brot":>5} {"rank":>5} {"tail mHa":>9} '
              f'{"params":>8} {"addr":>5} {"Q":>5} {"heurT":>7} {"T":>8} '
              f'{"cost":>14} {"x ours":>8}')
        for r in rs[:n]:
            s = r['shape']
            print(f'{s[0]:>3}{s[1]:>5}{s[2]:>4}{s[3]:>5} {r["rank"]:>5} '
                  f'{r["tail_mHa"]:>9.2f} {r["params"]:>8} {r["addr"]:>5} '
                  f'{r["Q"]:>5} {r["heurT"]:>7} {r["T"]:>8.0f} '
                  f'{r["cost_at_our_lam"]:>14,.0f} {r["ratio_vs_ours"]:>8.4f}')

    hard.sort(key=lambda r: r['cost_at_our_lam'])
    prac.sort(key=lambda r: r['cost_at_our_lam'])
    show('HARD-feasible (tail <= 20 mHa), cheapest first', hard, 25)
    show('PRACTICAL (rank >= 414, same fit headroom as ours), cheapest first', prac, 25)

    # the "free lunch" family: identical rank AND identical parameter count to
    # ours (52,578) but a larger C -> fewer addresses at the same rank budget
    same = [r for r in rows if r['params'] == 9 * 127 * 46]
    same.sort(key=lambda r: r['cost_at_our_lam'])
    show('same rank>=414 AND exactly 52,578 parameters as ours', same, 20)

    out = ROOT / 'work/recon/chem_rank_shape_scan.json'
    out.write_text(json.dumps(dict(ours=dict(shape=[9, 127, 46, 7], cost=OUR_COST,
                                             lam=OUR_LAM, L=OUR_L, addr=OUR_ADDR),
                                  toff_per_addr=TOFF_PER_ADDR,
                                  best_hard=hard[:40], best_practical=prac[:40],
                                  same_params=same[:20]), indent=2))
    print(f'\nwrote {out}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
