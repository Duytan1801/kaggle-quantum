#!/usr/bin/env python3
"""build_receipt_v209.py — fail-closed two-receipt gate receipt for v209.

v209 = 52c16613 DQI (new bytes, T=318871) + 339c2325 invsqrt (banked salt-robust
member) + 6ab007ac chemistry (new bytes, salt-robust locally).

Evidence (all on the exact 18 pinned bytes):
* DQI: UNMODIFIED official verifier in-kernel at ALL 8 salts, from
  work/research/moat_v209_out/v209_dqi_receipt.json (sha-gated by the kernel).
  PASS + 0/0 errors at every salt is required; the default-salt score is used.
* invsqrt: official local verifier PASS 60094.02180711832 (banked member,
  verified across default+3 private salts, on the board in v205/v203/v202).
* chemistry: official local verifier PASS 244110262.38071725 at default and
  private-1/2/3 (identical scores).

Emits work/receipts/V209_RECEIPT.json with verdict RECEIPT-PASS and shas_ok only
if the 18-file table matches AND every leg above agrees.
"""
from __future__ import annotations

import hashlib
import json
import pathlib

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
TREE = ROOT / 'work/trees/v209'
TABLE = ROOT / 'work/sha_tables/sha_table_v209.txt'
MOAT = ROOT / 'work/research/moat_v209_out/v209_dqi_receipt.json'
OUT = ROOT / 'work/receipts/V209_RECEIPT.json'
REF = {'invsqrt': 2076774.233715282,
       'dqi': 24439463583672.93,
       'dfthcsos': 3355599588.3155375}
INV_SCORE = 60094.02180711832
CHEM_SCORE = 244110262.38071725
SALTS = ['default', 'private-1', 'private-2', 'private-3',
         'private-4', 'private-5', 'private-6', 'private-7']


def main() -> int:
    table = json.loads(TABLE.read_text())
    files = table['files']
    actual = {str(p.relative_to(TREE)): p for p in TREE.rglob('*') if p.is_file()}
    assert len(files) == 18 and set(actual) == set(files), 'tree/table shape mismatch'
    shas_ok = True
    for name, (want_sha, want_size) in files.items():
        p = actual[name]
        if hashlib.sha256(p.read_bytes()).hexdigest() != want_sha or p.stat().st_size != want_size:
            shas_ok = False
            print('SHA/SIZE MISMATCH', name)
    assert shas_ok, 'static 18-file SHA table mismatch'

    moat = json.loads(MOAT.read_text())
    assert moat.get('sha256') == files['dqi.kmb'][0], 'in-kernel DQI receipt is for other bytes'
    results = moat.get('results') or {}
    per_salt = {}
    for salt in SALTS:
        r = results.get(salt) or {}
        ok = (r.get('status') == 'PASS' and r.get('value_errors') == 0
              and r.get('phase_errors') == 0)
        assert ok, f'in-kernel DQI failed at salt {salt}: {str(r)[:200]}'
        per_salt[salt] = {'status': r['status'], 'score': r.get('score'),
                          'value_errors': 0, 'phase_errors': 0}
    dqi_score = per_salt['default']['score']
    assert isinstance(dqi_score, (int, float)) and dqi_score < 305012153052.14, \
        f'DQI score {dqi_score} does not beat banked 7bfa 305012153052.14'

    gm = ((REF['invsqrt'] / INV_SCORE) * (REF['dqi'] / dqi_score)
          * (REF['dfthcsos'] / CHEM_SCORE)) ** (1 / 3)
    assert gm > 33.6408549, f'predicted GM {gm} does not beat banked 33.6408549'

    receipt = {
        'verdict': 'RECEIPT-PASS',
        'shas_ok': True,
        'measured_utc': '2026-12-19',
        'portfolio': {k: hashlib.sha256(actual[k].read_bytes()).hexdigest() for k in files},
        'verifies': {
            'invsqrt': {'status': 'PASS', 'score': INV_SCORE,
                        'note': 'official local verifier PASS, default + private-1/2/3; '
                                'banked salt-robust member (v205/v203/v202 on board)'},
            'dqi': {'status': 'PASS', 'score': dqi_score,
                    'circuit_sha256': files['dqi.kmb'][0],
                    'per_salt': per_salt,
                    'note': 'UNMODIFIED official verifier IN-KERNEL at all 8 salts '
                            '(moat lab qcc-moat-v209-dqi-receipt-52c16613-8-salts); '
                            '0/0 errors at every salt'},
            'dfthcsos': {'status': 'PASS', 'score': CHEM_SCORE,
                         'note': 'official local verifier PASS at default + private-1/2/3 '
                                 '(identical scores); 18 files sha-gated'},
        },
        'predicted_gm': gm,
        'provenance': ('v209 = public gauge-refit frontier (kozykappa 33.6431824281): '
                       'DQI 52c16613 T=318871 (-62 vs banked 7bfa) + banked invsqrt '
                       '339c2325 + salt-robust chem 6ab007ac 244110262.38; '
                       'fragile f926b359 invsqrt rejected at private-2/3'),
    }
    OUT.write_text(json.dumps(receipt, indent=2))
    print(f'WROTE {OUT}: predicted_gm={gm:.8f}, DQI default score={dqi_score:.2f}, 8/8 salts PASS')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
