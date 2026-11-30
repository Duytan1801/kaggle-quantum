#!/usr/bin/env python3
"""chem_plant.py -- can DEAD-WORD freedom move a group-start target into the
wired product span?

Background (the wired scheme).  A wired loader writes

    D_i = XOR_p (u_p AND v_p) XOR R_i ,      u_p, v_p in F = span{1, 11 addr
    bits, 5 low QUADs, 82 cached AND features},

so the set of functions the scheme can realise is  P = span(F + {f_a AND f_b}),
and P has codimension 2 in the 1219-dimensional function space (measured:
dim P = 1217).  The group-start targets (k = 0,1,5,7,11) fall partly OUTSIDE
P, which is why no fixed feature space loads them.

Dead-word freedom.  The angle loaded for (batch k, column j) is irrelevant
where the corresponding orbital amplitude is zero.  So the word value at such
an address may be changed freely -- goodpjw2008 calls this the word descent.

Chain subtlety (this tool models it, unlike the earlier estimates).  The word
registers are chained:  w_k = w_{k-1} XOR D_k.  Changing w_k at an address
propagates into every LATER batch of the same column, because w_{k+1} =
w_k XOR D_{k+1} and loader k+1 computes D_{k+1} from the *old* table.  Hence
w_k may only be changed at an address where the amplitude is dead for the
column in EVERY batch k..14.  This tool computes that effective free set.

Question answered, exactly: is the target of a group-start batch, after an
arbitrary change on its effective free set, inside P?  That is a linear
question: let pi: V -> V/P be the quotient (2-dimensional).  We need a change
E supported on the free set with pi(E) = pi(D_i), which is possible iff the
images pi(e_a), a in the free set, span V/P.

Usage:
    chem_plant.py <tree-dir> <feature-batch> <target-batch> [...]
    chem_plant.py work/trees/v153/dfthcsos 2 11 7 1 5 0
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
BANK, LOW = ADDR >> 4, ADDR & 15
QUADS = [(0, 1), (0, 2), (1, 2), (0, 3), (1, 3)]
NB = 15          # batches
NCOL = 5         # columns per batch


# ----------------------------------------------------------------- linear algebra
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


# ----------------------------------------------------------------- features
def feature_space(tree, k, states):
    """The wired feature basis F of loader k (address-only functions)."""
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
    """span{f_a AND f_b} over a basis of F, as a pivot dict."""
    piv = {}
    n = len(feats)
    for a in range(n):
        fa = feats[a]
        for b in range(a, n):
            add_to(piv, fa & feats[b])
    return piv


# ----------------------------------------------------------------- amplitudes
def amplitudes(npz):
    """AMP[a, r] = |amplitude of the orbital before rotation r|."""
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


def effective_free_sets(AMP):
    """free[k][j] = addresses where the amplitude is dead for column j in
    EVERY batch k..14 (chain-safe dead-word freedom)."""
    dead = AMP < 1e-9
    free = {}
    for k in range(NB - 1, -1, -1):
        free[k] = []
        for j in range(NCOL):
            col = 5 * k + j
            m = dead[:, col].copy()
            if k + 1 < NB:
                m &= free[k + 1][j]
            free[k].append(m)
    return free


# ----------------------------------------------------------------- targets
def deltas(tree, k):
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


def bits_of(f):
    return np.unpackbits(np.frombuffer(f.to_bytes((NV + 7) // 8, 'little'),
                                       dtype=np.uint8), bitorder='little')[:NV].astype(bool)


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
    Pp = product_span(feats)
    codim = NV - len(Pp)
    print(f'[feature k={fk}] {nand} ANDs, |F| = {len(Fp)}, dim P = {len(Pp)}, '
          f'codim(P) = {codim}', flush=True)

    AMP = amplitudes(tree / 'submission.npz')
    free = effective_free_sets(AMP)
    print('[free sets (chain-safe)] addresses per column:', flush=True)
    for k in range(NB):
        print(f'   k={k:2d}: ' + ' '.join(f'{int(free[k][j].sum()):4d}' for j in range(NCOL)), flush=True)

    # quotient basis of V/P: vectors whose P-reduction is non-zero
    # (the complement is the set of P-reductions; take a few representatives)
    def quotient(v):
        return reduce_v(Pp, v)

    for tk in targets:
        D = deltas(tree, tk)
        print(f'\n=== target k={tk}', flush=True)
        # per column: can the free coordinates realise the needed quotient?
        for j in range(NCOL):
            fs = np.nonzero(free[tk][j])[0]
            need = []
            for i in range(7):
                r = quotient(D[5 * j + i])
                if r:
                    need.append(r)
            if not need:
                print(f'  col {j}: all 7 deltas already inside P', flush=True)
                continue
            # span of the quotient images of the free coordinate functions
            img_piv = {}
            for a in fs:
                e = 1 << int(a)
                add_to(img_piv, quotient(e))
            # check whether every needed quotient is in that span
            ok = all(reduce_v(img_piv, r) == 0 for r in need)
            # how many free coordinates are needed at all?
            print(f'  col {j}: |free| = {len(fs):4d}, quotients needed = {len(need)}/7, '
                  f'free-coordinate quotient span dim = {len(img_piv)} -> '
                  f'{"ADJUSTABLE" if ok else "NOT adjustable"}', flush=True)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
