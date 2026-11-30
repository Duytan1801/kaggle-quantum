#!/usr/bin/env python3
"""chem_metrics.py — LOCAL chemistry metrics without any circuit simulation.

WHAT THIS IS
------------
The chemistry leg's verifier runs a full shot simulation (the ANGLE loader
circuits) to recover the angle words, then evaluates the DF-THC metrics from
the npz.  The simulation is only needed to RECOVER the words -- the metrics
themselves are a pure function of (npz arrays, angle_words, tree_edges, brot).

This tool calls the verifier's OWN UNCHANGED functions

    dfthcsos.verify.load_inputs(npz)          -> SubmissionInputs
    dfthcsos.verify.evaluate_words(...)        -> metrics (error_1, error_2,
                                                   Lambda, E_gap, lambda_eff)
    dfthcsos.verify.heuristic_costs(...)       -> Q_total / heuristic Toffolis

so a candidate factorization can be scored in seconds instead of hours.  That
makes the FACTORIZATION SHAPE (R, B, C) a searchable quantity.

Usage:
  work/toolchain/venv/bin/python work/tools/chem_metrics.py \
      --npz work/trees/v157_cost_surface/dfthcsos/submission.npz --brot 7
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

from dfthcsos import verify as V  # noqa: E402


def full_metrics(npz_path: pathlib.Path, brot: int,
                 angles_toffoli: float = 6608.0) -> dict:
    inputs = V.load_inputs(npz_path)
    with np.load(npz_path, allow_pickle=False) as d:
        angle_words = np.array(d['angle_words'])
        tree_edges = np.array(d['tree_edges'])

    R, B, C = inputs.w.shape
    N = inputs.num_orbitals
    metrics = V.evaluate_words(inputs, angle_words, tree_edges, brot)
    heur = V.heuristic_costs(N, R, B, C, brot)

    angles_persistent = 5 * brot
    angles_temporary = 128 - 11 - angles_persistent
    persistent = heur['persistent_qubits'] + angles_persistent
    temporary = max(heur['temporary_qubits'], angles_temporary)
    Q = persistent + temporary
    T = angles_toffoli + heur['toffoli']

    lam = float(metrics['lambda_eff'])
    out = {
        'npz': str(npz_path),
        'R': R, 'B': B, 'C': C, 'N': N, 'brot': brot,
        'error_1_mHa': float(metrics['error_1']) * 1000.0,
        'error_2_mHa': float(metrics['error_2']) * 1000.0,
        'error_1_limit_mHa': V.ERROR_1_THRESHOLD * 1000.0,
        'error_2_limit_mHa': V.ERROR_2_THRESHOLD * 1000.0,
        'Lambda': float(metrics['Lambda']),
        'E_SOS': float(metrics['E_SOS']),
        'E_gap': float(metrics['E_gap']),
        'lambda_eff': lam,
        'gap_in_domain': bool(metrics['gap_in_domain']),
        'passes_accuracy': bool(V.passes_accuracy(metrics)),
        'persistent_qubits': persistent,
        'temporary_qubits': temporary,
        'Q_total': Q,
        'heuristic_toffoli': heur['toffoli'],
        'angles_toffoli': angles_toffoli,
        'T_total': T,
        'inner_state_prep_toffoli': heur['inner_state_prep_toffoli'],
        'inner_state_prep_temporary_qubits': heur['inner_state_prep_temporary_qubits'],
        'outer_state_prep_toffoli': heur['outer_state_prep_toffoli'],
        'givens_rotations_toffoli': heur['givens_rotations_toffoli'],
        'score_proxy': lam * T * Q,
    }
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--npz', type=pathlib.Path,
                    default=ROOT / 'work/trees/v157_cost_surface/dfthcsos/submission.npz')
    ap.add_argument('--brot', type=int, default=7)
    ap.add_argument('--angles-toffoli', type=float, default=6608.0)
    ap.add_argument('--out', type=pathlib.Path, default=None)
    args = ap.parse_args()

    m = full_metrics(args.npz, args.brot, args.angles_toffoli)
    for k, v in m.items():
        if isinstance(v, float):
            print(f'{k:>42} = {v!r}')
        else:
            print(f'{k:>42} = {v}')
    if args.out:
        args.out.write_text(json.dumps(m, indent=1) + '\n')
        print('wrote', args.out)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
