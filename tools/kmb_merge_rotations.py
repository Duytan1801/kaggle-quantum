#!/usr/bin/env python3
"""kmb_merge_rotations.py — merge commuting Z rotations on the same qubit.

The invsqrt score is `Q * (toffolis + T/4)` where

    T = t_base + n_rot * (0.56 * log2(1/eps) + 5.3),   eps = pi*margin/2^64/n_rot

so every *rotation* costs ~29 T = ~7.2 Toffoli-equivalents, and because `eps`
is split evenly over `n_rot`, merging rotations lowers BOTH factors.  On the
frontier leg (Q=36, 33 rotations, T tax 236.96 Toffoli-equiv) one merged
rotation is worth about **+0.05 GM**.

Two Z rotations on the same qubit compose exactly:  Z_q(a) Z_q(b) = Z_q(a+b).
They may be merged whenever every gate between them commutes with a Z rotation
on that qubit, i.e. every intervening gate is *diagonal on q*:

    Z (0x10), Z_POW (0x13), Z if (0x90), Z_POW if (0x93)          always
    CZ (0x20), CZ if (0xa0), CCZ (0x30), CCZ if (0xb0)            always
    CX (0x21), CX if (0xa1)                                       iff q is the control
    CCX (0x31), CCX if (0xb1)                                     iff q is a control

Everything else (X, HMR, SWAP, unknown opcodes) blocks.  Unconditional and
conditional rotations never merge with each other.

The angle is a 128-bit little-endian fixed-point value in half-turns:
`value = angle_half_turns * 2**127`, stored as (lo uint64, hi int64).

Usage:
    kmb_merge_rotations.py <in.kmb> <out.kmb> [--dry]
"""
from __future__ import annotations

import collections
import pathlib
import sys

import numpy as np

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
sys.path.insert(0, str(ROOT / 'work/tools'))
from kmb_cols import Kmb, write_patched     # noqa: E402

ONE = (0x10, 0x11, 0x13, 0x50, 0x90, 0x91, 0x93, 0xd0)
TWO = (0x20, 0x21, 0x22, 0xa0, 0xa1)
TOF3 = (0x30, 0x31, 0x32, 0xb0, 0xb1)
PHASE = (0x13, 0x93)
UNIT = 1 << 127

DIAG_1Q = {0x10, 0x13, 0x90, 0x93}
DIAG_2Q = {0x20, 0xa0}          # CZ: diagonal on both operands
DIAG_3Q = {0x30, 0xb0}          # CCZ: diagonal on all three
CX_2Q = {0x21, 0xa1}            # diagonal on operand 1 only
CX_3Q = {0x31, 0xb1}            # diagonal on operands 1 and 2 only


def angle_int(b: bytes) -> int:
    lo = int.from_bytes(b[0:8], 'little')
    hi = int.from_bytes(b[8:16], 'little', signed=True)
    return (hi << 64) | lo


def angle_bytes(v: int) -> bytes:
    """Encode a signed 128-bit half-turn count (mod 2 half-turns)."""
    v %= 2 * UNIT
    if v >= UNIT:
        v -= 2 * UNIT                     # keep it in (-1, 1] half-turns
    lo = v & ((1 << 64) - 1)
    hi = (v >> 64) & ((1 << 64) - 1)
    return lo.to_bytes(8, 'little') + hi.to_bytes(8, 'little')


def class_of(v: int) -> str:
    if (v * 2) % UNIT == 0:
        return 'clifford'
    if (v * 4) % UNIT == 0:
        return 't'
    return 'rotation'


def main() -> int:
    if len(sys.argv) < 3:
        print(__doc__)
        return 2
    src, dst = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    dry = '--dry' in sys.argv

    k = Kmb(src)
    ops = np.frombuffer(k.read_col(1), dtype=np.uint8)
    n = ops.size
    c1 = np.frombuffer(k.read_col(7), dtype=np.int32)
    c2a = np.frombuffer(k.read_col(5), dtype=np.int32)
    c2b = np.frombuffer(k.read_col(6), dtype=np.int32)
    c3a = np.frombuffer(k.read_col(2), dtype=np.int32)
    c3b = np.frombuffer(k.read_col(3), dtype=np.int32)
    c3t = np.frombuffer(k.read_col(4), dtype=np.int32)
    raw = k.read_col(10)
    ang = [angle_int(raw[i * 16:(i + 1) * 16]) for i in range(len(raw) // 16)]

    # per-op qubits (in the order the op declares them)
    qs: list[tuple[int, ...] | None] = [None] * n
    i1 = i2 = i3 = 0
    for o in range(n):
        op = int(ops[o])
        if op in ONE:
            qs[o] = (int(c1[i1]),); i1 += 1
        elif op in TWO:
            qs[o] = (int(c2a[i2]), int(c2b[i2])); i2 += 1
        elif op in TOF3:
            qs[o] = (int(c3a[i3]), int(c3b[i3]), int(c3t[i3])); i3 += 1
    assert i1 == c1.size and i2 == c2a.size and i3 == c3a.size

    def diagonal_on(o: int, q: int) -> bool:
        op = int(ops[o])
        qq = qs[o]
        if qq is None:
            return True                       # classical op: no qubit touched
        if op in DIAG_1Q or op in DIAG_2Q or op in DIAG_3Q:
            return True
        if op in CX_2Q:
            return qq[0] == q                 # control only
        if op in CX_3Q:
            return qq[0] == q or qq[1] == q   # the two controls
        return False                          # X, HMR, SWAP, unknown -> blocks

    # phase ops in file order, with their column-10 index
    ph_ops = [o for o in range(n) if int(ops[o]) in PHASE]
    ph_col = {o: i for i, o in enumerate(ph_ops)}

    # group consecutive phase ops per (qubit, conditional-bit)
    groups: list[list[int]] = []
    last: dict[tuple[int, int | None], int] = {}
    for o in ph_ops:
        q = qs[o][0]
        cond = None if int(ops[o]) == 0x13 else -1     # -1: "some condition"
        key = (q, cond)
        prev = last.get(key)
        ok = prev is not None and all(diagonal_on(m, q) for m in range(prev + 1, o))
        if ok:
            groups[-1].append(o)
        else:
            groups.append([o])
        last[key] = o

    keep = {}
    dropped = 0
    for g in groups:
        if len(g) == 1:
            continue
        s = sum(ang[ph_col[o]] for o in g) % (2 * UNIT)
        keep[g[0]] = s
        dropped += len(g) - 1

    before = collections.Counter(class_of(a) for a in ang)
    after = collections.Counter()
    for g in groups:
        v = keep.get(g[0], ang[ph_col[g[0]]])
        after[class_of(v)] += 1
    print(f'{src.name}: {n:,} ops, {len(ph_ops)} phase ops, '
          f'{len(groups)} after merge -> drop {dropped}')
    print(f'  classes before {dict(before)}')
    print(f'  classes after  {dict(after)}')
    if dropped == 0:
        print('  nothing to merge')
        return 0
    n_rot_b, n_rot_a = before['rotation'], after['rotation']
    print(f'  rotations {n_rot_b} -> {n_rot_a}')
    if dry:
        for g in groups:
            if len(g) > 1:
                print('   group', [qs[o][0] for o in g], [f'{ang[ph_col[o]]/UNIT:+.12f}' for o in g])
        return 0

    # rebuild the columns
    drop = set()
    for g in groups:
        drop.update(g[1:])
    keep_mask = np.ones(n, dtype=bool)
    keep_mask[list(drop)] = False

    new_ops = ops[keep_mask].tobytes()

    # column 7: 1-qubit operands, in op order
    one_pos = np.flatnonzero(np.isin(ops, ONE))
    new_c1 = c1[np.isin(one_pos, np.flatnonzero(keep_mask))].tobytes()

    # column 10: angles of the surviving phase ops, with merged values
    out_ang = []
    for o in ph_ops:
        if o in drop:
            continue
        v = keep.get(o, ang[ph_col[o]])
        out_ang.append(angle_bytes(v))
    new_c10 = b''.join(out_ang)

    # conditional (col 9) and measurement (col 8) columns are untouched:
    # no 0x13 op appears in them (verified: an unconditional Z_POW contributes
    # only to cols 1, 7 and 10).
    assert not np.isin(ops[list(drop)], (0x93,)).any(), 'refusing to drop a conditional op'

    counts = list(k.counts)
    counts[0] = n - len(drop)
    counts[3] = counts[3] - len(drop)          # 1-qubit ops
    counts[6] = counts[6] - len(drop)          # phase ops
    write_patched(src, dst, {1: new_ops, 7: new_c1, 10: new_c10}, counts=counts)
    print(f'  wrote {dst} ({dst.stat().st_size:,} bytes)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
