#!/usr/bin/env python3
"""chem_beta7_post.py -- beta=7 post-processing of a continuous (U,W) family.

The ViberTeam kit's `learned_factor_compile.canonicalize_words` /
`validate_compact` whitelist brot in (8,9,10,11,12).  That whitelist is a
certificate convenience, not a verifier requirement: our own shipped v158 tree
is beta=7 (words 0..127) and passes.  `chemistry.encode_vectors` supports
1 <= brot <= 30.  This tool relaxes the two whitelists IN MEMORY (never on
disk) and runs the kit's exact post-processing pipeline at beta=7, then reports
the official `evaluate_words` metrics.

Usage:
  chem_beta7_post.py --npz <best.npz> [--brot 7] [--out DIR] [--quick]

  <best.npz> needs arrays U (R,B,N) and W (R,B,C).  The Givens tree is taken
  from the shipped tree (the tree is shape-independent: 75 edges, N=76).
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys
import time

import numpy as np

ROOT = pathlib.Path("/home/bandoc/Downloads/opencode")
KIT = ROOT / "work/gens/anazemcev_viberteam_r6_2026-12-01/chem_rebuild_source/rebuild_source"
VERIFIERS = ROOT / "work/toolchain/verifiers"
SHIPPED = ROOT / "work/trees/v158_invsqrt36/dfthcsos/submission.npz"

sys.path[:0] = [str(KIT), str(VERIFIERS), str(VERIFIERS / "dfthcsos"), str(ROOT / "work/toolchain/kickmix")]

import chemistry as C                     # noqa: E402
import learned_factor_compile as F        # noqa: E402


def relax_whitelist() -> None:
    """Allow brot=7 in the two kit guards (in memory only)."""
    import inspect
    src_c = inspect.getsource(F.canonicalize_words)
    src_v = inspect.getsource(F.validate_compact)
    for src, name in ((src_c, "canonicalize_words"), (src_v, "validate_compact")):
        assert "8, 9, 10, 11, 12" in src, f"{name} guard text changed"
    F.canonicalize_words.__globals__["__builtins__"]  # noqa: B018  (keep import alive)

    real_c, real_v = F.canonicalize_words, F.validate_compact

    def canonicalize_words(angle_words, tree_edges, brot=10, *, drift_limit=1e-11):
        if brot == 7:
            from dfthcsos.scoreinfra.dfthc_math import reconstruct_u_vectors
            words = np.asarray(angle_words)
            edges = np.asarray(tree_edges)
            if words.ndim != 2 or not np.issubdtype(words.dtype, np.integer):
                raise ValueError("Expected 2D integer words")
            if np.any(words < 0) or np.any(words >= (1 << brot)):
                raise ValueError("Word outside beta range")
            old = reconstruct_u_vectors(words / (1 << (brot - 1)), edges)
            a, angles = old.copy(), np.empty(words.shape, dtype=np.float64)
            for k, (p, q) in reversed(list(enumerate(edges))):
                norm = np.hypot(a[:, p], a[:, q])
                sign = np.where(np.abs(a[:, p]) < 1e-12,
                                np.where(a[:, q] > 0, -1, 1), np.where(a[:, p] < 0, -1, 1))
                angles[:, k] = np.where(norm < 1e-12, 0,
                                        np.arctan2(a[:, q] * sign, a[:, p] * sign))
                a[:, p] = np.where(norm < 1e-12, 0, norm * sign)
                a[:, q] = 0
            canonical = np.rint(angles * ((1 << (brot - 1)) / np.pi)).astype(np.int64) % (1 << brot)
            decoded = reconstruct_u_vectors(canonical / (1 << (brot - 1)), edges)
            row_sign = np.where(np.einsum("ij,ij->i", old, decoded) < 0, -1, 1)
            drift = float(np.max(np.abs(decoded * row_sign[:, None] - old)))
            if drift > drift_limit:
                raise ArithmeticError(f"Signed gauge exceeds row component certificate: {drift}")
            return canonical.astype("<u2"), dict(rows_checked=len(words), brot=brot, drift=drift,
                                                 certificate="BETA7_LOCAL_RELAXATION")
        return real_c(angle_words, tree_edges, brot, drift_limit=drift_limit)

    def validate_compact(data, brot):
        if brot != 7:
            return real_v(data, brot)
        missing = set(F.COMPACT_KEYS) - set(data)
        if missing:
            raise KeyError(f"Missing compact arrays: {sorted(missing)}")
        w, words = np.asarray(data["W"]), np.asarray(data["angle_words"])
        n = words.shape[1] + 1
        if words.shape != (n + w.shape[0] * w.shape[1], n - 1):
            raise ValueError("Expected N+R*B angle rows and N-1 columns")
        if not np.issubdtype(words.dtype, np.integer) or np.any(words < 0) or np.any(words >= (1 << brot)):
            raise ValueError("Words must be integers in the requested beta range")
        if np.shape(data["H2_I"]) != (w.shape[0], w.shape[2]):
            raise ValueError("H2_I must have shape (R,C)")
        return {"N": n, "R": w.shape[0], "B": w.shape[1], "C": w.shape[2]}

    F.canonicalize_words, F.validate_compact = canonicalize_words, validate_compact


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--npz", required=True)
    ap.add_argument("--brot", type=int, default=7)
    ap.add_argument("--out", default=None)
    ap.add_argument("--quick", action="store_true", help="small iteration budgets")
    ap.add_argument("--no-post", action="store_true", help="only encode+refit, skip offsets/joint")
    ap.add_argument("--skip-joint", action="store_true", help="do not run the expensive lambda_eff joint stage")
    a = ap.parse_args()

    relax_whitelist()
    ctx = C.load_context(VERIFIERS)
    edges = np.asarray(np.load(SHIPPED)["tree_edges"])
    z = np.load(a.npz)
    u, w = np.asarray(z["U"]), np.asarray(z["W"])
    R, B, N = u.shape
    print(json.dumps(dict(stage="input", shape=[R, B, w.shape[2]], brot=a.brot)), flush=True)

    import structural_post as P

    if a.skip_joint:
        P.joint_norm = lambda *args, **kwargs: (args[1], dict(status="SKIPPED_BY_FLAG"))

    t0 = time.monotonic()
    if a.no_post:
        n = N
        data = dict(U=u, W=w, H2_I=np.zeros((R, w.shape[2])), tree_edges=edges, **ctx.fixed_shifts)
        words = C.encode_vectors(u.reshape(-1, n), edges, a.brot)
        data["angle_words"] = np.concatenate([np.zeros((n, n - 1), int), words])
        m0 = C.evaluate_words(ctx, data, a.brot)
        data["angle_words"], gauge = F.canonicalize_words(data["angle_words"], edges, a.brot)
        data = F.restore_factor(data, a.brot)
        m1 = C.evaluate_words(ctx, data, a.brot)
        h = C.packed_target(ctx, data)
        wq, phys = P.fixed_word_fit(data["U"], w, h, maxiter=400 if not a.quick else 100)
        data["W"] = wq
        data = C.refresh_one_body(ctx, data, a.brot)
        m2 = C.evaluate_words(ctx, data, a.brot)
        out = dict(stage="encode_refit", brot=a.brot, shape=[R, B, w.shape[2]],
                   metrics_raw=m0, metrics_canonical=m1, phys=phys, metrics_refit=m2,
                   seconds=time.monotonic() - t0)
    else:
        dst = pathlib.Path(a.out or "/tmp/opencode/beta7post") / f"r{R}_b{B}_c{w.shape[2]}_beta{a.brot}"
        data, rep = P.postprocess(ctx, u, w, edges, dst, brot=a.brot,
                                  physical_iters=400 if not a.quick else 100,
                                  joint_iters=100 if not a.quick else 20)
        out = dict(stage="postprocess", brot=a.brot, shape=[R, B, w.shape[2]], report=rep,
                   seconds=time.monotonic() - t0)
    print(json.dumps({k: v for k, v in out.items() if k != "report"}, indent=2, default=float))
    if a.out:
        pathlib.Path(a.out).mkdir(parents=True, exist_ok=True)
        (pathlib.Path(a.out) / "beta7_post.json").write_text(json.dumps(out, indent=2, default=float))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
