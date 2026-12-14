#!/usr/bin/env python3
"""build_dqi_variants_batch2 — build the `badboyhalo1801/qcc-variants-screen2` kernel.

Batch 2 of the DQI variant ticket factory (2026-12-14). Unlike batch 1, this
kernel uploads ONLY the 1 GB base `d856de9b` (dataset badboyhalo1801/qcc-d856-base)
and GENERATES six NEW variants in-kernel with the embedded kalidenaiarys-v10
window-rewrite builder (work/recon/dqi_builder_lib.py). Each generated kmb is
sha-gated against the local sha256, then screened at 8 salts with the UNMODIFIED
official verifier. Nothing is adopted or submitted; screening only.

48 runs x ~300 s ~= 4 h, inside the 12 h kernel limit. `variants_screen2.json`
is rewritten after EVERY run so a timeout still leaves partial results.
"""
from __future__ import annotations

import ast
import json
import pathlib

DST = pathlib.Path('/tmp/opencode/kernel_variants_screen2')
BUILDER_SRC = pathlib.Path('/home/bandoc/Downloads/opencode/work/recon/dqi_builder_lib.py').read_text()

BASE_SHA256 = 'd856de9bbe021afad4a9f86698dc5966fcc1d2de575bd5933ee51a8bf1222f01'
SALTS = ['', 'private-1', 'private-2', 'private-3',
         'private-4', 'private-5', 'private-6', 'private-7']

# Six NEW semantically-valid variants (n1..n3 pinned to 20; the conjunction is
# ws[:20] per the de246c public receipt — changing n1..n3 changes the decoder's
# function). Free degrees of freedom: prefix n4 in [12,16] and the phase_check
# group plan. All non-[8] plans passed the exhaustive 2^20 check_oracle locally.
# Local build evidence: work/recon/dqi_variants_batch2_local.json.
VARIANTS = [
    {'tag': 'w20_20_20_13_p5_4', 'widths': [20, 20, 20, 13], 'plan': [5, 4],
     'sha12': '007f53ae6009',
     'sha256': '007f53ae6009f70a027902fa6c0d1512f62d03ee64afb00dc4d01a8d20f49157',
     'static_triples': 318924, 'size': 1014608643, 'family': 'alt-plan'},
    {'tag': 'w20_20_20_13_p6_3', 'widths': [20, 20, 20, 13], 'plan': [6, 3],
     'sha12': '460e8cffcda8',
     'sha256': '460e8cffcda8049e19176937fcd224c05a50713309647b735325fccb1d95c070',
     'static_triples': 318924, 'size': 1014608643, 'family': 'alt-plan'},
    {'tag': 'w20_20_20_14_p5_4', 'widths': [20, 20, 20, 14], 'plan': [5, 4],
     'sha12': '4a335f2bf89a',
     'sha256': '4a335f2bf89a5eb7fe503386b928ae055f035d1265ef5ac82759760ba7783e96',
     'static_triples': 318925, 'size': 1014608698, 'family': 'alt-plan'},
    {'tag': 'w20_20_20_14_p6_3', 'widths': [20, 20, 20, 14], 'plan': [6, 3],
     'sha12': '1be036f94c09',
     'sha256': '1be036f94c09faf77a0e36595cbfd3ec0a23d609e157dc307ba33f244cd0e08f',
     'static_triples': 318925, 'size': 1014608698, 'family': 'alt-plan'},
    {'tag': 'w20_20_20_15_p6_3', 'widths': [20, 20, 20, 15], 'plan': [6, 3],
     'sha12': '4af58c02e0ba',
     'sha256': '4af58c02e0ba1b0c9f0b4f19fbb8bda9d5739314e5cd8fc6588c015698beaa60',
     'static_triples': 318926, 'size': 1014608753, 'family': 'alt-plan'},
    {'tag': 'w20_20_20_15_p8', 'widths': [20, 20, 20, 15], 'plan': [8],
     'sha12': 'eefcbf34123d',
     'sha256': 'eefcbf34123d9ef2fbe57c455ea4007b73e1b5a0c47c18b6080d73a2a741d54e',
     'static_triples': 318926, 'size': 1014608840, 'family': 'plan8-control'},
]

CELL1 = r'''# qcc-variants-screen2 (1/3) — setup: verifiers, base dataset, embedded builder
# Screening ONLY. Generate six DQI WIDTHS/plan variants IN-KERNEL from the single
# 1 GB base d856de9b (dataset badboyhalo1801/qcc-d856-base), sha-gate each, then
# run the UNMODIFIED verify_submission_dqi.py at 8 salts.
# Builder: Apache-2.0 kalidenaiarys v10 window-rewrite pipeline; DQI source
# Vladislav Lavrentev V16; original builder Syed Asad Ali.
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
    assert hits, 'competition verifiers not found'
    COMP = hits[0]
VER, KICK = COMP + '/verifiers', COMP + '/kickmix'
# competition kickmix FIRST on PYTHONPATH (a stub without Circuit wins otherwise)
sys.path[:0] = [KICK, VER]
log('COMP', COMP)

BASE_SHA256 = __BASE_SHA__
VARIANTS = __VARIANTS__
SALTS = __SALTS__
SHOTS = 102400  # official default draw size

def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 22), b''):
            h.update(chunk)
    return h.hexdigest()

bases = [p for p in glob.glob('/kaggle/input/**/*.kmb', recursive=True)
         if os.path.getsize(p) == 1014611760]
assert bases, 'base dqi.kmb not mounted'
base = next((p for p in bases if sha256(p) == BASE_SHA256), None)
assert base, f'no base with sha256 {BASE_SHA256}; got {[(p, sha256(p)[:12]) for p in bases]}'
log('base', base, 'sha12', BASE_SHA256[:12])

# materialize the embedded builder (kept identical to work/recon/dqi_builder_lib.py)
WORK = Path('/kaggle/working')
(WORK / 'dqi_builder_lib.py').write_text(__BUILDER_SRC__)
sys.path.insert(0, str(WORK))
from dqi_builder_lib import Builder  # noqa: E402
b = Builder(base, check_sha=BASE_SHA256)
log(f'Builder ready: ops={b.base_ops:,} static_triples={b.base_triples:,}')

script = VER + '/dqi/verify_submission_dqi.py'
assert os.path.isfile(script), 'verify_submission_dqi.py missing'
PY = KICK + ':' + VER + ':' + os.environ.get('PYTHONPATH', '')

SCREEN = {
    'salts': SALTS, 'shots': SHOTS, 'base_sha256': BASE_SHA256,
    'mode': 'in-kernel generation from single base',
    'results': {},
    'variants': {v['sha12']: {k: v[k] for k in ('tag', 'widths', 'plan',
                                               'static_triples', 'family', 'sha256')}
                 for v in VARIANTS},
}
(WORK / 'variants_screen2.json').write_text(json.dumps(SCREEN, indent=1))
print('=== SETUP-OK ===')
'''

CELL2 = r'''# qcc-variants-screen2 (2/3) — build, sha-gate, 8-salt verify each variant
for v in VARIANTS:
    sha12, tag = v['sha12'], v['tag']
    dest = str(WORK / (tag + '.kmb'))
    SCREEN['results'][sha12] = {}
    (WORK / 'variants_screen2.json').write_text(json.dumps(SCREEN, indent=1))
    try:
        plans = {int(n): p for n, p in v.get('plans', {'20': v['plan']}).items()}
        for n, plan in plans.items():
            if plan != [8]:
                b.check_oracle(plan, n=n)
        t = time.time()
        b.build_candidate(tuple(v['widths']), plans, dest)
        got = sha256(dest)
        assert got == v['sha256'], (f'{tag} sha mismatch {got} != {v["sha256"]}')
        log(f'{tag}: built {os.path.getsize(dest):,} B sha12={got[:12]} '
            f'({time.time()-t:.1f}s) oracle=PASS')
        for salt in SALTS:
            key = salt or 'default'
            cmd = [sys.executable, script, dest, '--num-shots', str(SHOTS)]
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
            rec = {'salt': key, 'status': res.get('status'), 'cost': res.get('score'),
                   'val': res.get('value_errors'), 'ph': res.get('phase_errors'),
                   'toffoli_count': res.get('toffoli_count'),
                   'rc': None if r is None else r.returncode,
                   'sec': round(time.time() - t, 1), 'raw_tail': out[-400:]}
            SCREEN['results'][sha12][key] = rec
            (WORK / 'variants_screen2.json').write_text(json.dumps(SCREEN, indent=1))
            log(f'{tag} [{key}] status={rec["status"]} cost={rec["cost"]} '
                f'val={rec["val"]} ph={rec["ph"]} ({rec["sec"]}s)')
    except Exception as e:
        SCREEN['results'][sha12]['build_error'] = f'{type(e).__name__}: {e}'[:400]
        (WORK / 'variants_screen2.json').write_text(json.dumps(SCREEN, indent=1))
        log(f'{tag}: BUILD/SHA FAIL {type(e).__name__}: {e}')
    finally:
        if os.path.exists(dest):
            os.remove(dest)  # keep /kaggle/working under the disk cap
print('=== VERIFY-LOOP-DONE ===')
'''

CELL3 = r'''# qcc-variants-screen2 (3/3) — summary: clean counts, zero-fail floor, bar
BAR_COST = 305005106792.09   # 45782483's zero-fail cost (pre-registered bar)
BAR_CLEAN = 5                # >= 5/8 salts clean
summary = {}
for v in VARIANTS:
    sha12 = v['sha12']
    recs = {k: r for k, r in SCREEN['results'].get(sha12, {}).items()
            if isinstance(r, dict) and 'status' in r}
    clean = [k for k, r in recs.items()
             if r.get('status') == 'PASS' and not r.get('val') and not r.get('ph')]
    zerofail = [r['cost'] for r in recs.values()
                if not r.get('val') and not r.get('ph') and r.get('cost')]
    entry = {'tag': v['tag'], 'widths': v['widths'], 'plan': v['plan'],
             'static_triples': v['static_triples'], 'family': v['family'],
             'clean_salts': sorted(clean), 'clean_count': len(clean),
             'near_bank_7_8': len(clean) >= 7,
             'zero_fail_min_cost': min(zerofail) if zerofail else None,
             'default_salt': recs.get('default', {}),
             'build_error': SCREEN['results'].get(sha12, {}).get('build_error')}
    entry['meets_bar'] = bool(len(clean) >= BAR_CLEAN and zerofail
                              and min(zerofail) < BAR_COST)
    summary[sha12] = entry
    log(f'{v["tag"]}: clean {len(clean)}/8 {sorted(clean)} '
        f'zero-fail min {entry["zero_fail_min_cost"]} bar={entry["meets_bar"]}')

SCREEN['summary'] = summary
(WORK / 'variants_screen2.json').write_text(json.dumps(SCREEN, indent=1))
(WORK / 'variants_summary2.json').write_text(json.dumps(summary, indent=1))
done = [e for e in summary.values() if e['clean_count'] or e['build_error']]
best = max(done or summary.values(),
           key=lambda e: (e['clean_count'], -(e['zero_fail_min_cost'] or 9e18)))
print('=== VARIANTS-SCREEN2-DONE best:', best['tag'], best['clean_count'], '/8 clean',
      'zero-fail min', best['zero_fail_min_cost'], '===')
'''


def build_cell(cell: str) -> str:
    return (cell.replace('__BASE_SHA__', repr(BASE_SHA256))
                .replace('__SALTS__', repr(SALTS))
                .replace('__VARIANTS__', json.dumps(VARIANTS, indent=1))
                .replace('__BUILDER_SRC__', repr(BUILDER_SRC)))


def main() -> None:
    DST.mkdir(parents=True, exist_ok=True)
    cells = [build_cell(c) for c in (CELL1, CELL2, CELL3)]
    for i, src in enumerate(cells):
        ast.parse(src)
    nb = {
        'cells': [{'cell_type': 'code', 'execution_count': None, 'metadata': {},
                   'outputs': [], 'source': c.splitlines(keepends=True)}
                  for c in cells],
        'metadata': {'kernelspec': {'display_name': 'Python 3', 'language': 'python',
                                    'name': 'python3'},
                     'language_info': {'name': 'python', 'version': '3.11.0'}},
        'nbformat': 4, 'nbformat_minor': 5,
    }
    ip = DST / 'variants-screen2.ipynb'
    ip.write_text(json.dumps(nb, indent=1) + '\n')
    meta = {
        'id': 'badboyhalo1801/qcc-variants-screen2',
        'title': 'QCC Variants Screen 2 (in-kernel generation)',
        'code_file': 'variants-screen2.ipynb',
        'language': 'python', 'kernel_type': 'notebook', 'is_private': True,
        'enable_gpu': False, 'enable_tpu': False, 'enable_internet': True,
        'keywords': [],
        'dataset_sources': ['badboyhalo1801/qcc-d856-base'],
        'competition_sources': ['google-verifiable-quantum-circuit-compilation'],
        'kernel_sources': [], 'model_sources': [],
    }
    (DST / 'kernel-metadata.json').write_text(json.dumps(meta, indent=1) + '\n')
    checks = {
        '6 distinct variants': len({v['sha12'] for v in VARIANTS}) == 6,
        'base dataset only': meta['dataset_sources'] == ['badboyhalo1801/qcc-d856-base'],
        'base sha gate': BASE_SHA256 in cells[0],
        'kickmix-first PYTHONPATH': "sys.path[:0] = [KICK, VER]" in cells[0],
        'embedded builder': 'class Builder:' in cells[0],
        'in-kernel build': 'b.build_candidate(' in cells[1],
        'sha gate per variant': "got == v['sha256']" in cells[1],
        '8 salts': "SALTS = " + repr(SALTS) in cells[0],
        'official verifier': 'verify_submission_dqi.py' in cells[0],
        'incremental json': 'variants_screen2.json' in cells[1],
        'summary + bar': '305005106792.09' in cells[2],
        'disk cleanup': 'os.remove(dest)' in cells[1],
    }
    for k, val in checks.items():
        print(f'  {k}: {val}')
    assert all(checks.values())
    print('built', ip, '- cells ast.parse OK')


if __name__ == '__main__':
    main()
