#!/usr/bin/env python3
"""build_chem_swap_tree.py — assemble a v158-based tree with a NEW chemistry leg.

The H56 ladder, if it passes, emits a `dfthcsos` family directory
(`submission.npz` + `angle_k_0..14.kmb`) built by the unchanged official
compiler.  This tool turns that family into a complete 18-file submission tree
and prices it locally, so the harvest wake can go straight to the in-kernel
receipt without hand-assembly.

Steps (all mechanical, each asserted):

  1. copy `invsqrt.kmb` and `dqi.kmb` **byte-identical** from the source tree
     (the DQI draw is a function of the DQI bytes alone, so keeping them means
     the board lottery cannot re-roll);
  2. copy the 16 chemistry files from the candidate family directory;
  3. assert the tree is EXACTLY 18 files;
  4. write the static SHA table via `build_sha_table.py`;
  5. run the **unchanged official verifier** on the new `dfthcsos` directory
     (chemistry is verifiable locally; only the DQI needs the in-kernel
     moat-lab), print the official cost and the predicted GM.

Self-test: `--chem-dir <v158 tree>/dfthcsos --dst-tree /tmp/opencode/selftest`
must reproduce `work/sha_tables/sha_table_v158.txt` exactly.

Usage:
  work/toolchain/venv/bin/python work/tools/build_chem_swap_tree.py \
      --chem-dir /tmp/opencode/h56out/out/r9_b96_c46/candidate_beta7 \
      --dst-tree work/trees/v159_chem_b96 \
      --label "v159 = v158 with the H56 (9,96,46) chemistry leg"
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from decimal import Decimal
from pathlib import Path

ROOT = Path('/home/bandoc/Downloads/opencode')
SRC_TREE = ROOT / 'work/trees/v158_invsqrt36'
TABLE_DIR = ROOT / 'work/sha_tables'
N_FILES = 18

REF = {
    'invsqrt': Decimal('2076774.233715282'),
    'dqi': Decimal('24439463583672.93'),
    'dfthcsos': Decimal('3355599588.3155375'),
}
# v158 measured leg costs (official verifier / in-kernel receipt)
COST_INVSQRT = Decimal('60566.49055755214')
COST_DQI = Decimal('305024406163.35')


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--chem-dir', type=Path, required=True,
                    help='candidate family dir: submission.npz + angle_k_*.kmb')
    ap.add_argument('--dst-tree', type=Path, required=True)
    ap.add_argument('--src-tree', type=Path, default=SRC_TREE)
    ap.add_argument('--label', default='')
    ap.add_argument('--table', type=Path, default=None,
                    help='sha table path (default work/sha_tables/sha_table_<dst>.txt)')
    ap.add_argument('--no-verify', action='store_true')
    args = ap.parse_args()

    chem = args.chem_dir
    npz = chem / 'submission.npz'
    kmbs = sorted(chem.glob('angle_k_*.kmb'))
    if not npz.is_file():
        print(f'missing {npz}', file=sys.stderr)
        return 2
    if len(kmbs) != 15:
        print(f'expected 15 angle_k_*.kmb, found {len(kmbs)}', file=sys.stderr)
        return 2

    dst = args.dst_tree
    if dst.exists():
        shutil.rmtree(dst)
    (dst / 'dfthcsos').mkdir(parents=True)
    for name in ('invsqrt.kmb', 'dqi.kmb'):
        shutil.copy2(args.src_tree / name, dst / name)
    shutil.copy2(npz, dst / 'dfthcsos' / 'submission.npz')
    for k in kmbs:
        shutil.copy2(k, dst / 'dfthcsos' / k.name)

    files = sorted(p.relative_to(dst).as_posix() for p in dst.rglob('*') if p.is_file())
    if len(files) != N_FILES:
        print(f'tree has {len(files)} files, expected {N_FILES}: {files}', file=sys.stderr)
        return 2
    print(f'tree {dst}: {len(files)} files')
    for f in files:
        print(f'  {f:28s} {sha256(dst / f)[:16]}  {(dst / f).stat().st_size:>12,}')

    table = args.table or TABLE_DIR / f'sha_table_{dst.name.split("_")[0]}.txt'
    table.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([sys.executable, str(ROOT / 'work/tools/build_sha_table.py'),
                    str(dst), '--out', str(table), '--tree-label', args.label],
                   check=True)
    print(f'sha table: {table}')

    if args.no_verify:
        return 0

    sys.path[:0] = [str(ROOT / 'work/toolchain/verifiers'),
                    str(ROOT / 'work/toolchain/kickmix')]
    from dfthcsos import verify as V

    result = V.verify(dst / 'dfthcsos', seed=None,
                      salt='vqcc-signed-digit-memory-v1-20261023')
    met, res = result['metrics'], result['resources']
    cost = Decimal(str(result['score']))
    ok = (met['error_1'] <= 0.020 and met['error_2'] <= 0.020
          and met['Lambda'] > 49.0 and met['E_gap'] > 3.914898 and met['gap_in_domain'])
    print(f"\nCHEMISTRY official: cost {cost:,.5f}  PASS={ok}")
    print(f"  error_1 {met['error_1']:.6f}  error_2 {met['error_2']:.6f}  "
          f"Lambda {met['Lambda']:.6f}  E_gap {met['E_gap']:.9f}")
    print(f"  T {res['toffoli']:.0f} (angles {res['angles_toffoli']:.0f} = "
          f"{res['angles_toffoli_per_pass']:.1f}/pass + heur {res['heuristic_toffoli']})"
          f"  Q {res['qubits']}  brot {res['brot']}")
    gm = ((REF['invsqrt'] / COST_INVSQRT) * (REF['dqi'] / COST_DQI)
          * (REF['dfthcsos'] / cost)) ** (Decimal(1) / Decimal(3))
    print(f'  predicted GM (other two legs at v158) = {gm:.5f}')
    (dst / 'CHEM_PRICE.json').write_text(json.dumps(dict(
        chem_dir=str(chem), cost=str(cost), pass_=ok, metrics=met,
        resources=res, predicted_gm=str(gm)), indent=2, default=str))
    print(f'  wrote {dst / "CHEM_PRICE.json"}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
