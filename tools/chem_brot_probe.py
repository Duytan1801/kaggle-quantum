#!/usr/bin/env python3
"""chem_brot_probe.py — is brot=6 (instead of 7) legal for our factorization?

WHY
---
The chemistry score is lambda_eff * T_total * Q_total and BOTH T and Q move
with `brot` (the width of the angle-word registers), with NO change to the
factorization arrays:

    brot=7 : Q=405, heuristic_toffoli=6500, T_total=13108   <- we ship this
    brot=6 : Q=400, heuristic_toffoli=6200, T_total=12808
             (givens rotations 1950 -> 1650; angles_persistent 35 -> 30)

so brot=6 is worth  -5 qubits (-0.137 GM)  and  -300 Toffolis (+0.254 GM)
= about +0.39 GM before any change in lambda_eff.

The blocker is ACCURACY.  The verifier decodes each word as
    theta / pi = word / 2**(brot - 1)
so a 6-bit register has HALF the angular resolution of a 7-bit one, and the
DF-THC residuals (error_1, error_2) grow.  Our brot=7 tree already sits at
19.99999977 mHa against a 20 mHa limit, so this must be measured, not assumed.

THIS TOOL measures it: it re-quantizes the shipped angle_words to a 6-bit grid
(truncate and round) and re-evaluates the verifier's OWN metrics code.

NOTE: this is a SENSITIVITY PROBE on the existing factorization, not a
finished brot=6 submission.  A real brot=6 submission needs the factorization
re-optimized at 6 bits (the public kernel srinath2495/dfthc-r8-b127-c46-brot6-gpu-train
is exactly that experiment) and the loaders rebuilt with 6-bit word registers.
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


def cost(R, B, C, N, brot, angles_toffoli):
    heur = V.heuristic_costs(N, R, B, C, brot)
    angles_persistent = 5 * brot
    angles_temporary = 128 - 11 - angles_persistent
    Q = heur['persistent_qubits'] + angles_persistent + max(heur['temporary_qubits'], angles_temporary)
    T = angles_toffoli + heur['toffoli']
    return Q, T, heur


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--npz', type=pathlib.Path,
                    default=ROOT / 'work/trees/v157_cost_surface/dfthcsos/submission.npz')
    ap.add_argument('--out', type=pathlib.Path, default=None)
    args = ap.parse_args()

    inputs = V.load_inputs(args.npz)
    with np.load(args.npz, allow_pickle=False) as d:
        words = np.array(d['angle_words'])
        edges = np.array(d['tree_edges'])

    R, B, C = inputs.w.shape
    N = inputs.num_orbitals
    w, W, S, beta_1 = inputs.w, inputs.W, inputs.S, float(inputs.beta_1)
    ref, eu = inputs.ref, inputs.energy_upper

    rows = []

    def probe(tag, brot, wds):
        # the verifier requires words < 2**brot
        u_all = DM.reconstruct_u_vectors(wds / (1 << (brot - 1)), edges)
        m = DM.evaluate_dfthc_vectors(u_all, w, W, S, beta_1, ref, energy_upper=eu)
        Q, T, heur = cost(R, B, C, N, brot, 6608.0)
        lam = float(m['lambda_eff'])
        row = {
            'tag': tag, 'brot': brot,
            'error_1_mHa': float(m['error_1']) * 1000.0,
            'error_2_mHa': float(m['error_2']) * 1000.0,
            'Lambda': float(m['Lambda']),
            'lambda_eff': lam,
            'E_gap': float(m['E_gap']),
            'passes': bool(V.passes_accuracy(m)),
            'Q_total': Q, 'T_total': T,
            'score_proxy': lam * T * Q,
        }
        rows.append(row)
        print(f'{tag:>16} brot={brot} err1={row["error_1_mHa"]:>14.6f} '
              f'err2={row["error_2_mHa"]:>14.6f} lam={lam:>9.4f} '
              f'Q={Q:>4} T={T:>7.0f} score={row["score_proxy"]:>14.1f} '
              f'{"PASS" if row["passes"] else "FAIL"}', flush=True)

    probe('shipped-7', 7, words)
    # 6-bit grids: the loader register would hold a 6-bit word, so the
    # representable angles are word/32 instead of word/64.
    probe('brot6-trunc', 6, np.floor(words / 2).astype(np.int64))
    probe('brot6-round', 6, np.round(words / 2).astype(np.int64))
    # 8-bit is the other direction (finer resolution, but the cost model
    # blows up in Q: brot=8 -> Q=697).  Kept for the sensitivity picture.
    probe('brot8-exact', 8, words)

    if args.out:
        args.out.write_text(json.dumps(rows, indent=1) + '\n')
        print('wrote', args.out)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
