#!/usr/bin/env python3
"""chem_shape_surface.py — the exact chemistry cost surface over the shape
(R, B, C, brot), with the LOADER term as an explicit unknown.

Why this exists
---------------
`work/tools/chem_config_targets.py` evaluates every candidate shape with a
**fixed** `ANGLES_TOF = 6608` (our 35-bit loaders, 3,304 Toffolis per pass).
That is only valid for a same-brot rebuild.  A `brot = 6` table has 30-bit
words (25 output bits per loader instead of 30) and a 128 - 11 - 30 = 87 wire
cache budget (instead of 82), so its loaders are strictly shorter.  Judging
`brot = 6` with the 35-bit loader count makes the pass criterion look far
worse than it is — and the two GPU runs training exactly that shape are judged
by it.

Everything except the loader count comes from the OFFICIAL verifier:

    Q_total = outer_persistent + inner_persistent + J*brot
              + max(outer_temp, inner_temp, 128 - 11 - J*brot)
    T_total = 2*L + outer_state_prep + inner_state_prep
              + 2*(N-1)*(2*brot-1)
    cost    = lambda_eff * T_total * Q_total

where `L` = loader Toffolis per pass (the unknown) and J = 5 words per loader.

The tool prints, per shape:
  * Q_total and the heuristic Toffoli part (exact, from the verifier),
  * the lambda_eff needed to merely TIE our shipped chemistry cost,
  * the lambda_eff needed for +0.25 / +0.50 / +0.60 GM,
  * the MAXIMUM L that still ties us, for a grid of lambda_eff values.

The last column is the operational one: it says how good the loaders must be
for a given trained table.
"""
from __future__ import annotations

import pathlib
import sys

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
sys.path.insert(0, str(ROOT / 'work/toolchain/verifiers'))
sys.path.insert(0, str(ROOT / 'work/toolchain/kickmix'))

from dfthcsos import verify as V  # noqa: E402

OUR_LAM = 46.91065903646806
OUR_COST = 249036492.05325943
OUR_T = 13108.0
OUR_Q = 405
OUR_L = 3304.0          # loader Toffolis per pass, measured on our family
REF_CHEM = 3355599588.3155375
REF_DQI = 24439463583672.93
REF_INV = 2076774.233715282
DQI_COST = 305024406163.35     # our clean-drawing DQI, zero-failure basis
INV_COST = 60566.49055755214   # maoxin123's 36-qubit invsqrt
N_ORB = 76
J = 5

# shapes to scan: (R, B, C, brot)
SHAPES = [
    (9, 127, 46, 7),   # ours
    (9, 127, 46, 6),
    (8, 127, 46, 6),
    (8, 127, 46, 7),
    (9, 112, 46, 6),
    (9, 112, 46, 7),
    (9, 96, 46, 6),
    (9, 96, 46, 7),
    (10, 127, 46, 6),
    (9, 127, 40, 6),
    (9, 127, 52, 6),
    (8, 112, 46, 6),
]

LAM_GRID = [46.44, 47.0, 48.0, 49.0, 50.0, 51.0]


def q_and_heur(R, B, C, brot, N=N_ORB):
    """Exact Q_total and heuristic Toffoli part from the official verifier."""
    heur = V.heuristic_costs(N, R, B, C, brot)
    angles_persistent = J * brot
    # the loader's own workspace: 11 selection + J*brot word + cache wires,
    # capped at 128 total; the cap is what the 82/87 ancilla budget is.
    angles_temporary = 128 - 11 - angles_persistent
    Q = (heur['persistent_qubits'] + angles_persistent
         + max(heur['temporary_qubits'], angles_temporary))
    return Q, heur


def cost_of(lam, L, R, B, C, brot, N=N_ORB):
    Q, heur = q_and_heur(R, B, C, brot, N)
    T = 2 * L + heur['toffoli']
    return lam * T * Q, T, Q


def gm_of(chem_cost):
    return ((REF_CHEM / chem_cost) * (REF_DQI / DQI_COST)
            * (REF_INV / INV_COST)) ** (1 / 3)


def main() -> int:
    print(f'ours: lam={OUR_LAM} L={OUR_L:.0f}/pass T={OUR_T:.0f} Q={OUR_Q} '
          f'cost={OUR_COST:,.2f} GM={gm_of(OUR_COST):.5f}')
    print()
    hdr = (f'{"R":>3}{"B":>5}{"C":>4}{"brot":>5} {"Q":>5} {"heurT":>7} '
           f'{"lamTie":>8} {"lam+.25":>8} {"lam+.50":>8} {"lam+.60":>8}')
    print(hdr)
    print('-' * len(hdr))
    # lambda needed for a given GM, with our loader count as the reference
    def lam_for_gm(gm, R, B, C, brot, L):
        Q, heur = q_and_heur(R, B, C, brot)
        T = 2 * L + heur['toffoli']
        K = ((REF_CHEM / gm ** 3) * (REF_DQI / DQI_COST) * (REF_INV / INV_COST))
        return K / (T * Q)

    for (R, B, C, brot) in SHAPES:
        try:
            Q, heur = q_and_heur(R, B, C, brot)
        except Exception as e:
            print(f'{R:>3}{B:>5}{C:>4}{brot:>5}  ERROR {e}')
            continue
        # for the lambda thresholds use a plausible loader count for the shape
        L = OUR_L if brot == 7 else 2940.0
        lam_tie = OUR_COST / (2 * L + heur['toffoli']) / Q
        g0 = gm_of(OUR_COST)
        print(f'{R:>3}{B:>5}{C:>4}{brot:>5} {Q:>5} {heur["toffoli"]:>7} '
              f'{lam_tie:>8.4f} '
              f'{lam_for_gm(g0 + 0.25, R, B, C, brot, L):>8.4f} '
              f'{lam_for_gm(g0 + 0.50, R, B, C, brot, L):>8.4f} '
              f'{lam_for_gm(g0 + 0.60, R, B, C, brot, L):>8.4f}')

    print()
    print('MAX loader Toffolis per pass L that still TIES our chemistry cost')
    print(f'{"R":>3}{"B":>5}{"C":>4}{"brot":>5} ' +
          ' '.join(f'{"lam=" + str(la):>12}' for la in LAM_GRID))
    print('-' * 90)
    for (R, B, C, brot) in SHAPES:
        try:
            Q, heur = q_and_heur(R, B, C, brot)
        except Exception:
            continue
        cells = []
        for la in LAM_GRID:
            # lam * (2L + heur) * Q = OUR_COST  =>  L = (OUR_COST/(lam*Q) - heur)/2
            L = (OUR_COST / (la * Q) - heur['toffoli']) / 2.0
            cells.append(f'{L:>12.0f}')
        print(f'{R:>3}{B:>5}{C:>4}{brot:>5} ' + ' '.join(cells))

    print()
    print('MAX loader Toffolis per pass L for +0.50 GM (needs the top-4 gap +0.4967)')
    print(f'{"R":>3}{"B":>5}{"C":>4}{"brot":>5} ' +
          ' '.join(f'{"lam=" + str(la):>12}' for la in LAM_GRID))
    print('-' * 90)
    g0 = gm_of(OUR_COST)
    K50 = ((REF_CHEM / (g0 + 0.50) ** 3) * (REF_DQI / DQI_COST) * (REF_INV / INV_COST))
    for (R, B, C, brot) in SHAPES:
        try:
            Q, heur = q_and_heur(R, B, C, brot)
        except Exception:
            continue
        cells = []
        for la in LAM_GRID:
            L = (K50 / (la * Q) - heur['toffoli']) / 2.0
            cells.append(f'{L:>12.0f}')
        print(f'{R:>3}{B:>5}{C:>4}{brot:>5} ' + ' '.join(cells))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
