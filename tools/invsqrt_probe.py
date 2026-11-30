#!/usr/bin/env python3
"""invsqrt_probe.py — per-shot phase-error profile of an invsqrt .kmb.

H57 (invsqrt min_margin / eps lever).

The official verifier prices an invsqrt circuit as
    cost = Q * (toffoli_mean + (t_base + n_rot*rotation_t_count(eps))/4),
    eps = pi * min_margin / 2^64 / n_rot,
    min_margin = min over shots of (tol(x) - |phase(x) - target(x)|).
The rotation ANGLES are not charged; only the measured worst-case slack is.
So a better angle table is a cheaper circuit with no extra gates.

This probe answers the one question that decides whether the lever is live:

  Q1. Is the worst-case slack SYSTEMATIC (the same phase error repeats at
      every shot of the same x) or SHOT-LIMITED (the 64 shots of one x scatter
      over a range much wider than the slack)?  If shot-limited, no choice of
      angles can widen the slack and the lane is dead.

  Q2. Where is the worst x, and how does the error/tolerance ratio vary with
      x?  (The verifier reports worst_x = 426 for our 37q file.)

It reproduces the verifier's exact RNG stream (base seed from the circuit
hash, the same SeedSequence(chunk) layout) so the numbers are the verifier's
own, and it prints per-x statistics over a chosen set of x values.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import pathlib
import sys
import time

import numpy as np

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
VERIFIER = ROOT / 'work/toolchain/verifiers/invsqrt/verify_submission_invsqrt.py'
sys.path.insert(0, str(ROOT / 'work/toolchain/kickmix'))

spec_ = importlib.util.spec_from_file_location('vinv', VERIFIER)
vinv = importlib.util.module_from_spec(spec_)
sys.modules['vinv'] = vinv
spec_.loader.exec_module(vinv)

import kickmix as km  # noqa: E402

DEFAULT = ROOT / 'work/trees/v155_konrad_dqi/invsqrt.kmb'


def load_circuit(path):
    return km.Circuit.from_file(str(path), format='kmb')


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--circuit', type=pathlib.Path, default=DEFAULT)
    ap.add_argument('--x-list', type=str, default='',
                    help='comma separated x values to probe (default: a spread)')
    ap.add_argument('--shots-per-x', type=int, default=64)
    ap.add_argument('--n-spread', type=int, default=120,
                    help='number of spread x values when --x-list is empty')
    ap.add_argument('--out', type=pathlib.Path, default=None)
    args = ap.parse_args()

    circuit = load_circuit(args.circuit)
    spec = vinv.ProblemSpecInvSqrt.for_n_p(vinv.N_P)
    print(json.dumps({'max_x': spec.max_x, 'width': spec.width,
                      'shots_per_x': spec.shots_per_x,
                      'num_shots': spec.num_shots,
                      'batch_size': vinv.DEFAULT_BATCH_SIZE,
                      'BATCHES_PER_CHUNK': vinv.BATCHES_PER_CHUNK,
                      'num_qubits': circuit.num_qubits}), flush=True)

    target, tol = vinv.reference_values(
        spec, np.arange(1, spec.max_x + 1, dtype=np.uint64))

    x_reg, scratch = vinv.validate_registers(circuit, spec)
    circuit_hash = vinv._circuit_sha256(circuit)
    print(json.dumps({'circuit_sha256': circuit_hash,
                      'base_seed': int(circuit_hash, 16)}), flush=True)

    if args.x_list:
        xs = [int(v) for v in args.x_list.split(',') if v.strip()]
    else:
        # a spread: small x (where tol is large), the worst x, and large x
        base = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16,
                17, 100, 200, 300, 400, 425, 426, 427, 428, 500, 1000,
                3133452, 3133451, 2000000, 1000000, 100000, 10000, 1000]
        extra = np.linspace(1, spec.max_x, args.n_spread).astype(np.int64)
        xs = sorted(set(base) | set(int(v) for v in extra))
    shots = args.shots_per_x

    # Reproduce the verifier's RNG exactly: it seeds per CHUNK of
    # BATCHES_PER_CHUNK*batch_size shots.  We simulate a synthetic shot
    # index range that starts at 0 so the first chunk's seed matches.
    batch_size = vinv.DEFAULT_BATCH_SIZE
    chunk_shots = vinv.BATCHES_PER_CHUNK * batch_size
    base_seed = int(circuit_hash, 16)
    seeds = (np.random.SeedSequence(base_seed, pool_size=8)
             .generate_state(4 * len(range(0, spec.num_shots, chunk_shots)),
                             dtype=np.uint64).reshape(-1, 4))
    chunk_seed = int.from_bytes(seeds[0], 'little')

    sim = km.Simulator(batch_size=shots, debug_print=False,
                       counting_operations=True, seed=chunk_seed)

    # the verifier walks shots 0..N, x = shot % max_x + 1.  To probe a given
    # x we therefore use shot index (x-1) and its 64 repetitions.
    rows = []
    started = time.monotonic()
    for x in xs:
        # The verifier vectorises: it writes a whole batch of shots and then
        # runs the circuit once.  We do the same with `shots` copies of x, so
        # the per-shot measurement outcomes (the HMR/R draws) are exactly the
        # kind of scatter the verifier sees.
        sim.clear_for_shot()
        sim.write_across_shots(
            x_reg, vinv.to_bits(np.full(shots, x, dtype=np.uint64), spec.width))
        sim.do(circuit)
        phases = [vinv.half_turns_to_units(sim.read_shot_phase(i))
                  for i in range(shots)]
        tgt = int(target[x - 1])
        errs = np.array([abs((int(p) - tgt) & ((1 << 64) - 1)
                             if (int(p) - tgt) < 0 else (int(p) - tgt))
                         for p in phases], dtype=np.int64)
        allowed = int(tol[x - 1])
        ratio = errs / allowed
        rows.append(dict(
            x=int(x), tol=int(allowed),
            err_min=int(errs.min()), err_max=int(errs.max()),
            err_spread=int(errs.max() - errs.min()),
            ratio_max=float(ratio.max()), ratio_min=float(ratio.min()),
            slack_at_worst=int(allowed - errs.max()),
            slack_at_best=int(allowed - errs.min()),
            distinct_phases=len(set(phases)),
        ))
        print(json.dumps(rows[-1]), flush=True)

    # summary
    worst = max(rows, key=lambda r: r['ratio_max'])
    spreads = [r['err_spread'] for r in rows]
    slack = [r['slack_at_worst'] for r in rows]
    summary = dict(
        circuit=str(args.circuit), circuit_sha256=circuit_hash,
        shots_per_x=shots, x_probed=len(rows),
        worst_ratio=float(worst['ratio_max']), worst_x=int(worst['x']),
        median_err_spread=float(np.median(spreads)),
        max_err_spread=int(max(spreads)),
        min_slack_at_worst_shot=int(min(slack)),
        # live lever test: if the shot spread is bigger than the slack we
        # could gain by better angles, the slack is shot-limited.
        shot_limited=bool(max(spreads) > min(slack)),
        elapsed=round(time.monotonic() - started, 1),
        rows=rows,
    )
    print(json.dumps({k: v for k, v in summary.items() if k != 'rows'}, indent=1))
    if args.out:
        args.out.write_text(json.dumps(summary, indent=1) + '\n')
        print('wrote', args.out)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
