#!/usr/bin/env python3
"""chem_shape_landscape.py — is there ANY (R,B,C,brot) shape whose chemistry cost
beats ours, evaluated at the achievable lambda_eff floor?

Why this exists
---------------
The public catalogue (`manwithacat/vqcc-apache-public-circuits`, 506 chemistry
rows) prices every public chemistry circuit.  Each row carries its shape
(R,B,C,brot), its loader cost (`T_angles` = 2 x loader Toffolis per pass), its
`Q_total`, and its `lambda_eff`.  Grouping the rows by shape gives, for each
shape:
  * the best loader cost anyone has published for that shape,
  * the best lambda_eff anyone has reached for that shape,
  * the best actual cost.

The decisive question is whether the *shape* can pay for itself.  Since
lambda_eff is bounded below by the saturated error budget (~46.91 for this
molecule: the error budget is exactly saturated, NR-0309), the optimistic cost
of a shape is

    cost_floor(shape) = 46.91065903646806 * T_total(shape, L_best(shape))
                                            * Q_total(shape)

and a shape is only interesting if cost_floor < our 249,036,492.  This script
computes cost_floor exactly (T_total and Q_total come from the OFFICIAL
verifier's cost model, not from a fitted formula) and prints the ranking.

A second table asks the opposite question: for each shape, how much would the
lambda_eff have to improve to make the shape pay off?
"""
from __future__ import annotations

import collections
import csv
import pathlib
import sys

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
sys.path.insert(0, str(ROOT / 'work/toolchain/verifiers'))
sys.path.insert(0, str(ROOT / 'work/toolchain/kickmix'))

from dfthcsos import verify as V  # noqa: E402

MANIFEST = ROOT / 'work/gens/manwithacat_vqcc_apache_public_circuits_2026-11-30/manifest.csv'
OUR_LAM = 46.91065903646806
OUR_COST = 249036492.05325943
OUR_T = 13108.0
OUR_Q = 405
N_ORB = 76
J = 5
LAM_FLOORS = [46.9107, 47.5, 48.5, 50.0]


def q_and_heur(R, B, C, brot, N=N_ORB):
    heur = V.heuristic_costs(N, R, B, C, brot)
    angles_persistent = J * brot
    angles_temporary = 128 - 11 - angles_persistent
    Q = (heur['persistent_qubits'] + angles_persistent
         + max(heur['temporary_qubits'], angles_temporary))
    return Q, heur


def main() -> int:
    rows = [r for r in csv.DictReader(open(MANIFEST)) if r['task'] == 'chemistry']
    by_shape = collections.defaultdict(list)
    for r in rows:
        try:
            key = (int(r['R']), int(r['B']), int(r['C']), int(r['brot']))
        except ValueError:
            continue
        by_shape[key].append(r)

    out = []
    for shape, rs in by_shape.items():
        R, B, C, brot = shape
        try:
            Q, heur = q_and_heur(R, B, C, brot)
        except Exception:
            continue
        L_best = min(float(r['T_angles']) for r in rs) / 2.0
        lam_best = min(float(r['lambda_eff']) for r in rs if r['lambda_eff'])
        cost_best = min(float(r['local_task_score']) for r in rs)
        T = 2 * L_best + heur['toffoli']
        out.append(dict(shape=shape, n=len(rs), L=L_best, Q=Q, T=T,
                        lam_best=lam_best, cost_best=cost_best,
                        cost_floor=OUR_LAM * T * Q,
                        heurT=heur['toffoli']))

    out.sort(key=lambda d: d['cost_floor'])
    print(f'ours: lam={OUR_LAM} T={OUR_T:.0f} Q={OUR_Q} cost={OUR_COST:,.0f}')
    print(f'{len(out)} distinct chemistry shapes in the public catalogue\n')
    hdr = (f'{"R":>3}{"B":>5}{"C":>4}{"brot":>5} {"n":>4} {"Lbest":>7} {"Q":>5} '
           f'{"T":>7} {"cost@floor":>14} {"best cost":>14} {"best lam":>9} {"beat us?":>9}')
    print(hdr)
    print('-' * len(hdr))
    beat = []
    for d in out:
        flag = 'YES' if d['cost_floor'] < OUR_COST else ''
        if flag:
            beat.append(d)
        print(f'{d["shape"][0]:>3}{d["shape"][1]:>5}{d["shape"][2]:>4}{d["shape"][3]:>5} '
              f'{d["n"]:>4} {d["L"]:>7.0f} {d["Q"]:>5} {d["T"]:>7.0f} '
              f'{d["cost_floor"]:>14,.0f} {d["cost_best"]:>14,.0f} '
              f'{d["lam_best"]:>9.4f} {flag:>9}')

    print()
    print('=== shapes whose cost at the lambda floor beats ours ===')
    if not beat:
        print('  NONE')
    for d in beat:
        R, B, C, brot = d['shape']
        # how much must lambda_eff improve so the shape TIES us, and so it
        # reaches +0.50 GM (chemistry cost <= 238,358,000)?
        need_tie = OUR_COST / (d['T'] * d['Q'])
        need_50 = 238358000.0 / (d['T'] * d['Q'])
        print(f'  R{R} B{B} C{C} brot{brot}: L={d["L"]:.0f} T={d["T"]:.0f} Q={d["Q"]} '
              f'cost@floor={d["cost_floor"]:,.0f} | lam needed to TIE {need_tie:.4f}, '
              f'to reach +0.50 GM {need_50:.4f} '
              f'(best published lam for this shape: {d["lam_best"]:.4f})')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
