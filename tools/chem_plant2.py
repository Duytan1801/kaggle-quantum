#!/usr/bin/env python3
"""chem_plant2.py -- PRODUCT COUNT for a dead-word-adjusted group-start target.

This is the H48 kill criterion, measured.

Model (validated by work/tools/chem_zmatch.py):
  * the word registers chain:  w_k = w_{k-1} XOR D_k;
  * a perturbation delta of the delta D_k, supported on the dead addresses of
    column j at batch k, is invisible to the physics (the amplitude is zero
    there), but it propagates: every downstream loader k' > k must apply
    D_k' XOR delta as well, so that the final word values are unchanged;
  * hence delta must satisfy, for EVERY loader in {k, k+1, ..., 14},
        D_{k'} XOR delta  in  P_{k'} = span(F_{k'} + pairwise ANDs),
    where F_{k'} is that loader's own feature space.  This is 2 linear
    conditions per loader (P has codimension 2), so it is a small GF(2) system.

This tool:
  1. solves that system per (column, bit) and reports solvability;
  2. applies the resulting delta to the target batch;
  3. runs a greedy linear covering of the adjusted targets by products of the
     feature space and reports the resulting PRODUCT COUNT nP;
  4. reports the same for every downstream loader (whose delta changed too),
     so the total cost of the change is visible.

The wired scheme realises one product as ONE CCX (u AND v, u,v in F), so the
loader cost is  nANDs + nP.  goodpjw2008's wired batches cost 205..213;
the group-start loaders cost 240..245.  To win, k11 needs nANDs + nP < 240.

Usage: chem_plant2.py <tree-dir> <target-batch> [feature-batch-for-target]
"""
from __future__ import annotations

import pathlib
import sys
import time
from collections import Counter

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


def greedy_cover(feats, targets, max_products=400, log=print):
    """Greedy linear covering of `targets` by products of the feature space."""
    Fp = {}
    for f in feats:
        add_to(Fp, f)
    basis = list(Fp.values())
    prods = []
    seen = set()
    for a in range(len(basis)):
        fa = basis[a]
        for b in range(a, len(basis)):
            p = fa & basis[b]
            if p and p not in seen:
                seen.add(p)
                prods.append(p)
    A = dict(Fp)
    img = [reduce_v(Fp, p) for p in prods]
    cur = [reduce_v(A, d) for d in targets]
    chosen = []
    while any(cur) and len(chosen) < max_products:
        cnt = Counter(img)
        best = None
        for r in set(cur):
            if r and cnt.get(r):
                if best is None or cnt[r] > best[0]:
                    best = (cnt[r], r)
        if best is None:
            break
        _, rp = best
        p = prods[img.index(rp)]
        chosen.append(p)
        newbit = rp.bit_length() - 1
        add_to(A, p)
        for i2 in range(len(img)):
            v = img[i2]
            if v and (v >> newbit) & 1:
                img[i2] = v ^ rp
        cur = [reduce_v(A, d) for d in targets]
    return len(chosen), sum(1 for r in cur if r), len(prods)


def main() -> int:
    tree = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / 'work/trees/v153/dfthcsos')
    args = [int(a) for a in sys.argv[2:]]
    tk = args[0]
    proxy = args[1] if len(args) > 1 else 2
    states = CE.chain_states(tree / 'submission.npz')

    # CORRECTED chain model: only the group loader (tk) and its ABSORBER (tk+1)
    # are constrained.  The absorber applies D_{tk+1} + delta, so the register is
    # exact again after it; loaders tk+2..14 keep their deltas unchanged.
    constrained = [tk, tk + 1]
    chain = list(range(tk, NB))
    feats_by_k, prod_by_k, ann_by_k = {}, {}, {}
    for k in chain:
        fk = k if k != tk else proxy
        feats, nand = feature_space(tree, fk, states)
        rows = product_rows(feats)
        feats_by_k[k] = feats
        prod_by_k[k] = rows
        ann_by_k[k] = annihilator(rows)
        print(f'[loader k={k}] features from batch {fk}: {nand} ANDs, dim P = {len(rows)}, '
              f'complement dim {len(ann_by_k[k])}'
              + ('   [constrained]' if k in constrained else ''), flush=True)

    AMP = amplitudes(tree / 'submission.npz')
    dead = AMP < 1e-9
    D = {k: delta_matrix(tree, k) for k in chain}

    print(f'\n=== target k={tk}: solving for the chain-consistent perturbation', flush=True)
    deltas = {}
    nsolv = 0
    for j in range(NCOL):
        S = [a for a in range(NV) if dead[a, 5 * tk + j]]
        for i in range(7):
            rows, rhs = [], []
            for k in constrained:
                Z = ann_by_k[k]
                Dk = D[k][5 * j + i]
                for z in Z:
                    r = 0
                    for idx, a in enumerate(S):
                        if parity(z, 1 << a):
                            r |= 1 << idx
                    rows.append(r)
                    rhs.append(parity(z, Dk))
            ok, sol = solve_gf2(rows, rhs, len(S))
            if ok:
                nsolv += 1
                d = 0
                for idx, a in enumerate(S):
                    if (sol >> idx) & 1:
                        d |= 1 << a
                deltas[(j, i)] = d
            else:
                print(f'  col {j} bit {i}: NO chain-consistent perturbation', flush=True)
    print(f'  solvable: {nsolv}/35', flush=True)

    # adjusted targets: the group loader applies D + delta, the absorber applies
    # D + delta (and cancels the error), all later loaders are untouched.
    adj = {}
    for k in chain:
        lst = []
        for j in range(NCOL):
            for i in range(7):
                d = deltas.get((j, i), 0) if k in constrained else 0
                lst.append(D[k][5 * j + i] ^ d)
        adj[k] = lst

    print(f'\n=== product counts', flush=True)
    for k in chain:
        feats = feats_by_k[k]
        nand = len(feats) - 17
        t0 = time.time()
        n0, unc0, npool = greedy_cover(feats, D[k], max_products=400,
                                        log=lambda *a: None)
        n1, unc1, _ = greedy_cover(feats, adj[k], max_products=400,
                                    log=lambda *a: None)
        tag = ' (TARGET)' if k == tk else ''
        print(f'  loader k={k}{tag}: ANDs {nand} | products before {n0} (uncovered {unc0}) '
              f'-> after perturbation {n1} (uncovered {unc1}) | loader cost '
              f'{nand + n1} | [{time.time() - t0:.0f}s, pool {npool}]', flush=True)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
