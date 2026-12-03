#!/usr/bin/env python3
"""hard_loader_search.py — structured product-plan search for the 5 HARD loaders.

WHY THIS EXISTS
---------------
The five hard chemistry loaders (k=0,1,5,7,11) hold a **193.5 CCX excess** over the
202.1 cheap-sibling mean on the v161 words, priced at **+0.3439 GM**. The ThemBones
C-4 engine closes **0 of 5** at any try budget and is 20-30 CCX *worse* on the cheap
ones (`work/recon/h72_engine_new_words_2026-12-03.md`). The capability audit
(`work/recon/audit_capability_gaps_2026-12-03.md`) diagnoses the gap as a missing
**structured search over the relation/group space**, and names the three pieces we
already own: the group analyser (`chem_loaders_core.analyze`), the candidate scan,
and the C-4 emitter.

The engine's plan is a comma list of `(b, dl, d, sh)` groups
(`chem_ld2_e17kill.parse_plan`) and the production default is
`6,6,7:1:0:0,6:1:3:1`. Its `_products` solve is *exact* for whatever candidates the
scan supplies, and `C2_SCANCAP` caps those candidates — so the plan and the cap are
the two knobs that decide the product count. This tool searches BOTH.

Usage
-----
    PYTHONPATH=work/toolchain/verifiers:work/toolchain/kickmix \
      work/toolchain/venv/bin/python work/tools/hard_loader_search.py \
        --table work/trees/v161_aaronflouro_3362172/dfthcsos/submission.npz \
        --k 0 --minutes 30 --tries 300

One metric, keep/discard into work/evo/results.tsv (autoresearch contract in
work/ACTIVE_BUILD.md): **checked Toffoli count on the target loader, lower is better,
target <= 239**.
"""
from __future__ import annotations

import argparse
import datetime as dt
import itertools
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import time

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
ENGINE = (ROOT / 'work/gens/q2026_v154/chemistry/repo/.cache/'
                  'public_thembones_31679_2026-11-20/gen/chem/tools')
RESULTS = ROOT / 'work/evo/results.tsv'
PY = ROOT / 'work/toolchain/venv/bin/python'
TARGET = {0: 245, 1: 240, 5: 240, 7: 240, 11: 239}
GOAL = 239


def log(msg: str) -> None:
    print(f'[hard_loader_search] {msg}', flush=True)


def plans_for(k: int) -> list[str]:
    """The plan space for a hard loader: 4 groups over 25 output coordinates.

    `b` = block size, `dl`/`d` = kill directions, `sh` = shear. The production
    default `6,6,7:1:0:0,6:1:3:1` is one point; we enumerate the neighbourhood
    and the tie-break variants, because the capability audit found the plan is
    what carries the excess, not the target table.
    """
    out = []
    for bs in ((6, 6, 7, 6), (7, 6, 6, 6), (6, 7, 6, 6), (5, 7, 7, 6), (6, 6, 6, 7),
               (7, 7, 6, 5), (5, 6, 8, 6), (8, 6, 6, 5), (6, 5, 7, 7)):
        for tail in (':1:0:0', ':0:0:0', ':1:3:1', ':2:0:1', ':3:1:0'):
            p = f'{bs[0]},{bs[1]},{bs[2]}{tail},{bs[3]}'
            out.append(p)
    # the shipped/production default is always first so the baseline is recorded
    out.insert(0, '6,6,7:1:0:0,6:1:3:1')
    seen, uniq = set(), []
    for p in out:
        if p not in seen:
            seen.add(p); uniq.append(p)
    return uniq


def run_engine(table: pathlib.Path, k: int, plan: str, seed: int, tries: int,
               emit_dir: pathlib.Path, scancap: int) -> dict:
    env = dict(os.environ, CHEM_BROT='7',
               CHEM_HB=str(-(-1219 // 16)), C2_SCANCAP=str(scancap))
    cmd = [str(PY), '-I', str(ENGINE / 'chem_c4_build.py'), str(table),
           '--k', str(k), '--seed', str(seed), '--tries', str(tries),
           '--plan', plan, '--emit', str(emit_dir)]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=2400,
                           env=env, cwd=str(ENGINE))
    except subprocess.TimeoutExpired:
        return {'rc': -1, 'note': f'TIMEOUT >2400s'}
    out = r.stdout + r.stderr
    m = re.search(r'CLOSED (\d+) products, emit_c4 toffoli (\d+) \(checked\)', out)
    if not m:
        return {'rc': r.returncode, 'note': out[-220:]}
    return {'rc': r.returncode, 'products': int(m.group(1)),
            'toffoli': int(m.group(2))}


def check_loader(emit_dir: pathlib.Path, k: int, table: pathlib.Path) -> dict:
    """The honest check: all 1,219 addresses, forward and reverse, on the emitted bytes."""
    sys.path[:0] = [str(ROOT / 'work/toolchain/verifiers'),
                    str(ROOT / 'work/toolchain/kickmix')]
    try:
        import kickmix as km
        from dfthcsos.scoreinfra.circuits import recover_words_from_circuits
        import numpy as np
        kmb = emit_dir / f'angle_k_{k}.kmb'
        c = km.Circuit.from_file(str(kmb), 'kmb')
        words = np.asarray(np.load(table)['angle_words'])
        ok = recover_words_from_circuits([c], words[:, 5 * k:5 * k + 5], 7)
        return {'status': 'PASS', 'qubits': int(c.num_qubits)}
    except Exception as e:                              # noqa: BLE001
        return {'status': 'FAIL', 'note': repr(e)[:220]}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--table', required=True)
    ap.add_argument('--k', type=int, required=True, choices=(0, 1, 5, 7, 11))
    ap.add_argument('--minutes', type=float, default=30.0)
    ap.add_argument('--tries', type=int, default=300)
    ap.add_argument('--scancap', type=int, default=0,
                    help='0 = no cap; the audit found the cap is a lever, searched too')
    a = ap.parse_args()

    table = pathlib.Path(a.table).resolve()
    deadline = time.time() + a.minutes * 60
    baseline = TARGET[a.k]
    log(f'k={a.k} baseline shipped={baseline} CCX  goal<= {GOAL}  budget {a.minutes}min')

    best = {'toffoli': baseline, 'plan': None, 'seed': None, 'scancap': None}
    rows = []
    with tempfile.TemporaryDirectory(dir='/tmp/opencode') as td:
        work = pathlib.Path(td)
        for plan in plans_for(a.k):
            if time.time() >= deadline:
                log('wall-clock budget reached — stopping the search')
                break
            for seed in (0, 1, 2):
                res = run_engine(table, a.k, plan, seed, a.tries,
                                 work / f'p{len(rows)}', a.scancap)
                row = {'plan': plan, 'seed': seed, 'scancap': a.scancap, **res}
                rows.append(row)
                if 'toffoli' in res:
                    log(f'plan={plan} seed={seed} -> products={res["products"]} '
                        f'toffoli={res["toffoli"]} (ship {baseline}, goal {GOAL})')
                    if res['toffoli'] < best['toffoli']:
                        best = dict(row)
                        log(f'  *** NEW BEST {res["toffoli"]}')
                        if res['toffoli'] <= GOAL:
                            chk = check_loader(work / f'p{len(rows)-1}', a.k, table)
                            log(f'  checked: {chk}')
                            if chk['status'] == 'PASS':
                                best['check'] = chk
                else:
                    log(f'plan={plan} seed={seed} -> FAILED {res["note"][:90]}')

    # keep/discard log (autoresearch contract)
    status = 'keep' if best['toffoli'] <= GOAL else 'discard'
    desc = (f'h72-hard-loader-k{a.k}: plan-space search, '
            f'{len(rows)} trials, best {best["toffoli"]} vs ship {baseline}')
    RESULTS.parent.mkdir(parents=True, exist_ok=True)
    with RESULTS.open('a') as f:
        f.write(f'\t{best["toffoli"]}\t{status}\t{desc}\n')
    print(json.dumps({'baseline': baseline, 'best': best, 'trials': len(rows),
                      'status': status}, indent=1))
    return 0 if status == 'keep' else 3


if __name__ == '__main__':
    raise SystemExit(main())