#!/usr/bin/env python3
"""invsqrt_bumpdiag.py — diagnose the phase response to a Z_POW angle bump.

For a chosen rotation gate line, simulate a small range of x with the original
circuit and with the angle bumped by `bump` (in turns), then report the
histogram of `(bumped_phase - base_phase) mod 2^64`.

Usage:
  work/toolchain/venv/bin/python work/tools/invsqrt_bumpdiag.py \
      --circuit work/trees/v155_konrad_dqi/invsqrt.kmb \
      --gate-line 8415 --bump-bits 40 --x0 1 --n 64
"""
from __future__ import annotations

import argparse
import collections
import io
import pathlib
import sys

import numpy as np

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
sys.path.insert(0, str(ROOT / 'work/toolchain/kickmix'))

import kickmix as km  # noqa: E402

sys.path.insert(0, str(ROOT / 'work/toolchain/verifiers/invsqrt'))
import verify_submission_invsqrt as vinv  # noqa: E402

sys.path.insert(0, str(ROOT / 'work/tools'))
from invsqrt_refit import is_rotation, set_angle, read_gates  # noqa: E402


def run(gates, x_reg, spec, xs, batch=256):
    sim = km.Simulator(batch_size=batch, debug_print=False,
                       counting_operations=False, seed=12345)
    circuit = km.Circuit('\n'.join(gates) + '\n')
    out = np.zeros(len(xs), dtype=np.uint64)
    for s in range(0, len(xs), batch):
        chunk = xs[s:s + batch]
        n = len(chunk)
        padded = np.concatenate([chunk, np.full(batch - n, chunk[-1], dtype=np.uint64)])
        sim.clear_for_shot()
        sim.write_across_shots(
            x_reg, (padded[None, :] >> np.arange(spec.width, dtype=np.uint64)[:, None]) & 1 == 1)
        sim.do(circuit)
        for i in range(n):
            out[s + i] = vinv.half_turns_to_units(sim.read_shot_phase(i))
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--circuit', type=pathlib.Path,
                    default=ROOT / 'work/trees/v155_konrad_dqi/invsqrt.kmb')
    ap.add_argument('--gate-line', type=int, default=None)
    ap.add_argument('--rotation-index', type=int, default=0)
    ap.add_argument('--bump-bits', type=int, default=40)
    ap.add_argument('--x0', type=int, default=1)
    ap.add_argument('--n', type=int, default=256)
    args = ap.parse_args()

    spec = vinv.ProblemSpecInvSqrt.for_n_p(vinv.N_P)
    gates = read_gates(args.circuit)
    circuit = km.Circuit('\n'.join(gates) + '\n')
    x_reg, _ = vinv.validate_registers(circuit, spec)
    rot_idx = [i for i, g in enumerate(gates) if is_rotation(g)]

    if args.gate_line is None:
        idx = rot_idx[args.rotation_index]
    else:
        idx = args.gate_line
    m = __import__('re').match(r'^Z_POW\s+(q\d+)\s+([-+0-9.eE]+)(\s+if\s+\S+)?\s*$',
                               gates[idx].strip())
    print(f'gate line {idx}: {gates[idx]}')

    bump = 1.0 / (1 << args.bump_bits)
    variant = set_angle(gates, idx, float(m.group(2)) + bump)

    xs = np.arange(args.x0, args.x0 + args.n, dtype=np.uint64)
    base = run(gates, x_reg, spec, xs)
    bumped = run(variant, x_reg, spec, xs)
    diff = (bumped.astype(object) - base.astype(object))
    diff = np.array([int(d) % (1 << 64) for d in diff], dtype=np.uint64)

    bump_units = int(round(bump * (1 << 64)))
    hist = collections.Counter(int(d) for d in diff)
    print(f'bump_units={bump_units} ({bump_units / 2**64:.6e} turns)')
    print(f'distinct diffs: {len(hist)}')
    for value, count in hist.most_common(20):
        print(f'  diff={value:>22d}  frac={value / bump_units:.6f}  count={count}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
