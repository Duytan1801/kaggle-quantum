#!/usr/bin/env python3
"""extract_acc1_kit.py — unpack the SomeJoint decoder kit and Pilny's ACC1 kernels.

David Pilny's public ACC1 notebook (Apache-2.0) embeds, in a single code cell,
the *unchanged* Apache-2.0 source files of SomeJoint's (Agniv Banerjee) DQI
decoder kit, each pinned by SHA-256, and Pilny's own ACC1 kernels.  The kit is
the decoder family that reaches 891-892 qubits (our shipped DQI is 900), so it
is the base on which ACC1's shared-denominator mechanism is defined.

This script performs the extraction, verifies every SHA-256, and writes:

    work/gens/somejoint_acc1_kit_2026-11-30/kit/...   SomeJoint kit (verbatim)
    work/gens/somejoint_acc1_kit_2026-11-30/acc1_cells/  Pilny's cells 4,7,8,10

Usage:
    work/toolchain/venv/bin/python work/tools/extract_acc1_kit.py
"""
from __future__ import annotations

import base64
import hashlib
import json
import pathlib
import re
import zlib

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
NOTEBOOK = ROOT / 'work/gens/davidpiln_acc1_dqi_2026-11-28/acc1-one-shared-denominator-for-a-dqi-decoder.ipynb'
OUT = ROOT / 'work/gens/somejoint_acc1_kit_2026-11-30'


def main() -> int:
    notebook = json.loads(NOTEBOOK.read_text())
    cells = notebook['cells']
    source = ''.join(cells[6]['source'])
    match = re.search(r'KIT = """(.*?)"""', source, re.S)
    if not match:
        raise SystemExit('KIT literal not found in cell 6')
    blob = ''.join(match.group(1).split())
    files = json.loads(zlib.decompress(base64.b85decode(blob)))

    digests_source = source[match.end():]
    digests_match = re.search(r'DIGESTS = json\.loads\((".*?")\)\n', digests_source, re.S)
    if not digests_match:
        raise SystemExit('DIGESTS literal not found')
    digests = json.loads(json.loads(digests_match.group(1)))

    kit_root = OUT / 'kit'
    bad = []
    for name, text in files.items():
        actual = hashlib.sha256(text.encode()).hexdigest()
        expected = digests.get(name)
        if expected is not None and actual != expected:
            bad.append((name, expected, actual))
            continue
        path = kit_root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding='utf-8')
    if bad:
        for name, expected, actual in bad:
            print(f'DIGEST MISMATCH {name}: expected {expected} got {actual}')
        raise SystemExit(f'{len(bad)} digest mismatches')

    acc1 = OUT / 'acc1_cells'
    acc1.mkdir(parents=True, exist_ok=True)
    for index, label in ((4, 'host_model.py'), (7, 'setup.py'), (8, 'acc1_kernels.py'), (10, 'check.py')):
        (acc1 / label).write_text(''.join(cells[index]['source']), encoding='utf-8')

    print(f'{len(files)} kit files extracted and SHA-256 verified -> {kit_root}')
    print(f'ACC1 cells written -> {acc1}')
    top = sorted({str(p.relative_to(kit_root)).split("/")[0] for p in kit_root.rglob("*") if p.is_file()})
    print('top level:', top)
    decoder = sorted(str(p.relative_to(kit_root)) for p in (kit_root / 'playbook/kit/decoder').rglob('*')
                     if p.is_file() and p.suffix in ('.py', '.json'))
    print(f'{len(decoder)} decoder files, e.g.:')
    for name in decoder[:40]:
        print('   ', name)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
