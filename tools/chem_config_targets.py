#!/usr/bin/env python3
"""chem_config_targets.py — for each candidate factorization shape (R,B,C,brot),
what lambda_eff must the trainer reach for the config to be worth a submission?

score = lambda_eff * T_total * Q_total ; lower is better.

Our shipped v157 chemistry: lambda_eff 46.91065903646806, T 13108, Q 405,
cost 249,036,492.05325943.

For a candidate shape we know Q and T from the verifier's cost model (they do
NOT depend on the trained weights -- only on the shape and on brot).  So the
trainer has ONE unknown: lambda_eff.  This script prints the lambda_eff each
shape must reach to hit a given GM gain, which is the pass criterion for the
GPU training runs.
"""
from __future__ import annotations

import pathlib
import sys

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
sys.path.insert(0, str(ROOT / 'work/toolchain/verifiers'))
sys.path.insert(0, str(ROOT / 'work/toolchain/kickmix'))

from dfthcsos import verify as V  # noqa: E402

OUR_LAM = 46.91065903646806
OUR_T = 13108.0
OUR_Q = 405
OUR_COST = 249036492.05325943
GM0 = 33.31433
REF_CHEM = 3355599588.3155375

# the ANGLE loaders' Toffoli count: unchanged for a same-shape rebuild, but a
# different word count changes the selection register.  We keep the shipped
# 6608 for the estimate and flag the dependence.
ANGLES_TOF = 6608.0

SHAPES = [
    (9, 127, 46, 7),   # ours
    (9, 127, 46, 6),
    (9, 112, 46, 7),
    (9, 112, 46, 6),
    (9, 96, 46, 7),
    (8, 127, 46, 7),
    (8, 127, 46, 6),
    (8, 112, 46, 7),
    (8, 112, 46, 6),
    (8, 96, 46, 7),
    (10, 127, 46, 7),
    (10, 112, 46, 7),
    (9, 127, 40, 7),
    (9, 112, 40, 7),
    (9, 127, 52, 7),
]


def cost_model(R, B, C, brot, N=76):
    heur = V.heuristic_costs(N, R, B, C, brot)
    angles_persistent = 5 * brot
    angles_temporary = 128 - 11 - angles_persistent
    Q = heur['persistent_qubits'] + angles_persistent + max(heur['temporary_qubits'], angles_temporary)
    T = ANGLES_TOF + heur['toffoli']
    return Q, T, heur


def gm_with(lam, T, Q):
    dqi = 306425274449.67
    inv = 60639.92586221679
    return ((REF_CHEM / (lam * T * Q)) * (24439463583672.93 / dqi) * (2076774.233715282 / inv)) ** (1 / 3)


def main() -> int:
    print(f'{"R":>3} {"B":>4} {"C":>3} {"brot":>5} {"words":>6} {"Q":>5} {"T":>7} '
          f'{"lamNeeded":>11} {"for+0.25GM":>11} {"for+0.51GM":>11} {"vs our lam":>10}')
    print('-' * 104)
    for (R, B, C, brot) in SHAPES:
        try:
            Q, T, heur = cost_model(R, B, C, brot)
        except Exception as e:
            print(f'{R:>3} {B:>4} {C:>3} {brot:>5}  ERROR {e}')
            continue
        words = 76 + R * B
        # lambda_eff needed to merely TIE our cost
        lam_tie = OUR_COST / (T * Q)
        # lambda_eff needed for +0.25 and +0.51 GM
        g25, g51 = GM0 + 0.25, GM0 + 0.51
        # solve for lam: gm = (K/(lam*T*Q))^(1/3) -> lam = K/(T*Q*gm^3)
        K = (REF_CHEM / g25 ** 3) * (24439463583672.93 / dqi_cost()) * (2076774.233715282 / 60639.92586221679)
        lam25 = K / (T * Q)
        K2 = (REF_CHEM / g51 ** 3) * (24439463583672.93 / dqi_cost()) * (2076774.233715282 / 60639.92586221679)
        lam51 = K2 / (T * Q)
        flag = '' if lam51 < OUR_LAM else '   (lam must improve)'
        print(f'{R:>3} {B:>4} {C:>3} {brot:>5} {words:>6} {Q:>5} {T:>7.0f} '
              f'{lam_tie:>11.4f} {lam25:>11.4f} {lam51:>11.4f} {OUR_LAM:>10.4f}{flag}')
    return 0


def dqi_cost():
    # our board-clean DQI cost for the given DQI bytes
    return 305025459982.48


if __name__ == '__main__':
    raise SystemExit(main())
