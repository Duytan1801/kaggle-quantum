#!/usr/bin/env python3
"""chem_swap.py -- transplant a public npz (factorisation) onto OUR loaders.

The verifier recomputes the two-body operator from the u vectors that the
LOADER CIRCUITS load and the submitted coefficients `W`, so a public npz is
only usable with our loaders if the coefficients still fit our word table
(error_2 / error_1 are computed against our words).

For every npz under <root>, build a tree = OUR 15 loaders + that npz and run
the OFFICIAL verifier.  A tree with `lambda_eff * T_ours * 405` below our
249,037,627.24471757 is a win.

Usage: chem_swap.py <our-dfthcsos-dir> <root-with-npzs>
"""
from __future__ import annotations

import pathlib
import shutil
import subprocess
import sys

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
PY = str(ROOT / 'work/toolchain/venv/bin/python')
VERIFY = str(ROOT / 'work/toolchain/verifiers/dfthcsos/verify.py')
OUR_CHEM = 249037627.24471757


def verify(d: pathlib.Path) -> tuple[str, dict | None, str]:
    env = {'PYTHONPATH': f'{ROOT}/work/toolchain/kickmix:{ROOT}/work/toolchain/verifiers',
           'PATH': '/usr/bin:/bin:/usr/local/bin'}
    r = subprocess.run([PY, VERIFY, str(d)], capture_output=True, text=True,
                       env=env, timeout=1800)
    out = r.stdout
    i = out.find('{')
    if i < 0:
        return 'FAIL', None, (out[-300:] + r.stderr[-300:])
    import json
    try:
        j = json.loads(out[i:])
    except Exception:
        return 'FAIL', None, out[-300:]
    if j.get('status') != 'PASS' or 'score' not in j:
        return 'FAIL', j, str(j.get('error', out[-300:]))[:300]
    return 'PASS', j, ''


def main() -> int:
    ours = pathlib.Path(sys.argv[1])
    root = pathlib.Path(sys.argv[2])
    work = pathlib.Path('/tmp/opencode/swap')
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True)
    loaders = sorted(ours.glob('angle_k_*.kmb'))
    best = None
    for npz in sorted(root.rglob('submission.npz')):
        tag = npz.parent.name
        d = work / tag
        d.mkdir()
        for l in loaders:
            shutil.copy(l, d / l.name)
        shutil.copy(npz, d / 'submission.npz')
        st, j, raw = verify(d)
        if st == 'PASS':
            score = j['score']
            m = j['metrics']
            print(f'{tag}: PASS  score {score:,.2f}  lambda_eff {m["lambda_eff"]:.9f}  '
                  f'T {j["resources"]["toffoli"]:.0f}  err1 {m["error_1"]:.6f}  '
                  f'err2 {m["error_2"]:.6f}  gap {m["E_gap"]:.6f}  '
                  f'{"*** BEATS OURS ***" if score < OUR_CHEM else ""}')
            if score < OUR_CHEM and (best is None or score < best[0]):
                best = (score, d)
        else:
            print(f'{tag}: FAIL  {raw[-220:]}')
    if best:
        print(f'\nBEST WINNER: {best[0]:,.2f} in {best[1]}')
    else:
        print('\nno npz beats ours with our loaders')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
