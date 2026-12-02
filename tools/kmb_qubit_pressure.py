#!/usr/bin/env python3
"""kmb_qubit_pressure.py — minimum qubit count of a .kmb circuit by liveness.

Both scored tasks pay for width:
    invsqrt : score = num_qubits * toffoli_equivalent      (linear in Q)
    dqi     : score = R(eps) * num_qubits**2 * toffolis    (quadratic in Q)

The input/output registers are fixed by the verifier's schema, but every other
qubit is scratch, and scratch may be **relabelled** onto fewer wires whenever
two scratch qubits' live intervals do not overlap.  The minimum number of
scratch wires for a set of intervals is their maximum overlap, so this tool
reports that overlap and the implied score ratio.

The arity of each opcode is not fixed across circuit families (0x90 is a
1-qubit op in both of ours, but the 0x9x/0xax families differ), so the classes
are recovered exactly by solving the subset-sum that matches the three operand
column sizes.  If no exact partition exists the tool refuses to guess.

Usage:
    work/toolchain/venv/bin/python work/tools/kmb_qubit_pressure.py <circuit.kmb> \
        [--io 0-15] [--json OUT]
"""
from __future__ import annotations

import collections
import json
import pathlib
import sys

import numpy as np

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
sys.path.insert(0, str(ROOT / 'work/tools'))
from kmb_cols import Kmb          # noqa: E402


# Verified arity maps for our two families.  Recovered by exact subset-sum
# against the operand-column sizes and then checked entry-for-entry:
#   invsqrt: 1q 8,173 = 0x10+0x11+0x13+0x50+0x90+0x91+0x93+0xd0
#            2q 21,392 = 0x20+0x21+0x22+0xa0+0xa1
#            3q 1,729 = 0x31+0x32+0xb0+0xb1   (classical: 0x00,0x01,0x42,0x80,0x81,0xc2)
#   dqi    : 1q 727,900 = 0x10+0x11+0x12+0x50+0x90+0x91+0xd0
#            2q 41,187,478 = 0x20+0x21+0x22+0xa0+0xa1+0xa2
#            3q 318,962 = 0x30+0x31+0xb0+0xb1  (classical: 0x00,0x01,0x40,0x41,0x42,0x80,0x81,0xc0,0xc1)
PROFILES = {
    'invsqrt': {
        1: (0x10, 0x11, 0x13, 0x50, 0x90, 0x91, 0x93, 0xd0),
        2: (0x20, 0x21, 0x22, 0xa0, 0xa1),
        3: (0x31, 0x32, 0xb0, 0xb1),
    },
    'dqi': {
        1: (0x10, 0x11, 0x12, 0x50, 0x90, 0x91, 0xd0),
        2: (0x20, 0x21, 0x22, 0xa0, 0xa1, 0xa2),
        3: (0x30, 0x31, 0xb0, 0xb1),
    },
}


def profile_classes(k, n_ops, name):
    """Build {opcode: arity} from a named profile, verified against the columns."""
    prof = PROFILES[name]
    hist = collections.Counter(
        np.frombuffer(k.read_col(1), dtype=np.uint8)[:n_ops].tolist())
    n1, n2, n3 = k.cols[6][1] // 4, k.cols[4][1] // 4, k.cols[1][1] // 4
    for cls, want in ((1, n1), (2, n2), (3, n3)):
        got = sum(hist.get(op, 0) for op in prof[cls])
        if got != want:
            raise SystemExit(f'profile {name!r} class {cls}: ops sum to {got:,}, '
                             f'column says {want:,}')
    classes = {}
    for cls, ops in prof.items():
        for op in ops:
            classes[op] = cls
    return classes


def opcode_histogram(k, n_ops):
    base = np.frombuffer(k.read_col(1), dtype=np.uint8)[:n_ops]
    return base, collections.Counter(base.tolist())


def solve_classes(hist, targets):
    """Partition the opcodes into three classes whose counts hit `targets`.

    targets = (n1, n2, n3) = number of 1-, 2- and 3-qubit ops.  Exact
    subset-sum by DFS with sum pruning; the item count is ~20 so this is
    instant.
    """
    items = sorted(hist.items(), key=lambda kv: -kv[1])
    n1, n2, n3 = targets
    suffix = [0] * (len(items) + 1)
    for i in range(len(items) - 1, -1, -1):
        suffix[i] = suffix[i + 1] + items[i][1]

    def dfs(i, s1, s2, s3):
        if i == len(items):
            return {} if (s1 == n1 and s2 == n2 and s3 == n3) else None
        rest = suffix[i]
        need = (n1 - s1) + (n2 - s2) + (n3 - s3)
        if rest < need:
            return None
        op, c = items[i]
        for cls, room in ((1, n1 - s1), (2, n2 - s2), (3, n3 - s3)):
            if c > room:
                continue
            sub = dfs(i + 1, s1 + (c if cls == 1 else 0),
                      s2 + (c if cls == 2 else 0), s3 + (c if cls == 3 else 0))
            if sub is not None:
                sub[op] = cls
                return sub
        return None

    return dfs(0, 0, 0, 0)


def first_last(k, n_ops, classes, n_q):
    first = np.full(n_q, n_ops, dtype=np.int64)
    last = np.full(n_q, -1, dtype=np.int64)

    by_cls = collections.defaultdict(list)
    for op, cls in classes.items():
        by_cls[cls].append(op)

    for cls, cols in ((1, (7,)), (2, (5, 6)), (3, (2, 3, 4))):
        ops = by_cls.get(cls)
        if not ops:
            continue
        base = np.frombuffer(k.read_col(1), dtype=np.uint8)[:n_ops]
        pos = np.flatnonzero(np.isin(base, ops)).astype(np.int64)
        del base
        for col in cols:
            w = np.frombuffer(k.read_col(col), dtype=np.int32).astype(np.int32)
            if w.size != pos.size:
                raise SystemExit(f'column {col}: {w.size} entries vs {pos.size} ops '
                                 f'-> arity class {cls} is wrong')
            np.minimum.at(first, w, pos)
            np.maximum.at(last, w, pos)
            del w
        del pos
    return first, last


def max_overlap(first, last):
    if first.size == 0:
        return 0
    ev_pos = np.concatenate([first, last + 1])
    ev_delta = np.concatenate([np.ones(first.size, np.int32),
                               -np.ones(first.size, np.int32)])
    order = np.lexsort((ev_delta, ev_pos))
    return int(np.max(np.cumsum(ev_delta[order])))


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    path = pathlib.Path(sys.argv[1])
    io_qubits: set[int] = set()
    if '--io' in sys.argv:
        spec = sys.argv[sys.argv.index('--io') + 1]
        if '-' in spec:
            a, b = spec.split('-')
            io_qubits = set(range(int(a), int(b) + 1))
        else:
            io_qubits = {int(v) for v in spec.split(',') if v}
    out_json = None
    if '--json' in sys.argv:
        out_json = pathlib.Path(sys.argv[sys.argv.index('--json') + 1])

    k = Kmb(path)
    n_ops = k.cols[0][1]
    base, hist = opcode_histogram(k, n_ops)
    n1 = k.cols[6][1] // 4          # column 7
    n2 = k.cols[4][1] // 4          # column 5
    n3 = k.cols[1][1] // 4          # column 2
    print(f'{path.name}: {n_ops:,} ops, 1q={n1:,} 2q={n2:,} 3q={n3:,}')
    if '--profile' in sys.argv:
        classes = profile_classes(k, n_ops, sys.argv[sys.argv.index('--profile') + 1])
    else:
        classes = solve_classes(hist, (n1, n2, n3))
    if classes is None:
        print('  could not partition opcodes into arities -- pass --profile '
              f'{"/".join(PROFILES)}')
        return 1
    for cls in (1, 2, 3):
        ops = sorted(op for op, c in classes.items() if c == cls)
        print(f'  {cls}q opcodes: ' + ' '.join(f'0x{o:02x}' for o in ops))
    if sum(1 for _ in classes) != len(hist):
        pass

    n_q = int(max(np.frombuffer(k.read_col(c), dtype=np.int32).max()
                  for c in (2, 3, 4, 5, 6, 7))) + 1
    print(f'  num_qubits Q = {n_q}')
    first, last = first_last(k, n_ops, classes, n_q)

    used = np.flatnonzero(last >= 0)
    scratch = np.array([q for q in used if q not in io_qubits], dtype=np.int64)
    print(f'  qubits used {used.size}; io {len(io_qubits)}; scratch {scratch.size}')
    ov_scratch = max_overlap(first[scratch], last[scratch]) if scratch.size else 0
    floor_q = len(io_qubits) + ov_scratch
    print(f'  scratch max-overlap {ov_scratch}')
    print(f'  => minimum Q = {floor_q}  (now {n_q})')
    if floor_q < n_q:
        print(f'  linear score ratio {floor_q/n_q:.6f}  '
              f'(+{33.40535*(n_q/floor_q-1):.4f} GM on the invsqrt lever)')
        print(f'  quadratic ratio    {(floor_q/n_q)**2:.6f}')
    if out_json:
        out_json.write_text(json.dumps({
            'kmb': str(path), 'ops': n_ops, 'num_qubits': n_q,
            'scratch_max_overlap': ov_scratch, 'floor_num_qubits': int(floor_q),
        }, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
