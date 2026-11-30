#!/usr/bin/env python3
"""invsqrt_errprofile.py -- per-x error profile of an invsqrt circuit.

Why this matters (H53): the official verifier prices a *generic rotation* at
    0.56*log2(1/eps) + 5.3  T each,  eps = pi*margin/(2^64*n_rot),
where `margin` = min_x (tol(x) - |error(x)|) over all shots.  Our 37 q circuit
spends 33 generic rotations = 237 of its 1639 C-units (14.5 %) and its margin
is only 0.1 % of tol(x=426).  So the *rotation price* is set by how close the
circuit's arithmetic error runs to the tolerance.

This tool computes the error/tolerance ratio for EVERY x, so we can tell:
  * "spiky"  -> a few x values dominate the margin -> a targeted angle refit
                could raise the margin by orders of magnitude (dial gets cheap);
  * "smooth" -> the fit is tight everywhere -> the margin cannot be raised
                cheaply and the dial price is irreducible.

Usage:
  invsqrt_errprofile.py CIRCUIT.kmx [--max-x N] [--batch-size N] [--out FILE.npz]
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys
import time

import numpy as np

sys.path.insert(0, '/home/bandoc/Downloads/opencode/work/toolchain/kickmix')
sys.path.insert(0, '/home/bandoc/Downloads/opencode/work/toolchain/verifiers')

import kickmix as km  # noqa: E402
from invsqrt.verify_submission_invsqrt import (  # noqa: E402
    ProblemSpecInvSqrt, reference_values, sample_shots, to_bits, half_turns_to_units,
    validate_registers, _circuit_sha256,
)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('circuit')
    ap.add_argument('--max-x', type=int, default=None)
    ap.add_argument('--batch-size', type=int, default=256)
    ap.add_argument('--out', default=None)
    ap.add_argument('--max-workers', type=int, default=None)
    args = ap.parse_args()

    circuit = km.Circuit.from_file(args.circuit, format='kmx' if args.circuit.endswith('.kmx') else 'kmb')
    spec = ProblemSpecInvSqrt.for_n_p(10)
    if args.max_x:
        spec = ProblemSpecInvSqrt(
            width=spec.width, max_x=args.max_x, beta=spec.beta,
            precision_bits=spec.precision_bits, shots_per_x=1,
            system_qubits=spec.system_qubits)
    x_reg, scratch = validate_registers(circuit, spec)
    target, tol = reference_values(spec, np.arange(1, spec.max_x + 1, dtype=np.uint64))

    bs = args.batch_size
    sim = km.Simulator(batch_size=bs, debug_print=False, counting_operations=False, seed=12345)
    ratios = np.zeros(spec.max_x, dtype=np.float64)
    signed = np.zeros(spec.max_x, dtype=np.float64)   # error in turns (signed)
    t0 = time.time()
    for start in range(0, spec.max_x, bs):
        xs = sample_shots(spec, start, min(start + bs, spec.max_x))
        n = len(xs)
        if n != bs:
            # pad the last partial batch by repeating the last x
            xs = np.concatenate([xs, np.full(bs - n, xs[-1], dtype=np.uint64)])
        sim.clear_for_shot()
        sim.write_across_shots(x_reg, to_bits(xs, spec.width))
        sim.do(circuit)
        theta = np.array([half_turns_to_units(sim.read_shot_phase(i)) for i in range(n)],
                         dtype=np.uint64)
        idx = xs[:n] - np.uint64(1)
        allowed = tol[idx]
        err = (theta - target[idx]).view(np.int64)
        used = np.abs(err).view(np.uint64)
        ratios[idx] = used / allowed
        signed[idx] = err / 2.0 ** 64
        if start % (bs * 256) == 0:
            el = time.time() - t0
            print(f'  x={start}..{start+n}  {el:.1f}s  '
                  f'worst so far {ratios[:start+n].max():.6f}', flush=True)

    worst = int(np.argmax(ratios))
    summary = {
        'circuit': str(args.circuit),
        'sha256': _circuit_sha256(circuit),
        'max_x': spec.max_x,
        'shots_per_x': 1,
        'worst_ratio': float(ratios[worst]),
        'worst_x': worst + 1,
        'tol_at_worst_turns': float(tol[worst] / 2.0 ** 64),
        'margin_at_worst_turns': float((tol[worst] - abs(signed[worst]) * 2.0 ** 64) / 2.0 ** 64),
        'count_gt_0.5': int((ratios > 0.5).sum()),
        'count_gt_0.9': int((ratios > 0.9).sum()),
        'count_gt_0.99': int((ratios > 0.99).sum()),
        'count_gt_0.999': int((ratios > 0.999).sum()),
        'median_ratio': float(np.median(ratios)),
        'mean_ratio': float(ratios.mean()),
        'p99_ratio': float(np.percentile(ratios, 99)),
        'p999_ratio': float(np.percentile(ratios, 99.9)),
        'seconds': round(time.time() - t0, 1),
    }
    # the top 40 worst x
    order = np.argsort(-ratios)[:40]
    summary['top_x'] = [(int(i + 1), float(ratios[i])) for i in order]
    print(json.dumps(summary, indent=2))
    if args.out:
        np.savez_compressed(args.out, ratios=ratios, signed=signed,
                            tol=tol, target=target)
        print('saved', args.out)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
