#!/usr/bin/env python3
"""dqi_classical_failure_hunt.py — locate the DQI decoder's rare failure patterns.

H55 (see work/recon/dqi_cost_model_2026-11-29.md).

The official DQI verifier draws its shots from a seed that depends ONLY on the
circuit hash (default salt is empty):  base_seed = int(circuit_hash, 16).
So the exact 102,400 official test cases can be regenerated locally with NO
quantum simulation and NO secret inputs.

For each regenerated shot we recover the physical error pattern
(roots = alpha^pos, magnitudes = vals) and run Syed Asad Ali's INDEPENDENT
CLASSICAL FAILURE CLASSIFIER
  .../controller_work/night_c27/census/reference.py::classify
which reproduces the decoder's algebraic failure predicates exactly:
  FINITE_N / FINITE_D  a pole in the active Euclidean recurrence
  DROP                 a degree drop > 2 in the half-Euclidean profile
  WINDOW17 / WINDOW14  simultaneous drop-2 starts {17,15} / {14,12}
  GCD                  nonconstant gcd

The classifier is decoder-family independent: these predicates are algebraic
properties of the error locator / Forney numerator, so any half-Euclidean
style DQI decoder fails on the same patterns.

Usage:
  work/toolchain/venv/bin/python work/tools/dqi_classical_failure_hunt.py \
      --circuit-sha 6f292c66... [--max-batches N] [--out FILE.json]
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import pathlib
import sys
import time

import numpy as np

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
VERIFIER = ROOT / 'work/toolchain/verifiers/dqi/verify_submission_dqi.py'
REFERENCE = (ROOT / 'work/gens/q2026_v154/dqi/repo/experiments/dqi/iterations/'
             '541_dqi_public_821bf8d1_base/builder/dqi_source/src/controller_work/'
             'night_c27/census/reference.py')

sys.path.insert(0, str(ROOT / 'work/toolchain/kickmix'))
sys.path.insert(0, str(ROOT / 'work/toolchain/verifiers'))


def load(name: str, path: pathlib.Path):
    spec = importlib.util.spec_from_file_location(name, str(path))
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


vdqi = load('vdqi', VERIFIER)
ref = load('dqi_census_reference', REFERENCE)


def regenerate_shots(circuit_sha: str, spec, tables, weight_probs,
                     max_batches: int | None = None):
    """Reproduce the verifier's exact per-batch RNG stream; yield (shot_index,
    positions, magnitudes) for every shot with weight >= 1."""
    base_seed = vdqi._initial_seed(circuit_sha, '')   # empty salt -> hash int
    num_shots = spec.num_shots
    batch_size = 256
    starts = list(range(0, num_shots, batch_size))
    if max_batches is not None:
        starts = starts[:max_batches]
    seeds = (np.random.SeedSequence(base_seed, pool_size=8)
             .generate_state(8 * len(starts), dtype=np.uint64)
             .reshape(-1, 2, 4))
    m = spec.m
    max_value = (1 << tables.degree) - 1
    n_weights = len(weight_probs)
    for i, start in enumerate(starts):
        rng_seed = int.from_bytes(seeds[i, 0], 'little')
        rng = np.random.default_rng(rng_seed)
        # --- identical draw order to verify_submission_dqi.sample_shots ---
        weights = rng.choice(n_weights, size=batch_size, p=weight_probs)
        # mbuc is drawn here and MUST be consumed (it advances the RNG stream)
        _mbuc = rng.integers(0, max_value, size=(batch_size, m),
                             endpoint=True, dtype=np.int64)
        for offset in np.flatnonzero(weights):
            k = int(weights[offset])
            pos = rng.choice(m, size=k, replace=False)
            vals = rng.integers(1, max_value, size=k, endpoint=True, dtype=np.int64)
            yield start + int(offset), pos, vals


def classify_one(args):
    """Worker: classify one (index, positions, magnitudes) shot."""
    index, pos, vals = args
    roots = [ref.EXP[int(p)] for p in pos]
    magnitudes = [int(v) for v in vals]
    try:
        out = ref.classify(roots, magnitudes)
    except Exception as exc:                      # internal assert -> treat as failure
        return dict(shot=index, weight=len(roots), error=repr(exc),
                    reason_mask=-1, union={str(c): True for c in ref.CUTOFFS},
                    finite=None, half=None)
    return dict(shot=index, weight=out['weight'], error=None,
                reason_mask=out['reason_mask'], union=out['union'],
                finite=out['finite'], half={k: out['half'][k] for k in
                                            ('degrees', 'reason_mask', 'admitted',
                                             'drop2_starts')},
                positions=[int(p) for p in pos],
                magnitudes=magnitudes)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--circuit-sha', required=True)
    ap.add_argument('--max-batches', type=int, default=None)
    ap.add_argument('--out', type=pathlib.Path, default=None)
    ap.add_argument('--workers', type=int, default=max(1, (os.cpu_count() or 2) - 1))
    args = ap.parse_args()

    spec = vdqi.ProblemSpecDQI.benchmark_instance()
    tables = vdqi.FieldTables(vdqi.km.GF2Field(spec.degree))
    weight_probs = vdqi.optimal_dqi_weights(spec.m, spec.max_errors,
                                            spec.degree, spec.r) ** 2
    weight_probs = weight_probs / weight_probs.sum()

    # --- field consistency: the verifier's antilog must equal reference.EXP ---
    same = np.array_equal(tables.antilog.astype(np.int64),
                          np.array(ref.EXP[:4095], dtype=np.int64))
    print(json.dumps({'field_tables_match_reference': bool(same),
                      'primitive_element': int(vdqi.km.GF2Field(spec.degree).primitive_element),
                      'num_shots': spec.num_shots, 'batch_size': 256,
                      'max_batches': args.max_batches,
                      'circuit_sha': args.circuit_sha,
                      'base_seed': int(args.circuit_sha, 16)}), flush=True)
    if not same:
        print('FATAL: field tables differ between verifier and census reference',
              file=sys.stderr)
        return 2

    import concurrent.futures as cf
    started = time.monotonic()
    total = 0
    failures = []
    weight_hist = {}
    with cf.ProcessPoolExecutor(max_workers=args.workers) as pool:
        batch = []
        batch_no = 0
        for index, pos, vals in regenerate_shots(args.circuit_sha, spec, tables,
                                                  weight_probs, args.max_batches):
            batch.append((index, pos, vals))
            if len(batch) >= 256:
                total += len(batch)
                for res in pool.map(classify_one, batch, chunksize=16):
                    weight_hist[res['weight']] = weight_hist.get(res['weight'], 0) + 1
                    if res['union']['15']:
                        failures.append(res)
                batch = []
                batch_no += 1
                if batch_no % 10 == 0:
                    print(json.dumps({'batches': batch_no, 'shots': total,
                                      'failures': len(failures),
                                      'elapsed': round(time.monotonic() - started, 1)}),
                          flush=True)
        if batch:
            total += len(batch)
            for res in pool.map(classify_one, batch, chunksize=16):
                weight_hist[res['weight']] = weight_hist.get(res['weight'], 0) + 1
                if res['union']['15']:
                    failures.append(res)

    summary = dict(
        circuit_sha=args.circuit_sha,
        shots_examined=total,
        algebraic_failures=len(failures),
        failure_shots=[{k: v for k, v in f.items() if k != 'half'} for f in failures],
        weight_histogram={str(k): v for k, v in sorted(weight_hist.items())},
        elapsed_seconds=round(time.monotonic() - started, 1),
        classifier=str(REFERENCE),
    )
    text = json.dumps(summary, indent=2, default=str)
    print(text[:6000], flush=True)
    if args.out:
        args.out.write_text(text + '\n')
        print('wrote', args.out, flush=True)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
