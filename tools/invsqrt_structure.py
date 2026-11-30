#!/usr/bin/env python3
"""invsqrt_structure.py — dump the structure of an invsqrt .kmb.

H54/H57: the official invsqrt verifier prices the circuit as
    cost = Q * (toffoli_mean + (t_base + n_rot*rotation_t_count(eps))/4)
with eps = pi * min_margin / 2^64 / n_rot and
    min_margin = min over shots of (tol(x) - |phase(x) - target(x)|).
`n_rot` counts z-power gates above Clifford level 4; `t_base` counts only
explicit T-like gates.  The rotation ANGLES are not charged directly - only
through the measured slack.  A better angle table (larger worst-case slack)
is therefore priced as a cheaper circuit.

This script reports the operation mix and the z-power gates (their angles and
their controls), plus any named angle parameters found in the diagram.
"""
from __future__ import annotations

import collections
import pathlib
import re
import sys

sys.path.insert(0, '/home/bandoc/Downloads/opencode/work/toolchain/kickmix')
import kickmix as km  # noqa: E402

PATH = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else
                    '/home/bandoc/Downloads/opencode/work/trees/v155_konrad_dqi/invsqrt.kmb')
OUT = pathlib.Path('/tmp/opencode/invsqrt_diagram.txt')

c = km.Circuit.from_file(str(PATH), format='kmb')
print('file      :', PATH)
print('num_qubits:', c.num_qubits)
print('num_ops   :', len(c))
print('registers :', list(c.register_data))
print('stats     :', c.operation_statistics())

txt = c.text_diagram()
OUT.write_text(txt)
lines = txt.split('\n')
print('diagram   :', OUT, len(txt), 'chars,', len(lines), 'lines')

print('\n--- line lengths ---')
for i, line in enumerate(lines):
    print(f'{i:4d} len={len(line):9d}  {line[:90]!r}')

print('\n--- z-power tokens (Z**...) ---')
zpow = collections.Counter(re.findall(r'Z\*\*[A-Za-z0-9_]+', txt))
for tok, n in zpow.most_common():
    print(f'{n:8d}  {tok}')

print('\n--- all ** tokens ---')
powtok = collections.Counter(re.findall(r'([A-Za-z]+)\*\*([A-Za-z0-9_]+)', txt))
for (base, arg), n in sorted(powtok.items(), key=lambda kv: -kv[1])[:40]:
    print(f'{n:8d}  {base}**{arg}')

print('\n--- named parameters (b0..b9 style) occurrences ---')
names = collections.Counter(re.findall(r'\*\*([A-Za-z][A-Za-z0-9_]*)', txt))
for nm, n in names.most_common(40):
    print(f'{n:8d}  {nm}')
