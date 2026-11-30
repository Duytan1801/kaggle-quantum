#!/usr/bin/env python3
"""invsqrt_phase_probe.py — raw phase granularity + response linearity.

Prints the raw `read_shot_phase` values (as Fractions) for a base circuit and
for angle-bumped variants, so we can measure (a) the simulator's phase
quantisation and (b) the exact response coefficient of a Z_POW angle bump.
"""
from __future__ import annotations

import argparse
import pathlib
import re
import sys
from decimal import Decimal, localcontext

import numpy as np

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
sys.path.insert(0, str(ROOT / 'work/toolchain/kickmix'))
sys.path.insert(0, str(ROOT / 'work/toolchain/verifiers/invsqrt'))
sys.path.insert(0, str(ROOT / 'work/tools'))

import kickmix as km  # noqa: E402
import verify_submission_invsqrt as vinv  # noqa: E402
from invsqrt_refit import is_rotation, read_gates  # noqa: E402

ZPOW_RE = re.compile(r'^Z_POW\s+(q\d+)\s+([-+0-9.eE]+)(\s+if\s+\S+)?\s*$')


def set_angle_decimal(gates: list[str], index: int, delta: Decimal) -> list[str]:
    out = list(gates)
    m = ZPOW_RE.match(out[index].strip())
    assert m, out[index]
    with localcontext() as ctx:
        ctx.prec = 120
        old = Decimal(m.group(2))
        new = old + delta
    out[index] = f'Z_POW {m.group(1)} {new}'
    return out


def raw_phase(gates, x_reg, spec, xs, batch=256):
    sim = km.Simulator(batch_size=batch, debug_print=False,
                       counting_operations=False, seed=12345)
    circuit = km.Circuit('\n'.join(gates) + '\n')
    out = []
    for s in range(0, len(xs), batch):
        chunk = xs[s:s + batch]
        n = len(chunk)
        padded = np.concatenate([chunk, np.full(batch - n, chunk[-1], dtype=np.uint64)])
        sim.clear_for_shot()
        sim.write_across_shots(
            x_reg, (padded[None, :] >> np.arange(spec.width, dtype=np.uint64)[:, None]) & 1 == 1)
        sim.do(circuit)
        for i in range(n):
            out.append(sim.read_shot_phase(i))
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--circuit', type=pathlib.Path,
                    default=ROOT / 'work/trees/v155_konrad_dqi/invsqrt.kmb')
    ap.add_argument('--gate-line', type=int, default=8415)
    ap.add_argument('--bump-bits', type=int, default=40)
    ap.add_argument('--xs', type=str, default='1,2,3,426,427,1000')
    args = ap.parse_args()

    spec = vinv.ProblemSpecInvSqrt.for_n_p(vinv.N_P)
    gates = read_gates(args.circuit)
    circuit = km.Circuit('\n'.join(gates) + '\n')
    x_reg, _ = vinv.validate_registers(circuit, spec)
    idx = args.gate_line
    m = ZPOW_RE.match(gates[idx].strip())
    print(f'gate {idx}: {gates[idx]}')

    xs = np.array([int(v) for v in args.xs.split(',')], dtype=np.uint64)
    base = raw_phase(gates, x_reg, spec, xs)

    for bits in (args.bump_bits - 2, args.bump_bits, args.bump_bits + 2):
        with localcontext() as ctx:
            ctx.prec = 120
            delta = Decimal(1) / (Decimal(2) ** bits)
        variant = set_angle_decimal(gates, idx, delta)
        bumped = raw_phase(variant, x_reg, spec, xs)
        print(f'--- bump 2^-{bits} half-turns = {float(delta):.6e} ---')
        for x, b, u in zip(xs, base, bumped):
            d = u - b
            nominal = float(delta) / 2 * (1 << 64)
            print(f'  x={int(x):>8}  base={b}  diff_units={float(d * (1 << 64)):+.1f} '
                  f'(nominal {nominal:+.1f})')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
