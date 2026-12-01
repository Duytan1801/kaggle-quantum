#!/usr/bin/env python3
"""chem_loader_rank_profile.py — the rank profile of the loader family.

For one batch k this measures, exactly:

  * the 30 target deltas as 77x16 (bank x low) matrices;
  * the residual space W = their classes mod F (the feature span);
  * for every residual: its GF(2) matrix rank and the rank of its
    "interaction part" (after the bank-only / low-only directions are removed);
  * for every product of the PUBLIC plan: the GF(2) matrix rank of the
    function it computes (u AND v);
  * the incidence count (how many products each output actually uses).

Why it matters: a product's class is a sum of at most ~5 rank-1 interaction
matrices, so a product can cancel at most ~5 of the residual's rank units.
If a residual's rank is r, an output needs at least ceil(r / 5) products; if
the public plan uses many more than that, the excess is the price of SHARING
(same product serving many outputs), and the minimum plan is a trade-off
between "rank absorbed per product" and "how many outputs a product serves".
"""
from __future__ import annotations

import argparse
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))

import chem_loader_plan as CLP                     # noqa: E402
from chem_loader_algebra import features_of, OUTS, NV  # noqa: E402

ADDR = np.arange(NV)
BANK, LOW = ADDR >> 4, ADDR & 15


def gf2_rank(mat):
    """GF(2) rank of a boolean matrix."""
    m = np.array(mat, dtype=np.uint8).copy()
    rows, cols = m.shape
    r = 0
    for c in range(cols):
        piv = None
        for i in range(r, rows):
            if m[i, c]:
                piv = i
                break
        if piv is None:
            continue
        m[[r, piv]] = m[[piv, r]]
        for i in range(rows):
            if i != r and m[i, c]:
                m[i] ^= m[r]
        r += 1
        if r == rows:
            break
    return r


NBANK = (NV + 15) // 16          # 77 banks of 16 addresses (the last has 3)


def to_matrix(bitvec):
    """1219 address bits -> 77 x 16 (bank x low) matrix, zero-padded."""
    a = np.unpackbits(np.frombuffer(bitvec.to_bytes((NV + 7) // 8, 'little'),
                                    dtype=np.uint8), bitorder='little')[:NV]
    pad = NBANK * 16 - NV
    if pad:
        a = np.concatenate([a, np.zeros(pad, dtype=a.dtype)])
    return a.reshape(NBANK, 16)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--notebook', type=pathlib.Path,
                    default=pathlib.Path('work/gens/goodpjw2008_chem_v42_2026-11-30/'
                                          'qcc-shorter-chemistry-loaders-lb-33-32786.ipynb'))
    ap.add_argument('--tree', type=pathlib.Path, required=True)
    ap.add_argument('--batch', type=int, default=8)
    args = ap.parse_args()

    ns = CLP.load_compiler(args.notebook.resolve())
    P = ns['LOADER'][args.batch]
    tree = args.tree.resolve()
    W = np.asarray(np.load(tree / 'submission.npz')['angle_words'])

    F = features_of(P)

    def wt(k):
        return np.stack([((W[:, 5 * k + j] >> i) & 1).astype(bool)
                         for j in range(5) for i in range(7)])

    cur, prev = wt(args.batch), wt(args.batch - 1)
    deltas = [int.from_bytes(np.packbits(cur[o] ^ prev[o], bitorder='little').tobytes(),
                                'little') for o in OUTS]

    # F basis with coordinates
    rows = []
    for i, f in enumerate(F):
        v, c = f, 1 << i
        for (pb, pv, pc) in rows:
            if (v >> pb) & 1:
                v ^= pv
                c ^= pc
        if v:
            rows.append((v.bit_length() - 1, v, c))
            rows.sort(key=lambda r: -r[0])

    def reduce_f(x):
        v, c = x, 0
        for (pb, pv, pc) in rows:
            if (v >> pb) & 1:
                v ^= pv
                c ^= pc
        return v, c

    res = [reduce_f(d)[0] for d in deltas]
    tgt_ranks = [gf2_rank(to_matrix(d)) for d in deltas]
    res_ranks = [gf2_rank(to_matrix(r)) for r in res]

    # the public plan's products: rank of the computed function
    prods = []
    for u, v in zip(P['U'], P['V']):
        fu = fv = 0
        for i in np.nonzero(np.asarray(u))[0]:
            fu ^= F[i]
        for i in np.nonzero(np.asarray(v))[0]:
            fv ^= F[i]
        prods.append(fu & fv)
    prod_ranks = [gf2_rank(to_matrix(p)) for p in prods]
    masks = [int(np.asarray(P['M'][j]).sum()) for j in range(len(prods))]
    per_out = [sum(1 for j in range(len(prods)) if np.asarray(P['M'][j])[i]) for i in range(30)]

    print(f'=== batch {args.batch} ===')
    print(f'target matrix rank      : mean {np.mean(tgt_ranks):.2f}  min {min(tgt_ranks)}  max {max(tgt_ranks)}')
    print(f'residual (mod F) rank    : mean {np.mean(res_ranks):.2f}  min {min(res_ranks)}  max {max(res_ranks)}')
    print(f'product function rank    : mean {np.mean(prod_ranks):.2f}  min {min(prod_ranks)}  max {max(prod_ranks)}')
    print(f'public plan: {len(prods)} products, mask weight mean {np.mean(masks):.1f}, '
          f'products per output mean {np.mean(per_out):.1f}')
    print(f'rank units to absorb: sum(residual ranks) = {sum(res_ranks)}; '
          f'absorbed by one product-incidence ~ {np.mean(prod_ranks):.2f} '
          f'=> lower bound per output ~ {np.mean([r / max(1, p) for r, p in zip(res_ranks, prod_ranks)]):.1f}')
    print(f'total incidences used    : {sum(per_out)}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
