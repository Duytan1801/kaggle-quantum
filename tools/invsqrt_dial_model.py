#!/usr/bin/env python3
"""invsqrt_dial_model.py -- build the full-domain LINEAR model of the 33 dial angles.

H54.  The 37 q invsqrt circuit's error is set by 33 unconditional generic rotations
(the "dial").  Measured properly (invsqrt_dial_sens.py), the tracked phase responds
LINEARLY to a small perturbation of most dial angles: resp_i(x) = c_i(x) * delta with
c_i(x) in {0, +1/2} for the small weights (and a half-turn branch flip for the big
weights, whose perturbation crosses a carry threshold).  H53's refit probe saw zero
response because it measured at the wrong scale/field -- this tool is the replacement.

This script computes, over the FULL legal domain (x = 1..3,133,452):
  e0(x)   baseline signed error in units of 2^-64 turns (int64)
  c_i(x)  linear coefficient of dial angle i (int64, = resp_i/delta in 2^-64 units)
  the per-angle distinct response values, so the matrix can be stored as uint8 codes

Outputs MODEL.npz:
  e0          (N,) int64
  resp_codes  (33,N) uint8   index into resp_values
  resp_values (33,K) int64   K = number of distinct responses per angle
  xs          (N,) uint64
  delta       scalar string

Usage: invsqrt_dial_model.py CIRCUIT.kmb OUTDIR [--delta 2**-40] [--bs 256]
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys
import time
from fractions import Fraction

import numpy as np

sys.path.insert(0, '/home/bandoc/Downloads/opencode/work/toolchain/kickmix')
sys.path.insert(0, '/home/bandoc/Downloads/opencode/work/toolchain/verifiers')

import kickmix as km  # noqa: E402
from invsqrt.verify_submission_invsqrt import (  # noqa: E402
    ProblemSpecInvSqrt, reference_values, sample_shots, to_bits, half_turns_to_units,
    validate_registers, z_pow_class,
)


def parse_op(line: str):
    toks = line.split()
    name = toks[0]
    wires, bit, cond, angle = [], None, None, None
    rest = toks[1:]
    if 'if' in rest:
        i = rest.index('if')
        cond = int(rest[i + 1][1:])
        rest = rest[:i]
    for t in rest:
        if t.startswith('q'):
            wires.append(int(t[1:]))
        elif t.startswith('b'):
            bit = int(t[1:])
        else:
            angle = Fraction(t)
    return name, tuple(wires), bit, cond, angle


def fmt_angle(a: Fraction) -> str:
    return f'{float(a):.40f}'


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
    ap.add_argument('outdir')
    ap.add_argument('--delta', default='2**-40')
    ap.add_argument('--bs', type=int, default=256)
    args = ap.parse_args()
    out = pathlib.Path(args.outdir)
    out.mkdir(parents=True, exist_ok=True)

    delta = eval(args.delta, {'__builtins__': {}}, {})  # noqa: S307
    delta = Fraction(delta, 1) if isinstance(delta, int) else Fraction(delta)
    d64 = int(delta * (1 << 64))       # delta in units of 2^-64 turns

    text = str(km.Circuit.from_file(args.circuit))
    lines = text.splitlines()
    gen = []
    for i, ln in enumerate(lines):
        s = ln.strip()
        if not s.startswith('Z_POW'):
            continue
        try:
            o = parse_op(s)
        except Exception:
            continue
        if o[0] == 'Z_POW' and z_pow_class(o[4]) == 'rotation':
            gen.append((i, o))
    assert len(gen) == 33, len(gen)

    spec = ProblemSpecInvSqrt.for_n_p(10)
    spec = ProblemSpecInvSqrt(width=spec.width, max_x=spec.max_x, beta=spec.beta,
                              precision_bits=spec.precision_bits, shots_per_x=1,
                              system_qubits=spec.system_qubits)
    N = spec.max_x
    xs = np.arange(1, N + 1, dtype=np.uint64)

    base_circuit = km.Circuit(text)
    x_reg, scratch = validate_registers(base_circuit, spec)
    t0 = time.time()
    base = run_phase(base_circuit, spec, x_reg, xs, args.bs)
    target, tol = reference_values(spec, xs)
    e0 = (base - target).view(np.int64)
    ratio = np.abs(e0).astype(np.float64) / tol.astype(np.float64)
    print(f'baseline: worst ratio {ratio.max():.9f} at x={int(np.argmax(ratio))+1} '
          f'({time.time()-t0:.1f}s)')

    codes = np.zeros((33, N), dtype=np.uint8)
    values = []
    for k, (li, o) in enumerate(gen):
        new = (o[4] + delta) % 1
        nl = list(lines)
        nl[li] = f'Z_POW q{o[1][0]} {fmt_angle(new)}'
        c = km.Circuit('\n'.join(nl) + '\n')
        p = run_phase(c, spec, x_reg, xs, args.bs)
        d = (p.astype(np.int64) - base.astype(np.int64))
        uq, inv = np.unique(d, return_inverse=True)
        if len(uq) > 255:
            raise SystemExit(f'angle {k}: {len(uq)} distinct responses (>255)')
        codes[k] = inv.astype(np.uint8)
        values.append(uq.astype(np.int64))
        print(f'  angle {k:2d} q{o[1][0]:2d} w={float(o[4]):.15f} distinct={len(uq)} '
              f'vals={uq[:4].tolist()} ({time.time()-t0:.0f}s)')

    np.savez_compressed(out / 'dial_model.npz', e0=e0, resp_codes=codes,
                        resp_values=np.array(values, dtype=object), xs=xs,
                        tol=tol, delta=str(delta))
    (out / 'dial_model.json').write_text(json.dumps(dict(
        circuit=str(args.circuit), delta=str(delta), n_x=int(N),
        rotations=[dict(k=k, line=li, qubit=int(o[1][0]), angle=str(o[4]),
                         angle_float=float(o[4]), weight=float(o[4])) for k, (li, o) in enumerate(gen)],
        baseline_worst_ratio=float(ratio.max()),
        baseline_worst_x=int(np.argmax(ratio)) + 1,
        seconds=round(time.time() - t0, 1)), indent=1))
    print('saved', out / 'dial_model.npz')


if __name__ == '__main__':
    main()
