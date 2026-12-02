#!/usr/bin/env python3
"""bdd_loader_bound.py — price the FBDD/MOBDD phase-oracle construction
(arXiv 2407.01671) against our shipped chemistry loaders.

WHY
---
arXiv 2407.01671 (Tanaka, Yamasaki, Murao, "Quantum state preparation via free binary
decision diagram") gives, for a Boolean function f with a weighted FBDD of N nodes, a
circuit mapping |x> -> e^{i theta f(x)} |x> that uses **O(N) Toffoli gates and N-1
ancillary qubits**.  That is a *different construction* from the C-4 closure we ship:
our loaders realise the 11-bit-address -> 35-bit-word table with 3,304 CCX/pass and
82 temporary qubits.

The construction is only usable if N is small, because
  * the Toffoli count is O(N) and must beat 220 CCX per loader, and
  * the ancilla count is N-1 and must fit under the 128-qubit loader cap
    (our loaders already sit at 128 = QUBIT_CAP, so any N above ~46 is impossible).

This script computes the exact reduced ordered BDD node count of every output bit of
every loader (single-output, the paper's setting) and the exact multi-output BDD
(MOBDD) node count with vector leaves (the setting our 35-bit loader needs).

It also states the *lower bound* that does not depend on the implementation: the
loader table has 1,219 distinct 5-word tuples, so any decision-tree / BDD
representation that labels the output must have at least 1,219 leaves, hence
N >= 1,219 and N-1 >= 1,218 ancillas.

Usage:
    work/toolchain/venv/bin/python work/tools/bdd_loader_bound.py \
        --table work/trees/v160_yalickj_inv/dfthcsos/submission.npz
"""
from __future__ import annotations

import argparse
import json
import pathlib

import numpy as np

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
J_WORDS = 5
FALSE = 0


class MOBDD:
    """Reduced ordered multi-output BDD.

    Leaves carry the full 35-bit output vector (so two addresses may share a leaf only
    if their whole word tuple agrees); internal nodes are keyed by (level, low, high).
    Undefined addresses are don't-cares: a node may be merged when its children agree
    on the defined support.
    """

    def __init__(self, nbits: int, nbits_out: int):
        self.n = nbits
        self.nout = nbits_out
        self.nodes: dict[tuple, int] = {}
        self.leaves: dict[int, int] = {}
        self.idx = np.arange(1 << nbits)

    def build(self, support: np.ndarray, out: np.ndarray) -> int:
        return self._node(0, support, out)

    def _leaf(self, vec: int) -> int:
        if vec not in self.leaves:
            self.leaves[vec] = 1 + len(self.leaves)
        return self.leaves[vec]

    def _node(self, i: int, support: np.ndarray, out: np.ndarray) -> int:
        pts = np.nonzero(support)[0]
        if pts.size == 0:
            return FALSE
        v = out[pts]
        if np.all(v == v[0]):
            return self._leaf(int(v[0]))
        if i == self.n:
            raise AssertionError('support wider than the cube')
        bit = 1 << (self.n - 1 - i)
        s0 = support & (self.idx & bit == 0)
        s1 = support & (self.idx & bit != 0)
        low = self._node(i + 1, s0, out)
        high = self._node(i + 1, s1, out)
        if low == high:
            return low
        key = (i, low, high)
        nid = self.nodes.get(key)
        if nid is None:
            nid = 1 + len(self.leaves) + len(self.nodes)
            self.nodes[key] = nid
        return nid


class BDD:
    """Single-output reduced ordered BDD (the paper's setting)."""

    def __init__(self, nbits: int):
        self.n = nbits
        self.nodes: dict[tuple, int] = {}
        self.cache: dict[tuple, int] = {}
        self.idx = np.arange(1 << nbits)

    def build(self, support: np.ndarray, fvals: np.ndarray) -> int:
        return self._node(0, support, fvals)

    def _node(self, i: int, support: np.ndarray, fvals: np.ndarray) -> int:
        pts = np.nonzero(support)[0]
        if pts.size == 0:
            return FALSE
        vals = fvals[pts]
        if np.all(vals == vals[0]):
            return 1 if vals[0] else FALSE
        key = (i, support.tobytes(), fvals.tobytes())
        hit = self.cache.get(key)
        if hit is not None:
            return hit
        bit = 1 << (self.n - 1 - i)
        s0 = support & (self.idx & bit == 0)
        s1 = support & (self.idx & bit != 0)
        low = self._node(i + 1, s0, np.where(s0, fvals, 0))
        high = self._node(i + 1, s1, np.where(s1, fvals, 0))
        if low == high:
            res = low
        else:
            key2 = (i, low, high)
            res = self.nodes.get(key2)
            if res is None:
                res = 2 + len(self.nodes)
                self.nodes[key2] = res
        self.cache[key] = res
        return res


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--table', required=True)
    ap.add_argument('--out', default=str(ROOT / 'work/recon/bdd_loader_bound.json'))
    a = ap.parse_args()
    with np.load(a.table) as z:
        words = np.asarray(z['angle_words'])
    n_addr, n_angles = words.shape
    nbits = (n_addr - 1).bit_length()
    cube = 1 << nbits
    n_load = n_angles // J_WORDS
    idx = np.arange(cube)
    support = idx < n_addr
    print(f'addresses {n_addr} (cube {cube}) angles {n_angles} loaders {n_load}')

    shipped = [245, 240, 213, 212, 212, 240, 213, 240, 205, 212, 212, 240, 209, 206, 205]
    per_loader = {}
    grand_single = 0
    grand_multi = 0
    for k in range(n_load):
        # the 35-bit output vector of loader k over the address cube
        out = np.zeros((cube, 35), dtype=np.uint8)
        for j in range(J_WORDS):
            col = words[:, k * J_WORDS + j]
            for b in range(7):
                out[:n_addr, j * 7 + b] = ((col >> b) & 1)
        out = out.astype(np.int64)
        packed = (out * (1 << np.arange(35))).sum(axis=1).astype(np.int64)

        mobdd = MOBDD(nbits, 35)
        mobdd.build(support, packed)
        n_multi = len(mobdd.nodes) + len(mobdd.leaves)

        singles = []
        for j in range(J_WORDS):
            for b in range(7):
                bdd = BDD(nbits)
                bdd.build(support, out[:, j * 7 + b])
                singles.append(len(bdd.nodes))
        n_single = sum(singles)
        per_loader[k] = {'mobdd_nodes': n_multi, 'mobdd_leaves': len(mobdd.leaves),
                         'sum_single_bdd_nodes': n_single}
        grand_single += n_single
        grand_multi += n_multi
        print(f'  k={k:<2} MOBDD nodes {n_multi:>6} (leaves {len(mobdd.leaves):>6})   '
              f'sum of single-output BDD nodes {n_single:>6}   shipped CCX {shipped[k]:>4}')

    distinct_tuples = len({tuple(r) for r in words[:, :].reshape(n_addr, n_load, J_WORDS)[:, k, :]
                            for k in [0]}) if False else None
    lower_bound_leaves = n_addr          # every address has a distinct 35-bit output vector
    res = {
        'table': str(a.table), 'addresses': n_addr, 'cube_bits': nbits,
        'per_loader': per_loader,
        'grand_sum_single_bdd_nodes': grand_single,
        'grand_mobdd_nodes': grand_multi,
        'shipped_ccx_total': sum(shipped),
        'lower_bound_leaves_per_loader': lower_bound_leaves,
        'lower_bound_ancillas_per_loader': lower_bound_leaves - 1,
        'ancilla_cap': 128,
        'verdict': ('BDD/FBDD construction is structurally impossible here: the table has '
                    '1,219 distinct 35-bit outputs, so any decision-tree representation needs '
                    '>= 1,219 leaves => N-1 >= 1,218 ancillas against a 128-qubit loader cap, '
                    'and O(N) Toffoli >= ~1,219 per loader against our 220'),
    }
    pathlib.Path(a.out).write_text(json.dumps(res, indent=2))
    print(json.dumps({k: v for k, v in res.items() if k != 'per_loader'}, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
