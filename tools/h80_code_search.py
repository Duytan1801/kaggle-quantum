#!/usr/bin/env python3
"""h80_code_search.py — local search over the 7-bit ANGLE-word CODE (H80).

PM-09 in work/recon/lit_chemistry_negative_results_2026-12-05.md is the only
unclosed chemistry route: "a different word code would change the rounding cost
that decided many chemistry closures". The monotone codes (sqrt/square) were
tested and are infeasible even with joint refit (error_1 66 mHa). This tool
searches SMALL perturbations of the identity code instead: swapping adjacent
quantisation indices, which leaves the global angle distribution intact and
changes only a few local words.

One metric (autoresearch contract in work/ACTIVE_BUILD.md): lambda_eff from the
UNMODIFIED official evaluate_words, requiring error_1, error_2 <= 0.02 and
E_gap >= 3.914898. Keep only if lambda_eff < 46.861532730627 (best public).

Usage:
  DFTHC_DATA=$PWD/work/toolchain PYTHONPATH=... python work/tools/h80_code_search.py \
    --tree work/trees/v162_kink_chem --minutes 25
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
ENGINE = (ROOT / 'work/gens/q2026_v154/chemistry/repo/.cache/'
                  'public_thembones_31679_2026-11-20/gen/chem/tools')
REFIT = ENGINE / 'chem_factor_refit_fixed.py'
RESULTS = ROOT / 'work/evo/results.tsv'
PY = ROOT / 'work/toolchain/venv/bin/python'
BEST_PUBLIC = 46.861532730627
BASE_LAM = 46.861869656187


def codes() -> list[tuple[str, dict]]:
    """Small perturbations of the identity 7-bit code: adjacent swaps."""
    out = []
    for a in (16, 32, 48, 64, 80, 96, 112):
        lut = list(range(128))
        lut[a], lut[a + 1] = lut[a + 1], lut[a]
        out.append((f'swap-{a}-{a+1}', {a: a + 1, a + 1: a}))
    return out


def metrics(npz: pathlib.Path) -> dict:
    sys.path[:0] = [str(ROOT / 'work/toolchain/verifiers'),
                    str(ROOT / 'work/toolchain/kickmix')]
    import numpy as np
    import dfthcsos.verify as V
    z = np.load(npz)
    inp = V.load_inputs({k: z[k] for k in z.files})
    m = V.evaluate_words(inp, z['angle_words'], z['tree_edges'], 7)
    return {k: float(m[k]) for k in ('lambda_eff', 'error_1', 'error_2', 'E_gap')}


def try_code(tree: pathlib.Path, name: str, swap: dict, work: pathlib.Path) -> dict:
    import numpy as np
    src = tree / 'dfthcsos'
    z = np.load(src / 'submission.npz')
    w = np.asarray(z['angle_words'])
    new = w.copy()
    for old, newv in swap.items():
        new[w == old] = newv
    indir = work / name / 'in'; outdir = work / name / 'out'
    indir.mkdir(parents=True, exist_ok=True)
    np.savez(indir / 'submission.npz',
             **{k: (new if k == 'angle_words' else z[k]) for k in z.files})
    for f in src.glob('angle_k_*.kmb'):
        shutil.copy(f, indir / f.name)
    env = dict(os.environ,
               DFTHC_DATA=str(ROOT / 'work/toolchain'),
               PYTHONPATH=':'.join([str(ROOT / 'work/toolchain/verifiers'),
                                    str(ROOT / 'work/toolchain/kickmix'),
                                    str(ROOT / 'work/tools/dfthc_refit')]))
    try:
        r = subprocess.run([str(PY), str(REFIT), str(indir), str(outdir),
                            '--outer', '5', '--inner', '80', '--rot-every', '3'],
                           capture_output=True, text=True, timeout=900, env=env)
        result = outdir / 'submission.npz'
        if r.returncode != 0 or not result.exists():
            return {'code': name, 'status': 'refit failed',
                    'note': (r.stdout + r.stderr)[-200:]}
        m = metrics(result)
        ok = m['error_1'] <= 0.02 and m['error_2'] <= 0.02 and m['E_gap'] >= 3.914898
        return {'code': name, 'status': 'pass' if ok else 'fail', **m}
    except Exception as e:                                   # noqa: BLE001
        return {'code': name, 'status': 'error', 'note': repr(e)[:200]}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--tree', default=str(ROOT / 'work/trees/v162_kink_chem'))
    ap.add_argument('--minutes', type=float, default=25.0)
    a = ap.parse_args()
    tree = pathlib.Path(a.tree).resolve()
    deadline = time.time() + a.minutes * 60
    best = {'lambda_eff': BASE_LAM, 'code': 'baseline'}
    rows = []
    with tempfile.TemporaryDirectory(dir='/tmp/opencode') as td:
        work = pathlib.Path(td)
        for name, swap in codes():
            if time.time() >= deadline:
                break
            r = try_code(tree, name, swap, work)
            rows.append(r)
            print(f'{name:14} {r["status"]:14} lambda_eff '
                  f'{r.get("lambda_eff", float("nan")):.8f} '
                  f'e1 {r.get("error_1", float("nan")):.6f} '
                  f'e2 {r.get("error_2", float("nan")):.6f}', flush=True)
            if (r['status'] == 'pass'
                    and r['lambda_eff'] < best['lambda_eff']):
                best = dict(r)
                print(f'  *** NEW BEST {best["lambda_eff"]:.8f}', flush=True)
    status = 'keep' if best['code'] != 'baseline' else 'discard'
    RESULTS.parent.mkdir(parents=True, exist_ok=True)
    with RESULTS.open('a') as f:
        f.write(f'\t{best["lambda_eff"]:.8f}\t{status}\t'
                f'h80-word-code-local-search: {len(rows)} adjacent-swap codes; '
                f'best={best["code"]} (baseline {BASE_LAM}) -- '
                f'best public to beat {BEST_PUBLIC}\n')
    print(json.dumps({'best': best, 'trials': len(rows), 'status': status}, indent=1))
    return 0 if status == 'keep' else 3


if __name__ == '__main__':
    raise SystemExit(main())