#!/usr/bin/env python3
"""build_chem_refit_input.py -- export the inputs for the Kaggle lambda_eff refit kernel.

The kernel searches the 414 one-body coefficients `z_c = W_c + sum_b w_b` of
the chemistry factorisation.  The word table (and therefore the 15 loader
circuits) must NOT change, so the kernel only needs:

  * the decoded u vectors (from the word table + Givens tree),
  * h1_thc, S, beta_1, ecore, electrons, energy_upper (the reference data),
  * the factorisation coefficients w and W.

Everything is tiny (a few MB), so the kernel input is a single dataset.
`tei` (the 76^4 two-body tensor) is NOT needed for the z-space search: the
two-body residual does not depend on z at all.

Usage:
  build_chem_refit_input.py <tree-dir> <out-dir>
"""
from __future__ import annotations

import pathlib
import sys

import numpy as np

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
sys.path.insert(0, str(ROOT / 'work/toolchain/verifiers'))
sys.path.insert(0, str(ROOT / 'work/toolchain/verifiers/dfthcsos'))
sys.path.insert(0, str(ROOT / 'work/toolchain/kickmix'))

import dfthcsos.verify as V                              # noqa: E402
from dfthcsos.scoreinfra import dfthc_math as DM         # noqa: E402


def main() -> int:
    tree = pathlib.Path(sys.argv[1])
    out = pathlib.Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    inp = V.load_inputs(tree / 'submission.npz')
    with np.load(tree / 'submission.npz') as z:
        words = np.asarray(z['angle_words'])
        edges = np.asarray(z['tree_edges'])
    # the brot of the loader family (the word-register width)
    from dfthcsos.scoreinfra import circuits as C
    brot = int(C.register_layout(V.load_circuits(tree, format='auto')).brot)
    w = np.asarray(inp.w, dtype=np.float64)
    oei = np.asarray(inp.ref['oei'], dtype=np.float64)
    tei = np.asarray(inp.ref['tei'], dtype=np.float64)
    h1_thc = oei - 0.5 * np.einsum('prrq->pq', tei)
    u_all = DM.reconstruct_u_vectors(words / (1 << (brot - 1)), edges)
    ref = dict(
        words=words, edges=edges, brot=np.int64(brot),
        h1_thc=h1_thc, S=np.asarray(inp.S, dtype=np.float64),
        beta_1=np.float64(inp.beta_1),
        ecore=np.float64(inp.ref['ecore']),
        electrons=np.int64(inp.ref['electrons']),
        energy_upper=np.float64(inp.energy_upper),
        w=w, W=np.asarray(inp.W, dtype=np.float64),
    )
    np.savez(out / 'ref.npz', **ref)
    import shutil
    shutil.copy(tree / 'submission.npz', out / 'submission.npz')
    print(f'brot {brot}  w {w.shape}  h1_thc {h1_thc.shape}')
    for f in sorted(out.iterdir()):
        print(f'  {f.name}: {f.stat().st_size / 1e6:.2f} MB')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
