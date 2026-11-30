#!/usr/bin/env python3
"""chem_words.py -- recover the authoritative angle words from the LOADER CIRCUITS.

The official verifier does NOT read the word table from `submission.npz`; it
simulates the `angle_k_*.kmb` family and reads the word registers back
(`recover_words_from_circuits`).  The npz's `angle_words` array is only a
convenience copy and CAN disagree with the circuits (V36 does).

Usage:
  chem_words.py <tree-dir> <out.npy>      # recover + cache
  chem_words.py --cmp <tree-dir>          # compare circuits vs npz angle_words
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
from dfthcsos.scoreinfra import circuits as C             # noqa: E402


def recover(tree: pathlib.Path, salt: str = ''):
    inputs = V.load_inputs(tree / 'submission.npz')
    edges = V.load_tree_edges(None, tree)
    family = V.load_circuits(tree, format='auto')
    digest = C.submission_sha256(
        family, inputs.factorization_file or inputs.params, edges)
    words, layout, toffoli = C.recover_words_from_circuits(
        family,
        num_vectors=inputs.num_vectors,
        num_angles=inputs.num_orbitals - 1,
        shots_per_address=C.SHOTS_PER_ADDRESS,
        seed=C.initial_seed(digest, salt),
    )
    return words, layout, toffoli, digest, inputs, edges


def main() -> int:
    args = sys.argv[1:]
    if args[0] == '--cmp':
        tree = pathlib.Path(args[1])
    else:
        tree = pathlib.Path(args[0])
    words, layout, toffoli, digest, inputs, edges = recover(tree)
    print(f'tree          : {tree}')
    print(f'brot          : {layout.brot}   batch_size {layout.batch_size}')
    print(f'toffoli       : {toffoli}')
    print(f'digest        : {digest[:16]}')
    print(f'words         : {words.shape} dtype {words.dtype} '
          f'max {words.max()} min {words.min()}')
    with np.load(tree / 'submission.npz') as z:
        npz_words = np.asarray(z['angle_words'])
    same = np.array_equal(words, npz_words)
    diff = int(np.count_nonzero(words != npz_words))
    print(f'npz angle_words: shape {npz_words.shape}  identical: {same}  '
          f'differing entries: {diff} / {words.size}')
    if not same:
        rows = np.where(np.any(words != npz_words, axis=1))[0]
        print(f'  rows that differ: {len(rows)} / {words.shape[0]}  '
              f'first: {rows[:12].tolist()}')
        for r in rows[:5]:
            a = npz_words[r]
            b = words[r]
            print(f'   row {r}: npz[:8] {a[:8].tolist()}  circ[:8] {b[:8].tolist()}')
    if args[0] == '--cmp':
        return 0
    out = pathlib.Path(args[1])
    np.save(out, words)
    print('wrote', out)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
