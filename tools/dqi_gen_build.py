#!/usr/bin/env python3
"""dqi_gen_build.py — build a DQI from the durable public generator source.

WHY
---
2026-12-08: `work/gens/b05204047elias/dqi_889q_generator` (Apache-2.0) is a
REPRODUCIBLE DQI generator (5 integration variants, each ~130-170 s), which
ACTIVE_BUILD had listed as a non-existent capability.  This wrapper prepares the
same root the vendor's `build.sh` does (copy `src/`, install the host kickmix +
official verifier where the pinned sources expect them) and then runs ONE of the
integration variants, reporting the built circuit's measured (Q, static Toffoli,
bytes, sha256) so the lab can price it.

Usage:
  python3 work/tools/dqi_gen_build.py --variant integration_v7 --work /tmp/x
  python3 work/tools/dqi_gen_build.py --variant integration_v6 --work /tmp/x --keep
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
SRC = ROOT / 'work/gens/b05204047elias_dqi_889q_generator/dqi_source'
KICK = ROOT / 'work/toolchain/kickmix'
VER = ROOT / 'work/toolchain/verifiers'
PY = ROOT / 'work/toolchain/venv/bin/python'
# Measured peak RSS of a full variant build is ~366 MB; the vendor's 4 GB/4 GB
# guard aborts on a busy host, so the defaults here are realistic, not generous.
RSS_SOFT = 1_500_000_000
AVAILABLE_RESERVE = 400_000_000
VARIANTS = ('integration_v4', 'integration_v5', 'integration_v5b',
            'integration_v6', 'integration_v7')


def sha256(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def build(variant: str, work: pathlib.Path, keep: bool = False,
          source: pathlib.Path | None = None) -> dict:
    if variant not in VARIANTS:
        return {'status': 'BAD_VARIANT', 'note': f'{variant} not in {VARIANTS}'}
    src_root = source or SRC
    stage = work / variant
    stage.mkdir(parents=True, exist_ok=True)
    root = stage / 'root'
    if not root.is_dir():
        shutil.copytree(src_root / 'src', root)
        subprocess.run(['chmod', '-R', 'u+w', str(root)], check=False)
        official = root / 'pro1_controller_bundle/1_task/official'
        official.mkdir(parents=True, exist_ok=True)
        (root / 'pro1_controller_bundle/1_task/verifiers/dqi').mkdir(
            parents=True, exist_ok=True)
        shutil.copy2(KICK / 'kickmix.so', official / 'kickmix.so')
        shutil.copy2(VER / 'dqi/verify_submission_dqi.py',
                     root / 'pro1_controller_bundle/1_task/verifiers/dqi/'
                     'verify_submission_dqi.py')
    out = stage / 'dqi.kmb'
    logs = stage / 'logs'
    if out.exists():
        out.unlink()
    if logs.exists():
        shutil.rmtree(logs)
    cmd = [str(PY), '-B', f'controller_work/after_v3/{variant}/gen_dqi.py',
           '--output', str(out), '--log-directory', str(logs),
           # The vendor default (4 GB soft / 4 GB reserve) aborts builds on a
           # busy host even though the real peak RSS is ~366 MB.  The guard is a
           # safety rail, not a resource need; lower it and keep the peak logged.
           '--rss-soft', str(int(RSS_SOFT)),
           '--available-reserve', str(int(AVAILABLE_RESERVE))]
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=2400,
                       cwd=str(root))
    res = {'variant': variant, 'rc': p.returncode,
           'stderr_tail': p.stderr[-1500:]}
    # The wrapper prints the real command and the real builder writes a report.
    for report in sorted(logs.glob('**/build.json'), reverse=True) + \
            sorted(logs.glob('build-status.json'), reverse=True):
        try:
            d = json.loads(report.read_text())
        except Exception:                                   # noqa: BLE001
            continue
        res['report'] = str(report.relative_to(stage))
        res['Q'] = d.get('Q') or d.get('num_qubits')
        res['static_T'] = d.get('static_T')
        res['bytes'] = d.get('bytes')
        res['sha256'] = d.get('sha256')
        if d.get('status'):
            res['report_status'] = d['status']
        break
    if out.exists():
        res['built'] = True
        res['kmb'] = str(out)
        res['Q'] = res.get('Q')
        res['bytes'] = res.get('bytes') or out.stat().st_size
        res['sha256'] = res.get('sha256') or sha256(out)
        sys.path.insert(0, str(KICK))
        try:
            import kickmix as km
            c = km.Circuit.from_file(str(out), 'kmb')
            st = c.operation_statistics()
            res['Q'] = int(c.num_qubits)
            res['static_T'] = int(getattr(st, 'num_toffoli_like', 0))
            res['ops'] = int(getattr(st, 'num_instructions', 0))
            res['status'] = 'MEASURED'
        except Exception as e:                              # noqa: BLE001
            res['stats_error'] = repr(e)[:200]
            res['status'] = 'BUILT_NO_STATS'
    else:
        res['status'] = 'BUILD_FAILED'
        res['error'] = (p.stderr or p.stdout)[-1500:]
    if not keep and out.exists():
        out.unlink()          # 400 MB per variant: price it, do not keep it
    return res


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--variant', default='integration_v7')
    ap.add_argument('--source', default='',
                    help='override the generator source root (for knob experiments)')
    ap.add_argument('--work', required=True)
    ap.add_argument('--keep', action='store_true',
                    help='keep the built multi-hundred-MB kmb (default: delete '
                         'after measuring, since /tmp has a 2 GB budget)')
    a = ap.parse_args()
    src = pathlib.Path(a.source) if a.source else None
    res = build(a.variant, pathlib.Path(a.work), a.keep, source=src)
    out = pathlib.Path(a.work) / a.variant / 'gen_result.json'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))
    return 0 if res.get('status') in ('MEASURED', 'BUILT_NO_STATS') else 2


if __name__ == '__main__':
    raise SystemExit(main())