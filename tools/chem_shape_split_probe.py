#!/usr/bin/env python3
"""chem_shape_split_probe.py — CPU probe: can a TRAINED factor be re-shaped?

H56's winning shapes need `R*min(B,C) >= 414` (the rank theorem) with fewer
parameters `R*B*C`.  Two ways to reach them:

  * prune `B` at fixed R,C  (the running GPU ladder), and
  * **split** `R` up and `B`,`C` down at once, from our own shipped (9,127,46).

The second is much cheaper to start: `split_initialize` inherits the trained
spectral columns and only re-selects projectors with OMP, so its starting error
is a real predictor of whether a GPU fit can finish the job.  The DCT probe
(`chem_dct_init_probe.py`) starts at 3.26 E2 at our own shape — 164x worse than
the trained 19.9 mHa — and is therefore useless as a warm start.  This tool
answers whether split does better.

Reports per shape: `initial_E2`, the ratio to the shipped 19.997 mHa, the
actual rank of x (does it reach the `R*min(B,C)` cap?), and the official
Q/heurT so the prize can be priced.

Usage:
    work/toolchain/venv/bin/python work/tools/chem_shape_split_probe.py \
        --shapes 9,46,46 10,42,42 11,38,38 12,35,35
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
FACTOR = ROOT / 'work/trees/v158_invsqrt36/dfthcsos/submission.npz'
OUT = ROOT / 'work/recon/chem_shape_split_probe.json'
N_ORB, J, LAM, OURS, BASE = 76, 5, 46.91065903646806, 249036492.05325943, 33.32780


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--shapes', nargs='*',
                    default=['9,46,46', '10,42,42', '11,38,38', '12,35,35'])
    ap.add_argument('--factor', type=Path, default=FACTOR)
    args = ap.parse_args()

    sys.path[:0] = [str(KIT), str(VERIFIERS), str(ROOT / 'work/toolchain/kickmix')]
    import chemistry as C
    from structural_train import split_initialize, physical_error, columns
    from dfthcsos.verify import heuristic_costs

    ctx = C.load_context(VERIFIERS)
    with np.load(args.factor, allow_pickle=False) as z:
        data = {k: np.array(z[k]) for k in z.files}
    data.update(ctx.fixed_shifts)
    h = np.asarray(C.packed_target(ctx, data), dtype=np.float64)
    u0, w0 = data['U'], data['W']
    e0 = physical_error(u0, w0, h)
    print(f'factor {args.factor.name}: U{u0.shape} W{w0.shape}  '
          f'E2={e0:.9f} ({e0*1000:.3f} mHa)  ||h||={np.linalg.norm(h):.6f}',
          flush=True)

    rows = []
    for spec in args.shapes:
        R, B, Cc = (int(x) for x in spec.split(','))
        if R < len(u0):
            print(f'({R},{B},{Cc}) needs R >= {len(u0)}; skipped', flush=True)
            continue
        t = time.monotonic()
        try:
            u, w, rep = split_initialize(u0, w0, R, B, Cc)
        except Exception as exc:                       # noqa: BLE001
            print(f'({R},{B},{Cc}) FAILED {type(exc).__name__}: {exc}', flush=True)
            rows.append(dict(shape=[R, B, Cc], error=f'{type(exc).__name__}: {exc}'))
            continue
        e = physical_error(u, w, h)
        x = columns(u, w)
        rank = int(np.linalg.matrix_rank(x, tol=1e-9 * np.linalg.norm(x, 2)))
        hc = heuristic_costs(N_ORB, R, B, Cc, 7)
        jb = J * 7
        Q = (hc['persistent_qubits'] + jb
             + max(hc['temporary_qubits'], 128 - 11 - jb))
        T = 2 * 3304.0 + hc['toffoli']
        cost = LAM * T * Q
        row = dict(shape=[R, B, Cc], rank_cap=R * min(B, Cc), rank_x=rank,
                   params=R * B * Cc, addr=N_ORB + R * B,
                   initial_E2=float(e), mHa=e * 1000, rel_to_shipped=e / e0,
                   Q=Q, heurT=hc['toffoli'], T=T, cost=cost,
                   cost_ratio=cost / OURS,
                   dGM=BASE * (cost / OURS) ** (-1 / 3) - BASE,
                   seconds=time.monotonic() - t)
        rows.append(row)
        print(f'({R},{B},{Cc})  rank {rank}/{row["rank_cap"]}  params {row["params"]:,}'
              f'  E2 {e*1000:10.1f} mHa  ({row["rel_to_shipped"]:7.2f}x shipped)'
              f'  Q {Q}  heurT {hc["toffoli"]}  dGM {row["dGM"]:+.3f}'
              f'  {row["seconds"]:.0f}s', flush=True)

    OUT.write_text(json.dumps(dict(factor=str(args.factor), shipped_E2=e0,
                                   rows=rows), indent=2))
    print(f'wrote {OUT}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
