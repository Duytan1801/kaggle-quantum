#!/usr/bin/env python3
"""chem_p_probe.py -- why is annihilator(F basis + pair residuals) 99-dim?

Usage: chem_p_probe.py <tree-dir> <feature-batch>
"""
from __future__ import annotations

import pathlib
import sys

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
sys.path.insert(0, str(ROOT / 'work/toolchain/kickmix'))
sys.path.insert(0, str(ROOT / 'work/tools'))
import chem_extract as CE                                  # noqa: E402
from chem_zmatch import annihilator, feature_space          # noqa: E402
from chem_rank3 import add_to, rref, reduce_v, gf2_rank, NV  # noqa: E402


def main() -> int:
    tree = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / 'work/trees/v153/dfthcsos')
    fk = int(sys.argv[2]) if len(sys.argv) > 2 else 2
    states = CE.chain_states(tree / 'submission.npz')
    feats, _ = feature_space(tree, fk, states)
    Fp = {}
    for f in feats:
        add_to(Fp, f)
    rref(Fp)
    basis = list(Fp.values())
    res = [reduce_v(Fp, basis[a] & basis[b])
           for a in range(len(basis)) for b in range(a, len(basis))]
    rows = list(Fp.values()) + res
    print(f'|F| = {len(Fp)}, |res| = {len(res)}, rank(res) = {gf2_rank(res)}')
    print(f'rank(F u res) = {gf2_rank(rows)}   (want 1217)')
    print(f'dim annihilator(F u res) = {len(annihilator(rows))}  (want 2)')
    print(f'rank(F) = {gf2_rank(list(Fp.values()))}')
    print(f'rank(F u res) - rank(F) = {gf2_rank(rows) - gf2_rank(list(Fp.values()))}')
    # is F contained in span(res)?
    print(f'rank(res u F) vs rank(res): {gf2_rank(rows)} vs {gf2_rank(res)}')
    # sanity: a residual must be orthogonal to the annihilator of F u res
    ann = annihilator(rows)
    bad = sum(1 for r in res if any(bin(r & z).count('1') & 1 for z in ann))
    print(f'residuals NOT orthogonal to the computed annihilator: {bad}/{len(res)}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
