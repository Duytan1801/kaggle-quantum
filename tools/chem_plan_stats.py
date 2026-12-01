#!/usr/bin/env python3
"""chem_plan_stats.py — decode goodpjw2008's published loader PLANS and report
their exact structure, plus the free savings that a plan-level audit can find.

The plan for loader k is a dict with
    ands   : 68/66 rows; row[:3] = generator indices for u, row[3:] for v
             (each row is an AND of two bank-generator functions)
    cols   : the two "low equality" columns used by the mixed caches
    B      : the bank functions behind the mixed caches
    early  : number of products emitted before the e1/e3 ancilla swap
    U,V    : per-product feature masks (indices into the feature space)
    M      : per-product output mask (which output bits receive the product)
    R      : per-output readout row (GF(2) combination of feature wires)

Cost of the emitted loader = (#cached ANDs) + (#products) Toffolis.

This tool answers, per loader:
  * how many products, how many output bits each product serves;
  * how many products are *duplicates* (same U,V) -> a free merge (one Toffoli
    saved each) if the masks can be unioned;
  * how many products are *affine* (U or V empty / constant) -> such a product
    is a linear term, i.e. it could be folded into the readout R for free;
  * whether a product's (U,V) pair differs from another's by a *feature swap*
    (u,v) vs (v,u) -> also mergeable;
  * the rank of the product set (GF(2) span of the U rows and V rows);
  * the "bilateral" structure: which features are used at all (unused cached
    ANDs are pure cost).
"""
from __future__ import annotations

import argparse
import collections
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from chem_loader_plan import load_compiler  # noqa: E402

import numpy as np  # noqa: E402


def gf2_rank(rows):
    """Rank over GF(2) of a list of int bitmasks."""
    basis = []
    for r in rows:
        for b in basis:
            r = min(r, r ^ b)
        if r:
            basis.append(r)
            basis.sort(reverse=True)
    return len(basis)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--notebook', type=pathlib.Path, required=True)
    ap.add_argument('--json-out', type=pathlib.Path, default=None)
    args = ap.parse_args()
    ns = load_compiler(args.notebook.resolve())
    KS = {k: v for k, v, *_ in ns['KS']}
    LOADER = ns['LOADER']
    print(f'KS table: {ns["KS"]}')
    print(f'BS table: {ns["BS"]}')
    print()

    report = {}
    for k in sorted(KS):
        P = LOADER.get(k)
        if P is None:
            print(f'loader {k}: plan missing')
            continue
        nb, nmix = (66, 9) if P['early'] > 0 else (68, 8)
        ncache = nb + 6 + nmix
        U = [np.asarray(x, dtype=object) for x in P['U']]
        V = [np.asarray(x, dtype=object) for x in P['V']]
        M = P['M']
        nprod = len(U)
        # masks over 30 output bits
        outs = [i for i in range(30) if M[i] is not None] if False else None
        mvals = [int.from_bytes(bytes(m), 'little') if not isinstance(m, int) else int(m)
                 for m in M]
        # duplicates / swaps
        seen = collections.defaultdict(list)
        for i, (u, v) in enumerate(zip(U, V)):
            key = tuple(sorted([tuple(np.nonzero(u)[0].tolist()),
                                tuple(np.nonzero(v)[0].tolist())]))
            seen[key].append(i)
        dup_groups = {k: v for k, v in seen.items() if len(v) > 1}
        # how many outputs each product serves
        served = [bin(m).count('1') for m in mvals]
        # feature usage: which feature indices appear in any U or V
        used = set()
        for u, v in zip(U, V):
            used |= set(np.nonzero(u)[0].tolist())
            used |= set(np.nonzero(v)[0].tolist())
        # affine products: one side empty
        affine = sum(1 for u, v in zip(U, V)
                     if len(np.nonzero(u)[0]) == 0 or len(np.nonzero(v)[0]) == 0)
        # rows of R: 30 output readouts, each a feature mask
        R = P['R']
        rused = set()
        for row in R:
            rused |= set(np.nonzero(np.asarray(row, dtype=object))[0].tolist())
        # distinct rows of R
        rdistinct = len({tuple(np.nonzero(np.asarray(r, dtype=object))[0].tolist())
                          for r in R})
        row = dict(loader=k, products=nprod, caches=ncache,
                   total=nprod + ncache, early=P['early'], mixed=nmix,
                   duplicate_product_groups=len(dup_groups),
                   duplicate_products=sum(len(v) for v in dup_groups.values()),
                   affine_products=affine,
                   outputs_served_hist=dict(collections.Counter(served)),
                   distinct_product_pairs=len(seen),
                   features_used_in_products=len(used),
                   distinct_readouts=rdistinct,
                   readout_features=len(rused))
        report[k] = row
        print(f'loader {k:>2}: products={nprod:>4} caches={ncache:>3} '
              f'total={nprod + ncache:>4} early={P["early"]:>2} mixed={nmix} '
              f'distinct(U,V)={len(seen):>4} dup_groups={len(dup_groups):>3} '
              f'affine_prod={affine:>3} distinct_R={rdistinct:>3} '
              f'feat_in_prod={len(used):>3} feat_in_R={len(rused):>3}')
        print(f'          outputs served per product: {sorted(collections.Counter(served).items())}')
        if dup_groups:
            for kk, vv in list(dup_groups.items())[:6]:
                print(f'          DUP {kk} -> products {vv}')

    tot_p = sum(r['products'] for r in report.values())
    tot_c = sum(r['caches'] for r in report.values())
    tot_dup = sum(r['duplicate_products'] for r in report.values())
    tot_aff = sum(r['affine_products'] for r in report.values())
    print(f'\nSTATIC-PLAN LOADERS: products={tot_p} caches={tot_c} '
          f'total={tot_p + tot_c} duplicate_products={tot_dup} affine_products={tot_aff}')
    if args.json_out:
        args.json_out.write_text(json.dumps(report, indent=1) + '\n')
        print(f'wrote {args.json_out}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
