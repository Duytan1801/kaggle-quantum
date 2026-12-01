#!/usr/bin/env python3
"""build_somejoint_dqi.py — build the SomeJoint decoder family from the public kit.

The kit (Apache-2.0, SHA-256 verified) was extracted from David Pilny's ACC1
notebook: work/gens/somejoint_acc1_kit_2026-11-30/kit/playbook/kit/decoder

It contains two decoder entry points:
  * decode.py            the baseline decoder ("the jet kernel ... sets Q at 883")
  * final_decoder/decode.py  "Nine homogeneous external chains, a trailing jet,
    and exact phase replay" (the newer variant, with the Z accumulator hook that
    ACC1 needs)

This driver builds either one and reports Q / instructions / Toffoli-like count,
so we can compare against our shipped Tony-Li-family DQI (900 q, 318,972 T).

Usage:
  PYTHONPATH=$PWD/work/toolchain/kickmix \
    work/toolchain/venv/bin/python work/tools/build_somejoint_dqi.py [--final] [--out FILE]
"""
from __future__ import annotations

import argparse
import pathlib
import sys
import time

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
KIT = ROOT / 'work/gens/somejoint_acc1_kit_2026-11-30/kit/playbook/kit/decoder'


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument('--final', action='store_true', help='build final_decoder instead of the baseline')
    parser.add_argument('--out', type=pathlib.Path, default=None)
    parser.add_argument('--positions', type=int, default=4095)
    args = parser.parse_args()

    import kickmix as km
    sys.modules['circ'] = km
    # The kit uses flat imports (`from common import *`, `from field import ...`,
    # `from exact_subs import ...`), so those directories have to be importable.
    # `final_decoder` must NOT be on the path: final_decoder/decode.py does
    # `import decode as baseline` and would shadow the kit's root decode.py.
    kit_root = KIT.parents[2]        # .../somejoint_acc1_kit_2026-11-30/kit
    roots = [
        KIT,
        KIT.parent,
        KIT / 'exp/decoder',
        KIT / 'exp/arithmetic',
        KIT / 'exp/scan',
        KIT / 'exp/convert',
        kit_root / 'exp/r-main/narrow240',
    ]
    for path in roots:
        if str(path) not in sys.path:
            sys.path.insert(0, str(path))

    started = time.monotonic()
    builder = km.CircuitBuilder()
    builder.set_max_qubits(920)
    # The 70 syndrome registers must be ALLOCATABLE wires, not named registers:
    # the kit frees the "border" register (words[1]) during the synthesis and
    # reclaims it during the undo (exp/alternating_gauge/kernel.py:55,61 and
    # final_decoder/decode.py:190,192).  kickmix's free() only accepts
    # alloc_qubits wires, and reclaim() matches them by their alloc-style names
    # ("q12"...), so create_quantum_register raises
    #   ValueError: Freed a qubit that wasn't allocated
    S = [builder.alloc_qubits(12) for _ in range(70)]
    E = [builder.create_classical_register(12, f'E{i}') for i in range(args.positions)]

    if args.final:
        from final_decoder import decode as decode_module
        name = 'final_decoder.decode'
    else:
        import decode as decode_module
        name = 'decode'
    print('entry point:', name, flush=True)
    decode_module.decode(builder, S, E)
    print(f'built stages in {time.monotonic() - started:.1f}s; allocated Q = {builder.num_allocated_qubits}', flush=True)

    circuit = builder.finish_circuit()
    stats = circuit.operation_statistics()
    print(f'Q                 = {circuit.num_qubits}')
    print(f'instructions      = {len(circuit):,}')
    print(f'toffoli_like      = {stats.num_toffoli_like:,}')
    print(f'wall              = {time.monotonic() - started:.1f}s')
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        circuit.to_file(args.out, format='kmb')
        print('wrote', args.out, args.out.stat().st_size, 'bytes')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
