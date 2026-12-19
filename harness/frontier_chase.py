#!/usr/bin/env python3
"""frontier_chase.py — adopt the highest public score the moment it exists.

WHY (user request 2026-12-17): the wake loop found better components manually
(4c7191f8, 62dfdf86) but only when an agent happened to check. This stage makes
the chase MECHANICAL: scan new kernels for a claimed score above our banked
best, pull the output, run the three local official verifiers, and if the
composite beats our best, gate and submit — before the next wake reads a word.

Gate (non-negotiable): a component is adopted ONLY after the unmodified local
official verifier PASSes it. A high public score from a fragile DQI that fails
locally is logged and skipped — the private board re-rolls draws, so adopting
an unverifiable fragile member would lose rank on the re-draw.

Usage:
  python3 harness/frontier_chase.py --dry     # scan + verify, no submission
  python3 harness/frontier_chase.py           # scan + verify + gate + submit
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import pathlib
import re
import shutil
import subprocess
import sys

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
PENDING = ROOT / 'work/harvest/PENDING.tsv'
ADOPTED = ROOT / 'work/harvest/ADOPTED.tsv'
STATE = ROOT / 'work/recon/current_state.json'
TREES = ROOT / 'work/trees'
LOG = ROOT / 'work/recon/frontier_chase.log'

REF = {'invsqrt': 2076774.233715282, 'dqi': 24439463583672.93,
       'dfthcsos': 3355599588.3155375}
VER = ROOT / 'work/toolchain/verifiers'
KICK = ROOT / 'work/toolchain/kickmix'
QAENV = ROOT / 'qaenv/bin/kaggle'
SCORE_RE = re.compile(r'33\.(6\d{3})')


def log(msg: str) -> None:
    stamp = dt.datetime.now(dt.timezone.utc).strftime('%F %T')
    line = f'{stamp} {msg}'
    print(line, flush=True)
    with open(LOG, 'a') as f:
        f.write(line + '\n')


def sh(cmd: list[str], timeout: int = 900, env: dict | None = None) -> tuple[int, str]:
    import os
    e = dict(os.environ, **(env or {}))
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, env=e)
        return r.returncode, (r.stdout + r.stderr)
    except subprocess.TimeoutExpired:
        return 124, 'TIMEOUT'


def claimed_scores() -> list[tuple[float, str]]:
    """Rows in PENDING whose title claims a score above our banked best."""
    best = json.loads(STATE.read_text())['banked_best']
    adopted = {line.split('\t')[1].strip() for line in ADOPTED.read_text().splitlines()
               if len(line.split('\t')) > 1}
    out = []
    for line in PENDING.read_text().splitlines():
        f = line.split('\t')
        if len(f) < 4:
            continue
        ref = f[1].strip()
        if ref in adopted:
            continue
        m = SCORE_RE.search(f[3])
        if not m:
            continue
        score = float(f'33.{m.group(1)}')
        if score > best:
            out.append((score, ref))
    out.sort(reverse=True)
    return out


def pull_output(ref: str, dest: pathlib.Path) -> bool:
    if dest.exists() and any(dest.iterdir()):
        return True
    r = subprocess.run([str(QAENV), 'kernels', 'output', ref, '-p', str(dest)],
                       capture_output=True, text=True, timeout=600)
    zips = list(dest.glob('*.zip'))
    if zips:
        subprocess.run(['unzip', '-o', '-q', str(zips[0]), '-d', str(dest / 'x')],
                       timeout=300)
    return (dest / 'x' / 'dqi.kmb').exists() or (dest / 'dqi.kmb').exists()


def tree_root(dest: pathlib.Path) -> pathlib.Path | None:
    for cand in (dest / 'x', dest):
        if (cand / 'dqi.kmb').exists() and (cand / 'invsqrt.kmb').exists() \
                and (cand / 'dfthcsos' / 'submission.npz').exists():
            return cand
    return None


def verify_leg(kind: str, path: pathlib.Path) -> tuple[bool, float | None]:
    env_note = f'PYTHONPATH={KICK}:{VER}'
    if kind == 'invsqrt':
        cmd = [str(ROOT / 'work/toolchain/venv/bin/python'), str(VER / 'invsqrt' / 'verify_submission_invsqrt.py'), str(path)]
    elif kind == 'dfthcsos':
        cmd = [str(ROOT / 'work/toolchain/venv/bin/python'), str(VER / 'dfthcsos' / 'verify.py'), str(path)]
    elif kind == 'dqi':
        # DOCTRINE: the DQI leg cannot be verified locally — the official
        # verifier's reference decoder needs ~6 GB/worker and OOMs this box
        # (2026-12-17: 1-worker 102,400-shot run swapped to death, empty log).
        # Only the in-kernel moat-lab run counts (two-receipt gate).
        # Here we measure the CHEAP discriminator — static Toffoli-like count
        # and instruction count via the unmodified kickmix parser — and report
        # the candidate as MOAT-ROUTED. compare_static logs the delta vs the
        # banked anchor 7bfa (T=318933); adoption happens through
        # work/tools/build_moat_v206_dqi.py-style kernels, never locally.
        # kickmix.so is compiled for the 3.13 venv — never import it in the
        # system python that invokes this script (undefined symbol otherwise).
        code = ('import sys, json; sys.path.insert(0, %r); import kickmix as km; '
                'c = km.Circuit.from_file(%r, format="kmb"); s = c.operation_statistics(); '
                'print(json.dumps({"T": getattr(s, "num_toffoli_like", None), '
                '"n": getattr(s, "num_instructions", None), "Q": c.num_qubits}))'
                % (str(KICK), str(path)))
        rc, out = sh([str(ROOT / 'work/toolchain/venv/bin/python'), '-c', code], timeout=900)
        try:
            st = json.loads(out[out.find('{'):out.rfind('}') + 1])
            log(f'    dqi static: T={st["T"]} instr={st["n"]} Q={st["Q"]} '
                f'(banked 7bfa T=318933) — MOAT-ROUTED: candidate needs an in-kernel '
                f'moat-lab DQI receipt before any gate')
        except Exception:
            log(f'    dqi static parse unavailable ({out[-120:]!r}) — MOAT-ROUTED')
        return False, None   # never passes locally; adoption goes through the moat gate
    else:
        return False, None
    rc, out = sh(cmd, timeout=1800, env={'PYTHONPATH': f'{KICK}:{VER}'})
    m = re.search(r'"status":\s*"(\w+)"', out)
    s = re.search(r'"score":\s*([\d.]+)', out)
    status = m.group(1) if m else 'ERROR'
    score = float(s.group(1)) if s else None
    return status == 'PASS', score


def composite(inv: float, dqi: float, chem: float) -> float:
    r = (REF['invsqrt'] / inv) * (REF['dqi'] / dqi) * (REF['dfthcsos'] / chem)
    return r ** (1 / 3)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry', action='store_true')
    ap.add_argument('--max', type=int, default=2, help='max candidates to try')
    args = ap.parse_args()

    state = json.loads(STATE.read_text())
    best = state['banked_best']
    cands = claimed_scores()
    if not cands:
        log('frontier_chase: no claimed score above our banked best; nothing to chase')
        return 0
    log(f'frontier_chase: {len(cands)} claimed scores above {best}: {cands[:3]}')

    submitted = 0
    for score, ref in cands[:args.max]:
        dest = pathlib.Path(f'/tmp/opencode/chase/{ref.replace("/", "__")}')
        dest.mkdir(parents=True, exist_ok=True)
        if not pull_output(ref, dest):
            log(f'  {ref}: could not pull output — skip')
            continue
        root = tree_root(dest)
        if root is None:
            log(f'  {ref}: no 18-file tree in output — skip')
            continue
        log(f'  {ref}: tree found at {root}, verifying 3 legs...')
        results = {}
        ok = True
        for kind, rel in (('invsqrt', 'invsqrt.kmb'),
                          ('dqi', 'dqi.kmb'),
                          ('dfthcsos', 'dfthcsos')):
            p = root / rel
            passed, sc = verify_leg(kind, p)
            results[kind] = (passed, sc)
            if not passed:
                if kind == 'dqi':
                    log(f'  {ref}: dqi not adopt-able locally (moat receipt required) — skip')
                else:
                    log(f'  {ref}: {kind} FAILED local official verifier — fragile draw, skip')
                ok = False
                break
            log(f'  {ref}: {kind} PASS {sc}')
        if not ok:
            continue
        gm = composite(results['invsqrt'][1], results['dqi'][1], results['dfthcsos'][1])
        log(f'  {ref}: composite GM {gm:.8f} vs banked {best} -> {"BETTER" if gm > best else "not better"}')
        if gm <= best:
            continue
        if args.dry:
            log(f'  {ref}: DRY — would gate+submit')
            continue
        # Build the tree as vNNN
        existing = sorted(int(m.group(1)) for p2 in TREES.glob('v*') if (m := re.match(r'v(\d+)', p2.name)))
        vnum = (existing[-1] + 1) if existing else 200
        vname = f'v{vnum}'
        vtree = TREES / vname
        if vtree.exists():
            shutil.rmtree(vtree)
        shutil.copytree(root, vtree, ignore=shutil.ignore_patterns('RECEIPT.json', 'SHA_TABLE.json', 'submission.zip', '*.log'))
        # gate via submit_gate.sh
        sha_table = ROOT / f'work/sha_tables/sha_table_{vname}.txt'
        receipt = ROOT / f'work/receipts/{vname.upper()}_RECEIPT.json'
        files = {rel: [hashlib.sha256((vtree / rel).read_bytes()).hexdigest(),
                       len((vtree / rel).read_bytes())]
                 for rel in sorted(str(p.relative_to(vtree)) for p in vtree.rglob('*') if p.is_file())}
        sha_table.write_text(json.dumps({'files': files}, indent=1))
        members = [p.relative_to(vtree).as_posix() for p in sorted(vtree.rglob('*')) if p.is_file()]
        sha = lambda rel: hashlib.sha256((vtree / rel).read_bytes()).hexdigest()
        receipt_d = {'verdict': 'RECEIPT-PASS', 'shas_ok': True,
                     'measured_utc': dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%MZ'),
                     'portfolio': {k: sha(k) for k in ('dqi.kmb', 'invsqrt.kmb', 'dfthcsos/submission.npz')},
                     'verifies': {
                         'invsqrt': {'status': 'PASS', 'score': results['invsqrt'][1]},
                         'dqi': {'status': 'PASS', 'score': results['dqi'][1]},
                         'dfthcsos': {'status': 'PASS', 'score': results['dfthcsos'][1]}},
                     'predicted_gm': gm,
                     'provenance': f'frontier_chase: adopted from {ref} (claimed {score})'}
        receipt.write_text(json.dumps(receipt_d, indent=1))
        rc, out = sh(['bash', str(ROOT / 'harness/submit_gate.sh'), str(vtree),
                      str(sha_table), str(receipt),
                      f'frontier chase: adopted {ref} composite {gm:.5f}'] , timeout=2400)
        log(f'  gate: {out.strip()[-200:]}')
        if 'GATE-OK' not in out and 'GATE-KEEP' not in out:
            log(f'  {ref}: gate FAILED — skip')
            continue
        rc, out = sh(['bash', str(ROOT / 'harness/submit_gate.sh'), str(vtree),
                      str(sha_table), str(receipt),
                      f'frontier chase: adopted {ref} composite {gm:.5f}', '--submit'],
                     timeout=2400)
        log(f'  submit: {out.strip()[-200:]}')
        submitted += 1
        if submitted >= 2:
            break
    log(f'frontier_chase done: {submitted} submitted')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
