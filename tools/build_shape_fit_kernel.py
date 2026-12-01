#!/usr/bin/env python3
"""build_shape_fit_kernel.py — H56 address-count lever: prune ladder on Kaggle GPU.

Background (see work/recon/chem_shape_forward_lane_2026-12-01.md):

  * the chemistry error obeys a HARD spectral bound  error_2 >= tail(R*min(B,C))
    (rank of x x^T, x = [P_1 w_1 | ... | P_R w_R], P_r of width B);
  * cost = lambda * (2*L + heurT) * Q, and the loader L is proportional to the
    address count  76 + R*B;
  * therefore at FIXED R and C, pruning B lowers the loader linearly while
    leaving the rank cap R*C untouched.

Our shipped shape is (9,127,46,7).  The public T7421 factor c1d_final.npz is
(9,143,46) at 11.33 mHa, i.e. the SAME R and C with 8.7 mHa of error headroom,
which makes it the ideal prune parent.

Predicted costs at brot=7 (loader HELD at our measured 3,304/pass — the ANGLE
loader is NOT linear in the address count: every product's value table has GF(2)
rank <= 4, so `products >= sum_o rank_o/4` = 109, floor 2,867/pass, and the rank
is invariant in the bank count; see work/recon/chem_loader_rank_2026-12-01.md):

    B=127  1,219 addr  1.0000x   0        (shipped, 19.997 mHa)
    B= 96    940 addr  0.9637x   +0.413 GM
    B= 64    652 addr  0.8590x   +1.732
    B= 48    508 addr  0.8190x   +2.294
    B= 46    490 addr  0.7883x   +2.750   (break-even loader cost 4,760/pass)

Usage:
  python3 work/tools/build_shape_fit_kernel.py --id qcc-chem-shape-prune-b46-1201 \
      --shapes 120 96 64 48 46 --total-seconds 18000 --stage-seconds 1500
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import re
from pathlib import Path

ROOT = Path('/home/bandoc/Downloads/opencode')
KIT = ROOT / 'work/gens/anazemcev_viberteam_r6_2026-12-01/chem_rebuild_source/rebuild_source'
COMP = 'google-verifiable-quantum-circuit-compilation'
WARM_DS = 'leotang09/vqcc-t7421-eligible-generators'

SETUP = '''import os,sys,json,time,hashlib
from pathlib import Path
os.environ.update(OPENBLAS_NUM_THREADS='2',OMP_NUM_THREADS='2',MKL_NUM_THREADS='2',PYTHONDONTWRITEBYTECODE='1')
sys.dont_write_bytecode=True
WORK=Path('/kaggle/working');INPUT=Path('/kaggle/input');SRC=WORK/'src';SRC.mkdir(exist_ok=True)
COMP=next((p for p in (INPUT,INPUT/'competitions/google-verifiable-quantum-circuit-compilation',
                       INPUT/'google-verifiable-quantum-circuit-compilation') if (p/'verifiers').is_dir()),None)
assert COMP is not None, 'competition data not found'
sys.path[:0]=[str(SRC),str(COMP/'verifiers'),str(COMP/'kickmix')]
os.environ['PYTHONPATH']=os.pathsep.join(sys.path[:3])
print('COMP',COMP)
'''


def patch_curriculum(src: str) -> tuple[str, str]:
    """curriculum.run hardcodes `for beta in (10,9)`; our tree is brot=7."""
    new, n = re.subn(r'for beta in \(10,9\):', 'for beta in (8,7):', src)
    if n != 1:
        raise SystemExit(f'curriculum.py patch matched {n} times (expected 1)')
    return new, 'beta ladder (10,9) -> (8,7)'


def build(shapes, total_seconds, stage_seconds, outdir: Path, kid: str, title: str) -> Path:
    outdir.mkdir(parents=True, exist_ok=True)

    modules = sorted(p.name for p in KIT.glob('*.py'))
    if not modules:
        raise SystemExit(f'no modules in {KIT}')

    cells = [
        {'cell_type': 'markdown', 'metadata': {},
         'source': [
             '# H56 address-count lever: prune ladder at fixed R,C\n',
             '\n',
             'DF-THC rank is capped by `R*min(B,C)` and the angle loader is linear in the\n',
             'address count `76 + R*B`.  At fixed `R` and `C`, pruning `B` therefore cuts the\n',
             'loader cost while leaving the rank (and hence the spectral error floor) alone.\n',
             '\n',
             'Warm start: public T7421 `c1d_final.npz` (9,143,46) at 11.33 mHa — same R and C as\n',
             'our shipped (9,127,46,7), with 8.7 mHa of error headroom to spend on pruning.\n',
             '\n',
             f'Ladder: {list(shapes)}.  Budget {total_seconds}s total / {stage_seconds}s per stage.\n',
             '\n',
             'Source: ViberTeam `chem_rebuild_source` (Apache-2.0), unmodified except the beta\n',
             'ladder `(10,9)` -> `(8,7)` because this tree uses 7-bit words.\n',
         ]},
        {'cell_type': 'code', 'metadata': {}, 'execution_count': None, 'outputs': [],
         'source': SETUP.splitlines(keepends=True)},
    ]

    # Modules are shipped as base64 so every code cell is valid Python for
    # nb_lint.py (no %%writefile magic, no quoting hazards).
    manifest = {}
    for name in modules:
        src = (KIT / name).read_text(encoding='utf8')
        note = ''
        if name == 'curriculum.py':
            src, note = patch_curriculum(src)
        compile(src, name, 'exec')                      # ast/compile check
        manifest[name] = hashlib.sha256(src.encode()).hexdigest()
        payload = base64.b64encode(src.encode('utf8')).decode('ascii')
        body = (f'# {name}  sha256={manifest[name]}\n'
                f'import base64 as _b64\n'
                f'(SRC / {name!r}).write_bytes(_b64.b64decode({payload!r}))\n')
        cells.append({'cell_type': 'code', 'metadata': {}, 'execution_count': None,
                      'outputs': [], 'source': body.splitlines(keepends=True)})
        if note:
            print(f'  patched {name}: {note}')

    # prediction table: official Q/heurT + our measured loader rate, so every
    # stage's measured E2 can be priced the moment the kernel finishes.
    pred = f'''import numpy as np, json
from dfthcsos.verify import heuristic_costs
L = 3304.0                      # measured loader, address-independent (rank bound)
N = 76
LAM = 46.91065903646806
OURS = 249036492.05325943
rows = []
for B in {list(shapes)}:
    for brot in (8, 7):
        hh = heuristic_costs(N, 9, B, 46, brot)
        jb = 5 * brot
        addr = N + 9 * B
        sel = max(1, int(np.ceil(np.log2(addr))))      # loader selection bits
        Q = hh['persistent_qubits'] + jb + max(hh['temporary_qubits'], 128 - sel - jb)
        T = 2 * L + hh['toffoli']
        cost = LAM * T * Q
        rows.append(dict(B=B, brot=brot, rank=9 * min(B, 46), addr=addr, sel=sel,
                         Q=Q, heurT=hh['toffoli'], L=L, T=round(T, 1),
                         cost=cost, ratio=cost / OURS,
                         GM=33.32780 * (cost / OURS) ** (-1 / 3)))
print(json.dumps(rows, indent=1))
(Path('/kaggle/working/PREDICTIONS.json')).write_text(json.dumps(rows, indent=1))
'''
    cells.append({'cell_type': 'code', 'metadata': {}, 'execution_count': None,
                  'outputs': [], 'source': pred.splitlines(keepends=True)})

    run = f'''import numpy as np, torch, glob, json
from pathlib import Path
import chemistry as C, learned_factor_compile as F
from structural_train import physical_error
from curriculum import run
assert torch.cuda.is_available(), 'no GPU'
print('GPU', torch.cuda.get_device_name(0))
ctx = C.load_context(COMP/'verifiers')

# public warm start: T7421 c1d_final (9,143,46), measured locally at 19.27 mHa
cands = sorted(glob.glob('/kaggle/input/**/chem/c1d_final.npz', recursive=True))
assert len(cands) == 1, cands
print('warm npz', cands[0], hashlib.sha256(Path(cands[0]).read_bytes()).hexdigest())
with np.load(cands[0], allow_pickle=False) as z:
    base = {{k: np.array(z[k]) for k in z.files}}
base.update(ctx.fixed_shifts)
print('warm shape', base['U'].shape, base['W'].shape)
h = C.packed_target(ctx, base)
e0 = physical_error(base['U'], base['W'], h)
print('warm continuous E2 =', e0, '(', e0*1000, 'mHa )')
assert e0 < 0.0205, 'warm start is not the (9,143,46) T7421 factor'

out = WORK/'out'
summary, best = run(base, h, ctx, np.asarray(base['tree_edges']), out,
                    device='cuda', total_seconds={total_seconds},
                    stage_seconds={stage_seconds}, shapes={tuple(shapes)})
print('SUMMARY', json.dumps(summary, indent=2))
print('BEST', json.dumps(best, indent=2) if best else None)
(Path('/kaggle/working/out/reports/H56_SUMMARY.json')).write_text(
    json.dumps(dict(warm_npz=cands[0], warm_E2=e0, ladder={list(shapes)},
                    total_seconds={total_seconds}, stage_seconds={stage_seconds},
                    summary=summary, best=best), indent=2))
'''
    cells.append({'cell_type': 'code', 'metadata': {}, 'execution_count': None,
                  'outputs': [], 'source': run.splitlines(keepends=True)})

    nb = {'cells': cells,
          'metadata': {'kernelspec': {'display_name': 'Python 3', 'language': 'python',
                                      'name': 'python3'},
                       'language_info': {'name': 'python', 'version': '3.13.0'}},
          'nbformat': 4, 'nbformat_minor': 5}
    nbpath = outdir / 'shape_fit.ipynb'
    nbpath.write_text(json.dumps(nb, indent=1))

    meta = {
        'id': kid,
        'title': title,
        'code_file': 'shape_fit.ipynb',
        'language': 'python',
        'kernel_type': 'notebook',
        'is_private': True,
        'enable_internet': False,
        'enable_gpu': True,
        'keywords': ['quantum', 'qcc', 'chemistry', 'dfthcsos', 'shape'],
        'dataset_sources': [WARM_DS],
        'competition_sources': [COMP],
        'model_sources': [],
    }
    (outdir / 'kernel-metadata.json').write_text(json.dumps(meta, indent=1))
    (outdir / 'source_receipt.json').write_text(json.dumps(
        dict(modules=manifest, metadata=meta, ladder=list(shapes),
             nb_sha256=hashlib.sha256(nbpath.read_bytes()).hexdigest()), indent=2))
    return nbpath


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--id', required=True)
    ap.add_argument('--title', default='')
    ap.add_argument('--shapes', type=int, nargs='+', default=[120, 96, 64, 48, 46])
    ap.add_argument('--total-seconds', type=int, default=21600)
    ap.add_argument('--stage-seconds', type=int, default=1800)
    ap.add_argument('--outdir', default='/tmp/opencode/shapefit/kernel')
    a = ap.parse_args()
    kid = f'badboyhalo1801/{a.id}'
    title = a.title or f'QCC Chem Shape Prune B{a.shapes[-1]} {a.id}'
    p = build(a.shapes, a.total_seconds, a.stage_seconds, Path(a.outdir), kid, title)
    print(f'wrote {p}')
    print(f'  id    = {kid}')
    print(f'  title = {title}')
    print(f'  push  = kaggle kernels push -p {Path(a.outdir)}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
