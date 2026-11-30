#!/usr/bin/env python3
"""chem_dead.py -- can any Toffoli of a chemistry loader be deleted for free?

A CCX whose two controls are never simultaneously 1 is a complete NO-OP: it
changes no value and applies the phase (-1)^{u AND v} = 1.  It can be deleted
without changing the loader at all.

More generally, a CCX that only fires on addresses where the orbital amplitude
is zero (the "dead" addresses) cannot change the energy: the angle it would
corrupt is multiplied by a zero amplitude.  goodpjw2008's word descent already
uses that freedom, so the question is whether any *gate* can use it.

This tool measures, exactly, for every loader:
  * CCX gates that never fire on any of the 1,219 addresses;
  * CCX gates that fire only on dead addresses;
  * the same for the products (word-register targets) and the features.

Usage: chem_dead.py <tree-dir> [batch ...]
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
ALL = CE.ALL


def bits_of(f):
    return np.unpackbits(np.frombuffer(f.to_bytes((NV + 7) // 8, 'little'),
                                       dtype=np.uint8), bitorder='little')[:NV].astype(bool)


def amplitudes(npz):
    """AMP[a, r] = |amplitude of the orbital before rotation r| (goodpjw's)."""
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


def analyse(tree, k, states, dead_sets):
    ops, sel, wq, _f, _features, _products, _cb = CE.extract(tree, k, states)
    f = {}
    for i, q in enumerate(sel):
        f[q] = CE.fun((CE.ADDR >> i) & 1)
    for j, q in enumerate(wq):
        f[q] = CE.fun(states[k][j])
    never = 0
    dead_only = 0
    live_small = []
    n_ccx = 0
    for t, a, c in ops:
        if t == 'CX':
            f[a[1]] = f.get(a[1], 0) ^ f.get(a[0], 0)
        elif t == 'X':
            f[a[0]] = f.get(a[0], 0) ^ ALL
        elif t == 'CCX':
            u, v = f.get(a[0], 0), f.get(a[1], 0)
            fire = u & v
            n_ccx += 1
            if fire == 0:
                never += 1
            else:
                b = bits_of(fire)
                if not b.any():
                    never += 1
                else:
                    live_small.append((a[2], int(b.sum())))
            f[a[2]] = f.get(a[2], 0) ^ fire
        elif t == 'HMR':
            f[a[0]] = 0
    # dead-only test (global dead set and per-batch dead set)
    dglob = dead_sets['global']
    dbatch = dead_sets['batch'][k]
    never_d = 0
    dead_d = 0
    f = {}
    for i, q in enumerate(sel):
        f[q] = CE.fun((CE.ADDR >> i) & 1)
    for j, q in enumerate(wq):
        f[q] = CE.fun(states[k][j])
    for t, a, c in ops:
        if t == 'CX':
            f[a[1]] = f.get(a[1], 0) ^ f.get(a[0], 0)
        elif t == 'X':
            f[a[0]] = f.get(a[0], 0) ^ ALL
        elif t == 'CCX':
            u, v = f.get(a[0], 0), f.get(a[1], 0)
            fire = bits_of(u & v)
            if not fire.any():
                never_d += 1
            elif (fire & ~dglob).sum() == 0:
                dead_d += 1
            f[a[2]] = f.get(a[2], 0) ^ (u & v)
        elif t == 'HMR':
            f[a[0]] = 0
    return dict(n_ccx=n_ccx, never=never, dead_only=dead_d, never_d=never_d,
                live=len(live_small))


def main() -> int:
    tree = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / 'work/trees/v153/dfthcsos')
    ks = [int(a) for a in sys.argv[2:]] or list(range(15))
    states = CE.chain_states(tree / 'submission.npz')
    AMP = amplitudes(tree / 'submission.npz')
    dead_col = AMP < 1e-9
    dead_sets = {
        'global': dead_col.all(axis=1),
        'batch': {k: dead_col[:, 5 * k:5 * k + 5].any(axis=1) for k in range(15)},
    }
    print(f'addresses dead for every column: {int(dead_sets["global"].sum())} of {NV}')
    for k in ks:
        r = analyse(tree, k, states, dead_sets)
        print(f"k={k:2d}: {r['n_ccx']:4d} CCX | never fire: {r['never']:3d} | "
              f"fire only on globally dead addresses: {r['dead_only']:3d} | "
              f"never (dead pass): {r['never_d']}")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
