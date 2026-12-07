#!/usr/bin/env python3
"""build_moat_frontier_dqi.py — in-kernel official DQI verifier for frontier bytes 0af13d33.

The campaign invariant: no DQI member enters a tree without an official verifier
receipt. Local runs are SIGTERM'd beyond one turn, so this pushes a Kaggle
notebook that runs the UNMODIFIED verify_submission_dqi.py on the exact bytes
and writes frontier_dqi_receipt.json.

Usage: python3 work/tools/build_moat_frontier_dqi.py
"""
from __future__ import annotations

import ast
import json
import pathlib

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
DST = pathlib.Path('/tmp/opencode/kernel_frontier_dqi')
DST.mkdir(parents=True, exist_ok=True)

CELL = r'''# moat-lab — official DQI verifier on frontier bytes 0af13d33
# Attaches ozertuu/quantum-sim-linalg-cache (dqi.kmb, sha 0af13d33...) and the
# competition verifiers. Runs the UNMODIFIED verify_submission_dqi.py at its
# defaults (102,400 shots, default salt) and records the exact cost/errors.
import glob, hashlib, json, os, subprocess, sys, time
from pathlib import Path

T0=time.time()
def log(*a): print(f'[{time.time()-T0:6.1f}s]', *a, flush=True)

COMP = next(p for p in ['/kaggle/input/competitions/google-verifiable-quantum-circuit-compilation',
                        '/kaggle/input/google-verifiable-quantum-circuit-compilation'] if os.path.isdir(p+'/verifiers'))
VER, KICK = COMP+'/verifiers', COMP+'/kickmix'
sys.path[:0]=[KICK, VER]

cands = [p for p in glob.glob('/kaggle/input/**/dqi.kmb', recursive=True)]
log('candidates', cands)
assert cands, 'no dqi.kmb attached'
dqi = max(cands, key=lambda p: os.path.getsize(p))
sha = hashlib.sha256(open(dqi,'rb').read()).hexdigest()
log('dqi sha', sha, 'bytes', os.path.getsize(dqi))
assert sha == '0af13d330e757dbf0acf8f1fd1a44a04483191877a1f359dff1463cb06e84c44', 'unexpected DQI bytes'

cmd = [sys.executable, VER+'/dqi/verify_submission_dqi.py', dqi]
log('running', ' '.join(cmd))
# The verifier spawns with its own sys.path; the competition kickmix must be
# first on PYTHONPATH or a stub without Circuit wins the import.
env = dict(os.environ, PYTHONPATH=KICK+':'+VER+':'+os.environ.get('PYTHONPATH',''))
p = subprocess.run(cmd, capture_output=True, text=True, timeout=3000, env=env)
log('rc', p.returncode)
res = {}
try:
    res = json.loads(p.stdout)
except Exception:
    res = {'parse_error': p.stdout[-2000:]}
res['sha256'] = sha
res['rc'] = p.returncode
res['stderr_tail'] = p.stderr[-2000:]
log('status', res.get('status'), 'cost', res.get('score'),
    'value_errors', res.get('value_errors'), 'phase_errors', res.get('phase_errors'))
json.dump(res, open('/kaggle/working/frontier_dqi_receipt.json','w'), indent=2)
print('=== FRONTIER-DQI-RECEIPT-'+('PASS' if res.get('status')=='PASS' else 'FAIL')+' ===')
'''

nb = {
 'cells': [{'cell_type':'code','execution_count':None,'metadata':{},'outputs':[],'source':[CELL]}],
 'metadata': {'kernelspec':{'display_name':'Python 3','language':'python','name':'python3'},
              'language_info':{'name':'python','version':'3.11'}},
 'nbformat':4, 'nbformat_minor':5,
}
ip = DST / 'frontier_dqi.ipynb'
ip.write_text(json.dumps(nb, indent=1))
ast.parse(CELL)
meta = {
 'id':'badboyhalo1801/qcc-frontier-dqi-receipt',
 'title':'QCC Frontier DQI Receipt',
 'code_file':'frontier_dqi.ipynb',
 'language':'python', 'kernel_type':'notebook', 'is_private':True,
 'enable_gpu':False, 'enable_tpu':False, 'enable_internet':True,
 'dataset_sources':['ozertuu/quantum-sim-linalg-cache'],
 'competition_sources':['google-verifiable-quantum-circuit-compilation'],
 'kernel_sources':[],
}
(DST/'kernel-metadata.json').write_text(json.dumps(meta, indent=1))
print('wrote', ip, '— notebook lints (ast.parse OK)')
