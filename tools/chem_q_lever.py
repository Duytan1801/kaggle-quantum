#!/usr/bin/env python3
"""chem_q_lever.py — enumerate the chemistry Q_total / T_total lever.

WHAT THIS ANSWERS
-----------------
The chemistry score is  score = lambda_eff * T_total * Q_total  (lower better).

The verifier computes (work/toolchain/verifiers/dfthcsos/verify.py):

    Q_total = (heuristic_persistent + angles_persistent)
              + max(heuristic_temporary, angles_temporary)

    heuristic_persistent = outer_persistent + inner_persistent   <- SpinFreeData_V1
    heuristic_temporary  = max(outer_temporary, inner_temporary)  <- SpinFreeData_V1
    angles_persistent    = batch_size * brot
    angles_temporary     = max_k(circuit.num_qubits) - selection - angles_persistent

The SpinFreeData_V1 numbers depend ONLY on (R, B, C, N, chi, beta=brot) -- i.e.
on the NPZ FACTORIZATION -- and NOT on the loader circuits.  So Q_total is a
pure function of the factorization: we can enumerate it with zero simulation.

This tool:
  1. reads the shipped npz and reports its (R, B, C, N, brot);
  2. evaluates the verifier's own cost model for that factorization;
  3. sweeps a grid of plausible alternative factorizations and reports
     (T_total, Q_total, score-proxy) so we can see which direction the Q lever
     actually moves.

It uses the verifier's UNCHANGED model code (imported, never copied).
"""
from __future__ import annotations

import argparse
import json
import math
import pathlib
import sys

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
sys.path.insert(0, str(ROOT / 'work/toolchain/verifiers'))
sys.path.insert(0, str(ROOT / 'work/toolchain/kickmix'))

import numpy as np  # noqa: E402

from dfthcsos.scoreinfra.costs_prepare import SpinFreeData_V1  # noqa: E402
from dfthcsos import verify as V  # noqa: E402


def model_costs(R: int, B: int, C: int, N: int, brot: int,
                angles_qubits: int = 128, selection_qubits: int = 11,
                batch_size: int = 5) -> dict:
    """Reproduce verify.resource_costs for a hypothetical factorization."""
    m = SpinFreeData_V1(R=R, B=B, C=C, N=N, chi=V.KEEP_BITS, beta=brot)
    oq = m.outer_state_prep_qubit_cost()
    iq = m.inner_state_prep_qubit_cost()
    outer_p, outer_t = int(oq['persistent']), int(oq['temporary'])
    inner_p, inner_t = int(iq['persistent']), int(iq['temporary'])
    heur_p = outer_p + inner_p
    heur_t = max(outer_t, inner_t)
    angles_p = batch_size * brot
    angles_t = angles_qubits - selection_qubits - angles_p
    persistent = heur_p + angles_p
    temporary = max(heur_t, angles_t)
    Q = persistent + temporary
    heur_tof = int(m.outer_state_prep()) + int(m.inner_state_prep()) + int(m.givens_rotations())
    return {
        'R': R, 'B': B, 'C': C, 'N': N, 'brot': brot,
        'outer_persistent': outer_p, 'outer_temporary': outer_t,
        'inner_persistent': inner_p, 'inner_temporary': inner_t,
        'heuristic_persistent': heur_p, 'heuristic_temporary': heur_t,
        'angles_persistent': angles_p, 'angles_temporary': angles_t,
        'persistent_qubits': persistent, 'temporary_qubits': temporary,
        'Q_total': Q,
        'outer_toffoli': int(m.outer_state_prep()),
        'inner_toffoli': int(m.inner_state_prep()),
        'givens_toffoli': int(m.givens_rotations()),
        'heuristic_toffoli': heur_tof,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--npz', type=pathlib.Path,
                    default=ROOT / 'work/trees/v157_cost_surface/dfthcsos/submission.npz')
    ap.add_argument('--grid', action='store_true')
    ap.add_argument('--out', type=pathlib.Path, default=None)
    args = ap.parse_args()

    d = np.load(args.npz, allow_pickle=True)
    print('=== npz keys ===')
    for k in d.files:
        a = d[k]
        print(f'  {k}: shape={getattr(a, "shape", None)} dtype={getattr(a, "dtype", None)}')

    # The verifier builds `w` from U (R,B,N) and W (R,B,C) -- see
    # scoreinfra.reference.load_factorization:  rank_r, bases_b, copies_c = W.shape
    U, W = d['U'], d['W']
    R, B, C = W.shape
    N = U.shape[-1]
    print(f'\nU.shape={U.shape}  W.shape={W.shape}  -> rank_r={R}, bases_b={B}, '
          f'ensemble_c={C}, N={N}')

    # num_orbitals and brot: read them the way the verifier does.
    no = N
    brot = None
    for key in ('brot', 'beta'):
        if key in d.files:
            brot = int(np.asarray(d[key]).reshape(-1)[0])
            print(f'{key} = {brot}')

    if no is None:
        no = 76
        print('num_orbitals: not in npz -> assuming 76 (from givens_toffoli 1950)')
    if brot is None:
        brot = 7
        print('brot: not in npz -> assuming 7 (from the receipt)')

    base = model_costs(R, B, C, no, brot)
    print('\n=== verifier cost model at the SHIPPED factorization ===')
    for k, v in base.items():
        print(f'  {k} = {v}')

    if args.grid:
        print('\n=== sweep: which (R,B,C,N,brot) lowers Q_total? ===')
        rows = []
        for r in range(1, 13):
            for b in (8, 16, 24, 32, 48, 64, 96, 127, 128):
                for c in range(1, 13):
                    for n in (no,):
                        for bb in (5, 6, 7, 8):
                            try:
                                mc = model_costs(r, b, c, n, bb)
                            except Exception:
                                continue
                            rows.append(mc)
        rows.sort(key=lambda d: (d['Q_total'], d['heuristic_toffoli']))
        seen = set()
        print(f'{"R":>3} {"B":>4} {"C":>3} {"brot":>5} {"Q":>5} {"heurT":>7} '
              f'{"heur_tof":>9} {"outerT":>7} {"innerT":>7} {"innerTof":>9}')
        shown = 0
        for mc in rows:
            key = (mc['Q_total'], mc['heuristic_toffoli'])
            if key in seen:
                continue
            seen.add(key)
            print(f'{mc["R"]:>3} {mc["B"]:>4} {mc["C"]:>3} {mc["brot"]:>5} '
                  f'{mc["Q_total"]:>5} {mc["heuristic_temporary"]:>7} '
                  f'{mc["heuristic_toffoli"]:>9} {mc["outer_temporary"]:>7} '
                  f'{mc["inner_temporary"]:>7} {mc["inner_toffoli"]:>9}')
            shown += 1
            if shown >= 40:
                break

        # ---- targeted: keep RC (and hence the outer state-prep) fixed, vary B --
        print('\n=== targeted: fix R=9,C=46 (RC=414), sweep B and brot ===')
        print(f'{"B":>5} {"brot":>5} {"Q":>5} {"innerT":>7} {"innerTof":>9} '
              f'{"heur_tof":>9} {"outerTof":>9} {"givensT":>8} {"T_total":>8}')
        for b in (8, 16, 24, 32, 48, 64, 96, 127):
            for bb in (6, 7, 8):
                try:
                    mc = model_costs(9, b, 46, no, bb)
                except Exception:
                    continue
                print(f'{b:>5} {bb:>5} {mc["Q_total"]:>5} {mc["inner_temporary"]:>7} '
                      f'{mc["inner_toffoli"]:>9} {mc["heuristic_toffoli"]:>9} '
                      f'{mc["outer_toffoli"]:>9} {mc["givens_toffoli"]:>8} '
                      f'{mc["heuristic_toffoli"] + 6608:>8}')

    if args.out:
        args.out.write_text(json.dumps(base, indent=1) + '\n')
        print('wrote', args.out)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
