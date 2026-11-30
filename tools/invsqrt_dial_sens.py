#!/usr/bin/env python3
"""invsqrt_dial_sens.py -- sensitivity of the final phase to each of the 33 dial angles.

Background (H54).  The 37 q invsqrt circuit's error is set by 33 UNCONDITIONAL generic
rotations (the "dial"), 11 on q18, 18 on q19, 2 on q25, 2 on q31.  H53's refit probe
reported an EXACTLY ZERO response of the tracked phase to a 2^-40-turn perturbation of
every dial angle, yet deleting all 33 rotations changes the final phase by ~0.125 turns.
That contradiction means the refit probe was broken, not that the angles are dead.

This tool measures the response properly:
  * it uses the official verifier's own simulator + phase reader
    (half_turns_to_units(sim.read_shot_phase(i))), so the numbers are the ones the
    verifier sees;
  * it perturbs ONE angle at a time by a user-chosen delta and re-simulates;
  * it reports the response per (angle, x) as an exact integer multiple of delta.

Usage:
  invsqrt_dial_sens.py CIRCUIT.kmb OUTDIR [--delta 2**-12] [--sample-npz prof.npz]
                [--top 20000] [--rand 20000] [--angles 0,1,2]
Outputs OUTDIR/sens.npz  with:
  xs       (n,)   the x values sampled
  base     (n,)   baseline tracked phase in units of 2^-64 turns (uint64)
  resp     (33,n) response in units of 2^-64 turns per delta unit (int64)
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


def run_phase(circuit, spec, x_reg, xs, bs=256):
    """Return the tracked phase (units of 2^-64 turns, uint64) for each x."""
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
    ap.add_argument('--delta', default='2**-12')
    ap.add_argument('--sample-npz', default=None)
    ap.add_argument('--top', type=int, default=20000)
    ap.add_argument('--rand', type=int, default=20000)
    ap.add_argument('--bs', type=int, default=256)
    ap.add_argument('--angles', default=None, help='comma list of rotation indices to probe')
    args = ap.parse_args()
    out = pathlib.Path(args.outdir)
    out.mkdir(parents=True, exist_ok=True)

    delta = eval(args.delta, {'__builtins__': {}}, {})  # noqa: S307 - controlled input
    if isinstance(delta, int):
        delta = Fraction(delta, 1)
    else:
        delta = Fraction(delta)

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
    print(f'{len(gen)} generic rotations found')
    assert len(gen) == 33, len(gen)

    # ---- choose the x sample
    spec = ProblemSpecInvSqrt.for_n_p(10)
    spec = ProblemSpecInvSqrt(width=spec.width, max_x=spec.max_x, beta=spec.beta,
                              precision_bits=spec.precision_bits, shots_per_x=1,
                              system_qubits=spec.system_qubits)
    if args.sample_npz:
        d = np.load(args.sample_npz)
        ratios = d['ratios']
        order = np.argsort(-ratios)[:args.top]
        top_x = (order + 1).astype(np.uint64)
        rng = np.random.default_rng(20261129)
        rest = np.setdiff1d(np.arange(1, spec.max_x + 1, dtype=np.uint64), top_x)
        pick = rest if len(rest) <= args.rand else rng.choice(rest, size=args.rand, replace=False)
        xs = np.concatenate([top_x, np.sort(pick)]).astype(np.uint64)
    else:
        xs = np.arange(1, min(spec.max_x, args.rand) + 1, dtype=np.uint64)
    print(f'sample: {len(xs)} x values')

    base_circuit = km.Circuit(text)
    x_reg, scratch = validate_registers(base_circuit, spec)
    t0 = time.time()
    base = run_phase(base_circuit, spec, x_reg, xs, args.bs)
    print(f'baseline phase: {time.time()-t0:.1f}s')

    target, tol = reference_values(spec, xs)
    err0 = (base - target).view(np.int64)
    ratio0 = np.abs(err0).astype(np.float64) / tol.astype(np.float64)
    print(f'baseline worst ratio on sample: {ratio0.max():.6f}')

    idxs = range(33) if not args.angles else [int(v) for v in args.angles.split(',')]
    resp = np.zeros((33, len(xs)), dtype=np.int64)
    meta = []
    t0 = time.time()
    for k in idxs:
        li, o = gen[k]
        ang = o[4]
        # perturb: angle + delta (mod 1)
        new = (ang + delta) % 1
        nl = list(lines)
        nl[li] = f'Z_POW q{o[1][0]} {fmt_angle(new)}'
        c = km.Circuit('\n'.join(nl) + '\n')
        p = run_phase(c, spec, x_reg, xs, args.bs)
        d = (p.astype(np.int64) - base.astype(np.int64))
        resp[k] = d
        nz = int((d != 0).sum())
        print(f'  angle {k:2d} q{o[1][0]:2d} w={float(ang):.12f} -> resp nonzero {nz}/{len(xs)} '
              f'max|d|={int(np.abs(d).max())}  ({time.time()-t0:.0f}s)')
        meta.append(dict(k=k, line=li, qubit=o[1][0], angle=str(ang),
                         angle_float=float(ang), nonzero=nz,
                         max_abs=int(np.abs(d).max())))

    np.savez_compressed(out / 'sens.npz', xs=xs, base=base, resp=resp,
                        target=target, tol=tol, delta=str(delta))
    (out / 'sens.json').write_text(json.dumps(dict(
        circuit=str(args.circuit), delta=str(delta), n_x=len(xs),
        rotations=[dict(line=li, qubit=o[1][0], angle=str(o[4]), angle_float=float(o[4]))
                   for li, o in gen],
        runs=meta, seconds=round(time.time() - t0, 1)), indent=1))
    print('saved', out / 'sens.npz')


if __name__ == '__main__':
    main()
