#!/usr/bin/env python3
"""chem_truncate.py — how does the DF-THC factorization trade B against the
20 mHa error budget and against Lambda?

THE QUESTION
------------
The chemistry score is lambda_eff * T_total * Q_total with

    lambda_eff = sqrt(E_gap * (2*Lambda - E_gap))
    Q_total    = f(R, B, C, N, brot)          <- cost model
    T_total    = angles_toffoli + f(R, B, C, N, brot)

so a SMALLER B is worth a lot:  (R=9, C=46) gives

    B=127 -> Q=405, T=13108     (our shipped tree)
    B= 48 -> Q=386, T=11264     (-19 qubits, -1844 Toffolis)
    B= 16 -> Q=351, T=10266     (-54 qubits, -2842 Toffolis)

The blocker is the accuracy budget: the shipped factorization already sits at
error_1 = 19.99999977 mHa and error_2 = 19.99999975 mHa against a 20 mHa
limit, so there is no slack left -- UNLESS the error at the limit is an
artifact of the current choice rather than a hard floor.

THIS TOOL measures that directly.  It drops the weakest b-vectors (the ones
whose weights contribute least to each rho's operators) and reports, for each
truncation:

    error_1, error_2   (the 20 mHa budget)
    Lambda, lambda_eff
    Q_total, T_total (from the verifier's cost model)
    score proxy = lambda_eff * T_total * Q_total

All metric code is the verifier's OWN UNCHANGED implementation.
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
from dfthcsos.scoreinfra import dfthc_math as DM  # noqa: E402


def cost_model(R, B, C, N, brot, angles_toffoli, angles_qubits=128,
               selection_qubits=11, batch_size=5):
    heur = V.heuristic_costs(N, R, B, C, brot)
    angles_persistent = batch_size * brot
    angles_temporary = angles_qubits - selection_qubits - angles_persistent
    persistent = heur['persistent_qubits'] + angles_persistent
    temporary = max(heur['temporary_qubits'], angles_temporary)
    Q = persistent + temporary
    T = angles_toffoli + heur['toffoli']
    return Q, T, heur


def evaluate(u_all, w, W_rho_c, S, beta_1, ref, energy_upper):
    return DM.evaluate_dfthc_vectors(u_all, w, W_rho_c, S, beta_1, ref,
                                     energy_upper=energy_upper)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--npz', type=pathlib.Path,
                    default=ROOT / 'work/trees/v157_cost_surface/dfthcsos/submission.npz')
    ap.add_argument('--brot', type=int, default=7)
    ap.add_argument('--angles-toffoli', type=float, default=6608.0)
    ap.add_argument('--keep', default='127,112,96,80,64,48,32,24,16,8',
                    help='comma list of B values to test (uniform truncation per rho)')
    ap.add_argument('--out', type=pathlib.Path, default=None)
    args = ap.parse_args()

    inputs = V.load_inputs(args.npz)
    with np.load(args.npz, allow_pickle=False) as d:
        words = np.array(d['angle_words'])
        edges = np.array(d['tree_edges'])
        H2_I = np.array(d['H2_I'], dtype=np.float64)

    R, B, C = inputs.w.shape
    N = inputs.num_orbitals
    w = np.asarray(inputs.w, dtype=np.float64)
    S = np.asarray(inputs.S, dtype=np.float64)
    beta_1 = float(inputs.beta_1)
    ref = inputs.ref
    eu = inputs.energy_upper

    u_all = DM.reconstruct_u_vectors(words / (1 << (args.brot - 1)), edges)
    one_body = u_all[:N]
    u_two = u_all[N:].reshape(R, B, N)

    # weight of each b inside its rho: sum_c |w[r,b,c]|
    weight = np.abs(w).sum(axis=2)          # (R, B)
    order = np.argsort(-weight, axis=1)     # best first

    results = []

    def record(tag, Bk, kept, w_new, H2_mode):
        u2 = np.stack([u_two[r, kept[r], :] for r in range(R)])   # (R, Bk, N)
        u_all_new = np.vstack([one_body, u2.reshape(R * Bk, N)])
        W_new = H2_I - np.sum(w_new, axis=1) if H2_mode == 'orig' \
            else -np.sum(w_new, axis=1)
        m = evaluate(u_all_new, w_new, W_new, S, beta_1, ref, eu)
        Q, T, heur = cost_model(R, Bk, C, N, args.brot, args.angles_toffoli)
        lam = float(m['lambda_eff'])
        row = {
            'tag': tag, 'B': Bk, 'R': R, 'C': C,
            'error_1_mHa': float(m['error_1']) * 1000.0,
            'error_2_mHa': float(m['error_2']) * 1000.0,
            'passes': bool(V.passes_accuracy(m)),
            'Lambda': float(m['Lambda']),
            'lambda_eff': lam,
            'E_gap': float(m['E_gap']),
            'Q_total': Q, 'T_total': T,
            'score_proxy': lam * T * Q,
            'H2_mode': H2_mode,
        }
        results.append(row)
        print(f'{tag:>22} B={Bk:>4} err1={row["error_1_mHa"]:>12.6f} '
              f'err2={row["error_2_mHa"]:>12.6f} lam={lam:>9.4f} '
              f'Q={Q:>4} T={T:>7.0f} score={row["score_proxy"]:>14.1f} '
              f'{"PASS" if row["passes"] else "FAIL"}', flush=True)
        return row

    # --- baseline (no truncation) -------------------------------------------
    all_idx = np.tile(np.arange(B), (R, 1))
    record('baseline', B, all_idx, w, 'orig')

    for Bk in [int(x) for x in args.keep.split(',')]:
        if Bk >= B:
            continue
        kept = np.stack([order[r, :Bk] for r in range(R)])       # (R, Bk)
        w_new = np.take_along_axis(w, kept[:, :, None], axis=1)   # (R, Bk, C)
        record(f'trunc-{Bk}', Bk, kept, w_new, 'orig')
        record(f'trunc-{Bk}-W0', Bk, kept, w_new, 'zero')

    if args.out:
        args.out.write_text(json.dumps(results, indent=1) + '\n')
        print('wrote', args.out)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
