#!/usr/bin/env python3
"""chem_bank_truncation_probe.py -- how much error does a smaller B cost, exactly?

A DF-THC bank rho shares ONE orthonormal basis U_rho (B columns) across all its
C blocks:  X_rho,c = U_rho diag(w_rho,c) U_rho^T  (a *simultaneous*
diagonalisation).  So "shrinking B" cannot mean an arbitrary projection -- it
means KEEPING FEWER u_b COLUMNS.  Because

    sum_c X_rc^2 = U_rho diag(sum_c w_rc^2) U_rho^T,

the best b columns to keep are the top-b eigenvectors of that matrix, which ARE
the u_b columns with the largest sum_c w_rc^2.  Dropping a column therefore
coincides exactly with `chem_loader_synth.py --prune-b` (which drops the LAST
columns of each bank, and the shipped table is already ordered by importance).

This tool reports the OFFICIAL metrics (error_1, error_2, Lambda, E_gap,
lambda_eff) of the pruned families via `evaluate_dfthc_vectors`, i.e. without
quantisation.  Dropping columns is the only way left to cut lambda_h2 -- the one
large lever -- so the numbers decide whether the prune-B lane is viable at all.

Usage:  chem_bank_truncation_probe.py [--banks 120,112,...,46]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path("/home/bandoc/Downloads/opencode")
VERIFIERS = ROOT / "work/toolchain/verifiers"
SHIPPED = ROOT / "work/trees/v158_invsqrt36/dfthcsos/submission.npz"
BROT = 7


def load_family():
    sys.path[:0] = [str(VERIFIERS), str(VERIFIERS / "dfthcsos")]
    from dfthcsos.scoreinfra import dfthc_math as DM
    from dfthcsos.scoreinfra import reference as REF
    with np.load(SHIPPED) as z:
        words = np.asarray(z["angle_words"], dtype=np.int64)
        edges = np.asarray(z["tree_edges"], dtype=np.int64)
        w = np.asarray(z["W"], dtype=np.float64)
        h2i = np.asarray(z["H2_I"], dtype=np.float64)
        h1i = float(np.asarray(z["H1_I"]))
        hsym = np.asarray(z["Hsym_lower"])
    ref = REF.load_reference(REF.check_fcidump())
    S = np.asarray(DM.symmetric_from_lower(hsym, 76), dtype=np.float64)
    beta_1 = h1i - 0.5 * float(np.trace(S))
    u_all = DM.reconstruct_u_vectors(words / (1 << (BROT - 1)), edges)
    u_all = u_all / np.linalg.norm(u_all, axis=1, keepdims=True)
    return DM, ref, S, beta_1, float(REF.UPPER_ENERGY), u_all, w, h2i


def metrics(DM, ref, S, beta_1, upper, u_all, w, offsets):
    m = DM.evaluate_dfthc_vectors(u_all, w, offsets, S, beta_1, ref, energy_upper=upper)
    return m


def fmt(m):
    return (f"e1={1e3*m['error_1']:8.3f}  e2={1e3*m['error_2']:9.3f}  "
            f"Lam={m['Lambda']:8.3f}  E_gap={m['E_gap']:8.4f}  lam={m['lambda_eff']:7.3f}")


def ok(m):
    return bool(m["error_1"] <= 0.020 and m["error_2"] <= 0.020 and m["Lambda"] > 49.0
                and m["E_gap"] > 3.914898 and m["gap_in_domain"])


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "work/recon/chem_bank_truncation.json"))
    ap.add_argument("--banks", default="120,116,112,108,104,96,88,80,72,64,56,46")
    a = ap.parse_args()

    DM, ref, S, beta_1, upper, u_all, w, h2i = load_family()
    R, B, C = w.shape
    offsets = h2i - w.sum(axis=1)                        # W = H2_I - sum_b w_b
    span = int(SHIPPED.exists()) and np.asarray(S).shape
    one_body = u_all[:76]

    m0 = metrics(DM, ref, S, beta_1, upper, u_all, w, offsets)
    print(f"shipped ({R},{B},{C}):  {fmt(m0)}   {'PASS' if ok(m0) else 'fail'}")
    rows = [dict(B=B, **{k: float(m0[k]) for k in
                         ("error_1", "error_2", "Lambda", "E_gap", "lambda_eff")},
                 pass_=ok(m0))]

    for b in [int(x) for x in a.banks.split(",")]:
        ub = u_all[76:].reshape(R, B, 76)
        score = np.sum(w ** 2, axis=2)                   # (R,B)  sum_c w_rc^2
        keep = np.argsort(-score, axis=1)[:, :b]
        keep.sort(axis=1)
        ub2 = np.take_along_axis(ub, keep[:, :, None], axis=1)
        w2 = np.take_along_axis(w, keep[:, :, None], axis=1)
        u2 = np.concatenate([one_body, ub2.reshape(R * b, 76)], axis=0)
        m = metrics(DM, ref, S, beta_1, upper, u2, w2, offsets)
        rows.append(dict(B=b, **{k: float(m[k]) for k in
                                 ("error_1", "error_2", "Lambda", "E_gap", "lambda_eff")},
                         pass_=ok(m)))
        print(f"B={b:4d}:  {fmt(m)}   {'PASS' if ok(m) else 'fail'}")
    Path(a.out).write_text(json.dumps(dict(shipped_B=B, rows=rows), indent=1))
    print("wrote", a.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
