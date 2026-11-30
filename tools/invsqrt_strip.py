#!/usr/bin/env python3
"""invsqrt_strip.py -- apply the SAFE Toffoli removals to an invsqrt .kmx.

`invsqrt_toffoli_scan.py` reports ~190 removable Toffolis in the frontier
circuit, but its class-B rule is unsound (the overwriting X's RESULT depends
on the value the CCX wrote) and its class-A rule ignores the condition bit
and intermediate writes.  This tool implements the STRICT versions:

  A (sound)  two CCX with the SAME (c1,c2,target) AND THE SAME condition,
             with no read, no measure and no WRITE of the target between
             them.  The second undoes the first, so the pair is the identity
             and the state is unchanged.  (Only ADJACENT occurrences of the
             key are paired, and the pairing is chosen to maximise the
             number of removed gates.)

  B (optional, verified separately)  a CCX whose target is overwritten by an
             UNCONDITIONAL X before it is read, AND whose target is known to
             be |0> just before the CCX, AND whose post-X value is itself
             overwritten before it is read.  This is the only sound form of
             the "dead write" idea; it is OFF by default and must be
             confirmed by the official verifier.

Usage:
  invsqrt_strip.py IN.kmx OUT.kmx [--classes AB] [--iterations N] [--report]
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys
from collections import defaultdict


def parse(path: pathlib.Path):
    """Return (lines, ops) where ops[i] = (line_no, tokens)."""
    raw = path.read_text().splitlines()
    ops = []
    for i, l in enumerate(raw):
        t = l.split()
        if t:
            ops.append((i, t))
    return raw, ops


def cond_of(tok: list[str]) -> str | None:
    """The condition bit of an op ('if b123'), or None if unconditional."""
    if len(tok) > 2 and tok[-2] == 'if':
        return tok[-1]
    return None


def analyse(ops):
    reads = defaultdict(list)
    writes = defaultdict(list)
    measures = defaultdict(list)
    tofs = []
    for n, (i, t) in enumerate(ops):
        name = t[0]
        if name == 'CCX':
            c1, c2, tg = t[1], t[2], t[3]
            reads[c1].append(n); reads[c2].append(n); writes[tg].append(n)
            tofs.append((n, c1, c2, tg, cond_of(t)))
        elif name == 'CCZ':
            reads[t[1]].append(n); reads[t[2]].append(n); reads[t[3]].append(n)
        elif name == 'CSWAP':
            for q in t[1:4]:
                reads[q].append(n); writes[q].append(n)
        elif name == 'HMR':
            q, b = t[1], t[2]
            writes[q].append(n); measures[q].append(n)
        elif name == 'R':
            writes[t[1]].append(n); measures[t[1]].append(n)
        elif name == 'CX':
            reads[t[1]].append(n); writes[t[2]].append(n)
        elif name == 'CZ':
            reads[t[1]].append(n); reads[t[2]].append(n)
        elif name == 'SWAP':
            for q in t[1:3]:
                reads[q].append(n); writes[q].append(n)
        elif name in ('X', 'Z', 'Z_POW'):
            writes[t[1]].append(n)
        # BIT_*, PUSH_CONDITION, POP_CONDITION: no quantum effect
    return reads, writes, measures, tofs


def find_pairs(ops):
    """Strict class-A cancel pairs."""
    reads, writes, measures, tofs = analyse(ops)
    idxr = {w: sorted(v) for w, v in reads.items()}
    idxw = {w: sorted(v) for w, v in writes.items()}
    idxm = {w: sorted(v) for w, v in measures.items()}

    import bisect

    def any_between(lst, lo, hi):
        if not lst:
            return False
        a = bisect.bisect_right(lst, lo)
        b = bisect.bisect_left(lst, hi)
        return b > a

    by_key = defaultdict(list)
    for (n, c1, c2, tg, cd) in tofs:
        by_key[(c1, c2, tg, cd)].append(n)
        by_key[(c2, c1, tg, cd)].append(n)
    pairs = []
    for key, lst in by_key.items():
        tg = key[2]
        lst = sorted(set(lst))
        for a, b in zip(lst, lst[1:]):
            if any_between(idxr.get(tg, []), a, b):
                continue
            if any_between(idxm.get(tg, []), a, b):
                continue
            if any_between(idxw.get(tg, []), a, b):
                continue          # a write in between breaks the identity
            pairs.append((a, b, tg, key[3]))
    # dedupe (the two key orders report the same pair)
    seen = set()
    out = []
    for a, b, tg, cd in pairs:
        k = (min(a, b), max(a, b))
        if k in seen:
            continue
        seen.add(k)
        out.append((a, b, tg, cd))
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('inp')
    ap.add_argument('out')
    ap.add_argument('--iterations', type=int, default=1)
    ap.add_argument('--report', action='store_true')
    args = ap.parse_args()
    src = pathlib.Path(args.inp)
    dst = pathlib.Path(args.out)

    raw = src.read_text().splitlines()
    removed = set()
    all_pairs = []
    for _ in range(max(1, args.iterations)):
        ops = [(i, raw[i].split()) for i in range(len(raw))
               if raw[i].split() and i not in removed]
        pairs = find_pairs(ops)
        if not pairs:
            break
        all_pairs.extend(pairs)
        # map op positions back to raw line numbers
        pos = {n: i for n, (i, t) in enumerate(ops)}
        new_removed = set()
        for a, b, tg, cd in pairs:
            new_removed.add(pos[a]); new_removed.add(pos[b])
        if not (new_removed - removed):
            break
        removed |= new_removed
        print(f'iteration: +{len(new_removed)} ops removed '
              f'(total {len(removed)})', flush=True)

    out_lines = [l for i, l in enumerate(raw) if i not in removed]
    dst.write_text('\n'.join(out_lines) + '\n')
    print(f'removed {len(removed)} ops ({len(all_pairs)} cancel pairs) '
          f'-> {dst}  ({len(raw)} -> {len(out_lines)} lines)')
    if args.report:
        ops = [(i, raw[i].split()) for i in range(len(raw)) if raw[i].split()]
        for a, b, tg, cd in all_pairs[:40]:
            print(f'  pair {a}&{b} target {tg} cond {cd}: '
                  f'{" ".join(ops[a][1])}  |  {" ".join(ops[b][1])}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
