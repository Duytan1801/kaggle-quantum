#!/usr/bin/env python3
"""dqi_wire_liveness.py — live-range analysis of the DQI KMX assembly.

Tony Li's DQI release is a 15-stage KMX assembly of flat instruction text with
explicit wire names (`q0`..`q899`) and NO alloc/free markers:

    CX q749 q50
    Z q50 if b55188
    CCX q1 q2 q3
    ...

The physical wire count is therefore a *choice*, not a constraint: two logical
wires may share a physical wire whenever their live ranges are disjoint.  The
verifier requires every scratch wire to return to |0>, so a dead wire is zero
and may be handed to the next logical wire.

This tool computes, over the whole assembly (in stage order):
  * first/last use of every logical wire,
  * the maximum number of simultaneously live wires (the interval-graph
    chromatic number, which greedy packing attains),
  * the liveness profile of the workspace wires q840..q899.

The three generated stages (lambda_selector, lambda_phase, restore_gauges) are
purely classical (BIT_* / PUSH_CONDITION) and touch no quantum wire, so they
are skipped -- they only shift instruction positions, not the ordering of wire
uses.

Usage:
    work/toolchain/venv/bin/python work/tools/dqi_wire_liveness.py <dqi_dir> [--json OUT]
"""
from __future__ import annotations

import argparse
import io
import json
import lzma
import pathlib
import re
import shutil
import sys

WIRE = re.compile(rb'\bq(\d+)\b')


def append_native(stream, name, root):
    with lzma.open(root / name, 'rb') as source:
        shutil.copyfileobj(source, stream, length=2**20)


def stage_blobs(root, arithmetic):
    """Yield (label, bytes) for every stage that can touch a quantum wire."""
    stages = json.loads((root / 'stages.json').read_text())
    for index, stage in enumerate(stages):
        if stage.get('generate'):
            continue                      # classical-only stage
        buf = io.BytesIO()
        if 'field' in stage:
            for part in stage['d16']:
                if 'product' in part:
                    arithmetic.emit_product(buf, root / part['product'])
                else:
                    append_native(buf, part['kmx'], root)
        else:
            append_native(buf, stage['kmx'], root)
        yield index, stage, buf.getvalue()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument('dqi_dir', type=pathlib.Path)
    parser.add_argument('--json', type=pathlib.Path, default=None)
    args = parser.parse_args()

    root = args.dqi_dir.resolve()
    sys.path.insert(0, str(root))
    import arithmetic

    first: dict[int, int] = {}
    last: dict[int, int] = {}
    position = 0          # global instruction counter
    total_lines = 0
    per_stage = []
    for index, stage, blob in stage_blobs(root, arithmetic):
        stage_lines = blob.count(b'\n')
        total_lines += stage_lines
        cursor = 0
        for match in WIRE.finditer(blob):
            position += blob.count(b'\n', cursor, match.start())
            cursor = match.start()
            wire = int(match.group(1))
            if wire not in first:
                first[wire] = position
            last[wire] = position
        position += stage_lines
        per_stage.append((index, json.dumps(stage)[:60], stage_lines))
        del blob

    print(f'assembly (wire-touching stages): {total_lines:,} instruction lines')
    for index, name, lines in per_stage:
        print(f'  stage {index:>2}  {lines:>12,}  {name}')

    events = []
    for wire, start in first.items():
        events.append((start, 1))
        events.append((last[wire] + 1, -1))
    events.sort()
    live = 0
    peak = 0
    peak_at = 0
    for position, delta in events:
        live += delta
        if live > peak:
            peak = live
            peak_at = position
    print(f'\nlogical wires used : {len(first):,}  (max index {max(first)})')
    print(f'PEAK simultaneous live wires (chromatic number) : {peak}  (near line {peak_at:,})')

    workspace = sorted(w for w in first if w >= 840)
    print(f'\nworkspace wires (index >= 840): {len(workspace)}')
    for wire in workspace:
        print(f'  q{wire:<4d} first={first[wire]:>12,}  last={last[wire]:>12,}  '
              f'span={last[wire] - first[wire]:>12,}')

    syndrome = [w for w in first if w < 840]
    print(f'\nsyndrome-range wires (<840): {len(syndrome)}, '
          f'first-use {min(first[w] for w in syndrome):,}..{max(first[w] for w in syndrome):,}, '
          f'last-use {min(last[w] for w in syndrome):,}..{max(last[w] for w in syndrome):,}')

    if args.json:
        args.json.write_text(json.dumps({
            'lines': total_lines,
            'peak_live': peak,
            'first': {str(k): v for k, v in first.items()},
            'last': {str(k): v for k, v in last.items()},
        }))
        print('wrote', args.json)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
