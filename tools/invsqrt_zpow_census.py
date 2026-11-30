#!/usr/bin/env python3
"""Census of Z_POW gates in an invsqrt circuit: class (clifford/t/rotation), target
qubit, condition (HMR outcome), angle.  Answers the merge question: can two generic
rotations on the SAME (qubit, condition) be merged into one Z_POW (angle sum mod 1)?

Usage: invsqrt_zpow_census.py <file.kmb> [--kmx out.kmx]
"""
from __future__ import annotations

import collections
import json
import os
import sys
from fractions import Fraction

sys.path.insert(0, '/home/bandoc/Downloads/opencode/work/toolchain/kickmix')
import kickmix  # noqa: E402

sys.path.insert(0, '/home/bandoc/Downloads/opencode/work/toolchain/verifiers')
from invsqrt.verify_submission_invsqrt import z_pow_class  # noqa: E402


def parse_op(line: str):
    toks = line.split()
    name = toks[0]
    wires, bit, cond, angle = [], None, None, None
    rest = toks[1:]
    if 'if' in rest:
        i = rest.index('if')
        cond = int(rest[i + 1][1:])
        rest = rest[:i]
    for t in rest:
        if t.startswith('q'):
            wires.append(int(t[1:]))
        elif t.startswith('b'):
            bit = int(t[1:])
        else:
            angle = Fraction(t)
    return name, tuple(wires), bit, cond, angle


def main():
    path = sys.argv[1]
    kmx_out = None
    if '--kmx' in sys.argv:
        kmx_out = sys.argv[sys.argv.index('--kmx') + 1]
    text = str(kickmix.Circuit.from_file(path))
    if kmx_out:
        open(kmx_out, 'w').write(text)
    lines = [ln.strip() for ln in text.splitlines() if ln.strip() and not ln.strip().startswith('#')]
    # header lines look like "QUBITS 37" etc; keep only op lines
    ops = []
    for ln in lines:
        if ln.startswith(('QUBIT', 'REGISTER', 'INPUT', 'OUTPUT', 'x ')):
            continue
        if ' ' not in ln:
            continue
        try:
            ops.append((ln, parse_op(ln)))
        except Exception:
            continue

    cls = collections.Counter()
    generic = []
    for ln, (name, wires, bit, cond, angle) in ops:
        if name != 'Z_POW':
            continue
        k = z_pow_class(angle)
        cls[k] += 1
        if k == 'rotation':
            generic.append((ln, wires, bit, cond, angle))

    print(json.dumps({
        'file': path,
        'total_ops': len(ops),
        'zpow_class': dict(cls),
        'generic_rotations': len(generic),
    }, indent=1))

    print('\n--- generic rotations ---')
    for ln, wires, bit, cond, angle in generic:
        print(f'  q{wires[0]:>3}  cond={"-" if cond is None else cond}  angle={angle}  ({float(angle):.12e} turns)  | {ln}')

    # merge analysis: group by (qubit, cond)
    groups = collections.defaultdict(list)
    for ln, wires, bit, cond, angle in generic:
        groups[(wires[0], cond)].append((angle, ln))
    print('\n--- merge groups (same qubit + same condition) ---')
    mergeable = 0
    for (q, cond), items in sorted(groups.items()):
        if len(items) > 1:
            mergeable += len(items) - 1
            print(f'  q{q} cond={cond}: {len(items)} generic rotations -> could merge to 1 '
                  f'(saves {len(items)-1})')
            for a, ln in items:
                print(f'      {a}  {ln}')
    print(f'\nMERGEABLE (same qubit+cond): {mergeable}')

    # cross-condition same qubit
    byq = collections.defaultdict(set)
    for (q, cond) in groups:
        byq[q].add(cond)
    multi = {q: c for q, c in byq.items() if len(c) > 1}
    print(f'qubits with generic rotations under >1 condition: {len(multi)} {multi if multi else ""}')

    # also: how many generic rotations are unconditional?
    unc = [g for g in generic if g[3] is None]
    print(f'unconditional generic rotations: {len(unc)}')

    # angle magnitudes (in turns) -- how fine are they?
    mags = sorted(abs(float(a)) for _, _, _, _, a in generic)
    print(f'angle magnitudes (turns): min={mags[0]:.3e} median={mags[len(mags)//2]:.3e} max={mags[-1]:.3e}')


if __name__ == '__main__':
    main()
