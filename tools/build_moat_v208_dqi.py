#!/usr/bin/env python3
"""build_moat_v208_dqi.py — official DQI receipt for the v208 best-of-breed tree.

v208 = seven-controls DQI 480869d9 (static T=318,871, −62 vs banked 7bfa=318,933,
measured locally with the unmodified kickmix parser) + invsqrt 339c2325 (local
PASS 60,094.0218) + chemistry 62dfdf86 (local PASS 244,110,342.671).

The DQI leg CANNOT be verified locally (the 6 GB reference decoder OOMs this
7 GB box), so per campaign doctrine the receipt comes from an in-kernel moat-lab
run: this kernel sha-gates ALL 18 tree files from the snapshot dataset
badboyhalo1801/qcc-release-v208, then runs the UNMODIFIED
verifiers/dqi/verify_submission_dqi.py at its official defaults (102,400 shots)
at ALL EIGHT salts (default + private-1..7) — the salt-robustness standard the
banked anchor 7bfa is held to (zero failures across all observed periods).

Receipt: /kaggle/working/v208_dqi_receipt.json + stdout marker
=== V206-DQI-RECEIPT-PASS|FAIL === (PASS requires 8/8 salts PASS with 0 errors).

Usage: python3 work/tools/build_moat_v208_dqi.py
Then:  kaggle kernels push -p /tmp/opencode/kernel_v208_dqi
"""
from __future__ import annotations

import ast
import hashlib
import json
import pathlib

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
DST = pathlib.Path('/tmp/opencode/kernel_v208_dqi')
DST.mkdir(parents=True, exist_ok=True)

TABLE = json.loads((ROOT / 'work/sha_tables/sha_table_v208.txt').read_text())
FILES = TABLE['files']  # rel path -> [sha256, bytes]
CAND_DQI = FILES['dqi.kmb'][0]

CELL = r'''# moat-lab v208 — official DQI receipt, 8-salt robustness, on the snapshot dataset.
import glob, hashlib, json, os, subprocess, sys, time
from pathlib import Path

T0 = time.time()
def log(*a): print(f'[{time.time()-T0:6.1f}s]', *a, flush=True)

COMP = next(p for p in ['/kaggle/input/competitions/google-verifiable-quantum-circuit-compilation',
                        '/kaggle/input/google-verifiable-quantum-circuit-compilation']
             if os.path.isdir(p + '/verifiers'))
VER, KICK = COMP + '/verifiers', COMP + '/kickmix'
sys.path[:0] = [KICK, VER]

# ---- 18-file sha gate on the snapshot dataset (flattened __ names) ----------
TABLE = json.loads(r''' + repr(json.dumps(FILES)) + r''')
# Scope to OUR dataset dir: /kaggle/input also contains the competition's
# sample_submission files, whose names collide (invsqrt.kmb etc.) and whose
# sizes may exceed ours — max(size) then picks the WRONG bytes (v1 failure:
# SHA GATE FAILED invsqrt.kmb e2bf8eb6 != 339c2325).
root = Path('/kaggle/input')
log('INPUT DIRS:', [p.name for p in root.iterdir()])
# Robust to Kaggle's mount-dir slugification AND collisions with the
# competition's sample_submission: search every input dir and accept only a
# byte-exact sha match (v1 failure: dataset dir name assumed literally).
found = {}
for rel, spec in TABLE.items():
    hits = list(root.glob('**/' + rel.replace('/', '__'))) + list(root.glob('**/' + rel))
    good = [p for p in hits if p.is_file()
            and hashlib.sha256(p.read_bytes()).hexdigest() == spec[0]]
    assert good, (f'SHA GATE FAILED {rel}: {len(hits)} candidates, '
                  f'dirs={[p.name for p in root.iterdir()]}')
    found[rel] = good[0]
log('sha gate OK on', len(found), 'files')

# reconstruct dfthcsos/ layout for completeness checks (not needed for DQI run)
work = Path('/kaggle/working')
dqi = found['dqi.kmb']
csha = hashlib.sha256(dqi.read_bytes()).hexdigest()
log('candidate dqi sha', csha[:16], 'bytes', dqi.stat().st_size)

# ---- official DQI verifier at ALL EIGHT salts ------------------------------
SALTS = ['', 'private-1', 'private-2', 'private-3',
         'private-4', 'private-5', 'private-6', 'private-7']
results = {}
all_pass = True
for salt in SALTS:
    key = salt or 'default'
    cmd = [sys.executable, VER + '/dqi/verify_submission_dqi.py', str(dqi)]
    if salt:
        cmd += ['--salt', salt]
    log('running', key)
    env = dict(os.environ, PYTHONPATH=KICK + ':' + VER + ':' + os.environ.get('PYTHONPATH', ''))
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=3600, env=env)
        res = json.loads(p.stdout) if p.stdout.strip().startswith('{') else {'parse_error': p.stdout[-1500:], 'stderr': p.stderr[-800:]}
    except Exception as ex:
        res = {'status': 'ERROR', 'error': str(ex)}
    res['salt'] = key
    results[key] = res
    ok = res.get('status') == 'PASS' and res.get('value_errors') == 0 and res.get('phase_errors') == 0
    all_pass = all_pass and ok
    log(key, '->', res.get('status'), 'score', res.get('score'),
        'val', res.get('value_errors'), 'ph', res.get('phase_errors'))
    json.dump({'sha256': csha, 'results': results, 'all_pass': all_pass},
              open(work / 'v208_dqi_receipt.json', 'w'), indent=2)

receipt = {'sha256': csha, 'results': results, 'all_pass': all_pass,
           'provenance': 'v208 best-of-breed: seven-controls DQI 480869d9 '
                         '(static T=318871, -28 vs 7bfa) + 339c2325 + 62dfdf86; '
                         'dataset badboyhalo1801/qcc-release-v208',
           'static_T_note': 'local kickmix operation_statistics: T=318871 instr=132048862 Q=900'}
json.dump(receipt, open(work / 'v208_dqi_receipt.json', 'w'), indent=2)
print('=== V206-DQI-RECEIPT-' + ('PASS' if all_pass else 'FAIL') + ' ===')
'''.replace('__TABLE__', json.dumps(FILES))

nb = {
    'cells': [{'cell_type': 'code', 'execution_count': None, 'metadata': {},
               'outputs': [], 'source': [CELL]}],
    'metadata': {'kernelspec': {'display_name': 'Python 3', 'language': 'python',
                                'name': 'python3'},
                 'language_info': {'name': 'python', 'version': '3.11'}},
    'nbformat': 4, 'nbformat_minor': 5,
}
ip = DST / 'moat_v208_dqi.ipynb'
ip.write_text(json.dumps(nb, indent=1))
ast.parse(CELL)                                            # nb_lint equivalent
meta = {
    # id MUST be the title-derived slug: a mismatched id 409s on re-push
    # (2026-12-17: v2 push Conflict because id 'moat-v208-dqi' != title slug).
    'id': 'badboyhalo1801/qcc-moat-v208-dqi-receipt-480869d9-8-salts',
    'title': 'qcc-moat-v208-dqi-receipt-480869d9-8-salts',
    'code_file': 'moat_v208_dqi.ipynb',
    'language': 'python', 'kernel_type': 'notebook', 'is_private': True,
    'enable_gpu': False, 'enable_tpu': False, 'enable_internet': False,
    'dataset_sources': ['badboyhalo1801/qcc-release-v208'],
    'competition_sources': ['google-verifiable-quantum-circuit-compilation'],
    'kernel_sources': [],
}
(DST / 'kernel-metadata.json').write_text(json.dumps(meta, indent=1))
print('wrote', ip, '— notebook lints (ast.parse OK); candidate dqi sha', CAND_DQI[:16])
