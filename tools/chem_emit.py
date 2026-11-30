#!/usr/bin/env python3
"""chem_emit.py -- import the public V33 emitter and check a plan end to end.

Loads goodpjw2008's V33 cell 5 (build_loader / run_loader / word_bits) as a
module, rebuilds a batch's loader from the decoded plan, simulates it on the
real incoming word state and compares the result with the npz target.

This is the ground truth for every algebraic model: whatever the simulation
produces IS what the circuit does.

Usage: chem_emit.py <batch> [tree-dir]
"""
from __future__ import annotations

import importlib.util
import pathlib
import sys

import numpy as np

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
sys.path.insert(0, str(ROOT / 'work/tools'))
sys.path.insert(0, str(ROOT / 'work/toolchain/kickmix'))
import chem_v33 as V33                                     # noqa: E402

CELL5 = ROOT / 'work/gens/goodpjw2008_chem_v33_2026-11-27/cell5_v33.py'


def load_emitter():
    import base64
    import io
    import re
    import zlib
    import kickmix as km
    spec = importlib.util.spec_from_file_location('cell5_v33', CELL5)
    mod = importlib.util.module_from_spec(spec)
    mod.__dict__.update(np=np, km=km, io=io, base64=base64, re=re, zlib=zlib,
                        shab=lambda b: __import__('hashlib').sha256(b).hexdigest())
    src = CELL5.read_text()
    cut = src.find('LIVE_BATCHES = ')
    if cut > 0:
        src = src[:cut]
    exec(compile(src, str(CELL5), 'exec'), mod.__dict__)
    return mod


def main() -> int:
    k = int(sys.argv[1]) if len(sys.argv) > 1 else 12
    tree = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / 'work/trees/v153/dfthcsos'
    E = load_emitter()
    d = V33.decode()
    plans, windows = d['plans'], d['windows']
    z = np.load(tree / 'submission.npz')
    W = np.asarray(z['angle_words'], dtype=np.int64)

    hdr, ops, sel, wq = E.read_loader(str(tree / f'angle_k_{k}.kmb'))
    if k in plans:
        newops = E.build_loader(plans[k], sel, wq)
        print(f'batch {k}: rebuilt plan -> {len(newops)} ops (original {len(ops)})')
        ops = newops
    else:
        print(f'batch {k}: window loader, {len(ops)} ops')
    # incoming state = words_{k-1}
    zin = E.word_bits(W, k - 1)
    out = E.run_loader(ops, sel, wq, zin)
    tgt = E.word_bits(W, k)
    ok = True
    for idx in range(35):
        same = np.array_equal(out[idx], tgt[idx])
        if not same:
            ok = False
            print(f'  bit {idx:2d}: MISMATCH on {np.sum(out[idx] != tgt[idx])} addresses')
    print(f'batch {k}: simulation matches the npz target: {ok}')
    if not ok:
        # which bits are the live ones?
        bad = [i for i in range(35) if not np.array_equal(out[i], tgt[i])]
        print('  bad bit indices:', bad)
        print('  live bits (OUTS) among them:', [i for i in bad if i % 7 != 6])
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
