#!/usr/bin/env python3
"""build_sha_table.py — write the static 18-file SHA table for a submission tree.

Usage:
  work/toolchain/venv/bin/python work/tools/build_sha_table.py \
      --tree work/trees/v159_prvsiyan36 \
      --out work/sha_tables/sha_table_v159.txt \
      --desc "v159 = prvsiyan/elias public release: invsqrt c04bf1d0 ..."
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import pathlib


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--tree', type=pathlib.Path, required=True)
    ap.add_argument('--out', type=pathlib.Path, required=True)
    ap.add_argument('--desc', required=True)
    args = ap.parse_args()
    tree = args.tree.resolve()

    files = {}
    for root, _, names in os.walk(tree):
        for n in names:
            p = pathlib.Path(root) / n
            rel = str(p.relative_to(tree)).replace(os.sep, '/')
            files[rel] = [hashlib.sha256(p.read_bytes()).hexdigest(), p.stat().st_size]

    if len(files) != 18:
        print(f'ERROR: tree has {len(files)} files, the gate expects exactly 18')
        return 2
    tab = {'tree': args.desc, 'files': dict(sorted(files.items()))}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(tab, indent=1))
    print(f'wrote {args.out} with {len(files)} files')
    for k, v in tab['files'].items():
        print(f'  {k:28s} {v[0][:16]} {v[1]}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
