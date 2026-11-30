#!/usr/bin/env python3
"""invsqrt_zpow.py — extract the z-power (rotation) gates of an invsqrt .kmb.

H57: the official verifier prices a circuit as
    cost = Q * (toffoli_mean + (t_base + n_rot*rotation_t_count(eps))/4),
    eps = pi * min_margin / 2^64 / n_rot,
    min_margin = min over shots of (tol(x) - |phase(x) - target(x)|).
The rotation ANGLES are not charged; only the measured worst-case slack is.
So a better angle table is a cheaper circuit, at no gate-count cost.

This script lists every z-power gate in the file, its angle exponent, its
control, and how often it is executed, so we can see whether the angles are
table-driven (a few parameters used many times) or per-gate.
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
OUT = pathlib.Path('/tmp/opencode/invsqrt_gates.txt')

c = km.Circuit.from_file(str(PATH), format='kmb')
text = str(c)
OUT.write_text(text)
gates = text.splitlines()
print('file:', PATH)
print('gates:', len(gates), '-> ', OUT)

hist = collections.Counter(g.split()[0] for g in gates if g.strip())
print('\n--- gate histogram ---')
for name, n in hist.most_common():
    print(f'{n:8d}  {name}')

print('\n--- sample of each gate kind ---')
seen = set()
for g in gates:
    t = g.split()
    if not t:
        continue
    k = t[0]
    if k not in seen:
        seen.add(k)
        print(f'  {k:28s} | {g[:160]}')

zpow = [g for g in gates if g.split() and g.split()[0].lower() in
        ('zpow', 'z_pow', 'rz', 'z')]
print(f'\n--- z-power gates: {len(zpow)} ---')
for g in zpow[:40]:
    print('   ', g[:160])
if len(zpow) > 40:
    print('    ...')
    for g in zpow[-10:]:
        print('   ', g[:160])

# angle parameters: any token that looks like an exponent
nums = collections.Counter()
for g in zpow:
    m = re.findall(r'-?\d+(?:\.\d+)?(?:/\d+)?', g)
    for t in m:
        nums[t] += 1
print('\n--- numeric tokens inside z-power gates (top 25) ---')
for t, n in nums.most_common(25):
    print(f'{n:8d}  {t}')
