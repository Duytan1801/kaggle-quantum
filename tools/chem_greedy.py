#!/usr/bin/env python3
"""chem_greedy.py -- sparse product decomposition of a batch's targets.

Given a feature bank (a solved batch's plan), the candidate products are all
pairs (f_a, f_b) of the 99 features; a loader for a batch exists iff each
target residual  red(f_i)  is a sum of candidate reduced forms, and the cost
is the number of candidate products used.

This tool measures the SPARSITY of that decomposition with a greedy:

  * the candidates are kept as a packed (n_cand, 20) uint64 matrix so the
    whole candidate set can be reduced against the growing selection with a
    handful of numpy calls per step,
  * at each step the candidate with the largest overlap with the residual is
    selected (classic max-Hamming-weight greedy over GF(2)),
  * the run reports the per-output product count.

Calibration: batch 12's SOLVED plan needs 127 products for 30 outputs
(~55 products per output in its masks), so a greedy that reports far fewer
per output means the plan scheme has room; far more means it does not.

Usage: chem_greedy.py <target-batch> [donor-batch ...]
"""
from __future__ import annotations

import pathlib
import sys
import time

import numpy as np

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
sys.path.insert(0, str(ROOT / 'work/tools'))
import chem_v33 as V33                                     # noqa: E402
import chem_solve as CS                                    # noqa: E402

W = 20            # 1219 bits -> 20 uint64 words
BITS = 1219


def pack(v: int) -> np.ndarray:
    a = np.zeros(W, dtype=np.uint64)
    for i in range(W):
        a[i] = (v >> (64 * i)) & 0xFFFFFFFFFFFFFFFF
    return a


def unpack(a: np.ndarray) -> int:
    v = 0
    for i in range(W):
        v |= int(a[i]) << (64 * i)
    return v


class Reducer:
    """reduce a set of packed vectors against a growing pivot basis"""

    def __init__(self, mat: np.ndarray):
        self.C = mat.copy()
        self.rows = []          # (word, bit, row_vector)

    def add_row(self, vec: np.ndarray):
        v = unpack(vec)
        b = v.bit_length() - 1
        row = vec.copy()
        # clear any existing pivot bits (decreasing)
        for (pw, pb, rv) in sorted(self.rows, key=lambda t: -t[0] * 64 - t[1]):
            if (int(row[pw]) >> pb) & 1:
                row ^= rv
        v2 = unpack(row)
        if v2 == 0:
            return False
        b2 = v2.bit_length() - 1
        self.rows.append((b2 // 64, b2 % 64, row))
        self.rows.sort(key=lambda t: -(t[0] * 64 + t[1]))
        return True

    def apply(self):
        for (pw, pb, rv) in self.rows:
            m = ((self.C[:, pw] >> np.uint64(pb)) & np.uint64(1)).astype(bool)
            if m.any():
                self.C[m] ^= rv

    def apply_one(self, vec: np.ndarray) -> np.ndarray:
        out = vec.copy()
        for (pw, pb, rv) in self.rows:
            if (int(out[pw]) >> pb) & 1:
                out ^= rv
        return out


def main() -> int:
    tks = [int(a) for a in sys.argv[1].split(',')] if len(sys.argv) > 1 else [11]
    donors = [int(a) for a in sys.argv[2].split(',')] if len(sys.argv) > 2 else [12]
    npz = str(ROOT / 'work/trees/v153/dfthcsos/submission.npz')
    d = V33.decode()
    plans = d['plans']
    for k in tks:
        tg = CS.deltas(npz, k)
        for b in donors:
            p = plans[b]
            feats = CS.build_features(p)
            V = CS.Span(feats)
            t0 = time.time()
            cand = []
            for a in range(len(feats)):
                for c in range(a, len(feats)):
                    g = feats[a] & feats[c]
                    if g == 0:
                        continue
                    rg = V.reduce(g)
                    if rg == 0:
                        continue
                    cand.append((a, c, rg))
            mat = np.array([pack(r) for (_, _, r) in cand], dtype=np.uint64)
            print(f'=== target k={k}, donor bank k={b}: {len(cand)} candidates '
                  f'({time.time() - t0:.1f}s)')
            counts = []
            total_used = 0
            for i, t in enumerate(tg):
                r = V.reduce(t)
                if r == 0:
                    counts.append(0)
                    continue
                R = Reducer(mat)
                chosen = []
                tgt = pack(r)
                while len(chosen) < 250:
                    R.apply()
                    rv = R.apply_one(tgt)
                    if not rv.any():
                        break
                    w = np.bitwise_count(R.C & rv[None, :]).sum(axis=1)
                    j = int(np.argmax(w))
                    if w[j] == 0:
                        break
                    R.add_row(R.C[j])
                    chosen.append(j)
                rem = R.apply_one(tgt)
                counts.append(len(chosen))
                total_used += len(chosen)
                print(f'   output {i:2d}: {len(chosen)} products '
                      f'({"DONE" if not rem.any() else "RESIDUAL LEFT"})')
            good = [c for c in counts if c >= 0]
            print(f'   TOTAL greedy products (no sharing): {total_used} '
                  f'(mean {np.mean(counts):.1f}/output)  [{time.time() - t0:.1f}s]')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
