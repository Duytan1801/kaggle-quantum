#!/usr/bin/env python3
"""chem_dct_init_probe.py — CPU probe: how does achievable error scale with B?

`chem_shape_rank_opt.py` shows the shape (9,48,46,7) would cost 0.5388x our
shipped chemistry, because the loader is linear in addresses (76 + R*B) and
B=48 gives 508 addresses instead of 1,219.  The rank cap is identical
(R*min(B,C) = 414 = ours), so the ONLY risk is dictionary quality: with B=48
leaf projectors per group, can the fit still reach error_2 <= 20 mHa?

This probe measures the cheap, deterministic proxy: ViberTeam's spectral
DCT initialiser (`dct_initialize.initialize`, numpy/scipy only, no torch).
It reports, per shape,

    before_scale_E2   physical_error of the raw OMP+lstsq factor
    after_scale_E2    physical_error after the convex nonnegative scale refit
    rank_x            the ACTUAL rank of x (is the R*min(B,C) cap attained?)
    target_rank_tail  ||h - best_rank(R*C)(h)||, the spectral floor

and the key control is `after_scale_E2` at OUR shape (9,127,46): the shipped
factor is 19.90 mHa after full training, so the ratio
`after_scale_E2(shape) / after_scale_E2(ours)` is the quantity to read.  A
shape whose initialiser is within a small factor of ours is worth a GPU fit;
one that is 10x worse is dead.

Usage:
    work/toolchain/venv/bin/python work/tools/chem_dct_init_probe.py \
        --shapes 9,127,46 9,48,46 9,64,46 9,96,46 8,56,52 6,127,69
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path('/home/bandoc/Downloads/opencode')
KIT = ROOT / 'work/gens/anazemcev_viberteam_r6_2026-12-01/chem_rebuild_source/rebuild_source'
VERIFIERS = ROOT / 'work/toolchain/verifiers'
N_ORB = 76


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('--shapes', nargs='*',
                    default=['9,127,46', '9,96,46', '9,64,46', '9,48,46',
                             '8,56,52', '6,127,69'])
    ap.add_argument('--scale-iterations', type=int, default=300)
    ap.add_argument('--out', type=Path, default=ROOT / 'work/recon/chem_dct_init_probe.json')
    args = ap.parse_args()

    sys.path[:0] = [str(KIT), str(VERIFIERS)]
    import chemistry as C
    from dct_initialize import initialize
    from structural_train import physical_error, columns

    ctx = C.load_context(VERIFIERS)
    dummy = {'U': np.zeros((1, 1, N_ORB)), 'W': np.zeros((1, 1, 1)), 'H2_I': np.zeros((1, 1))}
    h = np.asarray(C.packed_target(ctx, dummy), dtype=np.float64)
    print(f'h {h.shape} ||h||_F={np.linalg.norm(h):.6f}', flush=True)

    out = []
    for spec in args.shapes:
        R, B, Cc = (int(x) for x in spec.split(','))
        t = time.monotonic()
        try:
            u, w, rep = initialize(h, R, B, Cc, scale_iterations=args.scale_iterations)
        except Exception as exc:                       # noqa: BLE001
            print(f'({R},{B},{Cc}) FAILED {type(exc).__name__}: {exc}', flush=True)
            out.append(dict(shape=[R, B, Cc], error=str(exc)))
            continue
        x = columns(u, w)
        rank = int(np.linalg.matrix_rank(x, tol=1e-9 * np.linalg.norm(x, 2)))
        e2 = physical_error(u, w, h)
        row = dict(shape=[R, B, Cc], rank_cap=R * min(B, Cc), rank_x=rank,
                   params=R * B * Cc, addr=N_ORB + R * B,
                   before_scale_E2=rep['before_scale_E2'],
                   after_scale_E2=rep['after_scale_E2'],
                   check_E2=e2,
                   target_rank_tail_E2=rep['target_rank_tail_E2'],
                   seconds=round(time.monotonic() - t, 1))
        out.append(row)
        print(f'({R:>2},{B:>3},{Cc:>3}) cap={row["rank_cap"]:>4} rank_x={rank:>4} '
              f'addr={row["addr"]:>5} params={row["params"]:>6} '
              f'init_E2={row["before_scale_E2"]*1000:>9.3f} mHa '
              f'-> scaled={row["after_scale_E2"]*1000:>9.3f} mHa '
              f'(tail {row["target_rank_tail_E2"]*1000:>7.3f}) {row["seconds"]:>5.1f}s',
              flush=True)

    ctrl = next((r for r in out if r.get('shape') == [9, 127, 46] and 'after_scale_E2' in r), None)
    if ctrl:
        print('\nrelative to our shape (9,127,46):')
        for r in out:
            if 'after_scale_E2' not in r:
                continue
            f = r['after_scale_E2'] / ctrl['after_scale_E2']
            r['rel_to_ours'] = f
            print(f'  {r["shape"]}: {f:8.3f}x   addr {r["addr"]:>5}  '
                  f'cost-addr-ratio {r["addr"]/1219:.4f}')

    args.out.write_text(json.dumps(dict(shapes=out), indent=2))
    print(f'\nwrote {args.out}')


if __name__ == '__main__':
    main()
