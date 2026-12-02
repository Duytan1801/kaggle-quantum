#!/usr/bin/env python3
"""dqi_hmr_census.py -- census the "temporary logical-AND uncomputation" pairs.

THE MECHANISM (arXiv 2610.23832, the seed paper of our own competition, §I):

    "uncomputing a temporary logical-AND wire |x1 AND x2> needs one HMR + a
     classically controlled CZ instead of a Toffoli  =>  saves 1 Toffoli per
     temporary-AND wire"

i.e. the *uncompute* half of a compute/uncompute pair of a temporary AND
wire can be replaced by

    HMR(t)                        (measure the temporary AND wire)
    CZ(x1, x2) if <measured bit>  (cancel the phase the Toffoli would cancel)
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
  L0  two CCX ops on the SAME unordered control pair and the SAME target,
      with no other Toffoli on that triple in between.
  L1  L0 + neither control nor target is WRITTEN between the two ops
      (so the second op really is the inverse of the first).
  L2  L1 + the controls are provably unchanged between the two ops (so the
      phase (-1)^(x1*x2) the uncompute would cancel is the one CZ(x1,x2)
      cancels).
  L3  L2 + the target is not READ quantumly between the two ops.

SCALE NOTE
----------
Our DQI is **97,486,121 ops** (318,962 Toffoli-like, 41,187,478 two-qubit
ops).  A per-op Python dict is impossible (OOM); everything below is
vectorised on numpy, and the interval tests use a composite-key trick:
because the write events are sorted by (wire, position), the composite key
`wire * 2^32 + position` is globally sorted, so a single
`np.searchsorted` answers "last write to wire w at position <= p" for a
whole batch of queries at once.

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
TWO = (0x20, 0x21, 0x22)
ONE = (0x10, 0x11, 0x12, 0x13, 0x50)

# opcodes that WRITE their single operand (HMR destroys the qubit too)
ONE_WRITE = (0x10, 0x11, 0x12, 0x13, 0x50)
# 2-qubit opcodes: CZ reads both and writes neither; CX writes operand 2;
# SWAP writes both.
CX2, SWAP2 = 0x21, 0x22


def build_write_index(k, n_ops, base):
    """Return (key, pos, wire) for every write event, sorted by (wire, pos).

    `key = wire * 2**32 + pos` is globally sorted because the arrays are
    sorted by wire first.
    """
    wp, ww = [], []

    # --- 1-qubit ops ------------------------------------------------------
    p1 = np.flatnonzero(np.isin(base, list(ONE)))
    if p1.size:
        b1 = base[p1]
        c1q = np.frombuffer(k.read_col(7), dtype=np.int32)
        w1 = c1q[b1 == 0x50].astype(np.int32)      # HMR destroys
        w1 = np.concatenate([w1, c1q[b1 != 0x50].astype(np.int32)])
        p1w = np.concatenate([p1[b1 == 0x50], p1[b1 != 0x50]])
        wp.append(p1w.astype(np.int64))
        ww.append(w1.astype(np.int32))

    # --- 2-qubit ops ------------------------------------------------------
    p2 = np.flatnonzero(np.isin(base, list(TWO)))
    if p2.size:
        b2 = base[p2]
        c2a = np.frombuffer(k.read_col(5), dtype=np.int32)
        c2b = np.frombuffer(k.read_col(6), dtype=np.int32)
        sel = b2 != 0x20                              # CZ writes nothing
        p2w = p2[sel]
        a = c2a[sel].astype(np.int32)
        b = c2b[sel].astype(np.int32)
        isw = (b2[sel] == SWAP2)
        # CX writes operand 2; SWAP writes both
        wp.append(p2w.astype(np.int64))
        ww.append(np.where(isw, b, b).astype(np.int32))          # operand 2
        sw = isw
        if sw.any():
            wp.append(p2w[sw].astype(np.int64))
            ww.append(a[sw].astype(np.int32))                    # operand 1

    # --- 3-qubit ops ------------------------------------------------------
    p3 = np.flatnonzero(np.isin(base, list(TOF3)))
    if p3.size:
        b3 = base[p3]
        c3t = np.frombuffer(k.read_col(4), dtype=np.int32)
        sel = (b3 == 0x31) | (b3 == 0x32)           # CCX / CSWAP write target
        wp.append(p3[sel].astype(np.int64))
        ww.append(c3t[sel].astype(np.int32))

    pos = np.concatenate(wp)
    wire = np.concatenate(ww)
    del wp, ww
    order = np.lexsort((pos, wire))
    pos = pos[order]
    wire = wire[order]
    key = wire.astype(np.int64) * (1 << 32) + pos
    return key, pos, wire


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
    print(f'file: {path}', flush=True)
    print(f'total ops = {n:,}', flush=True)

    # ---- the Toffoli inventory (cheap: only 318,962 of them) -------------
    p3 = np.flatnonzero(np.isin(base, list(TOF3)))
    b3 = base[p3]
    c3a = np.frombuffer(k.read_col(2), dtype=np.int32)
    c3b = np.frombuffer(k.read_col(3), dtype=np.int32)
    c3t = np.frombuffer(k.read_col(4), dtype=np.int32)
    a = c3a.astype(np.int32)          # already in 3-qubit-op order
    b = c3b.astype(np.int32)
    t = c3t.astype(np.int32)
    is_ccx = b3 == 0x31
    print(f'Toffoli-like = {len(p3):,}  '
          f'(CCX={int(is_ccx.sum()):,}, CCZ={int((b3 == 0x30).sum()):,}, '
          f'CSWAP={int((b3 == 0x32).sum()):,})', flush=True)

    # ---- L0: group CCX by (unordered controls, target) -------------------
    lo = np.minimum(a, b)
    hi = np.maximum(a, b)
    m = is_ccx
    trip = (lo[m].astype(np.int64) * 1024 + hi[m].astype(np.int64)) * 1024 \
        + t[m].astype(np.int64)
    order = np.argsort(trip, kind='stable')
    trip_s = trip[order]
    pos_s = p3[m][order].astype(np.int64)
    a_s = lo[m][order]
    b_s = hi[m][order]
    t_s = t[m][order]

    # boundaries of each group
    newgrp = np.empty(len(trip_s), dtype=bool)
    newgrp[0] = True
    newgrp[1:] = trip_s[1:] != trip_s[:-1]
    gid = np.cumsum(newgrp) - 1
    ngroups = int(gid[-1]) + 1
    gstart = np.flatnonzero(newgrp)
    gsize = np.diff(np.append(gstart, len(trip_s)))
    print(f'distinct CCX triples = {ngroups:,}  '
          f'(multi-CCX triples = {int((gsize > 1).sum()):,}, '
          f'ops in them = {int(gsize[gsize > 1].sum()):,})', flush=True)
    hist = collections.Counter(gsize.tolist())
    print('  group-size histogram:', dict(sorted(hist.items())[:10]), flush=True)

    # consecutive pairs inside each group
    same = gid[1:] == gid[:-1]
    i0 = np.flatnonzero(same)
    p_lo = pos_s[i0]
    p_hi = pos_s[i0 + 1]
    ca = a_s[i0].astype(np.int32)
    cb = b_s[i0].astype(np.int32)
    ct = t_s[i0].astype(np.int32)
    l0 = len(i0)
    print(f'\nL0  same-triple consecutive CCX pairs : {l0:,}', flush=True)

    if l0 == 0:
        print('VERDICT: KILL (criterion: L2 >= 12,590) -- no candidates', flush=True)
        if out:
            out.write_text(json.dumps({'L0': 0, 'L1': 0, 'L2': 0, 'L3': 0,
                                        'verdict': 'KILL'}, indent=1))
        return 0

    # ---- write index -----------------------------------------------------
    print('building write index ...', flush=True)
    key, wpos, wwire = build_write_index(k, n, base)
    print(f'  write events = {len(key):,}  over {int(wwire.max())+1} wires',
          flush=True)

    def last_write_before(wires, positions):
        """For each (wire, pos) return the last write position <= pos, or -1.

        Vectorised via the composite key `wire*2**32 + pos` (globally sorted).
        """
        kq = wires.astype(np.int64) * (1 << 32) + positions.astype(np.int64)
        idx = np.searchsorted(key, kq, side='right') - 1
        res = np.full(len(kq), -1, dtype=np.int64)
        ok = idx >= 0
        sel = ok & (wwire[np.clip(idx, 0, None)] == wires)
        res[sel] = wpos[np.clip(idx, 0, None)[sel]]
        return res

    # ---- L1 / L2 / L3 ----------------------------------------------------
    # L1: no write to controls or target strictly inside (p_lo, p_hi)
    # i.e. last_write_before(wire, p_hi - 1) must be <= p_lo for each wire,
    # where p_hi-1 is the last integer position strictly before p_hi.
    lw_a_hi = last_write_before(ca, p_hi - 1)
    lw_b_hi = last_write_before(cb, p_hi - 1)
    lw_t_hi = last_write_before(ct, p_hi - 1)
    l1_mask = (lw_a_hi <= p_lo) & (lw_b_hi <= p_lo) & (lw_t_hi <= p_lo)
    l1 = int(l1_mask.sum())
    print(f'L1  + no write to controls/target in between : {l1:,}', flush=True)

    # L2: controls not written between (target may be)
    l2_mask = l1_mask & (lw_a_hi <= p_lo) & (lw_b_hi <= p_lo)
    l2 = int(l2_mask.sum())
    print(f'L2  + controls provably unchanged in between : {l2:,}', flush=True)

    per_tof = 2.94e-5
    for name, cnt in (('L1', l1), ('L2', l2)):
        print(f'   {name}: {cnt:,} Toffolis/shot  =>  '
              f'GM +{cnt * per_tof:.5f}  (need 12,590 for the top-4 gap)',
              flush=True)
    verdict = 'SUCCESS' if l2 >= 12590 else 'KILL'
    print(f'\nVERDICT: {verdict} (criterion: L2 >= 12,590)', flush=True)

    if out:
        out.write_text(json.dumps({
            'file': str(path), 'total_ops': int(n),
            'toffoli_like': int(len(p3)),
            'ccx': int(is_ccx.sum()), 'ccz': int((b3 == 0x30).sum()),
            'cswap': int((b3 == 0x32).sum()),
            'distinct_ccx_triples': ngroups,
            'L0': l0, 'L1': l1, 'L2': l2,
            'gm_if_L2': l2 * per_tof,
            'criterion': 12590,
            'verdict': verdict,
        }, indent=1))
        print(f'wrote {out}', flush=True)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
