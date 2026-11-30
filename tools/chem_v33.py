#!/usr/bin/env python3
"""chem_v33.py -- decode goodpjw2008's V33 loader plans (the current frontier).

V33's cell 5 differs from the V22 copy that `chem_plan.py` decodes:

  * the KS table gained two columns (c1, c2): the two LOW COLUMNS at which
    the mixed features switch on (V22 hard-coded 7 and 14),
  * the product counts changed (nP = 123..131 instead of 123..132),
  * batches 1, 5, 7 and 11 are not plans at all but "window" programs
    (zlib blobs) emitted by `build_window`.

This module decodes the V33 PACK blob into plans + window blobs and answers
the questions the H48 lane needs:

  * is the FEATURE BANK (the 68 bank ANDs + the 8 mixed bank sets) the same
    for every wired batch?  (if yes, products can be shared across batches)
  * how much do the per-batch product sets overlap?
"""
from __future__ import annotations

import base64
import hashlib
import pathlib
import re
import sys
import zlib

import numpy as np

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
CELL5 = ROOT / 'work/gens/goodpjw2008_chem_v33_2026-11-27/cell5_v33.py'

# k, nP, early, c1, c2
KS33 = [[2, 131, 0, 5, 13], [3, 130, 0, 7, 3], [4, 130, 0, 3, 7], [6, 131, 0, 4, 11],
        [8, 123, 0, 11, 4], [9, 130, 0, 13, 7], [10, 130, 0, 7, 6], [12, 127, 0, 6, 8],
        [13, 124, 0, 11, 3], [14, 123, 0, 6, 9]]
BS33 = [[1, 20881], [5, 20721], [7, 20798], [11, 20956]]

NV, OUTS = 1219, [o for o in range(35) if o % 7 != 6]
ADDR = np.arange(NV)
BANK, LOW = ADDR >> 4, ADDR & 15


def pack_blob() -> bytes:
    src = CELL5.read_text()
    m = re.search(r"PACK = r'''(.*?)'''", src, re.S)
    if not m:
        raise SystemExit(f'PACK not found in {CELL5}')
    blob = base64.b85decode(m.group(1).replace('\n', ''))
    return blob


def decode() -> dict:
    """-> {'plans': {k: plan}, 'windows': {k: bytes}, 'sha': hexdigest}"""
    blob = pack_blob()
    pos = 0
    plans: dict = {}
    windows: dict = {}

    def take(shape):
        nonlocal pos
        n = int(np.prod(shape))
        a = np.frombuffer(blob[pos:pos + n], np.uint8).reshape(shape)
        pos += n
        return a

    for k, nP, early, c1, c2 in KS33:
        nf, nm = (100, 9) if early else (99, 8)
        plans[k] = dict(
            early=early, cols=(c1, c2),
            ands=take((68, 6)),
            B=np.unpackbits(take((nm, 10)), axis=1)[:, :77],
            U=np.unpackbits(take((nP, 13)), axis=1)[:, :nf],
            V=np.unpackbits(take((nP, 13)), axis=1)[:, :nf],
            M=np.unpackbits(take((nP, 4)), axis=1)[:, :30],
            R=np.unpackbits(take((30, 13)), axis=1)[:, :nf],
        )
    for k, n in BS33:
        windows[k] = zlib.decompress(bytes(take((n,))))
    assert pos == len(blob), (pos, len(blob))
    return dict(plans=plans, windows=windows, sha=hashlib.sha256(blob).hexdigest())


def main() -> int:
    d = decode()
    plans = d['plans']
    print(f'PACK sha256 {d["sha"]}')
    print(f'wired plans: {sorted(plans)}')
    print(f'window blobs: {sorted(d["windows"])}  sizes '
          f'{ {k: len(v) for k, v in d["windows"].items()} }')

    print('\n=== feature bank identity across batches ===')
    ks = sorted(plans)
    base = plans[ks[0]]
    for k in ks:
        p = plans[k]
        same_ands = np.array_equal(p['ands'], base['ands'])
        same_B = np.array_equal(p['B'], base['B'])
        print(f'  k={k:2d} nP={len(p["U"]):3d} cols={p["cols"]} '
              f'ands_same_as_k{ks[0]}={same_ands} B_same={same_B}')

    print('\n=== mixed bank sets B (first 4 rows = low c1, last 4 = low c2) ===')
    for k in ks:
        p = plans[k]
        print(f'  k={k:2d}: ' + ' '.join(
            f'{int(row.sum()):2d}' for row in p['B']))

    print('\n=== product set overlap (U,V as 99-bit masks) ===')
    for i, a in enumerate(ks):
        for b in ks[i + 1:]:
            sa = {tuple(u) for u, v in zip(plans[a]['U'], plans[a]['V'])}
            sb = {tuple(u) for u, v in zip(plans[b]['U'], plans[b]['V'])}
            inter = len(sa & sb)
            if inter:
                print(f'  k={a} vs k={b}: {inter} shared products '
                      f'({len(sa)}, {len(sb)})')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
