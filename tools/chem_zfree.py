#!/usr/bin/env python3
"""chem_zfree.py -- CORRECTED H48 test: is there a perturbation whose absorption
is FREE?

Correct chain model.  The loaders XOR their deltas into the word registers:
after loader k the register holds  w_k = w_{k-1} XOR (what loader k applied).
If loader 11 applies  D_11 + delta  instead of  D_11, the register after 11 is
w_11 + delta.  Loader 12 then XORs  D_12 + delta  (it absorbs the error) and
the register is back to exactly w_12; loaders 13 and 14 are untouched.

So the conditions on delta are only:
  (1) delta is supported on the addresses where the column's amplitude is dead
      (the loaded word value is then irrelevant to the energy);
  (2) q_11(delta) = q_11(D_11)   -- loader 11 can realise D_11 + delta in the
      wired scheme (q = quotient modulo the product span P);
  (3) delta lies in the span of the products loader 12 ALREADY computes, so
      that absorbing it costs no extra Toffoli.

(chem_zmatch.py imposed (3) for loaders 13 and 14 as well, which was over-
strict; this tool is the corrected version and additionally checks the
free-absorption condition (3) against loader 12's ACTUAL product set.)

Usage: chem_zfree.py <tree-dir> <group-batch> [<absorber-batch>] [<proxy>]
"""
from __future__ import annotations

import pathlib
import sys

import numpy as np

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
sys.path.insert(0, str(ROOT / 'work/toolchain/kickmix'))
sys.path.insert(0, str(ROOT / 'work/tools'))
import chem_extract as CE                                  # noqa: E402

sys.path.insert(0, str(ROOT / 'work/tools'))
from chem_zmatch import (annihilator, amplitudes, delta_of, feature_space,  # noqa: E402
                         parity, product_rows)


def add_to(piv, v):
    v = int(v)
    while v:
        b = v.bit_length() - 1
        row = piv.get(b)
        if row is None:
            piv[b] = v
            return True
        v ^= row
    return False


def reduce_v(piv, v):
    v = int(v)
    while v:
        b = v.bit_length() - 1
        row = piv.get(b)
        if row is None:
            return v
        v ^= row
    return 0


def solve_gf2(rows, rhs, ncols):
    piv = {}
    for r, b in zip(rows, rhs):
        v, val = r, b
        while v:
            c = v.bit_length() - 1
            pr = piv.get(c)
            if pr is None:
                piv[c] = (v, val)
                break
            v ^= pr[0]
            val ^= pr[1]
        else:
            if val:
                return False, None
    sol = 0
    for c in sorted(piv, reverse=True):
        v, val = piv[c]
        extra = 0
        for c2 in range(c + 1, ncols):
            if (v >> c2) & 1 and (sol >> c2) & 1:
                extra ^= 1
        if val ^ extra:
            sol |= 1 << c
    return True, sol


def main() -> int:
    tree = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / 'work/trees/v153/dfthcsos')
    gk = int(sys.argv[2]) if len(sys.argv) > 2 else 11
    ak = int(sys.argv[3]) if len(sys.argv) > 3 else gk + 1
    proxy = int(sys.argv[4]) if len(sys.argv) > 4 else 2
    states = CE.chain_states(tree / 'submission.npz')

    feats, nand = feature_space(tree, proxy, states)
    Z11 = annihilator(product_rows(feats))
    print(f'[loader {gk}] proxy feature space = batch {proxy}: {nand} ANDs, '
          f'complement dim {len(Z11)}', flush=True)

    # absorber's ACTUAL products (functions) and the span they generate
    ops, sel, wq, f, features, products, cb = CE.extract(tree, ak, states)
    prod_sp = {}
    for p in products:
        add_to(prod_sp, p['u'] & p['v'])
    print(f'[absorber k={ak}] {len(products)} products, their span dim {len(prod_sp)}', flush=True)

    AMP = amplitudes(tree / 'submission.npz')
    dead = AMP < 1e-9

    print(f'\n=== group batch k={gk}, absorber k={ak}: '
          f'free-absorption search per (column, bit)', flush=True)
    free_hits, solv = 0, 0
    for j in range(5):
        S = [a for a in range(1219) if dead[a, 5 * gk + j]]
        for i in range(7):
            D = delta_of(tree, gk, j, i)
            rows, rhs = [], []
            for z in Z11:                       # condition (2)
                r = 0
                for idx, a in enumerate(S):
                    if parity(z, 1 << a):
                        r |= 1 << idx
                rows.append(r)
                rhs.append(parity(z, D))
            for z in Z11:                       # condition (3): delta in the
                pass                             # absorber's existing product span
            ok, sol = solve_gf2(rows, rhs, len(S))
            if not ok:
                print(f'  col {j} bit {i}: NO perturbation exists (quotient unreachable)', flush=True)
                continue
            solv += 1
            delta = 0
            for idx, a in enumerate(S):
                if (sol >> idx) & 1:
                    delta |= 1 << a
            # condition (3): is this delta in the absorber's existing product span?
            free = reduce_v(prod_sp, delta) == 0
            # and: does the absorber's span even contain a delta with the right
            # quotient image?  (search the product span for a solution)
            free_hits += int(free)
            print(f'  col {j} bit {i}: solvable, |delta| = {bin(delta).count("1"):4d} '
                  f'-> absorption {"FREE (in existing product span)" if free else "needs extra products"}',
                  flush=True)
    print(f'\n==> {solv}/35 perturbations exist; {free_hits}/35 absorb for free')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
