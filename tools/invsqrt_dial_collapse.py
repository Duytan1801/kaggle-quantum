#!/usr/bin/env python3
"""invsqrt_dial_collapse.py -- H54: can the 33 generic dial rotations of the 37 q
invsqrt circuit be COLLAPSED into fewer generic rotations?

Why: the official verifier prices a generic rotation at
    0.56*log2(1/eps) + 5.3  T each,  eps = pi*margin/(2^64*n_rot),
and cost = Q * (toffoli_mean + T/4 + n_rot*price/4).  Our circuit has n_rot = 33
on only FOUR qubits (q18 x11, q19 x18, q25 x2, q31 x2), all UNCONDITIONAL, each
sitting immediately before an HMR of that qubit (pattern: X q; Z_POW q t; X q,
and X Z(t) X == Z(-t) exactly).  If the 33 could be merged into 1, we would save
32 * ~7.16 C-units = 229 C-units of 1639 (14 %) => cost 60,658 -> ~52,900 => +1.5 GM.

Variants emitted (each a .kmx + .kmb in OUT):
  base    unmodified
  del     all 33 generic rotations removed (sanity: how much do they matter?)
  collapse1  all 33 replaced by ONE Z_POW with the summed angle, at the first
             generic rotation's position, on that rotation's qubit
  collapseQ  per-qubit collapse: 11 on q18 -> 1, 18 on q19 -> 1, 2 on q25 -> 1,
             2 on q31 -> 1  (4 rotations total)

Usage: invsqrt_dial_collapse.py CIRCUIT.kmb OUTDIR [--variants a,b,c]
"""
from __future__ import annotations

import argparse
import json
import os
import pathlib
import sys
from fractions import Fraction

sys.path.insert(0, '/home/bandoc/Downloads/opencode/work/toolchain/kickmix')
sys.path.insert(0, '/home/bandoc/Downloads/opencode/work/toolchain/verifiers')
import kickmix as km  # noqa: E402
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


def fmt_angle(a: Fraction) -> str:
    return f'{float(a):.40f}'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('circuit')
    ap.add_argument('outdir')
    ap.add_argument('--variants', default='base,del,collapse1,collapseQ')
    args = ap.parse_args()
    out = pathlib.Path(args.outdir)
    out.mkdir(parents=True, exist_ok=True)

    text = str(km.Circuit.from_file(args.circuit))
    lines = text.splitlines()
    # locate op lines and their indices
    ops = []
    for i, ln in enumerate(lines):
        s = ln.strip()
        if not s or ' ' not in s:
            continue
        if s.startswith(('QUBIT', 'REGISTER', 'INPUT', 'OUTPUT')):
            continue
        try:
            ops.append((i, parse_op(s)))
        except Exception:
            pass
    gen_idx = [i for i, o in ops if o[0] == 'Z_POW' and z_pow_class(o[4]) == 'rotation']
    print(f'{len(ops)} ops, {len(gen_idx)} generic rotations')
    assert len(gen_idx) == 33, len(gen_idx)

    def write(name, new_lines):
        p = out / f'{name}.kmx'
        p.write_text('\n'.join(new_lines) + '\n')
        c = km.Circuit('\n'.join(new_lines) + '\n')
        c.to_file(str(out / f'{name}.kmb'), format='kmb')
        print(f'  wrote {name}: {c.num_qubits} q, {len(c)} ops')
        return str(out / f'{name}.kmb')

    want = set(args.variants.split(','))
    made = {}

    if 'base' in want:
        made['base'] = write('base', lines)

    if 'del' in want:
        nl = [ln for i, ln in enumerate(lines) if i not in set(gen_idx)]
        made['del'] = write('del', nl)

    # collapse1: keep one Z_POW at the FIRST generic rotation, angle = sum of all 33
    angles = [parse_op(lines[i].strip())[4] for i in gen_idx]
    total = sum(angles, Fraction(0)) % 1
    first = gen_idx[0]
    firstq = parse_op(lines[first].strip())[1][0]
    if 'collapse1' in want:
        nl = []
        for i, ln in enumerate(lines):
            if i == first:
                nl.append(f'Z_POW q{firstq} {fmt_angle(total)}')
            elif i in set(gen_idx):
                continue
            else:
                nl.append(ln)
        made['collapse1'] = write('collapse1', nl)

    # collapseQ: per-qubit collapse (keep the LAST rotation of each qubit as the
    # representative, with the summed angle of that qubit's rotations)
    perq = {}
    for i in gen_idx:
        o = parse_op(lines[i].strip())
        perq.setdefault(o[1][0], []).append((i, o[4]))
    nl = []
    drop = set()
    repl = {}
    for q, items in perq.items():
        s = sum((a for _, a in items), Fraction(0)) % 1
        keep = items[-1][0]
        repl[keep] = f'Z_POW q{q} {fmt_angle(s)}'
        drop.update(i for i, _ in items[:-1])
    for i, ln in enumerate(lines):
        if i in drop:
            continue
        nl.append(repl.get(i, ln))
    if 'collapseQ' in want:
        made['collapseQ'] = write('collapseQ', nl)

    meta = {'source': args.circuit, 'generic_rotations': len(gen_idx),
            'per_qubit': {str(q): len(v) for q, v in perq.items()},
            'summed_angle_all': str(total), 'variants': made}
    (out / 'variants.json').write_text(json.dumps(meta, indent=1))
    print(json.dumps(meta, indent=1, default=str))


if __name__ == '__main__':
    main()
