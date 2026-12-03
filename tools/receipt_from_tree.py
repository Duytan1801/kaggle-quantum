#!/usr/bin/env python3
"""receipt_from_tree.py — the generic three-leg verifier harness (capability audit).

WHY
---
The campaign had ~45 hand-authored `build_moat_vNNN.py` files, a hash-only
`submit_gate.sh`, and a *predictor* (`work/l1/score_portfolio.py`) — but no
generic tool that takes arbitrary public bytes and produces an HONEST three-leg
receipt. Every adoption therefore required a human to author a one-off builder,
which is why 2,113 release verdicts produced 0 new mechanisms.

This is that primitive. Give it any 18-file tree and it:
  1. verifies the exact member shas against a supplied table (optional),
  2. runs the THREE UNMODIFIED official verifiers on those exact bytes,
  3. writes an honest receipt (status + score per leg, GM, and the prediction
     error if a sha table was supplied),
  4. never claims a score from a verdict note or a notebook title.

Usage
-----
    PYTHONPATH=work/toolchain/verifiers:work/toolchain/kickmix \\
      python work/tools/receipt_from_tree.py <tree-dir> --out work/receipts/FOO.json
    ... --fast          # 4096 DQI shots for triage only (never a submission receipt)
    ... --table <sha-table.json>

Exit: 0 = all three legs PASS, 3 = any leg FAIL (receipt still written).
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import math
import pathlib
import subprocess
import sys
import time

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
VER = ROOT / 'work/toolchain/verifiers'
PY = ROOT / 'work/toolchain/venv/bin/python'
REF = {'invsqrt': 2076774.233715282, 'dqi': 24439463583672.93,
       'dfthcsos': 3355599588.3155365}
MEMBERS = ('invsqrt.kmb', 'dqi.kmb', 'dfthcsos/submission.npz')


def sha(p: pathlib.Path) -> str:
    h = hashlib.sha256()
    with p.open('rb') as f:
        for c in iter(lambda: f.read(1 << 20), b''):
            h.update(c)
    return h.hexdigest()


def parse_json(out: str) -> dict | None:
    dec = json.JSONDecoder()
    for i, ch in enumerate(out):
        if ch != '{':
            continue
        try:
            obj, _ = dec.raw_decode(out[i:])
            if isinstance(obj, dict) and 'status' in obj:
                return obj
        except json.JSONDecodeError:
            continue
    return None


def env() -> dict:
    import os
    return dict(os.environ, PYTHONPATH=f'{VER}:{VER.parent / "kickmix"}')


def run_verifier(cmd: list[str], cwd: pathlib.Path, timeout: int) -> tuple[dict, str]:
    t = time.time()
    try:
        r = subprocess.run([str(PY)] + cmd, cwd=str(cwd), env=env(),
                           capture_output=True, text=True, timeout=timeout)
        out = r.stdout + r.stderr
        d = parse_json(out)
        if d is None:
            d = {'status': 'NO_JSON', 'tail': out[-600:], 'rc': r.returncode}
    except subprocess.TimeoutExpired:
        d = {'status': 'TIMEOUT', 'tail': f'> {timeout}s'}
    d['elapsed_s'] = round(time.time() - t, 1)
    return d, json.dumps(d)[:1400]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('tree', type=pathlib.Path)
    ap.add_argument('--out', type=pathlib.Path, default=None)
    ap.add_argument('--table', type=pathlib.Path, default=None)
    ap.add_argument('--fast', action='store_true',
                    help='4096 DQI shots for triage only -- NOT a submission receipt')
    ap.add_argument('--dqi-shots', type=int, default=None)
    ap.add_argument('--timeout', type=int, default=7200)
    a = ap.parse_args()

    tree = a.tree.resolve()
    if not tree.is_dir():
        print(f'not a directory: {tree}', file=sys.stderr)
        return 3
    shots = a.dqi_shots or (4096 if a.fast else 102400)

    # 1. shas, and optional table check before spending hours on the verifiers
    shas = {}
    for name in MEMBERS:
        p = tree / name
        shas[name] = {'sha256': sha(p), 'bytes': p.stat().st_size} if p.is_file() else None
    shas_ok = None
    if a.table:
        tab = json.loads(a.table.read_text())
        entries = tab['files'] if 'files' in tab else tab
        shas_ok = True
        for name, v in shas.items():
            want = entries.get(name)
            if isinstance(want, list):
                want = want[0]
            elif isinstance(want, dict):
                want = want.get('sha256')
            if not v or want != v['sha256']:
                shas_ok = False
                print(f'MISMATCH {name}: tree {v and v["sha256"][:16]} '
                      f'table {str(want)[:16]}', file=sys.stderr)
        if not shas_ok:
            print('refusing to verify: sha table mismatch', file=sys.stderr)
            return 3

    # 2. the three UNMODIFIED official verifiers on the exact bytes
    v = {}
    v['invsqrt'], _ = run_verifier(
        ['invsqrt/verify_submission_invsqrt.py', str(tree / 'invsqrt.kmb')],
        VER, a.timeout)
    v['dqi'], _ = run_verifier(
        ['dqi/verify_submission_dqi.py', str(tree / 'dqi.kmb'),
         '--num-shots', str(shots), '--batch-size', '256', '--max-workers', '6'],
        VER, a.timeout)
    v['dfthcsos'], _ = run_verifier(
        ['dfthcsos/verify.py', str(tree / 'dfthcsos')], VER, a.timeout)

    # 3. one metric, computed from the measured costs
    costs = {k: val.get('score') for k, val in v.items()}
    complete = all(isinstance(c, (int, float)) and math.isfinite(c) for c in costs.values())
    gm = (math.prod(REF[k] / costs[k] for k in REF) ** (1.0 / 3.0)) if complete else None
    ratios = ({k: REF[k] / costs[k] for k in REF} if complete else {})
    all_pass = all(v[k].get('status') == 'PASS' for k in v)

    rec = {
        'tree': str(tree),
        'measured_utc': dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds'),
        'mode': 'FAST-TRIAGE (not a submission receipt)' if a.fast and shots < 102400
                else 'FULL',
        'dqi_shots': shots,
        'shas': shas,
        'shas_ok': shas_ok,
        'verifies': v,
        'ratios': ratios,
        'predicted_gm': gm,
        'all_pass': all_pass,
    }
    out = a.out or (ROOT / 'work/receipts' / f'{tree.name}_RECEIPT.json')
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(rec, indent=1, sort_keys=True))
    print(f'receipt: {out}')
    print(f'  invsqrt  {v["invsqrt"].get("status"):<8} {costs["invsqrt"]}')
    print(f'  dqi      {v["dqi"].get("status"):<8} {costs["dqi"]} '
          f'(val {v["dqi"].get("value_errors")}, ph {v["dqi"].get("phase_errors")})')
    print(f'  chem     {v["dfthcsos"].get("status"):<8} {costs["dfthcsos"]}')
    print(f'  GM       {gm}   all_pass={all_pass}')
    return 0 if all_pass else 3


if __name__ == '__main__':
    raise SystemExit(main())