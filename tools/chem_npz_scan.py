#!/usr/bin/env python3
"""chem_npz_scan.py — scan every public chemistry npz for its FACTORIZATION SHAPE
and its cost-model numbers.

WHY
---
The chemistry score is  score = lambda_eff * T_total * Q_total, and BOTH
T_total (the state-prep part) and Q_total are pure functions of the npz
factorization shape (R, B, C, N) plus brot:

    Q_total = (outer_persistent + inner_persistent + batch_size*brot)
              + max(outer_temporary, inner_temporary, angles_temporary)
    T_total = angles_toffoli + outer_state_prep + inner_state_prep + givens

So a factorization with a SMALLER B can be worth several GM on its own -- if
lambda_eff does not blow up.  This tool therefore reports, for every npz it
finds:

  * (R, B, C, N) from U (R,B,N) and W (R,B,C)
  * Lambda_H2 from the verifier's own formula
  * the cost-model Q_total / heuristic_toffoli
  * the score proxy  lambda_eff * T_total * Q_total  (with the current loaders)

and ranks them.  All numbers come from the UNCHANGED verifier code.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
sys.path.insert(0, str(ROOT / 'work/toolchain/verifiers'))
sys.path.insert(0, str(ROOT / 'work/toolchain/kickmix'))

import numpy as np  # noqa: E402

from dfthcsos.scoreinfra import dfthc_math as DM  # noqa: E402
from dfthcsos.scoreinfra.costs_prepare import SpinFreeData_V1  # noqa: E402
from dfthcsos import verify as V  # noqa: E402

ANGLES_TOF = 6608.0   # our shipped loaders (unchanged in this comparison)
BATCH = 5
SEL_Q = 11
ANGLES_Q = 128


def factors(npz_path: pathlib.Path) -> dict | None:
    try:
        with np.load(npz_path, allow_pickle=False) as d:
            if not {'U', 'W', 'H2_I'} <= set(d.files):
                return None
            U = np.array(d['U'], dtype=np.float64)
            Wb = np.array(d['W'], dtype=np.float64)
            H2_I = np.array(d['H2_I'], dtype=np.float64)
            has_words = 'angle_words' in d.files
            nw = np.array(d['angle_words']) if has_words else None
    except Exception:
        return None

    R, B, C = Wb.shape
    N = U.shape[-1]
    # native_inputs: w = W, W = H2_I - sum_b w
    w = Wb
    W_c = H2_I - np.sum(w, axis=1)
    lam_h2 = DM.lambda_h2(w, W_c)

    # cost model
    def model(brot):
        m = SpinFreeData_V1(R=R, B=B, C=C, N=N, chi=V.KEEP_BITS, beta=brot)
        oq = m.outer_state_prep_qubit_cost()
        iq = m.inner_state_prep_qubit_cost()
        op, ot = int(oq['persistent']), int(oq['temporary'])
        ip, it = int(iq['persistent']), int(iq['temporary'])
        ap = BATCH * brot
        at = ANGLES_Q - SEL_Q - ap
        heur_p, heur_t = op + ip, max(ot, it)
        Q = heur_p + ap + max(heur_t, at)
        tof = int(m.outer_state_prep()) + int(m.inner_state_prep()) + int(m.givens_rotations())
        return Q, tof, op, ot, ip, it

    # brot is fixed by the loader word registers; try the known values and take
    # the shipped one when the npz carries angle_words whose width matches.
    brot = 7
    if nw is not None:
        # brot is the word-register width; the verifier reads it from the
        # circuits.  7 is our shipped value; also report 6/8 for sensitivity.
        pass

    Q7, tof7, op, ot, ip, it = model(brot)
    Q6, tof6, *_ = model(6)
    return {
        'path': str(npz_path),
        'R': R, 'B': B, 'C': C, 'N': N,
        'num_vectors_needed': N + R * B,
        'angle_words_rows': int(nw.shape[0]) if nw is not None else None,
        'lambda_h2': lam_h2,
        'Q_total_brot7': Q7,
        'heuristic_toffoli_brot7': tof7,
        'T_total_brot7': ANGLES_TOF + tof7,
        'Q_total_brot6': Q6,
        'heuristic_toffoli_brot6': tof6,
        'outer_persistent': op, 'outer_temporary': ot,
        'inner_persistent': ip, 'inner_temporary': it,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('roots', nargs='+')
    ap.add_argument('--top', type=int, default=25)
    ap.add_argument('--out', type=pathlib.Path, default=None)
    args = ap.parse_args()

    files = []
    for r in args.roots:
        p = pathlib.Path(r)
        if p.is_file() and p.suffix == '.npz':
            files.append(p)
        elif p.is_dir():
            files.extend(sorted(p.rglob('*.npz')))
    print(f'scanning {len(files)} npz files under {args.roots}')

    rows = []
    for f in files:
        info = factors(f)
        if info:
            rows.append(info)
    print(f'{len(rows)} usable factorizations\n')

    # lambda_eff = (lambda_h1 + lambda_h2)/E_gap-ish; use lambda_h2 as the
    # discriminating quantity and report the score proxy with E_gap = 3.914898.
    EGAP = 3.914898000020912
    for r in rows:
        # approximate lambda_h1 as negligible (it is a separate small term)
        lam_eff = r['lambda_h2'] / EGAP
        r['lambda_eff_proxy'] = lam_eff
        r['score_proxy'] = lam_eff * r['T_total_brot7'] * r['Q_total_brot7']
        r['score_proxy_brot6'] = lam_eff * (ANGLES_TOF + r['heuristic_toffoli_brot6']) * r['Q_total_brot6']

    rows.sort(key=lambda d: d['score_proxy'])
    print(f'{"B":>5} {"R":>3} {"C":>4} {"N":>4} {"lamH2":>10} {"lamEff~":>8} '
          f'{"Q":>5} {"T":>7} {"scoreProxy":>13} {"path":s}')
    for r in rows[:args.top]:
        print(f'{r["B"]:>5} {r["R"]:>3} {r["C"]:>4} {r["N"]:>4} '
              f'{r["lambda_h2"]:>10.4f} {r["lambda_eff_proxy"]:>8.4f} '
              f'{r["Q_total_brot7"]:>5} {r["T_total_brot7"]:>7.0f} '
              f'{r["score_proxy"]:>13.1f}  {r["path"][-70:]}')

    if args.out:
        args.out.write_text(json.dumps(rows, indent=1) + '\n')
        print('wrote', args.out)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
