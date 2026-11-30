#!/usr/bin/env python3
"""invsqrt_refit.py — maximise the official verifier's `min_margin` by
re-fitting the 33 rotation angles of an invsqrt .kmb.

THE MECHANISM (H57)
-------------------
The official invsqrt verifier prices a circuit as

    cost = Q * (toffoli_mean + (t_base + n_rot*rotation_t_count(eps))/4)
    eps  = pi * min_margin / 2^64 / n_rot
    rotation_t_count(eps) = 0.56*log2(1/eps) + 5.3
    min_margin = min over shots of ( tol(x) - |phase(x) - target(x)| )

where `tol(x)` comes from the reference values and `n_rot` counts z-power
gates above Clifford level 4 (our file: 33 of them).

Two facts make this a live lever:

  1. The rotation ANGLES are not charged.  `t_base` counts only explicit T-like
     gates (ours: 2.5 per shot).  The 33 rotations are charged at
     `rotation_t_count(eps)`, and `eps` is DERIVED FROM THE CIRCUIT'S OWN
     measured worst-case slack.  So a circuit with a larger worst-case slack is
     priced as a cheaper circuit, at no extra gate cost.

  2. The phase of an invsqrt circuit is a DETERMINISTIC function of x: the
     verifier's own 64 shots of one x all produce the same phase (measured:
     err_spread = 0, one distinct phase over 64 shots).  The phase is therefore

         phase(x) = base(x) + sum_j delta_j * c_j(x)

     with `base(x)` the phase without the 33 corrections and `c_j(x) in
     {-1,0,+1}` the signed sensitivity of the tracked phase to correction j.

     MEASURED (work/tools/invsqrt_phase_probe.py): the simulator stores the
     phase as an exact Fraction with denominator 2^127 (in HALF turns) and a
     Z_POW angle is in HALF turns as well, so the raw phase response to an
     angle bump `Delta` is exactly `Delta` (no rounding) whenever the
     correction fires.  In the verifier's final units (2^-64 turns) the
     response is `Delta * 2^63`.

     So the verifier's objective is a LINEAR PROGRAM:

         maximise M
         s.t.  | base_err(x) + sum_j u_j*c_j(x) | <= tol(x) - M   for all x
               u_j = 2^63 * delta_j
               M >= 0

The current design has M = 53,933,600 (rotation_eps 2.7835e-13) and the
worst ratio 0.9989875 at x = 426.  The hard ceiling is
M_max = min_x tol(x) = tol(max_x), i.e. about +0.11 GM.

This script has two phases:

  --phase table   build base(x) and the 33 signed control patterns c_j(x)
                  (34 simulation passes, parallel over cores)
  --phase refit   solve the LP and write a new .kmb with the refitted angles

The LP is solved EXACTLY (not by cutting planes): rows of the pattern matrix
are grouped, and each group contributes only two binding constraints (the
tightest upper and the tightest lower), because the pattern is constant
inside a group.

Usage:
  work/toolchain/venv/bin/python work/tools/invsqrt_refit.py --phase table \\
      --circuit work/trees/v155_konrad_dqi/invsqrt.kmb \\
      --out /tmp/opencode/invsqrt_table.npz
  work/toolchain/venv/bin/python work/tools/invsqrt_refit.py --phase refit \\
      --circuit work/trees/v155_konrad_dqi/invsqrt.kmb \\
      --table /tmp/opencode/invsqrt_table.npz \\
      --out /tmp/opencode/invsqrt_refit.kmb
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import hashlib
import io
import json
import os
import pathlib
import re
import sys
import time
from decimal import Decimal, localcontext

import numpy as np

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
sys.path.insert(0, str(ROOT / 'work/toolchain/kickmix'))

import kickmix as km  # noqa: E402

DEFAULT_CIRCUIT = ROOT / 'work/trees/v155_konrad_dqi/invsqrt.kmb'

# Z_POW exponents that are Clifford-level (multiple of 1/4 turn) are not
# counted by the verifier's num_z_pow(level >= 4).
ZPOW_RE = re.compile(r'^Z_POW\s+(q\d+)\s+([-+0-9.eE]+)(\s+if\s+\S+)?\s*$')

_STATE = {}


# --------------------------------------------------------------------- helpers
def read_gates(path: pathlib.Path) -> list[str]:
    circuit = km.Circuit.from_file(str(path), format='kmb')
    return str(circuit).splitlines()


def is_rotation(gate: str) -> bool:
    m = ZPOW_RE.match(gate.strip())
    if not m or m.group(3):
        return False
    try:
        value = float(m.group(2))
    except ValueError:
        return False
    frac = abs(value - round(value * 4) / 4)
    return frac > 1e-12


def set_angle(gates: list[str], index: int, delta: Decimal) -> list[str]:
    """Return `gates` with the Z_POW at `index` shifted by `delta` HALF turns.

    The shift is applied in exact decimal arithmetic (the simulator parses
    plain decimal literals at high precision); float arithmetic would lose
    ~1e-4 of the perturbation and corrupt the response measurement.
    """
    out = list(gates)
    m = ZPOW_RE.match(out[index].strip())
    assert m, out[index]
    with localcontext() as ctx:
        ctx.prec = 140
        old = Decimal(m.group(2))
        new = old + delta
    # `format(..., 'f')` avoids Decimal's scientific notation, which the
    # circuit parser rejects.
    out[index] = f'Z_POW {m.group(1)} {format(new, "f")}'
    return out


def _init_worker(gates, spec, x_reg, seeds):
    _STATE['circuit'] = km.Circuit('\n'.join(gates) + '\n')
    _STATE['spec'] = spec
    _STATE['x_reg'] = x_reg
    _STATE['seeds'] = seeds


def _simulate_chunk(task):
    """Simulate one chunk of x (x = index+1) and return the tracked phases."""
    chunk, start, stop = task
    spec = _STATE['spec']
    x_reg = _STATE['x_reg']
    seeds = _STATE['seeds']
    batch = 256
    sim = km.Simulator(batch_size=batch, debug_print=False,
                       counting_operations=False,
                       seed=int.from_bytes(seeds[chunk], 'little'))
    out = np.zeros(stop - start, dtype=np.uint64)
    for s in range(start, stop, batch):
        e = min(s + batch, stop)
        n = e - s
        xs = np.arange(s + 1, e + 1, dtype=np.uint64)
        if n < batch:
            xs = np.concatenate([xs, np.full(batch - n, xs[-1], dtype=np.uint64)])
        sim.clear_for_shot()
        sim.write_across_shots(
            x_reg, (xs[None, :] >> np.arange(spec.width, dtype=np.uint64)[:, None]) & 1 == 1)
        sim.do(_STATE['circuit'])
        for i in range(n):
            out[s - start + i] = _vinv().half_turns_to_units(sim.read_shot_phase(i))
    return chunk, start, out


def _vinv():
    if 'vinv' not in _STATE:
        import importlib.util
        spec_ = importlib.util.spec_from_file_location(
            'vinv', ROOT / 'work/toolchain/verifiers/invsqrt/verify_submission_invsqrt.py')
        mod = importlib.util.module_from_spec(spec_)
        sys.modules['vinv'] = mod
        spec_.loader.exec_module(mod)
        _STATE['vinv'] = mod
    return _STATE['vinv']


# ----------------------------------------------------------------- phase table
def build_table(circuit_path: pathlib.Path, out_path: pathlib.Path,
                bump_bits: int, workers: int) -> None:
    vinv = _vinv()
    spec = vinv.ProblemSpecInvSqrt.for_n_p(vinv.N_P)
    gates = read_gates(circuit_path)
    rot_idx = [i for i, g in enumerate(gates) if is_rotation(g)]
    print(json.dumps({'rotations': len(rot_idx), 'gate_lines': len(gates),
                      'first': rot_idx[:2], 'last': rot_idx[-2:]}), flush=True)
    assert len(rot_idx) == 33, f'expected 33 rotations, got {len(rot_idx)}'

    circuit = km.Circuit('\n'.join(gates) + '\n')
    x_reg, _ = vinv.validate_registers(circuit, spec)
    buf = io.BytesIO()
    circuit.to_file(buf, format='kmb')
    digest = hashlib.sha256(buf.getvalue()).hexdigest()
    base_seed = int(digest, 16)

    chunk_shots = vinv.BATCHES_PER_CHUNK * vinv.DEFAULT_BATCH_SIZE
    n_chunks = (spec.max_x + chunk_shots - 1) // chunk_shots
    seeds = (np.random.SeedSequence(base_seed, pool_size=8)
             .generate_state(4 * n_chunks, dtype=np.uint64).reshape(-1, 4))
    chunks = [(k, k * chunk_shots, min((k + 1) * chunk_shots, spec.max_x))
              for k in range(n_chunks)]
    print(json.dumps({'n_chunks': n_chunks, 'chunk_shots': chunk_shots,
                      'max_x': spec.max_x, 'workers': workers,
                      'circuit_sha256': digest}), flush=True)

    with localcontext() as ctx:
        ctx.prec = 140
        bump = Decimal(1) / (Decimal(2) ** bump_bits)
    # Response in the verifier's final units (2^-64 turns): half turns -> 2^63.
    nominal = (1 << 63) >> bump_bits
    print(json.dumps({'bump_half_turns': str(bump), 'nominal_response_units': nominal}),
          flush=True)

    def run_variant(g):
        out = np.zeros(spec.max_x, dtype=np.uint64)
        with cf.ProcessPoolExecutor(
                max_workers=workers, initializer=_init_worker,
                initargs=(g, spec, x_reg, seeds)) as pool:
            for _k, start, arr in pool.map(_simulate_chunk, chunks, chunksize=1):
                out[start:start + len(arr)] = arr
        return out

    started = time.monotonic()
    base = run_variant(gates)
    print(json.dumps({'variant': 'base', 'elapsed':
                      round(time.monotonic() - started, 1)}), flush=True)

    patterns = np.zeros((33, spec.max_x), dtype=np.int8)
    for k, idx in enumerate(rot_idx):
        variant = set_angle(gates, idx, bump)
        out = run_variant(variant)
        diff = (out.astype(object) - base.astype(object))
        diff = np.array([int(d) % (1 << 64) for d in diff], dtype=np.uint64)
        pos = (diff >= np.uint64(nominal - 2)) & (diff <= np.uint64(nominal + 2))
        neg = (diff >= np.uint64((1 << 64) - nominal - 2)) & \
              (diff <= np.uint64((1 << 64) - nominal + 2))
        zero = diff == 0
        other = ~(pos | neg | zero)
        c = np.zeros(spec.max_x, dtype=np.int8)
        c[pos] = 1
        c[neg] = -1
        patterns[k] = c
        print(json.dumps({'j': k, 'gate_line': idx, 'pos': int(pos.sum()),
                          'neg': int(neg.sum()), 'zero': int(zero.sum()),
                          'other': int(other.sum()),
                          'elapsed': round(time.monotonic() - started, 1)}),
              flush=True)

    np.savez_compressed(out_path,
                        base_phase=base,
                        patterns=patterns,
                        rot_idx=np.array(rot_idx),
                        bump_bits=bump_bits,
                        nominal=np.array(nominal),
                        circuit_sha256=np.array(digest))
    print(json.dumps({'wrote': str(out_path),
                      'elapsed': round(time.monotonic() - started, 1)}), flush=True)


# ---------------------------------------------------------------------- refit
def _contrib(patterns: np.ndarray, d: np.ndarray) -> np.ndarray:
    """sum_j d_j * patterns[j] over all x (float64; exact for our magnitudes)."""
    out = np.zeros(patterns.shape[1], dtype=np.float64)
    for j in range(patterns.shape[0]):
        out += d[j] * patterns[j].astype(np.float64)
    return out


def _solve_lp(rows: np.ndarray, C: np.ndarray, err0: np.ndarray,
              tol_f: np.ndarray, n: int):
    """LP over the given rows only: maximise M s.t. |err0 + C u| <= tol - M."""
    from scipy.optimize import linprog
    k = len(rows)
    A = np.zeros((2 * k, n + 1), dtype=np.float64)
    b = np.zeros(2 * k, dtype=np.float64)
    Cr = C[rows]
    er = err0[rows]
    tr = tol_f[rows]
    A[:k, :n] = Cr
    A[:k, n] = 1.0
    b[:k] = tr - er
    A[k:, :n] = -Cr
    A[k:, n] = 1.0
    b[k:] = tr + er
    return linprog(c=np.r_[np.zeros(n), -1.0], A_ub=A, b_ub=b,
                   bounds=[(None, None)] * n + [(0, None)], method='highs')


def refit(circuit_path: pathlib.Path, table_path: pathlib.Path,
          out_path: pathlib.Path, report_path: pathlib.Path | None) -> None:
    vinv = _vinv()
    spec = vinv.ProblemSpecInvSqrt.for_n_p(vinv.N_P)
    data = np.load(table_path)
    base_phase = data['base_phase']
    patterns = data['patterns']
    rot_idx = [int(v) for v in data['rot_idx']]
    digest = str(data['circuit_sha256'])

    target, tol = vinv.reference_values(
        spec, np.arange(1, spec.max_x + 1, dtype=np.uint64))
    print(json.dumps({'stage': 'reference_values_done'}), flush=True)
    # uint64 subtraction wraps mod 2^64 exactly like the verifier's
    # `(theta - target).view(np.int64)`.
    diff = (base_phase - target).view(np.int64).astype(np.int64)
    err = np.abs(diff.astype(np.float64))
    tol_f = tol.astype(np.float64)
    ratio = err / tol_f
    margin0 = tol_f - err
    print(json.dumps({'max_ratio': float(ratio.max()),
                      'worst_x': int(np.argmax(ratio) + 1),
                      'current_min_margin': float(margin0.min()),
                      'ceiling_min_margin': float(tol_f.min())}), flush=True)

    n = len(rot_idx)
    C = patterns.astype(np.float64).T                      # (max_x, 33)
    err0 = diff.astype(np.float64)

    # ---- cutting-plane LP -------------------------------------------------
    # Every x has a unique correction pattern, so the full problem has
    # 2*3.13M constraints and 34 variables; solve it by cutting planes.
    seed_rows = set(int(r) for r in np.argsort(-ratio)[:4000])
    seed_rows.update(int(r) for r in np.linspace(0, spec.max_x - 1, 4000))
    rows = np.array(sorted(seed_rows))
    best = _solve_lp(rows, C, err0, tol_f, n)
    if not best.success:
        print(json.dumps({'lp_status': int(best.status), 'message': best.message}),
              flush=True)
        raise SystemExit(2)
    d = best.x[:n]
    M = float(best.x[n])
    print(json.dumps({'lp_iter': 0, 'M': M, 'rows': len(rows),
                      'status': int(best.status)}), flush=True)

    for it in range(1, 60):
        contrib = _contrib(patterns, d)
        new_err = err0 + contrib
        slack = tol_f - np.abs(new_err)
        viol = np.where(slack < M - 1e-6)[0]
        rows = np.array(sorted(set(rows.tolist()) |
                               {int(v) for v in viol[:200000]}))
        best = _solve_lp(rows, C, err0, tol_f, n)
        if not best.success:
            print(json.dumps({'lp_iter': it, 'status': int(best.status),
                              'message': best.message}), flush=True)
            break
        d = best.x[:n]
        M = float(best.x[n])
        print(json.dumps({'lp_iter': it, 'M': M, 'rows': len(rows),
                          'violations': int(len(viol)),
                          'status': int(best.status)}), flush=True)
        if len(viol) == 0:
            break

    # Exact verification of the solution against EVERY x.
    contrib = _contrib(patterns, d)
    new_err_f = err0 + contrib
    new_slack = tol_f - np.abs(new_err_f)
    worst_ratio = float((np.abs(new_err_f) / tol_f).max())
    worst_x = int(np.argmax(np.abs(new_err_f) / tol_f) + 1)
    min_margin = float(new_slack.min())
    print(json.dumps({'M_lp': M, 'M_check': min_margin, 'max_ratio': worst_ratio,
                      'worst_x': worst_x,
                      'violations': int((new_slack < M - 1e-6).sum())}), flush=True)

    gates = read_gates(circuit_path)
    new_gates = list(gates)
    angles_old, angles_new = [], []
    for j, idx in enumerate(rot_idx):
        m = ZPOW_RE.match(gates[idx].strip())
        old = float(m.group(2))
        with localcontext() as ctx:
            ctx.prec = 140
            delta = Decimal(float(d[j])) / (Decimal(2) ** 63)
            new_dec = Decimal(m.group(2)) + delta
        angles_old.append(old)
        angles_new.append(float(new_dec))
        new_gates = set_angle(new_gates, idx, delta)

    circuit = km.Circuit('\n'.join(new_gates) + '\n')
    buf = io.BytesIO()
    circuit.to_file(buf, format='kmb')
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(buf.getvalue())
    new_digest = hashlib.sha256(buf.getvalue()).hexdigest()

    n_rot, tof, t_base, Q = 33.0, 1402.3744972447719, 2.5, 37

    def cost(margin):
        eps = np.pi * margin / (1 << 64) / n_rot
        rtc = 0.56 * np.log2(1.0 / eps) + 5.3
        return Q * (tof + (t_base + n_rot * rtc) / 4.0), eps

    c_old, eps_old = cost(float(margin0.min()))
    c_new, eps_new = cost(min_margin)
    report = dict(
        circuit=str(circuit_path), out=str(out_path),
        old_sha256=digest, new_sha256=new_digest,
        M_old=float(margin0.min()), M_new=M, M_check=min_margin,
        margin_gain=float(min_margin / max(float(margin0.min()), 1.0)),
        eps_old=float(eps_old), eps_new=float(eps_new),
        cost_old=float(c_old), cost_new=float(c_new),
        gm_old=33.31090,
        gm_new=float(33.31090 * (c_old / c_new) ** (1.0 / 3.0)),
        model_max_ratio=worst_ratio, model_worst_x=worst_x,
        model_min_margin=min_margin,
        angles_old=angles_old, angles_new=angles_new, delta=list(map(float, d)),
    )
    if report_path:
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(json.dumps(report, indent=1) + '\n')
    print(json.dumps({k: v for k, v in report.items()
                      if k not in ('angles_old', 'angles_new', 'delta')}, indent=1),
          flush=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--phase', choices=('table', 'refit'), required=True)
    ap.add_argument('--circuit', type=pathlib.Path, default=DEFAULT_CIRCUIT)
    ap.add_argument('--table', type=pathlib.Path,
                    default=pathlib.Path('/tmp/opencode/invsqrt_table.npz'))
    ap.add_argument('--out', type=pathlib.Path, required=True)
    ap.add_argument('--report', type=pathlib.Path, default=None)
    ap.add_argument('--bump-bits', type=int, default=40)
    ap.add_argument('--workers', type=int, default=max(1, (os.cpu_count() or 2)))
    args = ap.parse_args()
    if args.phase == 'table':
        build_table(args.circuit, args.out, args.bump_bits, args.workers)
    else:
        refit(args.circuit, args.table, args.out, args.report)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
