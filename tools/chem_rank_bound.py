#!/usr/bin/env python3
"""chem_rank_bound.py — a rigorous rank lower bound on the DF-THC chemistry leg.

The official chemistry metric is

    error_2 = || x x^T - h ||_F ,   x in R^{D x (R*C)},  D = n(n+1)/2 = 2926

where `h` is the symmetry-shifted two-body target in the triangular metric
(`chemistry.packed_target`).  Because `rank(x x^T) <= R*C`, every factorization
obeys

    error_2  >=  tail(R*C)  :=  || h - best_rank(R*C)(h) ||_F
                             =  sqrt( sum_{k > R*C} lambda_k^2 )

with lambda the eigenvalues of the (symmetric) target.  This is a HARD bound:
no amount of fitting, no choice of B, no GPU time can beat it.  It converts
"is shape (R,B,C) feasible at 20 mHa?" into a one-off spectral computation.

The bound is tight in the sense that it is attained iff the optimal rank-(R*C)
approximation is itself expressible as x x^T with x's columns being the
Kronecker-style pair projectors the ANSATZ allows; the achievable error is
therefore >= tail and usually somewhat above it.  So `tail > 0.02` is a KILL
and `tail << 0.02` is a green light for the fit, not a proof of feasibility.

Usage:
    PYTHONPATH=work/toolchain/verifiers work/toolchain/venv/bin/python \
        work/tools/chem_rank_bound.py [--shapes 9,127,46 6,96,40 ...]

Writes work/recon/chem_rank_bound.json and prints a table.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path('/home/bandoc/Downloads/opencode')
KIT = ROOT / 'work/gens/anazemcev_viberteam_r6_2026-12-01/chem_rebuild_source/rebuild_source'
VERIFIERS = ROOT / 'work/toolchain/verifiers'
OUT = ROOT / 'work/recon/chem_rank_bound.json'

N_ORB = 76
BUDGET = 0.020            # error_2 budget, in Ha (= 20 mHa)


def build_h():
    """The shape-independent (D x D) target, exactly as the verifiers see it."""
    sys.path[:0] = [str(KIT), str(VERIFIERS)]
    import chemistry as C

    ctx = C.load_context(VERIFIERS)
    # packed_target only reads n = data["U"].shape[-1]; the rest of `data` is
    # consumed by native_inputs (fixed shifts + a zero weight matrix).
    r, b, c = 1, 1, 1
    dummy = {
        'U': np.zeros((r, b, N_ORB)),
        'W': np.zeros((r, b, c)),
        'H2_I': np.zeros((r, c)),
    }
    h = C.packed_target(ctx, dummy)
    return np.asarray(h, dtype=np.float64)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('--shapes', nargs='*', default=['9,127,46', '6,96,40', '6,127,46', '9,96,46'])
    ap.add_argument('--budget', type=float, default=BUDGET)
    args = ap.parse_args()

    t0 = time.monotonic()
    h = build_h()
    d = h.shape[0]
    asym = float(np.abs(h - h.T).max())
    print(f'h: {h.shape}  ||h||_F = {np.linalg.norm(h):.6f}  asymmetry = {asym:.3e}', flush=True)

    t = time.monotonic()
    lam = np.linalg.eigvalsh(h)
    lam = lam[::-1]                       # descending
    lam_abs2 = lam ** 2
    tail_sq = np.concatenate([np.cumsum(lam_abs2[::-1])[::-1], [0.0]])
    # tail_sq[L] = sum_{k >= L} lam_k^2  (0-based, so rank L keeps k < L)
    tail = np.sqrt(tail_sq)
    print(f'eigh {d}x{d}: {time.monotonic()-t:.1f}s   '
          f'lam_max={lam[0]:.6f}  lam_min={lam[-1]:.3e}  '
          f'#neg={int((lam < 0).sum())}', flush=True)

    # minimum rank that satisfies the budget
    ok = np.nonzero(tail <= args.budget)[0]
    L_star = int(ok[0]) if len(ok) else None
    print(f'L* (min R*C with tail <= {args.budget}) = {L_star}', flush=True)

    rows = []
    for spec in args.shapes:
        R, B, C = (int(x) for x in spec.split(','))
        L = R * C
        rows.append(dict(shape=[R, B, C], rank=L, tail=float(tail[L]),
                         feasible_by_rank=bool(tail[L] <= args.budget),
                         slack=float(args.budget - tail[L])))
        print(f'  ({R},{B},{C})  R*C={L:5d}  tail={tail[L]:.6f} Ha '
              f'= {tail[L]*1000:8.3f} mHa   {"FEASIBLE-RANK" if tail[L] <= args.budget else "IMPOSSIBLE"}'
              f'   slack={args.budget-tail[L]:+.6f}', flush=True)

    # the rank/budget frontier: tail at every power-of-two-ish rank
    frontier = []
    for L in [50, 100, 150, 200, 240, 300, 400, 414, 500, 600, 800, 1000, 1500, 2000, 2500]:
        if L < d:
            frontier.append(dict(rank=L, tail=float(tail[L])))

    payload = dict(
        built_unix=time.time(), dim=int(d), norm_h=float(np.linalg.norm(h)),
        budget=args.budget, L_star=L_star, shapes=rows, frontier=frontier,
        lam_head=[float(x) for x in lam[:12]],
        seconds=time.monotonic() - t0,
    )
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(payload, indent=2))
    print(f'\nwrote {OUT}  ({time.monotonic()-t0:.1f}s total)', flush=True)


if __name__ == '__main__':
    main()
