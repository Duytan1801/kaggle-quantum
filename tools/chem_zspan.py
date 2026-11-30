#!/usr/bin/env python3
"""chem_zspan.py -- can the DEAD-WORD freedom kill the complement of the wired
product span?

The wired loaders realise each output as

    D_i = R_i  XOR  (XOR of products) ,   R_i in F, product = u AND v, u,v in F

where F is the feature space (99-dim for the wired scheme: 1, 11 address bits,
5 low QUADs, 82 cached ANDs).  Because AND is bilinear, the span of ALL
products is  span{ f_a AND f_b }  over a basis of F, and for the wired F that
span has dimension 1217 of 1219: the complement is 2-dimensional.  The
group-start targets (k = 0,1,5,7,11) fall into that 2-dim complement, so a
*fixed* feature set from another batch cannot load them.

The one freedom left is the DEAD-WORD freedom: at an address whose orbital
amplitude is zero the loaded word value does not matter, so the word table may
be changed there.  The exact question this tool answers:

    for every output bit i and column j of the target batch, is the
    complement component of D_i reachable by changing the word only on the
    dead addresses of column j?

The complement is represented by the 2-dimensional annihilator Z of
F + products:  Z(v) = ( <z1,v>, <z2,v> )  over GF(2), with z1,z2 orthogonal to
every element of F + products.  Changing the word at address a changes D_i by
an arbitrary amount at a, hence changes Z(D_i) by Z(e_a) * (that amount).
So the reachable set for column j is  S_j = span{ Z(e_a) : a dead in j },
and the test is  Z(D_i) in S_j  for all i, j.

Usage: chem_zspan.py <tree-dir> <feature-batch> <target-batch> [...]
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
ADDR = CE.ADDR
LOW = ADDR & 15
QUADS = [(0, 1), (0, 2), (1, 2), (0, 3), (1, 3)]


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
    """The 99-dim basis of the wired scheme, taken from loader k."""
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
            cur[a[0]] = cur.get(a[0], 0) ^ CE.ALL
        elif t == 'CCX':
            u, v = cur.get(a[0], 0), cur.get(a[1], 0)
            if a[2] >= 46:
                feats.append(u & v)
            cur[a[2]] = cur.get(a[2], 0) ^ (u & v)
        elif t == 'HMR':
            cur[a[0]] = 0
    lin = [CE.ALL] + [CE.fun((ADDR >> i) & 1) for i in range(11)]
    lin += [CE.fun(((LOW >> x) & 1) & ((LOW >> y) & 1)) for x, y in QUADS]
    return lin + feats, len(feats)


def product_basis(feats):
    """A basis of span{f_a AND f_b} (deduplicated)."""
    piv = {}
    n = len(feats)
    for a in range(n):
        fa = feats[a]
        for b in range(a, n):
            add_to(piv, fa & feats[b])
    return list(piv.values())


def annihilator(rows):
    """Basis of {z : <z,w> = 0 for all w in rows} (GF(2) null space of rows)."""
    # rows: list of 1219-bit ints, in echelon form by leading bit.
    ech = sorted(rows, key=lambda r: r.bit_length())
    piv_col = {}
    for r in ech:
        v = r
        while v:
            b = v.bit_length() - 1
            row = piv_col.get(b)
            if row is None:
                piv_col[b] = v
                break
            v ^= row
    pivots = sorted(piv_col)                    # ascending
    used = set(pivots)
    free = [c for c in range(NV) if c not in used]
    basis = []
    for fc in free:
        z = 0
        z |= 1 << fc
        for p in reversed(pivots):              # back-substitute
            row = piv_col[p]
            # <row, z> must be 0; row has leading bit p
            if bin(row & z).count('1') & 1:
                z |= 1 << p
        basis.append(z)
    return basis


def parity(a, b):
    return bin(a & b).count('1') & 1


def amplitudes(npz):
    """AMP[a, r] = |amplitude of the orbital before rotation r|."""
    z = np.load(npz)
    W = np.asarray(z['angle_words'], dtype=np.float64)
    edges = z['tree_edges']
    AMP = np.zeros((NV, 75))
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
    """D[j][i] = int mask of the delta of column j, bit i."""
    z = np.load(pathlib.Path(tree) / 'submission.npz')
    W = np.asarray(z['angle_words'])
    out = []
    for j in range(5):
        col = 5 * k + j
        row = []
        for i in range(7):
            bit = ((W[:, col] >> i) & 1).astype(bool)
            prev = np.zeros(NV, bool) if k == 0 else ((W[:, col - 5] >> i) & 1).astype(bool)
            row.append(CE.fun(bit ^ prev))
        out.append(row)
    return out


def main() -> int:
    tree = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / 'work/trees/v153/dfthcsos')
    args = [int(a) for a in sys.argv[2:]]
    fk = args[0]
    targets = args[1:] or [11]
    states = CE.chain_states(tree / 'submission.npz')

    feats, nand = feature_space(tree, fk, states)
    Fp = {}
    for f in feats:
        add_to(Fp, f)
    prows = product_basis(feats)
    Wrows = list(Fp.values()) + proows
    print(f'[feature k={fk}] {nand} ANDs, |F| = {len(Fp)}, |products span| = {len(prows)}, '
          f'|F+products| = {len(Wrows)} of {NV}', flush=True)
    Z = annihilator(Wrows)
    print(f'[complement] dim {len(Z)} (annihilator vectors found)', flush=True)
    if len(Z) == 0:
        print('    complement is empty: the wired product span is the whole space')
        return 0

    AMP = amplitudes(tree / 'submission.npz')
    dead_col = AMP < 1e-9

    def zvec(v):
        return tuple(parity(z, v) for z in Z)

    for tk in targets:
        D = delta_matrix(tree, tk)
        print(f'\n=== target k={tk}', flush=True)
        allok = True
        for j in range(5):
            dead = [a for a in range(NV) if dead_col[a, 5 * tk + j]]
            # reachable Z-shifts for this column
            reach = {(0, 0)}
            for a in dead:
                ze = zvec(1 << a)
                reach |= {(x ^ ze[0], y ^ ze[1]) for x, y in reach}
            ok = 0
            bad = []
            for i in range(7):
                zv = zvec(D[j][i])
                if zv in reach:
                    ok += 1
                else:
                    bad.append((i, zv))
            allok &= (ok == 7)
            print(f'  col {j}: dead {len(dead):4d} | reachable Z-set dim {len(reach)}/2 '
                  f'| bits in reach {ok}/7' + (f' | bad {bad}' if bad else ''), flush=True)
        print(f'  ==> k={tk}: {"ALL 35 bits killable by dead-word freedom" if allok else "NOT all killable"}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
