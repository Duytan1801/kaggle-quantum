#!/usr/bin/env python3
"""chem_fscan.py -- does ANY wired feature space contain the group-start targets?

H48 test (pre-registered 2026-11-28): the group-start batches (k = 0,1,5,7,11)
fall outside span(F + products) for the feature space F of batch 2, so no fixed
feature set from another batch can load them.  This tool asks the sharper
question: is there ANY of the ten WIRED feature spaces (the ones goodpjw2008
actually ships) that contains the five group-start targets?

For each candidate F it reports, per target batch and column, the number of
the 7 output bits whose quotient in V/P is non-zero (0 = representable).

It also reports the chain-safe dead-word freedom per target: the word registers
are chained (w_k = w_{k-1} XOR D_k), so changing w_k at an address is only
harmless if the amplitude is dead for that column in EVERY batch k..14.

Usage: chem_fscan.py <tree-dir> [feature-batch ...]
"""
from __future__ import annotations

import pathlib
import sys

import numpy as np

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
sys.path.insert(0, str(ROOT / 'work/toolchain/kickmix'))
sys.path.insert(0, str(ROOT / 'work/tools'))
import chem_extract as CE                                  # noqa: E402

NV = 1219
NADDR = 11
ALL = CE.ALL
ADDR = CE.ADDR
LOW = ADDR & 15
QUADS = [(0, 1), (0, 2), (1, 2), (0, 3), (1, 3)]
NB, NCOL = 15, 5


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


def feature_space(tree, k, states):
    ops, sel, wq = CE.parse_kmx(pathlib.Path(tree) / f'angle_k_{k}.kmb')
    cur = {}
    for i, q in enumerate(sel):
        cur[q] = CE.fun((ADDR >> i) & 1)
    for j, q in enumerate(wq):
        cur[q] = CE.fun(states[k][j])
    feats = []
    for t, a, c in ops:
        if t == 'CX':
            cur[a[1]] = cur.get(a[1], 0) ^ cur.get(a[0], 0)
        elif t == 'X':
            cur[a[0]] = cur.get(a[0], 0) ^ ALL
        elif t == 'CCX':
            u, v = cur.get(a[0], 0), cur.get(a[1], 0)
            if a[2] >= 46:
                feats.append(u & v)
            cur[a[2]] = cur.get(a[2], 0) ^ (u & v)
        elif t == 'HMR':
            cur[a[0]] = 0
    lin = [ALL] + [CE.fun((ADDR >> i) & 1) for i in range(NADDR)]
    lin += [CE.fun(((LOW >> x) & 1) & ((LOW >> y) & 1)) for x, y in QUADS]
    return lin + feats, len(feats)


def product_span(feats):
    piv = {}
    n = len(feats)
    for a in range(n):
        fa = feats[a]
        for b in range(a, n):
            add_to(piv, fa & feats[b])
    return piv


def amplitudes(npz):
    z = np.load(npz)
    W = np.asarray(z['angle_words'], dtype=np.float64)
    edges = z['tree_edges']
    AMP = np.zeros((NV, 5 * NB))
    vec = np.zeros((NV, 76))
    vec[:, 0] = 1.0
    for r, (p, c) in enumerate(edges):
        AMP[:, r] = np.abs(vec[:, p])
        th = np.pi * W[:, r] / 64
        pv, cv = vec[:, p].copy(), vec[:, c].copy()
        vec[:, p] = np.cos(th) * pv - np.sin(th) * cv
        vec[:, c] = np.sin(th) * pv + np.cos(th) * cv
    return AMP


def delta_matrix(tree, k):
    z = np.load(pathlib.Path(tree) / 'submission.npz')
    W = np.asarray(z['angle_words'])
    out = []
    for j in range(NCOL):
        col = 5 * k + j
        for i in range(7):
            bit = ((W[:, col] >> i) & 1).astype(bool)
            prev = np.zeros(NV, bool) if k == 0 else ((W[:, col - 5] >> i) & 1).astype(bool)
            out.append(CE.fun(bit ^ prev))
    return out


def main() -> int:
    tree = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / 'work/trees/v153/dfthcsos')
    wired = [int(a) for a in sys.argv[2:]] or [2, 3, 4, 6, 8, 9, 10, 12, 13, 14]
    groups = [0, 1, 5, 7, 11]
    states = CE.chain_states(tree / 'submission.npz')
    AMP = amplitudes(tree / 'submission.npz')
    dead = AMP < 1e-9
    # chain-safe free set: dead for the column in EVERY batch k..14
    chainfree = {}
    for k in range(NB - 1, -1, -1):
        chainfree[k] = []
        for j in range(NCOL):
            m = dead[:, 5 * k + j].copy()
            if k + 1 < NB:
                m &= chainfree[k + 1][j]
            chainfree[k].append(m)

    targets = {tk: delta_matrix(tree, tk) for tk in groups}
    print(f'{"feat":>4s} {"dimP":>5s} | ' +
          ' '.join(f'k={tk:<2d}' for tk in groups) + '   (bits outside the span, 35 each)')
    best = None
    for fk in wired:
        feats, nand = feature_space(tree, fk, states)
        Pp = product_span(feats)
        row = []
        for tk in groups:
            n = sum(1 for d in targets[tk] if reduce_v(Pp, d))
            row.append(n)
        print(f'{fk:4d} {len(Pp):5d} | ' + ' '.join(f'{n:4d}' for n in row), flush=True)
        score = min(row)
        if best is None or score < best[0]:
            best = (score, fk)
    print(f'\nbest feature space: k={best[1]} with min {best[0]} bits outside the span')
    print('chain-safe dead-word freedom (addresses, summed over the 5 columns):')
    for tk in groups:
        tot = int(sum(int(chainfree[tk][j].sum()) for j in range(NCOL)))
        print(f'   k={tk:2d}: {tot:4d}  (per column: '
              + ' '.join(f'{int(chainfree[tk][j].sum())}' for j in range(NCOL)) + ')')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
