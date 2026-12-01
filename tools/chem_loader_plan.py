#!/usr/bin/env python3
"""chem_loader_plan.py — goodpjw2008's published chemistry-loader COMPILER and
the 15 embedded loader PLANS, usable locally.

WHY
---
goodpjw2008's public kernel "QCC | Shorter Chemistry Loaders | LB 33.32786"
(version 42, 2026-11-30) ships the **source** of the loader builder and the
**plans** for all 15 loaders of the current public chemistry frontier
(3,304 Toffolis per pass).  The notebook cell "Our chemistry loaders: decoded
from a compact description, emitted as circuits, simulated, compared" contains:

  * ``build_loader(P, sel, wq)``  — emit a loader from a static plan
    (82 ancilla wires, 68 bank caches + 6 low + 8 mixed);
  * ``build_window(b, wq)``       — emit a **sliding-window** loader, a
    DIFFERENT construction that can use more bank features than there are
    ancillas (it computes a feature when a product needs it and releases it
    when nothing later needs it);
  * ``read_loader`` / ``run_loader`` / ``word_bits`` — decode a ``.kmb`` loader
    and simulate it over all 1,219 addresses with numpy;
  * ``PACK`` — a base85 blob holding the 10 static plans and the 4 sliding
    window programs, sha256 ``c6915ebf8c941143f572d068aadc3105fb7124dd2c9ee2fae65a22b86ef1c510``.

This module extracts that cell from the published notebook and exposes it as a
library, then re-emits every loader from its plan and checks it exactly.

The plan product counts (from the notebook's own ``KS`` table) are
  k2 131, k3 130, k4 130, k6 131, k8 123, k9 130, k10 130, k12 127, k13 124,
  k14 123   (static ``build_loader`` construction)
and k1, k5, k7, k11 are the sliding-window ``build_window`` programs — exactly
the 96-product loaders.  k0 is maoxin123's public loader, unchanged.

Usage
-----
    work/toolchain/venv/bin/python work/tools/chem_loader_plan.py \
        --notebook work/gens/goodpjw2008_chem_v42_2026-11-30/qcc-shorter-chemistry-loaders-lb-33-32786.ipynb \
        --tree work/trees/v158_invsqrt36/dfthcsos [--emit DIR]

``--emit DIR`` writes the re-emitted ``angle_k_<k>.kmb`` files (for the loaders
that have a plan) into DIR.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import io
import json
import pathlib
import sys
import types
import zlib

CUT = 'LIVE_BATCHES = {1, 2, 3, 4, 5, 6, 7, 8, 9, 10}'


def load_compiler(notebook: pathlib.Path):
    """Exec the published loader-compiler cell in a private namespace."""
    nb = json.loads(notebook.read_text())
    cell = None
    for c in nb.get('cells', []):
        src = ''.join(c.get('source', []))
        if 'def build_loader(' in src and 'PACK = ' in src:
            cell = src
            break
    if cell is None:
        raise SystemExit(f'loader-compiler cell not found in {notebook}')
    cell = cell.split(CUT)[0]

    import numpy as np
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]
                           / 'toolchain' / 'kickmix'))
    import kickmix as km

    def shab(b):
        return hashlib.sha256(b).hexdigest()

    ns = {'np': np, 'io': io, 'zlib': zlib, 'base64': base64,
          'km': km, 'shab': shab, '__name__': 'chem_loader_plan_cell'}
    exec(compile(cell, str(notebook) + ':loader_cell', 'exec'), ns)
    return ns


def check(ns, tree: pathlib.Path, emit: pathlib.Path | None):
    import numpy as np
    read_loader = ns['read_loader']
    run_loader = ns['run_loader']
    word_bits = ns['word_bits']
    build_loader = ns['build_loader']
    build_window = ns['build_window']

    npz = np.load(tree / 'submission.npz')
    W = npz['angle_words']
    FMT = {'CX': 'CX q%d q%d', 'X': 'X q%d', 'CCX': 'CCX q%d q%d q%d',
           'HMR': 'HMR q%d b0', 'CZ': 'CZ q%d q%d if b0', 'Z': 'Z q%d'}

    hdr0 = None
    sel = wq = None
    for k in range(15):
        p = tree / f'angle_k_{k}.kmb'
        if not p.exists():
            continue
        hdr, ops, s, w = read_loader(str(p))
        if hdr0 is None:
            hdr0, sel, wq = hdr, s, w
        tof = sum(t[0] in ('CCX', 'CCZ') for t in ops)
        q = 1 + max(max(t[1:]) for t in ops)
        print(f'  shipped angle_k_{k:<2d}  Toffolis={tof:>4d}  qubits={q:>3d}  '
              f'roundtrip={"?" }')
    print()

    import kickmix as km
    total = 0
    rows = []
    for k in range(15):
        plan = ns['LOADER'].get(k)
        if plan is None:
            rows.append((k, None, None, 'public (no plan)'))
            continue
        if isinstance(plan, bytes):
            ops = build_window(plan, wq)
            kind = 'window'
        else:
            ops = build_loader(plan, sel, wq)
            kind = 'plan'
        tof = sum(t[0] in ('CCX', 'CCZ') for t in ops)
        q = 1 + max(max(t[1:]) for t in ops)
        # exact check: the loader must load batch k from batch k-1 and undo it
        zin = word_bits(W, k - 1)
        zout = run_loader(ops, sel, wq, zin)
        back = run_loader(ops, sel, wq, zout)
        ok_fwd = bool(np.array_equal(zout, word_bits(W, k)))
        ok_back = bool(np.array_equal(back, zin))
        rows.append((k, tof, q, f'{kind}: fwd={ok_fwd} back={ok_back}'))
        total += tof
        if emit is not None:
            emit.mkdir(parents=True, exist_ok=True)
            text = '\n'.join(hdr0 + [FMT[t[0]] % t[1:] for t in ops]) + '\n'
            km.Circuit.from_file(io.BytesIO(text.encode()),
                                 format='kmx').to_file(
                str(emit / f'angle_k_{k}.kmb'), format='kmb')
    print(f'{"loader":>8s}{"Toffolis":>10s}{"qubits":>8s}   check')
    for k, tof, q, note in rows:
        print(f'{k:>8d}{"-" if tof is None else tof:>10}{"-" if q is None else q:>8}   {note}')
    print(f'\nre-emitted loaders: {total:,} Toffolis '
          f'(the notebook claims 3,304 for the 14 planned loaders + public k0)')
    return rows


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--notebook', type=pathlib.Path, required=True)
    ap.add_argument('--tree', type=pathlib.Path, required=True)
    ap.add_argument('--emit', type=pathlib.Path, default=None)
    args = ap.parse_args()
    ns = load_compiler(args.notebook.resolve())
    print(f'KS = {ns["KS"]}')
    print(f'BS = {ns["BS"]}')
    print()
    check(ns, args.tree.resolve(), args.emit)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
