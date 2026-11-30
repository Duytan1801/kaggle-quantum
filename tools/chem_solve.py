#!/usr/bin/env python3
"""chem_solve.py -- bilinear-rank solver for chemistry loader PLANS.

THE MODEL (derived from goodpjw2008's public emitter `build_loader`)

    output_i  =  R_i . F   XOR   SUM_{p : i in M_p} ( U_p . F ) AND ( V_p . F )

where F is the 99-slot static feature basis (1 + 11 address bits + 5 QUADs +
68 cached bank ANDs + 6 fixed low ANDs + 8 mixed), U_p/V_p are GF(2)
combinations of F and M_p is a 30-bit output mask.  One product = one CCX,
one cached feature = one CCX, so a loader costs

        82 + nP          (non-early layout)

A plan for a batch exists iff the TARGET deltas are representable.  Writing
`red(.)` for reduction modulo the feature span V, representability is

        red(f_i)  in  span{ red(U_p . F AND V_p . F) : p in M_i } .

so the cost question is a BILINEAR-RANK problem over the 9901 candidate
products (alpha, beta) in F x F.

This tool:
  * builds the feature basis of a given V33 plan,
  * builds the candidate product set with their reduced (mod V) forms,
  * VALIDATES the machinery on a solved batch (does the solved plan's own
    product set span the target residuals?),
  * runs a greedy per-output spanning and reports the resulting nP.

Usage:
    chem_solve.py --validate [batch ...]
    chem_solve.py --greedy   [batch ...]
"""
from __future__ import annotations

import argparse
import pathlib
import sys
import time

import numpy as np

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
sys.path.insert(0, str(ROOT / 'work/tools'))
import chem_v33 as V33                                     # noqa: E402

NV = 1219
ADDR = np.arange(NV)
BANK, LOW = ADDR >> 4, ADDR & 15
ALL = (1 << NV) - 1
QUADS = [(0, 1), (0, 2), (1, 2), (0, 3), (1, 3)]
LOW_ANDS = [((2,), 3), ((0, 1), 2), ((0, 1), 3), ((0, 2), 3), ((1, 2), 3), ((0, 1, 2), 3)]
OUTS = [o for o in range(35) if o % 7 != 6]


def fun(f) -> int:
    return int.from_bytes(np.packbits(np.asarray(f, bool), bitorder='little').tobytes(), 'little')


def bank_bit(i):
    return fun(np.array([(b >> i) & 1 for b in range(77)], bool)[BANK])


# --------------------------------------------------------------------- GF(2)
class Span:
    """GF(2) span with pivot rows; `reduce` returns the canonical remainder."""

    def __init__(self, rows=()):
        self.piv = {}
        for r in rows:
            self.add(r)

    def add(self, v: int) -> int:
        v = int(v)
        while v:
            b = v.bit_length() - 1
            row = self.piv.get(b)
            if row is None:
                self.piv[b] = v
                return v
            v ^= row
        return 0

    def reduce(self, v: int) -> int:
        """canonical remainder modulo the span (LINEAR projection).

        All pivot bits are cleared, highest first; the remaining (non-pivot)
        bits are the canonical complement representative.
        """
        v = int(v)
        for b in sorted(self.piv, reverse=True):
            if (v >> b) & 1:
                v ^= self.piv[b]
        return v

    def contains(self, v: int) -> bool:
        return self.reduce(v) == 0

    def __len__(self):
        return len(self.piv)


# ----------------------------------------------------------------- features
def build_features(p) -> list[int]:
    """the 99 static feature functions of a V33 plan (ints over 1219 points)"""
    feats = [ALL]
    for i in range(11):
        feats.append(fun((ADDR >> i) & 1))
    for x, y in QUADS:
        feats.append(fun((LOW >> x) & 1 & (LOW >> y)))
    gens = [bank_bit(i) for i in range(7)]
    for row in p['ands']:
        u = v = 0
        for i in row[:3]:
            if i != 255:
                u ^= gens[int(i)]
        for i in row[3:]:
            if i != 255:
                v ^= gens[int(i)]
        gens.append(u & v)
        feats.append(gens[-1])
    for s, t in LOW_ANDS:
        u = ALL
        for x in s:
            u &= fun((LOW >> x) & 1)
        feats.append(u & fun((LOW >> t) & 1))
    c1, c2 = p['cols']
    for g in range(8):
        col = c1 if g < 4 else c2
        bankmask = 0
        for b in range(77):
            if p['B'][g][b]:
                bankmask |= 1 << b
        # the bank mask lives in BANK space: expand it to the 1219 addresses
        bm = [bool((bankmask >> int(b)) & 1) for b in BANK]
        feats.append(fun(np.array(bm, bool) & (LOW == col)))
    return feats


def combo(feats, mask) -> int:
    v = 0
    for i in np.nonzero(mask)[0]:
        v ^= feats[int(i)]
    return v


# ------------------------------------------------------------------ targets
def deltas(npz_path, k):
    """-> list of 30 target functions (ints) for batch k (bit order OUTS)"""
    z = np.load(npz_path)
    W = np.asarray(z['angle_words'], dtype=np.int64)
    bits = []
    for j in range(5):
        for i in range(7):
            bits.append(((W[:, 5 * k + j] >> i) & 1).astype(bool))
    cur = bits
    prev = bits if k == 0 else None
    if k > 0:
        z2 = W
        pb = []
        for j in range(5):
            for i in range(7):
                pb.append(((z2[:, 5 * (k - 1) + j] >> i) & 1).astype(bool))
        cur = bits
        d = [a ^ b for a, b in zip(cur, pb)]
    else:
        d = cur
    return [fun(d[o]) for o in OUTS]


# --------------------------------------------------------------- candidates
def candidates(feats, span: Span, verbose=True):
    """all products (alpha,beta) -> reduced form.  Returns list of dicts."""
    nf = len(feats)
    out = []
    t0 = time.time()
    for a in range(nf):
        fa = feats[a]
        for b in range(a, nf):
            fb = feats[b]
            g = fa & fb
            if g == 0:
                continue
            c = span.reduce(g)
            if c == 0:
                continue
            out.append((a, b, c))
    if verbose:
        print(f'    candidates: {len(out)} non-trivial products '
              f'({time.time() - t0:.1f}s)')
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--validate', action='store_true')
    ap.add_argument('--greedy', action='store_true')
    ap.add_argument('--npz', default=str(ROOT / 'work/trees/v153/dfthcsos/submission.npz'))
    ap.add_argument('batches', nargs='*', type=int)
    args = ap.parse_args()
    ks = args.batches or sorted(V33.decode()['plans'])
    d = V33.decode()
    for k in ks:
        p = d['plans'][k]
        print(f'=== batch k={k}  (solved plan nP={len(p["U"])}, cols={p["cols"]})')
        feats = build_features(p)
        V = Span(feats)
        print(f'    feature span dim {len(V)} of 99 slots')
        tg = deltas(args.npz, k)
        red = [V.reduce(t) for t in tg]
        nz = sum(1 for r in red if r)
        print(f'    targets: {len(tg)}; residual (mod V) nonzero for {nz}; '
              f'target span dim {len(Span(red))}')
        cands = candidates(feats, V)
        # --- validate with the solved plan's own products (per-output masks)
        solved = []
        for u, v in zip(p['U'], p['V']):
            g = combo(feats, u) & combo(feats, v)
            solved.append(V.reduce(g))
        ok = 0
        for i, r in enumerate(red):
            sub = Span(solved[j] for j in range(len(solved)) if p['M'][j][i])
            if r == 0 or sub.contains(r):
                ok += 1
        S = Span(solved)
        print(f'    VALIDATION: solved plan\'s {len(solved)} products span '
              f'{ok}/{len(red)} target residuals (per-output masks); '
              f'product span dim {len(S)}')
        cspan = Span(c[2] for c in cands)
        okc = sum(1 for r in red if cspan.contains(r))
        print(f'    candidate set spans {okc}/{len(red)} target residuals; '
              f'candidate span dim {len(cspan)}')
        if args.greedy:
            # per-output greedy: repeatedly add the candidate that removes the
            # most bits of the residual (heuristic), then check the span
            counts = []
            for i, t in enumerate(red):
                if t == 0:
                    counts.append(0)
                    continue
                rem = t
                chosen = []
                loc = Span()
                while rem and len(chosen) < 60:
                    best = None
                    bestw = None
                    for (a, b, c) in cands:
                        cc = loc.reduce(c)
                        w = bin(cc & rem).count('1')
                        if bestw is None or w > bestw:
                            bestw, best = w, (a, b, cc)
                    if best is None or bestw == 0:
                        break
                    loc.add(best[2])
                    rem = loc.reduce(rem)
                    chosen.append(best)
                counts.append(len(chosen))
                if rem:
                    counts[-1] = -1
            good = [c for c in counts if c >= 0]
            print(f'    per-output greedy spanning: '
                  f'{[(c) for c in counts]}  '
                  f'(sum {sum(good)} for {len(good)} solved outputs)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
