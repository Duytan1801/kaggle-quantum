#!/usr/bin/env python3
"""build_moat_kali_dqi.py — official DQI verifier on the PATCHED candidate d856de9b.

WHY
---
2026-12-08: `kalidenaiarys/vqcc-verified-circuit-refinement-33-62524-lb` published a
guarded measurement-based uncomputation of OUR v165 DQI (0af13d33 -> d856de9b):
45 Toffolis saved on 18 earlier AND products, same 900 qubits, claimed LB 33.62524
(+0.00003 over our 33.62521). It is the first public release ABOVE our ceiling, so
it goes through the same two-receipt gate as every other adoption: no DQI member
enters a tree without an official verifier receipt.

The kernel attaches the reference dataset (dqi.kmb 0af13d33), applies the 349
byte-splices published in `work/gens/kali_dqi_patch.b64`, asserts the exact
candidate sha, then runs the UNMODIFIED verify_submission_dqi.py at its defaults
(102,400 shots, default salt) and writes kali_dqi_receipt.json.

Usage: python3 work/tools/build_moat_kali_dqi.py
"""
from __future__ import annotations

import ast
import json
import pathlib

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
DST = pathlib.Path('/tmp/opencode/kernel_kali_dqi')
DST.mkdir(parents=True, exist_ok=True)

REF_SHA = '0af13d330e757dbf0acf8f1fd1a44a04483191877a1f359dff1463cb06e84c44'
CAND_SHA = 'd856de9bbe021afad4a9f86698dc5966fcc1d2de575bd5933ee51a8bf1222f01'
PATCH_B64 = (ROOT / 'work/gens/kali_dqi_patch.b64').read_text().strip()

CELL = r'''# moat-lab — official DQI verifier on the PATCHED candidate d856de9b.
# Source: kalidenaiarys/vqcc-verified-circuit-refinement-33-62524-lb (Apache-2.0
# public kernel): 349 byte splices turning frontier DQI 0af13d33 into d856de9b by
# guarded measurement-based uncomputation (45 Toffolis on 18 AND products,
# same 900 qubits). Attached dataset carries dqi.kmb sha 0af13d33.
import base64, glob, hashlib, json, os, subprocess, sys, time, zlib, mmap
from pathlib import Path

T0 = time.time()
def log(*a): print(f'[{time.time()-T0:6.1f}s]', *a, flush=True)

COMP = next(p for p in ['/kaggle/input/competitions/google-verifiable-quantum-circuit-compilation',
                        '/kaggle/input/google-verifiable-quantum-circuit-compilation']
             if os.path.isdir(p + '/verifiers'))
VER, KICK = COMP + '/verifiers', COMP + '/kickmix'
sys.path[:0] = [KICK, VER]

cands = [p for p in glob.glob('/kaggle/input/**/dqi.kmb', recursive=True)]
log('candidates', cands)
assert cands, 'no dqi.kmb attached'
dqi = max(cands, key=lambda p: os.path.getsize(p))
sha = hashlib.sha256(open(dqi, 'rb').read()).hexdigest()
log('reference dqi sha', sha, 'bytes', os.path.getsize(dqi))
assert sha == '__REF__', 'unexpected reference DQI bytes'

PATCH = '__PATCH__'
splices = json.loads(zlib.decompress(base64.b64decode(PATCH)))
log('splices', len(splices))
work = Path('/kaggle/working')
patched = work / 'patched_dqi.kmb'
with open(dqi, 'rb') as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as raw, \
        patched.open('wb') as w:
    prev = 0
    for a, b, repl in splices:
        assert prev <= a <= b <= len(raw)
        w.write(memoryview(raw)[prev:a])
        w.write(base64.b64decode(repl))
        prev = b
    w.write(memoryview(raw)[prev:])
csha = hashlib.sha256(open(patched, 'rb').read()).hexdigest()
log('patched dqi sha', csha, 'bytes', patched.stat().st_size)
assert csha == '__CAND__', 'patched bytes do not match the published candidate'

cmd = [sys.executable, VER + '/dqi/verify_submission_dqi.py', str(patched)]
log('running', ' '.join(cmd))
env = dict(os.environ, PYTHONPATH=KICK + ':' + VER + ':' + os.environ.get('PYTHONPATH', ''))
p = subprocess.run(cmd, capture_output=True, text=True, timeout=3000, env=env)
log('rc', p.returncode)
res = {}
try:
    res = json.loads(p.stdout)
except Exception:
    res = {'parse_error': p.stdout[-2000:]}
res['reference_sha256'] = sha
res['sha256'] = csha
res['rc'] = p.returncode
res['stderr_tail'] = p.stderr[-2000:]
res['provenance'] = ('kalidenaiarys/vqcc-verified-circuit-refinement-33-62524-lb: '
                     '349 guarded-uncompute splices 0af13d33 -> d856de9b')
log('status', res.get('status'), 'cost', res.get('score'),
    'value_errors', res.get('value_errors'), 'phase_errors', res.get('phase_errors'))
json.dump(res, open('/kaggle/working/kali_dqi_receipt.json', 'w'), indent=2)
print('=== KALI-DQI-RECEIPT-' + ('PASS' if res.get('status') == 'PASS' else 'FAIL') + ' ===')
'''.replace('__PATCH__', PATCH_B64).replace('__REF__', REF_SHA).replace('__CAND__', CAND_SHA)

nb = {
    'cells': [{'cell_type': 'code', 'execution_count': None, 'metadata': {},
               'outputs': [], 'source': [CELL]}],
    'metadata': {'kernelspec': {'display_name': 'Python 3', 'language': 'python',
                                'name': 'python3'},
                 'language_info': {'name': 'python', 'version': '3.11'}},
    'nbformat': 4, 'nbformat_minor': 5,
}
ip = DST / 'kali_dqi.ipynb'
ip.write_text(json.dumps(nb, indent=1))
ast.parse(CELL)                                            # nb_lint equivalent
meta = {
    'id': 'badboyhalo1801/qcc-kali-receipt',
    'title': 'QCC kαli DQI Receipt (patched d856de9b)',
    'code_file': 'kali_dqi.ipynb',
    'language': 'python', 'kernel_type': 'notebook', 'is_private': True,
    'enable_gpu': False, 'enable_tpu': False, 'enable_internet': True,
    'dataset_sources': ['ozertuu/quantum-sim-linalg-cache'],
    'competition_sources': ['google-verifiable-quantum-circuit-compilation'],
    'kernel_sources': [],
}
(DST / 'kernel-metadata.json').write_text(json.dumps(meta, indent=1))
print('wrote', ip, '— notebook lints (ast.parse OK)')