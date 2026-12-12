#!/usr/bin/env python3
"""recon_rotate.py — pick the next parallel recon mandates for this wake.

Pattern ported from Mirendil's Lor (https://mirendil.com/lor/): a research
platform fans one job out to dozens/hundreds of agents, each with a narrow
mandate, while the researcher decides what to trust.  Our campaign can't spawn
100 OpenCode subagents from a shell, but it CAN keep a durable mandate pool and
have each strategy pass fan out the next N non-overlapping mandates to
parallel subagents (the wake prompt instructs the model to do this).

This tool writes `work/recon/recon_assignments.json`: a deterministic,
round-robin slice of `work/harvest/RECON_MANDATES.tsv`, so successive wakes
cover different mandates instead of re-running the same three forever.

Usage: python3 harness/recon_rotate.py --n 4
"""
from __future__ import annotations

import argparse
import json
import pathlib
import time

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
REG = ROOT / 'work/harvest/RECON_MANDATES.tsv'
CTR = ROOT / 'work/recon/recon_rotation_counter'
OUT = ROOT / 'work/recon/recon_assignments.json'


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--n', type=int, default=4)
    a = ap.parse_args()
    rows = []
    if REG.exists():
        for line in REG.read_text().splitlines()[1:]:
            if not line.strip():
                continue
            f = line.split('\t')
            if len(f) < 4:
                continue
            rows.append({'id': f[0], 'leg': f[1], 'mandate': f[2],
                         'output_file': f[3]})
    if not rows:
        return 1
    try:
        start = int(CTR.read_text().strip() or 0) if CTR.exists() else 0
    except ValueError:
        start = 0
    chosen = [rows[(start + i) % len(rows)] for i in range(min(a.n, len(rows)))]
    CTR.parent.mkdir(parents=True, exist_ok=True)
    CTR.write_text(str((start + len(chosen)) % len(rows)))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({
        'generated_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
        'pool_size': len(rows), 'start_index': start,
        'note': 'Launch these as parallel subagents this wake; each writes its '
                'output_file and returns a pointer only. Pre-REGISTER the kill '
                'criteria already in the mandate. Do not modify trees/gate/tools.',
        'assignments': chosen,
    }, indent=1))
    print(f'recon_rotate: {len(chosen)} mandates -> {OUT}')
    for c in chosen:
        print(f"  {c['id']} [{c['leg']}] {c['mandate'][:70]}...")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
