#!/usr/bin/env python3
"""chem_zmatch.py -- DECISIVE H48 test: is there a dead-word perturbation that
the whole downstream chain can implement?

Setup.  The word registers are chained:  w_k = w_{k-1} XOR D_k, and the loader
for batch k applies D_k.  The value loaded for (batch k, column j) is
irrelevant where the orbital amplitude is zero, so w_k may be changed there --
that is the dead-word freedom.

But a change introduced at batch 11 is NOT free downstream: loader 12 reads
the (changed) word registers, so its own delta must change by the same amount
to reproduce w_12 exactly.  Hence a perturbation delta supported on the
dead addresses of column j must satisfy, for EVERY downstream loader k:

    D_k XOR delta   is inside  P_k = span(F_k + {f_a AND f_b})

where F_k is loader k's own feature space and P_k is the space its scheme can
realise.  Each P_k has codimension 2 (measured), so this is 2 linear
conditions per loader -- 8 in total for the 12/13/14 chain (plus 2 for the
proxy space of loader 11 itself).

The system is:  find delta supported on S (the dead set of column j) with
q_k(delta) = q_k(D_k) for all k, where q_k is the quotient map V -> V/P_k.
Solvability is a small GF(2) linear system (8 rows, |S| columns).

If it is solvable for some column/bit, the group-start target IS reachable in
principle and the only remaining question is the PRODUCT COUNT.  If it is not,
the 82-feature scheme is closed for that batch.

Usage: chem_zmatch.py <tree-dir> <target-batch> [<proxy-feature-batch> ...]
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


def product_rows(feats):
    piv = {}
    n = len(feats)
    for a in range(n):
        fa = feats[a]
        for b in range(a, n):
            add_to(piv, fa & feats[b])
    return list(piv.values())


def annihilator(rows):
    """Basis of {z : <z,w> = 0 for all w in rows}."""
    piv_col = {}
    for r in sorted(rows, key=lambda r: r.bit_length()):
        v = r
        while v:
            b = v.bit_length() - 1
            row = piv_col.get(b)
            if row is None:
                piv_col[b] = v
                break
            v ^= row
    pivots = sorted(piv_col)
    used = set(pivots)
    free = [c for c in range(NV) if c not in used]
    basis = []
    for fc in free:
        z = 1 << fc
        for p in reversed(pivots):
            row = piv_col[p]
            if bin(row & z).count('1') & 1:
                z |= 1 << p
        basis.append(z)
    return basis


def parity(a, b):
    return bin(a & b).count('1') & 1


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


def delta_of(tree, k, j, i):
    z = np.load(pathlib.Path(tree) / 'submission.npz')
    W = np.asarray(z['angle_words'])
    col = 5 * k + j
    bit = ((W[:, col] >> i) & 1).astype(bool)
    prev = np.zeros(NV, bool) if k == 0 else ((W[:, col - 5] >> i) & 1).astype(bool)
    return CE.fun(bit ^ prev)


def solve_gf2(rows, rhs, ncols):
    """rows: list of int bitmasks over ncols columns. rhs: list of bits.
    Returns (solvable, solution bitmask)."""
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
    # back substitute (pivots are ordered by leading column, descending)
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
    args = [int(a) for a in sys.argv[2:]]
    tk = args[0]
    proxies = args[1:] or [2]
    states = CE.chain_states(tree / 'submission.npz')

    # quotient maps q_k for every downstream loader k = tk+1 .. 14, and for the
    # proxy space of loader tk itself.
    chain = list(range(tk + 1, NB)) + [tk]
    Q = {}
    for k in chain:
        fk = k if k != tk else proxies[0]
        feats, nand = feature_space(tree, fk, states)
        rows = product_rows(feats)
        Z = annihilator(rows)
        Q[k] = (Z, fk, nand, len(rows))
        print(f'[loader k={k}] feature space from batch {fk}: {nand} ANDs, '
              f'dim P = {len(rows)}, complement dim {len(Z)}', flush=True)

    AMP = amplitudes(tree / 'submission.npz')
    dead = AMP < 1e-9

    print(f'\n=== target batch k={tk}: perturbation must be implementable by every '
          f'loader {list(range(tk + 1, NB))} and by k={tk} itself')
    total_solvable = 0
    total_bits = 0
    for j in range(NCOL):
        S = [a for a in range(NV) if dead[a, 5 * tk + j]]
        print(f'\n  column {j}: dead addresses |S| = {len(S)}', flush=True)
        for i in range(7):
            rows, rhs = [], []
            for k in chain:
                Z = Q[k][0]
                D = delta_of(tree, k, j, i)
                for z in Z:
                    rows.append(0)
                    rhs.append(0)
            # build the matrix: row per (loader, annihilator vector)
            rows, rhs = [], []
            for k in chain:
                Z = Q[k][0]
                D = delta_of(tree, k, j, i)
                for z in Z:
                    r = 0
                    for idx, a in enumerate(S):
                        if parity(z, 1 << a):
                            r |= 1 << idx
                    rows.append(r)
                    rhs.append(parity(z, D))
            ok, sol = solve_gf2(rows, rhs, len(S))
            total_bits += 1
            total_solvable += int(ok)
            mark = 'SOLVABLE' if ok else 'inconsistent'
            print(f'    bit {i}: {mark}', flush=True)
    print(f'\n==> {total_solvable}/{total_bits} (column,bit) perturbations are '
          f'implementable by the whole chain')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
