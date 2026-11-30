#!/usr/bin/env python3
"""invsqrt_tightness.py — run the kozykappa/prvsiyan exhaustive tightness audit
on one of our invsqrt circuits.

WHAT IT ANSWERS (both are top-4 levers):

  1. `occupancy`  — at each checkpoint of the circuit, how many ancillas are
     simultaneously non-zero?  The invsqrt verifier prices the circuit as
     Q * (...), and the x-register is fixed at 22 wires, so ANY reduction of
     the ancilla count below 15 is a direct 37 -> 36 (or 35) qubit win:
     +0.3051 GM per qubit.  If the live ranges of the 15 ancillas never all
     overlap, the circuit can be re-packed onto fewer physical wires.

  2. `scan_toffolis` — for every CCX/CCZ/CSWAP: does it ever run?  Is one
     control constant?  Are the two controls always equal (2-qubit gate)?  Is
     the CCX target always 0 afterwards (a free measured uncomputation)?
     Each removable Toffoli is worth +0.0068 GM.

Source of the audit code: kozykappa/vqcc-33-31437-dqi-zero-failure (a credited
fork of prvsiyan's verifier-guided notebook), harvested into
work/tools/kozy/tightness.py.

Usage:
  work/toolchain/venv/bin/python work/tools/invsqrt_tightness.py \
      --circuit work/trees/v157_cost_surface/invsqrt.kmb --mode occupancy
  ... --mode toffoli --seeds 1,99
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys
import time

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
sys.path.insert(0, str(ROOT / 'work/toolchain/kickmix'))
sys.path.insert(0, str(ROOT / 'work/tools/kozy'))

import kickmix as km  # noqa: E402
import tightness  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--circuit', type=pathlib.Path,
                    default=ROOT / 'work/trees/v157_cost_surface/invsqrt.kmb')
    ap.add_argument('--mode', choices=('occupancy', 'toffoli', 'both'), default='both')
    ap.add_argument('--seeds', default='1,99')
    ap.add_argument('--batch', type=int, default=8192)
    ap.add_argument('--step', type=int, default=40)
    ap.add_argument('--max-x', type=int, default=0,
                    help='override MAXX (for a quick probe); 0 = all 3,133,452')
    ap.add_argument('--out', type=pathlib.Path, default=None)
    args = ap.parse_args()

    if args.max_x:
        tightness.MAXX = args.max_x
    seeds = tuple(int(s) for s in args.seeds.split(','))
    t0 = time.time()
    result = {'circuit': str(args.circuit), 'max_x': tightness.MAXX,
              'seeds': list(seeds), 'mode': args.mode}

    if args.mode in ('occupancy', 'both'):
        occ, n_anc, cps = tightness.occupancy(km, args.circuit, step=args.step,
                                              seed=seeds[0], batch=args.batch,
                                              log=lambda *a: print(*a, flush=True))
        live = occ.tolist()
        result['occupancy'] = {
            'n_ancillas': n_anc,
            'n_checkpoints': len(cps),
            'max_live': int(max(live)) if live else 0,
            'min_live': int(min(live)) if live else 0,
            'mean_live': float(sum(live) / len(live)) if live else 0.0,
            'checkpoint_live': live,
            'implied_width': 22 + int(max(live)) if live else None,
        }
        print(json.dumps({k: v for k, v in result['occupancy'].items()
                          if k != 'checkpoint_live'}, indent=1), flush=True)
        print(f'occupancy done in {time.time() - t0:.0f}s', flush=True)

    if args.mode in ('toffoli', 'both'):
        cats, n, mean_exec = tightness.scan_toffolis(
            km, args.circuit, seeds=seeds, batch=args.batch,
            log=lambda *a: print(*a, flush=True))
        result['toffoli'] = {
            'n_toffoli_like_gates': n,
            'mean_exec_per_shot': mean_exec,
            'categories': {k: [{'line': i, 'gate': g, 'exec_rate': r}
                                for (i, g, r) in v[:400]] for k, v in cats.items()},
            'category_counts': {k: len(v) for k, v in cats.items()},
        }
        print(json.dumps(result['toffoli']['category_counts'], indent=1), flush=True)
        for k, v in cats.items():
            print(f'--- {k}: {len(v)} ---')
            for (i, g, r) in v[:20]:
                print(f'  line {i:6d} rate={r:.6f}  {g}')
        print(f'toffoli audit done in {time.time() - t0:.0f}s', flush=True)

    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(result, indent=1) + '\n')
        print('wrote', args.out)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
