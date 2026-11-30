#!/usr/bin/env python3
"""invsqrt_dial_probe.py -- exact-precision response probe of the dial angles.

For each requested angle and each requested delta, print the exact distinct
responses of the tracked phase over a sample of x, using EXACT dyadic angle
arithmetic (work/tools/invsqrt_dial_common.fmt_angle_exact).

Usage:
  invsqrt_dial_probe.py CIRCUIT.kmb [--angles 0,1,3,6] [--deltas 2**-12,2**-24,2**-40]
                     [--top 2000] [--rand 2000] [--bs 256]
"""
from __future__ import annotations

import argparse
import collections
import json
import sys
import time
from fractions import Fraction

import numpy as np

sys.path.insert(0, '/home/bandoc/Downloads/opencode/work/toolchain/kickmix')
sys.path.insert(0, '/home/bandoc/Downloads/opencode/work/toolchain/verifiers')

import kickmix as km  # noqa: E402
from invsqrt.verify_submission_invsqrt import (  # noqa: E402
    ProblemSpecInvSqrt, reference_values, sample_shots, to_bits, half_turns_to_units,
    validate_registers,
)
from invsqrt_dial_common import generic_rotation_lines, perturb  # noqa: E402


def run_phase(circuit, spec, x_reg, xs, bs):
    sim = km.Simulator(batch_size=bs, debug_print=False, counting_operations=False, seed=12345)
    out = np.zeros(len(xs), dtype=np.uint64)
    for start in range(0, len(xs), bs):
        chunk = xs[start:start + bs]
        n = len(chunk)
        padded = chunk if n == bs else np.concatenate([chunk, np.full(bs - n, chunk[-1], dtype=np.uint64)])
        sim.clear_for_shot()
        sim.write_across_shots(x_reg, to_bits(padded, spec.width))
        sim.do(circuit)
        for i in range(n):
            out[start + i] = half_turns_to_units(sim.read_shot_phase(i))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('circuit')
    ap.add_argument('--angles', default='0,1,3,6,26')
    ap.add_argument('--deltas', default='2**-12,2**-24,2**-40')
    ap.add_argument('--top', type=int, default=2000)
    ap.add_argument('--rand', type=int, default=2000)
    ap.add_argument('--bs', type=int, default=256)
    ap.add_argument('--profile', default=None, help='npz with ratios for the worst-x selection')
    args = ap.parse_args()

    text = str(km.Circuit.from_file(args.circuit))
    lines = text.splitlines()
    gen = generic_rotation_lines(lines)
    assert len(gen) == 33, len(gen)

    spec = ProblemSpecInvSqrt.for_n_p(10)
    spec = ProblemSpecInvSqrt(width=spec.width, max_x=spec.max_x, beta=spec.beta,
                              precision_bits=spec.precision_bits, shots_per_x=1,
                              system_qubits=spec.system_qubits)
    if args.profile:
        d = np.load(args.profile)
        ratios = d['ratios']
        order = np.argsort(-ratios)[:args.top]
        top_x = (order + 1).astype(np.uint64)
        rng = np.random.default_rng(20261129)
        rest = np.setdiff1d(np.arange(1, spec.max_x + 1, dtype=np.uint64), top_x)
        pick = rest if len(rest) <= args.rand else rng.choice(rest, size=args.rand, replace=False)
        xs = np.concatenate([top_x, np.sort(pick)]).astype(np.uint64)
    else:
        xs = np.arange(1, args.rand + 1, dtype=np.uint64)
    print(f'{len(xs)} x values')

    base_c = km.Circuit(text)
    x_reg, scratch = validate_registers(base_c, spec)
    t0 = time.time()
    base = run_phase(base_c, spec, x_reg, xs, args.bs)
    target, tol = reference_values(spec, xs)
    print(f'baseline done ({time.time()-t0:.1f}s)')

    deltas = [Fraction(eval(d, {'__builtins__': {}}, {})) for d in args.deltas.split(',')]
    aids = [int(a) for a in args.angles.split(',')]
    results = []
    for k in aids:
        li, o = gen[k]
        ang = o[4]
        w = (Fraction(2) - ang) % 1
        print(f'\n=== angle {k}  q{o[1][0]}  theta={float(ang):.18f}  weight(2-theta)={float(w):.6e}')
        for dl in deltas:
            nl = perturb(lines, gen, k, dl)
            c = km.Circuit('\n'.join(nl) + '\n')
            p = run_phase(c, spec, x_reg, xs, args.bs)
            d = (p.astype(np.int64) - base.astype(np.int64))
            cnt = collections.Counter(d.tolist())
            d64 = int(dl * (1 << 64))
            coef = {v: (v / d64) for v, _ in cnt.most_common(4)}
            print(f'  delta={float(dl):.3e} ({dl}): {len(cnt)} distinct; '
                  f'top {[(v, n) for v, n in cnt.most_common(3)]}')
            print(f'      coefficients (turns/turn): {[(round(cf, 12), n) for (v, n), cf in zip(cnt.most_common(3), coef.values())]}')
            results.append(dict(angle=k, delta=str(dl), delta_float=float(dl),
                                 counts=[[int(v), int(n)] for v, n in cnt.most_common(8)]))
    json.dump(results, open('/tmp/opencode/dial_probe.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
