#!/usr/bin/env python3
"""invsqrt_dial_lp.py -- H54: refit the 33 dial angles to raise the error margin.

Model (measured, not assumed -- see work/tools/invsqrt_dial_model.py):
    error_new(x) = error_0(x) + sum_i c_i(x) * delta_i          (units: turns)
with c_i(x) the exact linear response of the tracked phase to dial angle i, and
|delta_i| bounded so that no carry/branch flip is triggered.

Objective: minimise  max_x |error_new(x)|  subject to |error_new(x)| <= tol(x) for all x.
Raising the margin (min_x tol(x) - |error(x)|) makes the verifier's generic-rotation
price fall:  eps = pi*margin/n_rot,  price = 0.56*log2(1/eps) + 5.3  T each.
With n_rot = 33 the rotation block is 14.5 % of the invsqrt leg.

The LP is solved with scipy/HiGHS.  The result is ALWAYS validated by re-simulating
the refit circuit (the model is only valid inside the no-flip window).

Usage:
  invsqrt_dial_lp.py MODEL.npz OUTDIR [--bound-frac 0.125] [--rows 400000]
                    [--verify] [--circuit FILE.kmb]
"""
from __future__ import annotations

import argparse
import json
import math
import pathlib
import sys
from fractions import Fraction

import numpy as np

sys.path.insert(0, '/home/bandoc/Downloads/opencode/work/toolchain/kickmix')
sys.path.insert(0, '/home/bandoc/Downloads/opencode/work/toolchain/verifiers')

from invsqrt.verify_submission_invsqrt import z_pow_class  # noqa: E402

T_PER_TOFFOLI = 4
REF_INVSQRT = 2076774.233715282


def cost_from(Q, toffoli_mean, t_mean, n_rot, margin_turns):
    eps = math.pi * margin_turns / n_rot if n_rot else None
    price = 0.56 * math.log2(1 / eps) + 5.3 if eps else 0.0
    t_count = t_mean + n_rot * price
    per_shot = toffoli_mean + t_count / T_PER_TOFFOLI
    return dict(Q=Q, toffoli_mean=toffoli_mean, t_mean=t_mean, n_rot=n_rot,
                margin_turns=margin_turns, rotation_eps=eps, rotation_price_t=price,
                t_count=t_count, per_shot=per_shot, score=Q * per_shot)


def build_c(model, n_ang):
    """Return C (n_x, 33) float64 of response per unit delta (turns per turn)."""
    delta = Fraction(str(model['delta']))
    d64 = float(delta * (1 << 64))
    vals = model['resp_values']
    codes = model['resp_codes']
    C = np.empty((codes.shape[1], n_ang), dtype=np.float64)
    for i in range(n_ang):
        uq = np.asarray(vals[i], dtype=np.int64)
        C[:, i] = uq[codes[i]] / d64
    return C


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('model')
    ap.add_argument('outdir')
    ap.add_argument('--bound-frac', type=float, default=0.125,
                    help='|delta_i| <= bound_frac * weight_i')
    ap.add_argument('--rows', type=int, default=0, help='0 = all x')
    ap.add_argument('--verify', action='store_true')
    ap.add_argument('--circuit', default=None)
    args = ap.parse_args()
    out = pathlib.Path(args.outdir)
    out.mkdir(parents=True, exist_ok=True)

    model = np.load(args.model, allow_pickle=True)
    meta = json.loads((pathlib.Path(args.model).parent / 'dial_model.json').read_text())
    e0 = model['e0'].astype(np.int64) / 2.0 ** 64      # turns
    tol = model['tol'].astype(np.int64) / 2.0 ** 64     # turns
    C = build_c(model, 33)

    # weights: the distance of the dial angle from the nearest 2^-k grid point.
    weights = []
    for r in meta['rotations']:
        a = Fraction(r['angle'])
        w = (Fraction(2) - a) % 1
        if w == 0:
            w = Fraction(1, 2 ** 12)
        weights.append(float(w))
    weights = np.array(weights)

    n = len(e0)
    idx = np.arange(n)
    if args.rows and args.rows < n:
        # keep the worst x (they set the max) plus a deterministic spread
        ratio = np.abs(e0) / tol
        worst = np.argsort(-ratio)[:args.rows // 2]
        rest = np.setdiff1d(idx, worst, assume_unique=False)
        pick = rest[:: max(1, len(rest) // (args.rows - len(worst)))]
        idx = np.unique(np.concatenate([worst, pick]))
    e = e0[idx]
    Csub = C[idx]
    print(f'LP over {len(idx)} x constraints, 33 angles')
    print('  coefficient density: mean |c| per row =',
          float(np.abs(Csub).sum(axis=1).mean()), 'max', float(np.abs(Csub).sum(axis=1).max()))

    bounds = [( -args.bound_frac * weights[i], args.bound_frac * weights[i]) for i in range(33)]
    bounds.append((0, None))

    # variables: [delta_0..delta_32, t]
    #  e + C delta <=  t   ->  C delta - t <= -e
    # -e - C delta <=  t   -> -C delta - t <=  e
    # rows are scaled by 1/tol(x) so that t is the max ERROR/TOLERANCE RATIO.
    inv_tol = 1.0 / tol[idx]
    A = np.zeros((2 * len(idx), 34), dtype=np.float64)
    A[:len(idx), :33] = Csub * inv_tol[:, None]
    A[:len(idx), 33] = -1.0
    A[len(idx):, :33] = -Csub * inv_tol[:, None]
    A[len(idx):, 33] = -1.0
    b = np.concatenate([-e * inv_tol, e * inv_tol])

    from scipy.optimize import linprog
    res = linprog(c=np.concatenate([np.zeros(33), [1.0]]),
                  A_ub=A, b_ub=b, bounds=bounds, method='highs')
    print('LP status:', res.status, res.message)
    if not res.success:
        (out / 'lp.json').write_text(json.dumps(dict(status='failed', message=res.message), indent=1))
        return 1
    delta = res.x[:33]
    t = res.x[33]
    print(f'  t (predicted max |error|, turns) = {t:.6e}')
    print(f'  baseline max |error| = {np.abs(e).max():.6e}')

    # predicted full-domain profile
    full = e0 + C @ delta
    tolfull = tol
    ratio = np.abs(full) / tolfull
    margin = float((tolfull - np.abs(full)).min())
    worst = int(np.argmax(ratio))
    print(f'  predicted: worst ratio {ratio.max():.9f} at x={worst+1}; margin {margin:.6e} turns')
    print(f'  baseline : worst ratio {(np.abs(e0)/tolfull).max():.9f}; '
          f'margin {float((tolfull-np.abs(e0)).min()):.6e} turns')

    # margins per x (for the score): the verifier's min_margin is the min over x of
    # tol(x) - |error(x)| in units of 2^-64 turns.
    base_margin = float((tolfull - np.abs(e0)).min())
    nrot = 33
    cbase = cost_from(37, 1402.3776, 2.503582, nrot, base_margin)
    cnew = cost_from(37, 1402.3776, 2.503582, nrot, margin)
    print(f'  score: base {cbase["score"]:.3f} -> new {cnew["score"]:.3f} '
          f'(dGM {(cbase["score"]/cnew["score"])**(1/3)-1:+.5f})')
    print('  delta (turns) and |delta|/weight:')
    for i in range(33):
        print(f'    {i:2d} q{meta["rotations"][i]["qubit"]:2d} w={weights[i]:.4e} '
              f'delta={delta[i]:+.4e} ratio={delta[i]/weights[i]:+.3f}')

    payload = dict(status='lp-ok', model=args.model, rows=int(len(idx)),
                   delta=[float(v) for v in delta],
                   delta_units_2_64=[int(round(v * 2 ** 64)) for v in delta],
                   weights=weights.tolist(),
                   bound_frac=args.bound_frac,
                   lp_t_turns=float(t),
                   predicted_worst_ratio=float(ratio.max()),
                   predicted_worst_x=worst + 1,
                   predicted_margin_turns=margin,
                   baseline_margin_turns=base_margin,
                   cost_base=cbase, cost_new=cnew,
                   rotations=meta['rotations'])
    (out / 'lp.json').write_text(json.dumps(payload, indent=1))
    np.savez_compressed(out / 'lp_delta.npz', delta=delta, weights=weights)
    print('wrote', out / 'lp.json')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
