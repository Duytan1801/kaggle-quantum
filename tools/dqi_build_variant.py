#!/usr/bin/env python3
"""dqi_build_variant.py — build the c27 DQI candidate under varied parameters.

The upstream `build_candidate.py` hard-codes `set_max_qubits(890)`, `j_min=15`
and asserts the resulting (Q, static_T).  This variant exposes those knobs so
we can map the (Q, Toffoli) Pareto surface of the decoder cheaply: the full
4095-position build takes ~2 minutes locally.

WHY WE CARE — the DQI cost model (work/recon/dqi_cost_model_2026-11-29.md):
    DQI cost = repetition_factor * num_qubits**2 * mean_executed_toffoli
so a qubit is worth +0.0247 GM and a Toffoli +3.5e-5 GM.  Our current DQI is
900 q / 316,113.354 Toffolis.  To beat it at Q=890 the candidate must keep
static_T <= 323,255; at Q=889, static_T <= 323,570.

Usage:
  PYTHONPATH=<official>:<synthesis>:<arithmetic>:<controller> \
    work/toolchain/venv/bin/python work/tools/dqi_build_variant.py \
      --output /tmp/opencode/dqisweep/dqi_j17.kmb --j-min 17 \
      --max-qubits 900 --scan-positions 4095
"""
from __future__ import annotations

import argparse
import gc
import hashlib
import json
import pathlib
import sys
import time

SRC = pathlib.Path('/home/bandoc/Downloads/opencode/work/gens/q2026_v154/dqi/repo/'
                   'experiments/dqi/iterations/541_dqi_public_821bf8d1_base/'
                   'builder/dqi_source/src')
C27 = SRC / 'controller_work/night_c27'
for directory in (SRC / 'pro1_controller_bundle/1_task/official',
                  C27 / 'synthesis', C27 / 'arithmetic', C27 / 'controller'):
    sys.path.insert(0, str(directory))

import kickmix as km                                      # noqa: E402
import fixed_pipeline as Pipeline                         # noqa: E402
import rolling_tail_conditional as Conditional            # noqa: E402
import raw_query_extractor as Extractor                   # noqa: E402

Pipeline.Tail = Conditional
Extractor.Tail = Conditional


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--output', type=pathlib.Path, required=True)
    ap.add_argument('--j-min', type=int, default=15, choices=(15, 16, 17))
    ap.add_argument('--max-qubits', type=int, default=890)
    ap.add_argument('--scan-positions', type=int, default=4095)
    ap.add_argument('--no-conditional-flags', action='store_true')
    args = ap.parse_args()
    if args.no_conditional_flags:
        import rolling_tail as Plain
        import raw_query_extractor as PlainExtractor
        Pipeline.Tail = Plain
        PlainExtractor.Tail = Plain

    started = time.monotonic()
    builder = km.CircuitBuilder()
    builder.set_max_qubits(args.max_qubits)
    S = [builder.create_quantum_register(12, f'S{i}') for i in range(70)]
    E = [builder.create_classical_register(12, f'E{i}') for i in range(4095)]

    def stage(message):
        print(json.dumps({'stage': message,
                          'elapsed': round(time.monotonic() - started, 2),
                          'allocated_Q': builder.num_allocated_qubits}), flush=True)

    contract = Pipeline.emit(builder, S, E, j_min=args.j_min,
                             scan_positions=args.scan_positions, stage=stage)
    allocated = builder.num_allocated_qubits
    circuit = builder.finish_circuit()
    del builder
    gc.collect()
    static_T = circuit.operation_statistics().num_toffoli_like
    Q = circuit.num_qubits
    args.output.parent.mkdir(parents=True, exist_ok=True)
    tmp = args.output.with_suffix(args.output.suffix + '.tmp')
    circuit.to_file(tmp, format='kmb')
    del circuit
    gc.collect()
    tmp.replace(args.output)
    with args.output.open('rb') as stream:
        sha = hashlib.file_digest(stream, 'sha256').hexdigest()
    report = dict(status='BUILT_UNVERIFIED_FIXED_CANDIDATE',
                  output=str(args.output), sha256=sha, bytes=args.output.stat().st_size,
                  Q=Q, allocated_Q=allocated, static_T=static_T,
                  j_min=args.j_min, max_qubits=args.max_qubits,
                  scan_positions=args.scan_positions,
                  conditional_flag_phases=not args.no_conditional_flags,
                  contract=contract,
                  elapsed_seconds=round(time.monotonic() - started, 1))
    print(json.dumps({k: v for k, v in report.items() if k != 'contract'}), flush=True)
    print(json.dumps({'scan_contract': contract.get('scan')}), flush=True)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
