#!/usr/bin/env python3
"""build_dqi_variants_screen — build the `badboyhalo1801/qcc-variants-screen` kernel.

Step 2 of work/ACTIVE_BUILD.md (2026-12-14): screen the WIDTHS variants of the
DQI decoder (kalidenaiarys v10 window-rewrite pipeline, local sweep in
work/recon/dqi_variants_sweep.py, dataset badboyhalo1801/qcc-dqi-variants-screen)
at 8 salts with the UNMODIFIED official verifier, and write variants_screen.json
{sha12: {salt: {cost, val, ph, ...}}}.  SCREENING ONLY — no adoption, no submission.

Pre-registered adoption bar (recorded from work/ACTIVE_BUILD.md, applied by the
caller AFTER the screen, not by this kernel): zero-fail cost < 305,005,106,792.09
AND clean at >= 5/8 salts AND 0/0 errors at the default salt.

32 runs x ~170 s ~= 95 min inside the 12 h kernel budget.
"""
from __future__ import annotations

import ast
import json
import pathlib

DST = pathlib.Path('/tmp/opencode/kernel_variants_screen')
SALTS = ['', 'private-1', 'private-2', 'private-3',
         'private-4', 'private-5', 'private-6', 'private-7']
# top-2 proven-plan[8] + top-2 alternative-plan variants of the local sweep
# (work/recon/dqi_variants_2026-12-14.d856.json); static triples from the
# pipeline deltas on base d856de9b (318,962 static triples, 132,046,295 ops).
VARIANTS = [
    {'tag': 'w20_20_20_12', 'sha12': '5fc4beb44b07', 'static_triples': 318923,
     'widths': [20, 20, 20, 12], 'plan': [8], 'family': 'plan8'},
    {'tag': 'w20_20_20_12_p5_4', 'sha12': '7ea83acc1254', 'static_triples': 318923,
     'widths': [20, 20, 20, 12], 'plan': [5, 4], 'family': 'alt-plan'},
    {'tag': 'w20_20_20_12_p6_3', 'sha12': '57eafc8020e7', 'static_triples': 318923,
     'widths': [20, 20, 20, 12], 'plan': [6, 3], 'family': 'alt-plan'},
    {'tag': 'w20_20_20_14', 'sha12': '8e07e1864dde', 'static_triples': 318925,
     'widths': [20, 20, 20, 14], 'plan': [8], 'family': 'plan8'},
]

CELL1 = r'''# qcc-variants-screen (1/3) — setup: competition verifiers, variant dataset, sha gates
# Screening ONLY: run the UNMODIFIED verify_submission_dqi.py at 8 salts on the
# 4 WIDTHS variants of the DQI decoder (dataset qcc-dqi-variants-screen).
# Variants were generated locally by work/recon/dqi_variants_sweep.py from base
# d856de9bbe02 (kalidenaiarys v10 window-rewrite pipeline, Apache-2.0; DQI source
# Vladislav Lavrentev V16; original builder Syed Asad Ali).
import glob, hashlib, json, os, subprocess, sys, time
from pathlib import Path

T0 = time.time()
def log(*a): print(f'[{time.time()-T0:6.1f}s]', *a, flush=True)

COMP = next((p for p in ['/kaggle/input/competitions/google-verifiable-quantum-circuit-compilation',
                         '/kaggle/input/google-verifiable-quantum-circuit-compilation']
             if os.path.isdir(p + '/verifiers')), None)
if COMP is None:
    hits = [p for p in glob.glob('/kaggle/input/**', recursive=True)
            if os.path.isdir(p + '/verifiers')]
    COMP = hits[0]
VER, KICK = COMP + '/verifiers', COMP + '/kickmix'
# competition kickmix FIRST on PYTHONPATH or a stub without Circuit wins the import
sys.path[:0] = [KICK, VER]
log('COMP', COMP)

VARIANTS = __VARIANTS__
SALTS = __SALTS__
SHOTS = 102400  # official default draw size

# locate the variant kmb files by sha12 (names are mount-implementation detail)
by_sha12 = {}
for p in glob.glob('/kaggle/input/**/*.kmb', recursive=True):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 22), b''):
            h.update(chunk)
    by_sha12[h.hexdigest()[:12]] = p
log('attached kmb sha12s', sorted(by_sha12))

found = {}
for v in VARIANTS:
    p = by_sha12.get(v['sha12'])
    assert p, f"variant {v['tag']} sha12 {v['sha12']} NOT attached"
    found[v['sha12']] = p
    log(f"variant {v['tag']}: {p} ({os.path.getsize(p):,} B, static triples {v['static_triples']})")

script = VER + '/dqi/verify_submission_dqi.py'
assert os.path.isfile(script), 'verify_submission_dqi.py missing'
PY = KICK + ':' + VER + ':' + os.environ.get('PYTHONPATH', '')

SCREEN = {'salts': SALTS, 'shots': SHOTS, 'results': {},
          'variants': {v['sha12']: {k: v[k] for k in ('tag', 'widths', 'plan',
                                                      'static_triples', 'family')}
                       for v in VARIANTS}}
(Path('/kaggle/working') / 'variants_screen.json').write_text(json.dumps(SCREEN, indent=1))
print('=== SETUP-OK ===')
'''

CELL2 = r'''# qcc-variants-screen (2/3) — 8-salt verification loop, incremental JSON after every run
for v in VARIANTS:
    sha12, kmb = v['sha12'], found[v['sha12']]
    SCREEN['results'][sha12] = {}
    for salt in SALTS:
        key = salt or 'default'
        cmd = [sys.executable, script, kmb, '--num-shots', str(SHOTS)]
        if salt:
            cmd += ['--salt', salt]
        t = time.time()
        try:
            r = subprocess.run(cmd, capture_output=True, text=True,
                               env={**os.environ, 'PYTHONPATH': PY}, timeout=3600)
            out = (r.stdout or '') + '\n' + (r.stderr or '')
        except subprocess.TimeoutExpired:
            r, out = None, 'TIMEOUT'
        i, j = out.find('{'), out.rfind('}')
        res = {}
        if 0 <= i < j:
            try:
                p = json.loads(out[i:j + 1])
                res = p if isinstance(p, dict) else {}
            except Exception:
                pass
        rec = {'salt': key,
               'status': res.get('status'),
               'cost': res.get('score'),
               'val': res.get('value_errors'),
               'ph': res.get('phase_errors'),
               'toffoli_count': res.get('toffoli_count'),
               'rc': None if r is None else r.returncode,
               'sec': round(time.time() - t, 1),
               'raw_tail': out[-400:]}
        SCREEN['results'][sha12][key] = rec
        (Path('/kaggle/working') / 'variants_screen.json').write_text(
            json.dumps(SCREEN, indent=1))
        log(f"{v['tag']} [{key}] status={rec['status']} cost={rec['cost']} "
            f"val={rec['val']} ph={rec['ph']} ({rec['sec']}s)")
print('=== VERIFY-LOOP-DONE ===')
'''

CELL3 = r'''# qcc-variants-screen (3/3) — summary: clean counts, zero-fail floor, bar check
BAR_COST = 305005106792.09   # 45782483's zero-fail cost (pre-registered bar)
BAR_CLEAN = 5                # >= 5/8 salts clean
summary = {}
for v in VARIANTS:
    sha12 = v['sha12']
    recs = SCREEN['results'].get(sha12, {})
    clean = [k for k, r in recs.items()
             if r.get('status') == 'PASS' and not r.get('val') and not r.get('ph')]
    zerofail = [r['cost'] for r in recs.values()
                if not r.get('val') and not r.get('ph') and r.get('cost')]
    entry = {'tag': v['tag'], 'widths': v['widths'], 'plan': v['plan'],
             'static_triples': v['static_triples'], 'family': v['family'],
             'clean_salts': sorted(clean), 'clean_count': len(clean),
             'zero_fail_min_cost': min(zerofail) if zerofail else None,
             'default_salt': recs.get('default', {})}
    entry['meets_bar'] = bool(len(clean) >= BAR_CLEAN and zerofail
                              and min(zerofail) < BAR_COST)
    summary[sha12] = entry
    log(f"{v['tag']}: clean {len(clean)}/8 {sorted(clean)} "
        f"zero-fail min {entry['zero_fail_min_cost']} bar={entry['meets_bar']}")

SCREEN['summary'] = summary
(Path('/kaggle/working') / 'variants_screen.json').write_text(json.dumps(SCREEN, indent=1))
(Path('/kaggle/working') / 'variants_summary.json').write_text(json.dumps(summary, indent=1))
best = max(summary.values(), key=lambda e: (e['clean_count'],
                                            -(e['zero_fail_min_cost'] or 9e18)))
print('=== VARIANTS-SCREEN-DONE best:', best['tag'], best['clean_count'], '/8 clean',
      'zero-fail min', best['zero_fail_min_cost'], '===')
'''


def build_cell(cell: str) -> str:
    return cell.replace('__VARIANTS__', json.dumps(VARIANTS, indent=1)) \
               .replace('__SALTS__', repr(SALTS))


def main() -> None:
    DST.mkdir(parents=True, exist_ok=True)
    cells = [build_cell(c) for c in (CELL1, CELL2, CELL3)]
    for i, src in enumerate(cells):
        ast.parse(src)  # pre-push gate
    nb = {
        'cells': [{'cell_type': 'code', 'execution_count': None, 'metadata': {},
                   'outputs': [], 'source': c.splitlines(keepends=True)}
                  for c in cells],
        'metadata': {'kernelspec': {'display_name': 'Python 3', 'language': 'python',
                                    'name': 'python3'},
                     'language_info': {'name': 'python', 'version': '3.11.0'}},
        'nbformat': 4, 'nbformat_minor': 5,
    }
    ip = DST / 'variants-screen.ipynb'
    ip.write_text(json.dumps(nb, indent=1) + '\n')
    meta = {
        'id': 'badboyhalo1801/qcc-variants-screen',
        'title': 'QCC Variants Screen',
        'code_file': 'variants-screen.ipynb',
        'language': 'python', 'kernel_type': 'notebook', 'is_private': True,
        'enable_gpu': False, 'enable_tpu': False, 'enable_internet': True,
        'keywords': [],
        'dataset_sources': ['badboyhalo1801/qcc-dqi-variants-screen'],
        'competition_sources': ['google-verifiable-quantum-circuit-compilation'],
        'kernel_sources': [],
        'model_sources': [],
    }
    (DST / 'kernel-metadata.json').write_text(json.dumps(meta, indent=1) + '\n')
    checks = {
        'salts': f'SALTS = {SALTS!r}' in cells[0],
        'sha12 gates': all(v["sha12"] in cells[0] for v in VARIANTS),
        'official verifier': 'verify_submission_dqi.py' in cells[0],
        'kickmix-first PYTHONPATH': "KICK + ':' + VER" in cells[0],
        'loop uses them': "cmd = [sys.executable, script" in cells[1]
                          and "env={**os.environ, 'PYTHONPATH': PY}" in cells[1],
        'incremental json': 'variants_screen.json' in cells[1],
        'bar check': '305005106792.09' in cells[2],
    }
    for k, val in checks.items():
        print(f'  {k}: {val}')
    assert all(checks.values())
    print('built', ip, '- cells ast.parse OK')


if __name__ == '__main__':
    main()
