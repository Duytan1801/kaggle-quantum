#!/usr/bin/env python3
"""dqi_liveness.py — how many ancilla wires does our DQI actually need?

The DQI score is `R(eps) * Q^2 * T`, with `Q = circuit.num_qubits` (verifier
lines 417-420).  The 70 syndrome registers S0..S69 are 70 x 12 = **840 qubits**
and are mandatory, so every qubit above 840 is a *reusable ancilla*.  Q enters
squared, so one ancilla at Q=900 costs 2*R*900*T = 0.222 % of the leg
(= 0.0248 GM), i.e. **16 ancillas = the whole top-4 gap**.

This tool answers the only question that matters: what is the register
pressure of the ancilla pool?  If the generator allocated 60 wires but never
more than k are live at once, the circuit can be relabelled onto 840+k qubits
with **zero gate changes** — a pure win of (900/(840+k))^2 on the whole leg.

Method: every qubit's live interval is [first touch, last touch].  The minimum
number of wires for a set of intervals is their maximum overlap, so the max
overlap of the ancilla intervals is the floor on Q.  (A qubit that is idle
inside its interval is still *allocated* — the generator does not reclaim it —
so intervals, not instantaneous use, are the right model.)

Usage:
    work/toolchain/venv/bin/python work/tools/dqi_liveness.py <dqi.kmb> [--json OUT]
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
sys.path.insert(0, str(ROOT / 'work/tools'))
from kmb_cols import Kmb          # noqa: E402

# Opcode classes, verified against the operand-column sizes of our own circuit:
#   1-qubit operands: 727,900 = 0x10+0x11+0x12+0x50+0x90+0x91+0xd0
#   2-qubit operands: 41,187,478 = 0x20+0x21+0x22+0xa0+0xa1+0xa2
#   3-qubit operands: 318,962 = 0x30+0x31+0xb0+0xb1
# (0x01/0x40/0x41/0x42/0x81 are classical-feedback ops: no qubit operand.)
ONE = (0x10, 0x11, 0x12, 0x50, 0x90, 0x91, 0xd0)
TWO = (0x20, 0x21, 0x22, 0xa0, 0xa1, 0xa2)
TOF3 = (0x30, 0x31, 0xb0, 0xb1)
SYNDROME_QUBITS = 70 * 12        # S0..S69, width b=12


def blocks(k, n_ops):
    """Yield (positions, [wire arrays]) one op-arity block at a time.

    IMPORTANT: the operand columns are stored **per arity**, i.e. column 7 holds
    one entry per 1-qubit op (727,900 of them), columns 5/6 one entry per
    2-qubit op (41,187,478) and columns 2/3/4 one entry per 3-qubit op
    (318,962).  They are NOT indexed by global op position -- indexing them
    with a global position raises IndexError or, worse, silently reads the
    wrong operand.  So each block's operands are already aligned with that
    block's op order.

    Memory is O(block), not O(n_ops): the 2-qubit block is 41 M and must never
    be held alongside everything else.
    """
    base = np.frombuffer(k.read_col(1), dtype=np.uint8)[:n_ops]

    p1 = np.flatnonzero(np.isin(base, list(ONE)))
    if p1.size:
        c1q = np.frombuffer(k.read_col(7), dtype=np.int32)
        assert c1q.size == p1.size, (c1q.size, p1.size)
        yield p1.astype(np.int64), [c1q.astype(np.int32)]
        del c1q
    p2 = np.flatnonzero(np.isin(base, list(TWO)))
    if p2.size:
        c2a = np.frombuffer(k.read_col(5), dtype=np.int32)
        c2b = np.frombuffer(k.read_col(6), dtype=np.int32)
        assert c2a.size == p2.size == c2b.size, (c2a.size, p2.size)
        yield p2.astype(np.int64), [c2a.astype(np.int32), c2b.astype(np.int32)]
        del c2a, c2b
    p3 = np.flatnonzero(np.isin(base, list(TOF3)))
    if p3.size:
        c3a = np.frombuffer(k.read_col(2), dtype=np.int32)
        c3b = np.frombuffer(k.read_col(3), dtype=np.int32)
        c3t = np.frombuffer(k.read_col(4), dtype=np.int32)
        assert c3a.size == p3.size == c3b.size == c3t.size, (c3a.size, p3.size)
        yield p3.astype(np.int64), [c3a.astype(np.int32), c3b.astype(np.int32),
                                    c3t.astype(np.int32)]
        del c3a, c3b, c3t


def max_overlap(first: np.ndarray, last: np.ndarray) -> int:
    """Maximum number of intervals [first, last] open at the same time."""
    if first.size == 0:
        return 0
    ev_pos = np.concatenate([first, last + 1])
    ev_delta = np.concatenate([np.ones(first.size, np.int32),
                               -np.ones(first.size, np.int32)])
    order = np.lexsort((ev_delta, ev_pos))     # -1 sorts before +1 at one pos
    return int(np.max(np.cumsum(ev_delta[order])))


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    path = pathlib.Path(sys.argv[1])
    out_json = None
    if '--json' in sys.argv:
        out_json = pathlib.Path(sys.argv[sys.argv.index('--json') + 1])

    k = Kmb(path)
    n_ops = k.cols[0][1]          # column 1 is one byte per op
    print(f'{path.name}: {n_ops:,} ops, {path.stat().st_size/1e6:.1f} MB')

    n_q = 0
    seen_max = -1
    for _, wires in blocks(k, n_ops):
        for w in wires:
            if w.size:
                seen_max = max(seen_max, int(w.max()))
    n_q = seen_max + 1
    print(f'  max qubit index: {seen_max}  => num_qubits Q = {n_q}')

    first = np.full(n_q, n_ops, dtype=np.int64)
    last = np.full(n_q, -1, dtype=np.int64)
    for pos, wires in blocks(k, n_ops):
        for w in wires:
            np.minimum.at(first, w, pos)
            np.maximum.at(last, w, pos)
        del pos, wires

    used = np.flatnonzero(last >= 0)
    anc = used[used >= SYNDROME_QUBITS]
    syn = used[used < SYNDROME_QUBITS]
    print(f'  qubits used: {used.size}  (syndrome {syn.size}, ancilla {anc.size})')
    print(f'  syndrome qubits never touched: {SYNDROME_QUBITS - syn.size}')

    ov_anc = max_overlap(first[anc], last[anc])
    ov_all = max_overlap(first[used], last[used])
    floor_q = SYNDROME_QUBITS + ov_anc
    print(f'  ancilla interval max-overlap: {ov_anc}')
    print(f'  ALL-qubit interval max-overlap: {ov_all}')
    print(f'  => minimum Q by interval colouring: {floor_q}  (now {n_q})')
    if floor_q < n_q:
        ratio = (floor_q / n_q) ** 2
        print(f'  cost ratio {ratio:.6f}  =>  GM x {ratio ** (-1/3):.6f} '
              f'(+{33.40535*(ratio ** (-1/3)-1):.4f} GM)')

    if out_json:
        out_json.write_text(json.dumps({
            'kmb': str(path), 'ops': n_ops, 'num_qubits': n_q,
            'syndrome_qubits': SYNDROME_QUBITS,
            'syndrome_used': int(syn.size),
            'ancilla_allocated': int(anc.size),
            'ancilla_max_overlap': ov_anc,
            'all_max_overlap': ov_all,
            'floor_num_qubits': int(floor_q),
        }, indent=2))
        print(f'  wrote {out_json}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
