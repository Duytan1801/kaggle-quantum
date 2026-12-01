#!/usr/bin/env python3
"""dqi_hmr_census.py -- census the "temporary logical-AND uncomputation" pairs.

THE MECHANISM (arXiv 2610.23832, the seed paper of our own competition, §I):

    "uncomputing a temporary logical-AND wire |x1 AND x2> needs one HMR + a
     classically controlled CZ instead of a Toffoli  =>  saves 1 Toffoli per
     temporary-AND wire"

i.e. the *uncompute* half of a compute/uncompute pair of a temporary AND
wire can be replaced by

    HMR(t)                       (measure the temporary AND wire)
    CZ(x1, x2) if <measured bit> (cancel the phase the Toffoli would cancel)
    [classically controlled X(t)  (return t to |0> -- free, X is not Toffoli)]

so each such pair removes **one** Toffoli from the DQI cost metric with **no
width change**.

WHY THIS CENSUS
---------------
The DQI score is `rep * Q^2 * mean_Toffoli`, and one Toffoli is worth
**2.94e-5 GM**.  The gap to the top-4 line is ~12,525 Toffolis/shot, so

    >= 12,590 convertible uncompute pairs  ==>  the gap closes outright.

The competition's own public negative-results ledger prices the *stage-level*
versions of this lever (NR-0084 "replay/HMR of the unextract stage, 118,546
static T" -> kill; NR-0081 "HMR release/recompute, 889->888 q at +424 T" ->
partial).  What is NOT priced anywhere is a **per-wire census** of our own
netlist.

PRE-REGISTERED CRITERIA (written before the run)
------------------------------------------------
  SUCCESS : level-L2 count >= 12,590  =>  the DQI gap closes with no width
            change; build lane = patch the Tony-Li generator to emit
            HMR + classically-controlled CZ for those pairs.
  KILL    : level-L2 count < 12,590  =>  this lever cannot close the gap on
            its own; record the count and move on.

LEVELS (increasing strictness)
------------------------------
  L0  any two Toffoli ops on the SAME unordered control pair and the SAME
      target, with no other Toffoli on that triple in between.
  L1  L0 + neither control nor target is WRITTEN between the two ops
      (so the second op really is the inverse of the first).
  L2  L1 + the controls are not WRITTEN between the two ops (so the phase
      (-1)^(x1*x2) the uncompute would cancel is the one CZ(x1,x2) cancels).
  L3  L2 + the target is not READ quantumly between the two ops.

Usage:
    work/toolchain/venv/bin/python work/tools/dqi_hmr_census.py <dqi.kmb> [--json OUT]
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

TOF3 = (0x30, 0x31, 0x32)
# opcodes that WRITE their (single) operand
WRITE1 = {0x10, 0x11, 0x12, 0x13, 0x50}          # Z X R ZAPOW HMR
# two-qubit ops: CZ reads both, CX writes its second, SWAP writes both
TWO = (0x20, 0x21, 0x22)
THREE = (0x30, 0x31, 0x32)


def main() -> int:
    path = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else
                        str(ROOT / 'work/trees/v160_yalickj_inv/dqi.kmb'))
    out = None
    if '--json' in sys.argv:
        out = pathlib.Path(sys.argv[sys.argv.index('--json') + 1])

    k = Kmb(path)
    ops = np.frombuffer(k.read_col(1), dtype=np.uint8)
    n = len(ops)
    base = ops & 127
    flagged = ops & 0x80

    # ---- index every op by (position, reads, writes) ----------------------
    writes = collections.defaultdict(list)     # wire -> positions where written
    reads = collections.defaultdict(list)      # wire -> positions where read

    p1 = np.flatnonzero(np.isin(base, list(WRITE1)))
    p2 = np.flatnonzero(np.isin(base, list(TWO)))
    p3 = np.flatnonzero(np.isin(base, list(THREE)))
    c3a = np.frombuffer(k.read_col(2), dtype=np.int32)
    c3b = np.frombuffer(k.read_col(3), dtype=np.int32)
    c3t = np.frombuffer(k.read_col(4), dtype=np.int32)
    c2a = np.frombuffer(k.read_col(5), dtype=np.int32)
    c2b = np.frombuffer(k.read_col(6), dtype=np.int32)
    c1q = np.frombuffer(k.read_col(7), dtype=np.int32)

    b1 = base[p1]; b2 = base[p2]; b3 = base[p3]
    for i, p in enumerate(p1):
        w = int(c1q[i])
        reads[w].append(int(p))
        if int(b1[i]) != 0x50:          # HMR destroys the qubit -> write
            writes[w].append(int(p))
    for i, p in enumerate(p2):
        a, bb = int(c2a[i]), int(c2b[i])
        op = int(b2[i])
        reads[a].append(int(p)); reads[bb].append(int(p))
        if op == 0x20:                  # CZ: reads both, writes neither
            pass
        elif op == 0x21:                # CX: writes its second operand
            writes[bb].append(int(p))
        else:                           # SWAP: writes both
            writes[a].append(int(p)); writes[bb].append(int(p))
    tof_pos, tof_a, tof_b, tof_t, tof_kind = [], [], [], [], []
    for i, p in enumerate(p3):
        op = int(b3[i])
        a, bb, t = int(c3a[i]), int(c3b[i]), int(c3t[i])
        if op == 0x31:                  # CCX(a,b,t): reads a,b; writes t
            reads[a].append(int(p)); reads[bb].append(int(p))
            writes[t].append(int(p))
            tof_pos.append(int(p)); tof_a.append(a); tof_b.append(bb)
            tof_t.append(t); tof_kind.append(op)
        elif op == 0x30:                # CCZ(a,b,c): reads all three
            reads[a].append(int(p)); reads[bb].append(int(p)); reads[t].append(int(p))
            tof_pos.append(int(p)); tof_a.append(a); tof_b.append(bb)
            tof_t.append(-1); tof_kind.append(op)
        else:                           # CSWAP(a,b,c): reads a,b; writes c
            reads[a].append(int(p)); reads[bb].append(int(p))
            writes[t].append(int(p))
            tof_pos.append(int(p)); tof_a.append(a); tof_b.append(bb)
            tof_t.append(t); tof_kind.append(op)
    print(f'file: {path}')
    print(f'ops={n}  Toffoli-like={len(tof_pos)}  '
          f'(CCX={tof_kind.count(0x31)}, CCZ={tof_kind.count(0x30)}, '
          f'CSWAP={tof_kind.count(0x32)})')

    writes = {w: np.array(sorted(v), dtype=np.int64) for w, v in writes.items()}
    reads = {w: np.array(sorted(v), dtype=np.int64) for w, v in reads.items()}

    def has_between(arr, lo, hi):
        """Is there an element of arr strictly inside (lo, hi)?"""
        if arr is None or len(arr) == 0:
            return False
        j = np.searchsorted(arr, lo, side='right')
        return j < len(arr) and arr[j] < hi

    def write_between(w, lo, hi):
        arr = writes.get(w)
        return has_between(arr, lo, hi)

    def read_between(w, lo, hi):
        arr = reads.get(w)
        return has_between(arr, lo, hi)

    # ---- group the CCX ops by (unordered controls, target) ----------------
    groups = collections.defaultdict(list)
    for idx, (a, bb, t) in enumerate(zip(tof_a, tof_b, tof_t)):
        if t < 0:
            continue                      # CCZ has no target wire
        key = (min(a, bb), max(a, bb), t)
        groups[key].append(idx)

    l0 = l1 = l2 = l3 = 0
    examples = []
    per_group = collections.Counter()
    for key, idxs in groups.items():
        if len(idxs) < 2:
            continue
        idxs.sort(key=lambda i: tof_pos[i])
        per_group[len(idxs)] += 1
        for u, v in zip(idxs, idxs[1:]):
            p0, p1_ = tof_pos[u], tof_pos[v]
            a, bb, t = key
            l0 += 1
            if write_between(a, p0, p1_) or write_between(bb, p0, p1_) \
                    or write_between(t, p0, p1_):
                continue
            l1 += 1
            if write_between(a, p0, p1_) or write_between(bb, p0, p1_):
                continue
            l2 += 1
            if read_between(t, p0, p1_):
                continue
            l3 += 1
            if len(examples) < 8:
                examples.append({'controls': [a, bb], 'target': t,
                                 'compute_pos': p0, 'uncompute_pos': p1_})

    print(f'\ngroup size histogram (triples with >=1 CCX): '
          f'{dict(sorted(per_group.items())[:8])}')
    print(f'\nL0  same-triple consecutive pairs                  : {l0:,}')
    print(f'L1  + no write to controls/target in between        : {l1:,}')
    print(f'L2  + controls provably unchanged in between        : {l2:,}')
    print(f'L3  + target not read quantumly in between          : {l3:,}')
    per_tof = 2.94e-5
    for name, cnt in (('L1', l1), ('L2', l2), ('L3', l3)):
        print(f'   {name}: {cnt:,} Toffolis/shot  =>  '
              f'GM +{cnt * per_tof:.5f}  (need 12,590 for the top-4 gap)')
    print(f'\nVERDICT: {"SUCCESS" if l2 >= 12590 else "KILL"} '
          f'(criterion: L2 >= 12,590)')
    print(f'examples: {json.dumps(examples[:4])}')
    if out:
        out.write_text(json.dumps({
            'file': str(path), 'ops': int(n),
            'toffoli_like': len(tof_pos),
            'ccx': tof_kind.count(0x31), 'ccz': tof_kind.count(0x30),
            'cswap': tof_kind.count(0x32),
            'L0': l0, 'L1': l1, 'L2': l2, 'L3': l3,
            'gm_if_L2': l2 * per_tof,
            'criterion': 12590,
            'verdict': 'SUCCESS' if l2 >= 12590 else 'KILL',
            'examples': examples,
        }, indent=1))
        print(f'wrote {out}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
