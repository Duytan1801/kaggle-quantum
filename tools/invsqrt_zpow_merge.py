#!/usr/bin/env python3
"""Analyse the 33 generic Z_POW rotations of our 37q invsqrt circuit:
  * op index of each
  * which ops intervene on the same qubit, and whether a Z_POW can commute past them
  * propose a merge plan and the resulting angles

Z_POW q t is a phase on q.  It commutes with:
    - any op not touching q
    - CZ(q,*), Z(q), Z_POW(q,*)                       (diagonal on q)
    - CX(q, r)  with q as CONTROL                      (control phase preserved)
    - HMR(r) for r != q
It does NOT commute with:
    - CX(r, q) with q as TARGET  (becomes Z_r Z_q)
    - X(q)      (flips the angle sign)
    - H(q)      (H Z H = X)
    - HMR(q)    (destroys the phase)
So a merge of two Z_POWs on q is exact iff every intervening op touching q is
in the commuting set.

Usage: invsqrt_zpow_merge.py <file.kmb> [--out plan.json]
"""
from __future__ import annotations

import collections
import json
import sys
from fractions import Fraction

sys.path.insert(0, '/home/bandoc/Downloads/opencode/work/toolchain/kickmix')
import kickmix  # noqa: E402

sys.path.insert(0, '/home/bandoc/Downloads/opencode/work/toolchain/verifiers')
from invsqrt.verify_submission_invsqrt import z_pow_class  # noqa: E402

COMMUTE_DIAGONAL = {'CZ', 'Z', 'Z_POW'}
NONCOMMUTE = {'CX', 'CCX', 'CCZ', 'CSWAP', 'X', 'H', 'HMR', 'S', 'Y', 'RX', 'RY', 'RZ'}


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


def load(path):
    text = str(kickmix.Circuit.from_file(path))
    ops = []
    for ln in text.splitlines():
        ln = ln.strip()
        if not ln or ' ' not in ln:
            continue
        if ln.startswith(('QUBIT', 'REGISTER', 'INPUT', 'OUTPUT')):
            continue
        try:
            ops.append((ln, parse_op(ln)))
        except Exception:
            pass
    return text, ops


def main():
    path = sys.argv[1]
    outp = None
    if '--out' in sys.argv:
        outp = sys.argv[sys.argv.index('--out') + 1]
    text, ops = load(path)

    gen = [(i, ln, o) for i, (ln, o) in enumerate(ops)
           if o[0] == 'Z_POW' and z_pow_class(o[4]) == 'rotation']
    byq = collections.defaultdict(list)
    for i, ln, o in gen:
        byq[o[1][0]].append((i, ln, o))

    print(f'total ops {len(ops)}; generic rotations {len(gen)}')
    print(f'qubits with generic rotations: {sorted(byq)}\n')

    plan = {}
    for q in sorted(byq):
        items = sorted(byq[q])
        print(f'=== q{q}: {len(items)} generic rotations')
        first, last = items[0][0], items[-1][0]
        blockers = []
        for k in range(len(items) - 1):
            a = items[k][0]
            b = items[k + 1][0]
            bad = []
            for j in range(a + 1, b):
                ln, o = ops[j]
                name, wires, bit, cond, angle = o
                if q not in wires:
                    continue
                if name in COMMUTE_DIAGONAL:
                    continue
                if name == 'CX' and wires and wires[0] == q:
                    continue          # q is control -> commutes
                bad.append((j, ln))
            if bad:
                blockers.append((a, b, bad))
        print(f'  span ops {first}..{last} ({last-first+1} ops)')
        if not blockers:
            print('  MERGEABLE: every intervening op on q commutes -> all rotations can be summed')
        else:
            print(f'  BLOCKED at {len(blockers)} gap(s):')
            for a, b, bad in blockers[:6]:
                print(f'    gap {a}->{b}: {len(bad)} non-commuting op(s) on q{q}, e.g.')
                for j, ln in bad[:6]:
                    print(f'       op {j}: {ln}')
        # show the neighbours in the op stream
        print('  op stream around the rotations (index: op):')
        shown = set()
        for i, ln, o in items:
            for j in range(max(0, i - 2), min(len(ops), i + 3)):
                if j not in shown:
                    shown.add(j)
                    mark = ' <<<' if j == i else ''
                    print(f'    {j}: {ops[j][0]}{mark}')
        print()

        # merge plan: sum all angles on q, emit at the LAST rotation position on q
        total = sum((o[4] for _, _, o in items), Fraction(0)) % 1
        plan[q] = dict(count=len(items), first=first, last=last,
                       blockers=len(blockers),
                       merged_angle=str(total),
                       merged_float=float(total),
                       merged_class=z_pow_class(total))
        print(f'  merged angle on q{q} = {total} = {float(total):.12e} turns '
              f'-> class {z_pow_class(total)}')
        if blockers:
            print()

    if outp:
        json.dump({'file': path, 'plan': plan}, open(outp, 'w'), indent=1, default=str)
        print(f'wrote {outp}')


if __name__ == '__main__':
    main()
