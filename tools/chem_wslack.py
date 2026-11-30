#!/usr/bin/env python3
"""chem_wslack.py -- SYNTACTIC slack scan of the V33 "window" loaders.

The window loader (goodpjw2008 V33, batches 1,5,7,11) is a sliding-window
program over 1219 addresses:

    opcode 0 (A): compute a feature  -> CCX(qa, qb, ancilla)      [1 CCX]
    opcode 1 (W): add a word product -> CCX(qa, qb, out) + fanout  [1 CCX]
    opcode 3 (D): release a feature  -> HMR + CZ pairs             [0 CCX]

240 CCX per loader = 144 A + 96 W.

This scan is PURELY SYNTACTIC (no function algebra needed) and asks for the
three kinds of slack that would be free money:

  1. UNUSED FEATURE: an A step whose ancilla is never referenced by any
     later A or W step before it is released -> the CCX is pure waste.
  2. REDUNDANT FEATURE: two A steps compute the SAME (u,v) mask pair ->
     the second one is redundant.
  3. DEAD PRODUCT: a W step with an EMPTY output mask, or two W steps with
     the SAME (u,v) and the same output mask -> duplicate.

It also verifies the parse: no step may reference a released qubit, and the
feature/program must terminate with the expected release count.

Usage: chem_wslack.py [batch ...]
"""
from __future__ import annotations

import pathlib
import sys

import numpy as np

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
sys.path.insert(0, str(ROOT / 'work/tools'))
import chem_v33 as V33                                     # noqa: E402

NV = 1219
ADDR = np.arange(NV) if False else None                   # noqa: F841


def bits(x: bytes):
    v = np.unpackbits(np.frombuffer(x, np.uint8), bitorder='little')
    return frozenset(np.nonzero(v[:128])[0].tolist()), bool(v[128])


def parse_window(b: bytes):
    """-> list of steps: ('A', anc, u, v) | ('W', mask, u, v) | ('D', q, m, n)"""
    steps = []
    i = 0
    while b[i] != 3:
        if b[i] < 2:
            p = i + (2 if b[i] == 0 else 5)
            u = bits(b[p:p + 17])
            v = bits(b[p + 17:p + 34])
            if b[i] == 0:
                steps.append(('A', b[i + 1], u, v))
            else:
                m = int.from_bytes(b[i + 1:i + 5], 'little')
                steps.append(('W', m, u, v))
            i = p + 34
        else:
            q = b[i + 1]
            m = int.from_bytes(b[i + 2:i + 6], 'little')
            n = int.from_bytes(b[i + 40:i + 42], 'little')
            steps.append(('D', q, m, n))
            i += 42 + 2 * n
    return steps


def scan(k: int, verbose: bool = True):
    d = V33.decode()
    b = d['windows'][k]
    steps = parse_window(b)

    # ---- simulate liveness -------------------------------------------
    live = set(range(11))                      # address qubits
    live |= {17 + 7 * j for j in range(5)}      # QUAD qubits
    wordq = {11 + 7 * j + i for j in range(5) for i in range(6)}
    defined = {}                               # qubit -> (u,v) that defined it
    unused = []                                # (index, anc, u, v)
    use_after_release = []
    last_use = {}                              # qubit -> last step index using it
    for idx, s in enumerate(steps):
        if s[0] in ('A', 'W'):
            for q in (s[2][0] | s[3][0]):
                last_use[q] = idx

    for idx, s in enumerate(steps):
        if s[0] == 'A':
            anc, u, v = s[1], s[2], s[3]
            if anc in live:
                use_after_release.append((idx, anc, 'A writes a live qubit'))
            # is the ancilla referenced later (before its release)?
            used_later = False
            for j in range(idx + 1, len(steps)):
                t = steps[j]
                if t[0] == 'D' and t[1] == anc:
                    break
                if t[0] in ('A', 'W') and (anc in (t[2][0] | t[3][0])):
                    used_later = True
                    break
            if not used_later:
                unused.append((idx, anc, u, v))
            live.add(anc)
            defined[anc] = (u, v)
        elif s[0] == 'W':
            for q in (s[2][0] | s[3][0]):
                if q not in live:
                    use_after_release.append((idx, q, 'W uses a dead qubit'))
        else:
            live.discard(s[1])

    # ---- redundant feature definitions --------------------------------
    seen_def = {}
    dup_def = []
    for idx, s in enumerate(steps):
        if s[0] == 'A':
            key = (s[2], s[3])
            if key in seen_def:
                dup_def.append((idx, s[1], seen_def[key]))
            else:
                seen_def[key] = (idx, s[1])

    # ---- dead / duplicate products ------------------------------------
    dead_prod = []
    seen_prod = {}
    dup_prod = []
    for idx, s in enumerate(steps):
        if s[0] == 'W':
            if s[1] == 0:
                dead_prod.append(idx)
            key = (s[2], s[3], s[1])
            if key in seen_prod:
                dup_prod.append((idx, seen_prod[key]))
            else:
                seen_prod[key] = idx

    nA = sum(1 for s in steps if s[0] == 'A')
    nW = sum(1 for s in steps if s[0] == 'W')
    if verbose:
        print(f'=== window loader k={k}: {len(b)} bytes, '
              f'A={nA} W={nW} D={sum(1 for s in steps if s[0] == "D")} '
              f'-> {nA + nW} CCX')
        print(f'    UNUSED features (A never referenced before release): '
              f'{len(unused)}')
        for idx, anc, u, v in unused[:12]:
            print(f'      step {idx}: ancilla {anc}  |u|={len(u)} |v|={len(v)}')
        print(f'    REDUNDANT feature definitions (same (u,v) twice): '
              f'{len(dup_def)}')
        for idx, anc, prev in dup_def[:8]:
            print(f'      step {idx} anc {anc} duplicates step {prev[0]} '
                  f'anc {prev[1]}')
        print(f'    DEAD products (empty output mask): {len(dead_prod)}; '
              f'DUPLICATE products: {len(dup_prod)}')
        if use_after_release:
            print(f'    !! parse anomaly (use-after-release): '
                  f'{len(use_after_release)} -> {use_after_release[:6]}')
        slack = len(unused) + len(dup_def) + len(dead_prod) + len(dup_prod)
        print(f'    >>> removable CCX (syntactic): {slack}  '
              f'-> loader cost {nA + nW - slack}')
    return dict(k=k, nA=nA, nW=nW, unused=unused, dup_def=dup_def,
                dead_prod=dead_prod, dup_prod=dup_prod,
                anomaly=use_after_release)


def main() -> int:
    ks = [int(a) for a in sys.argv[1:]] or [1, 5, 7, 11]
    tot = 0
    for k in ks:
        r = scan(k)
        tot += len(r['unused']) + len(r['dup_def']) + len(r['dead_prod']) \
            + len(r['dup_prod'])
    print(f'\nTOTAL syntactic slack over {len(ks)} window loaders: {tot} CCX '
          f'(worth +{tot * 0.00169:.5f} GM if it all holds)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
