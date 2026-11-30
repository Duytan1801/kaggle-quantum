#!/usr/bin/env python3
"""chem_rank2_probe.py -- diagnose why chem_rank2.py fails its own calibration.

Checks, on the frontier tree:
  1. dim F (feature span) and dim(V/F).
  2. dim of the image of phi (pairwise ANDs) modulo F, and the TRUE kernel
     dimension  (#pairs - rank).
  3. Whether the loader's word-register functions lie in F (the suspected
     modelling gap: a product whose control is a word qubit is NOT in F x F).

Usage: chem_rank2_probe.py <tree-dir> <feature-batch>
"""
from __future__ import annotations

import pathlib
import sys

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
sys.path.insert(0, str(ROOT / 'work/toolchain/kickmix'))
sys.path.insert(0, str(ROOT / 'work/tools'))
import chem_extract as CE                                  # noqa: E402
from chem_zmatch import feature_space                      # noqa: E402

NV = 1219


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


def gf2_rank(rows):
    piv = {}
    r = 0
    for v in rows:
        v = int(v)
        while v:
            b = v.bit_length() - 1
            row = piv.get(b)
            if row is None:
                piv[b] = v
                r += 1
                break
            v ^= row
    return r


def main() -> int:
    tree = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / 'work/trees/v153/dfthcsos')
    fk = int(sys.argv[2]) if len(sys.argv) > 2 else 2
    states = CE.chain_states(tree / 'submission.npz')
    feats, nand = feature_space(tree, fk, states)
    Fp = {}
    for f in feats:
        add_to(Fp, f)
    basis = list(Fp.values())
    m = len(basis)
    print(f'[feature batch {fk}] {nand} ANDs, |F| = {m}, dim(V/F) = {NV - m}')

    bad = sum(1 for f in basis if reduce_v(Fp, f) != 0)
    print(f'[reduce_v] basis vectors not annihilated: {bad}/{m}')
    pivmask = 0
    for b in Fp:
        pivmask |= 1 << b
    pairs = [(a, b, basis[a] & basis[b]) for a in range(m) for b in range(a, m)]
    res = [reduce_v(Fp, p) for a, b, p in pairs]
    leaked = sum(1 for r in res if r & pivmask)
    print(f'[reduce_v] pair residuals still carrying an F pivot bit: {leaked}/{len(res)}')

    print(f'[phi] INDEPENDENT GF(2) rank of pair residuals = {gf2_rank(res)}  '
          f'(dim(V/F) = {NV - m})')

    piv_val = {}
    for a, b, p in pairs:
        v = reduce_v(Fp, p)
        while v:
            lb = v.bit_length() - 1
            row = piv_val.get(lb)
            if row is None:
                piv_val[lb] = v
                break
            v ^= row
    print(f'[phi] chem_rank2 piv_val count = {len(piv_val)}; '
          f'TRUE kernel dim = {len(pairs) - gf2_rank(res)}')

    Rpiv = {}
    for a, b, p in pairs:
        add_to(Rpiv, p)
    print(f'[raw product span] dim = {len(Rpiv)}  '
          f'(RESEARCH_STATE says dim P = 1217, codim 2)')

    for k in (fk, fk + 1):
        outside = 0
        for fn in states[k][:5]:
            r = reduce_v(Fp, int(fn))
            if r:
                outside += 1
        print(f'  word fns of batch {k}: {outside}/5 NOT in F')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
