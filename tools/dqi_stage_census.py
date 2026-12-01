#!/usr/bin/env python3
"""dqi_stage_census.py — per-stage instruction / Toffoli census of the DQI assembly.

The DQI release (Tony Li, SHA 4b572141...) is a 15-stage KMX assembly.  This
script assembles each stage on its own and reports its instruction count and
its Toffoli-like gate count, so that mechanism work can be aimed at the stage
that actually carries the cost.

Usage:
    PYTHONPATH=$PWD/work/toolchain/kickmix \
      work/toolchain/venv/bin/python work/tools/dqi_stage_census.py <dqi_dir>
"""
import io
import json
import lzma
import shutil
import sys
from pathlib import Path

import kickmix


def append_native(stream, name, root):
    with lzma.open(root / name, 'rb') as source:
        shutil.copyfileobj(source, stream, length=2**20)


def stage_stream(stage, root, arithmetic, selector):
    stream = io.BytesIO()
    if 'field' in stage:
        for part in stage['d16']:
            if 'product' in part:
                arithmetic.emit_product(stream, root / part['product'])
            else:
                append_native(stream, part['kmx'], root)
    elif 'kmx' in stage:
        append_native(stream, stage['kmx'], root)
    elif stage['generate'] == 'lambda_selector':
        selector.emit_selector(stream)
    elif stage['generate'] == 'lambda_phase':
        selector.emit_lambda_phase(stream)
    elif stage['generate'] == 'restore_gauges':
        selector.gauges(selector.Classical(stream), restore=True)
    else:
        raise ValueError(f'Unknown stage {stage}')
    return stream.getvalue()


def main():
    root = Path(sys.argv[1]).resolve()
    sys.path.insert(0, str(root))
    import arithmetic
    import selector

    stages = json.loads((root / 'stages.json').read_text())
    totals = {'instructions': 0, 'toffoli_like': 0}
    rows = []
    for index, stage in enumerate(stages):
        blob = stage_stream(stage, root, arithmetic, selector)
        path = root / f'.census-{index}.kmx'
        path.write_bytes(blob)
        circuit = kickmix.Circuit.from_file(path, format='kmx')
        stats = circuit.operation_statistics()
        toffoli = getattr(stats, 'num_toffoli_like', None)
        rows.append((index, json.dumps(stage)[:78], len(circuit), toffoli))
        totals['instructions'] += len(circuit)
        totals['toffoli_like'] += (toffoli or 0)
        path.unlink()
    print(f"{'#':>3}  {'instructions':>13}  {'toffoli-like':>13}  stage")
    for index, name, instructions, toffoli in rows:
        print(f'{index:>3}  {instructions:>13,}  {(toffoli if toffoli is not None else -1):>13,}  {name}')
    print(f"\nTOTAL  {totals['instructions']:>13,}  {totals['toffoli_like']:>13,}")
    print('\nraw operation_statistics fields:')
    blob = stage_stream(stages[0], root, arithmetic, selector)
    path = root / '.census-fields.kmx'
    path.write_bytes(blob)
    circuit = kickmix.Circuit.from_file(path, format='kmx')
    stats = circuit.operation_statistics()
    path.unlink()
    for field in dir(stats):
        if field.startswith('_'):
            continue
        value = getattr(stats, field)
        if isinstance(value, (int, float)):
            print(f'  {field} = {value:,}' if isinstance(value, int) else f'  {field} = {value}')


if __name__ == '__main__':
    main()
