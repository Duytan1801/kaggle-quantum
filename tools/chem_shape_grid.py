#!/usr/bin/env python3
"""chem_shape_grid.py — scan UNPUBLISHED chemistry shapes (R,B,C,brot).

Why this exists
---------------
`chem_shape_landscape.py` proves that **none of the 22 PUBLIC chemistry
shapes** beats our cost at the achievable lambda_eff floor.  But the public
catalogue is a *sample*: it contains 22 of the many possible shapes.  A shape
nobody has published could still have a lower `T_total * Q_total`, and the
question "can a shape pay for itself?" decomposes into

    cost(shape) = lambda_eff(shape) * (2*L(shape) + heurT(shape)) * Q(shape)

where `heurT` and `Q` are **exact functions of the shape** (official verifier
cost model) and only `L` (loader Toffolis/pass) and `lambda_eff` (factorization
quality) are unknown.

This tool inverts the question: for every shape in a grid it computes

    L_max(shape, lambda) = (OUR_COST / (lambda * Q) - heurT) / 2

i.e. **the largest loader cost that still ties our shipped chemistry cost** at
a given lambda_eff.  If `L_max >= 3304` (our current loader cost) the shape is
"loader-neutral": it only needs a factorization as good as ours.

A second table gives the **lambda_eff a shape must reach** to tie us, given
that its loaders can be re-planned at our current cost (L = 3304) and at the
public best for that brot.

Only shapes whose `L_max` is >= 3304 are actionable, and even then the shape
must come with (a) a trained factorization at that lambda and (b) a fresh
loader plan for its word table.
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
OUR_L = 3304.0
N_ORB = 76
J = 5

# shapes seen in the public catalogue (so we can mark them)
PUBLIC = {
    (9, 127, 46, 7), (8, 143, 44, 8), (8, 143, 45, 8), (9, 143, 39, 8),
    (9, 143, 40, 8), (9, 130, 46, 8), (8, 143, 60, 8), (9, 143, 42, 8),
    (9, 132, 46, 8), (9, 143, 43, 8), (8, 143, 47, 8), (8, 143, 48, 8),
    (8, 143, 49, 8), (8, 143, 50, 8), (8, 143, 51, 8), (8, 143, 52, 8),
    (8, 143, 53, 8), (8, 143, 54, 8), (8, 143, 55, 8), (8, 143, 56, 8),
    (8, 143, 57, 8), (10, 120, 54, 10), (9, 127, 46, 6),
}

GRID = []
for R in (6, 7, 8, 9, 10, 11, 12):
    for B in (96, 104, 112, 120, 127, 134, 143, 152):
        for C in (40, 42, 44, 46, 48, 50, 54, 60):
            for brot in (6, 7, 8):
                GRID.append((R, B, C, brot))


def q_and_heur(R, B, C, brot, N=N_ORB):
    heur = V.heuristic_costs(N, R, B, C, brot)
    angles_persistent = J * brot
    angles_temporary = 128 - 11 - angles_persistent
    Q = (heur['persistent_qubits'] + angles_persistent
         + max(heur['temporary_qubits'], angles_temporary))
    return Q, heur


def main() -> int:
    print(f'ours: lam={OUR_LAM} L={OUR_L:.0f}/pass cost={OUR_COST:,.0f}')
    print(f'grid: {len(GRID)} shapes\n')
    rows = []
    for (R, B, C, brot) in GRID:
        try:
            Q, heur = q_and_heur(R, B, C, brot)
        except Exception:
            continue
        # largest loader cost that still ties us, at three lambda levels
        lmax = {}
        for la in (46.5, 46.9107, 47.5):
            lmax[la] = (OUR_COST / (la * Q) - heur['toffoli']) / 2.0
        # lambda needed to tie us if the loaders can be re-planned at OUR cost
        lam_need = OUR_COST / ((2 * OUR_L + heur['toffoli']) * Q)
        # lambda needed to tie us if the loaders come in at the public best for
        # this brot (brot 7: 3304/pass; brot 8: 4022/pass; brot 6: 2940/pass)
        L_best = {6: 2940.0, 7: 3304.0, 8: 4022.0}[brot]
        lam_need_best = OUR_COST / ((2 * L_best + heur['toffoli']) * Q)
        rows.append(dict(shape=(R, B, C, brot), Q=Q, heurT=heur['toffoli'],
                         lmax=lmax, lam_need=lam_need,
                         lam_need_best=lam_need_best,
                         pub=(R, B, C, brot) in PUBLIC))

    # --- table 1: loader-neutral shapes (L_max >= our loader cost) ---
    print('=== shapes where L_max (at lam=46.9107) >= our 3,304 loader Toffolis/pass ===')
    print(f'{"R":>3}{"B":>5}{"C":>4}{"brot":>5} {"Q":>5} {"heurT":>7} '
          f'{"Lmax@46.5":>10} {"Lmax@46.91":>11} {"Lmax@47.5":>10} '
          f'{"lamNeeded":>10} {"public?":>8}')
    cand = [r for r in rows if r['lmax'][46.9107] >= OUR_L]
    cand.sort(key=lambda r: -r['lmax'][46.9107])
    for r in cand:
        print(f'{r["shape"][0]:>3}{r["shape"][1]:>5}{r["shape"][2]:>4}{r["shape"][3]:>5} '
              f'{r["Q"]:>5} {r["heurT"]:>7} {r["lmax"][46.5]:>10.0f} '
              f'{r["lmax"][46.9107]:>11.0f} {r["lmax"][47.5]:>10.0f} '
              f'{r["lam_need"]:>10.4f} {"PUB" if r["pub"] else "":>8}')
    if not cand:
        print('  NONE')
    print(f'  ({len(cand)} of {len(rows)} grid shapes qualify)\n')

    # --- table 2: shapes whose T*Q is better even with the loader term held
    #     at the public best for their brot (i.e. they need only a good table)
    print('=== shapes that beat us even with the loader at the public best for their brot ===')
    print(f'{"R":>3}{"B":>5}{"C":>4}{"brot":>5} {"Q":>5} {"heurT":>7} '
          f'{"lamNeeded":>10} {"public?":>8}')
    cand2 = [r for r in rows if r['lam_need_best'] < OUR_LAM]
    cand2.sort(key=lambda r: r['lam_need_best'])
    for r in cand2:
        print(f'{r["shape"][0]:>3}{r["shape"][1]:>5}{r["shape"][2]:>4}{r["shape"][3]:>5} '
              f'{r["Q"]:>5} {r["heurT"]:>7} {r["lam_need_best"]:>10.4f} '
              f'{"PUB" if r["pub"] else "":>8}')
    if not cand2:
        print('  NONE')
    print(f'  ({len(cand2)} of {len(rows)} grid shapes qualify)\n')

    # --- table 3: best T*Q over the grid (ignoring lambda and loaders) ---
    print('=== grid shapes with the smallest Q*(heurT+2*L_best) (loader at public best) ===')
    print(f'{"R":>3}{"B":>5}{"C":>4}{"brot":>5} {"Q":>5} {"heurT":>7} {"T":>7} {"TQ":>10} '
          f'{"cost@floor":>14} {"public?":>8}')
    rows3 = []
    for r in rows:
        L_best = {6: 2940.0, 7: 3304.0, 8: 4022.0}[r['shape'][3]]
        T = 2 * L_best + r['heurT']
        rows3.append((r, T, T * r['Q'], OUR_LAM * T * r['Q']))
    rows3.sort(key=lambda x: x[2])
    for r, T, TQ, cost in rows3[:20]:
        print(f'{r["shape"][0]:>3}{r["shape"][1]:>5}{r["shape"][2]:>4}{r["shape"][3]:>5} '
              f'{r["Q"]:>5} {r["heurT"]:>7} {T:>7.0f} {TQ:>10,.0f} {cost:>14,.0f} '
              f'{"PUB" if r["pub"] else "":>8}')
    ours_TQ = (2 * 3304 + 6500) * 405
    print(f'\n  ours: T=13108 Q=405 TQ={ours_TQ:,} cost@floor={OUR_COST:,.0f}')
    print(f'  grid best TQ={rows3[0][2]:,.0f} '
          f'({rows3[0][2]/ours_TQ:.4f}x ours) shape={rows3[0][0]["shape"]}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
