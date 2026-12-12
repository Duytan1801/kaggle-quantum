#!/usr/bin/env python3
"""recon_rotate.py — pick the next parallel recon mandates for this wake.

Pattern ported from Mirendil's Lor (https://mirendil.com/lor/): a research
platform fans one job out to dozens/hundreds of agents, each with a narrow
mandate, while the researcher decides what to trust.  Our campaign can't spawn
100 OpenCode subagents from a shell, but it CAN keep a durable mandate pool and
have each strategy pass fan out the next N non-overlapping mandates to
parallel subagents (the wake prompt instructs the model to do this).

This tool writes `work/recon/recon_assignments.json`: a deterministic slice of
`work/harvest/RECON_MANDATES.tsv`.  It is **freshness-aware** (2026-12-12): a
mandate whose output file was written within `--stale-hours` is skipped unless
`--force`, because a fresh NEGATIVE result is already on disk and re-running it
is logged work repeated.  Among the stale ones it advances round-robin from
`work/recon/recon_rotation_counter`, so coverage still rotates.

Usage: python3 harness/recon_rotate.py --n 4 [--stale-hours 12] [--force]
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
    ap.add_argument('--stale-hours', type=float, default=12.0,
                    help='skip a mandate whose output file is fresher than this')
    ap.add_argument('--force', action='store_true',
                    help='ignore freshness and re-run everything')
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
                         'output_glob': f[3]})
    if not rows:
        return 1
    try:
        start = int(CTR.read_text().strip() or 0) if CTR.exists() else 0
    except ValueError:
        start = 0

    now = time.time()
    fresh, stale = [], []
    for i, r in enumerate(rows):
        hits = sorted(ROOT.glob(r['output_glob']), key=lambda q: q.stat().st_mtime)
        p = hits[-1] if hits else None
        age_h = (now - p.stat().st_mtime) / 3600.0 if p else float('inf')
        r['_order'] = (i - start) % len(rows)
        r['_age_hours'] = round(age_h, 2) if age_h < float('inf') else None
        (stale if (a.force or not p.exists() or age_h > a.stale_hours)
         else fresh).append(r)

    # Freshness first, then round-robin order from the counter.
    stale.sort(key=lambda r: r['_order'])
    chosen = stale[:a.n]
    CTR.parent.mkdir(parents=True, exist_ok=True)
    CTR.write_text(str((start + max(1, len(chosen) - (1 if chosen else 0))) % len(rows)))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({
        'generated_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
        'pool_size': len(rows), 'start_index': start,
        'stale_hours_threshold': a.stale_hours,
        'freshness': {r['id']: r['_age_hours'] for r in fresh},
        'note': 'Launch these as parallel subagents this wake; each writes its '
                'output_file and returns a pointer only. If empty, every mandate '
                'is fresh — resume the build lane in ACTIVE_BUILD.md instead of '
                're-running logged work. Do not modify trees/gate/tools.',
        'assignments': [{k: v for k, v in c.items() if not k.startswith('_')}
                        for c in chosen],
    }, indent=1))
    print(f'recon_rotate: {len(chosen)} stale of {len(rows)} mandates '
          f'(freshness window {a.stale_hours}h) -> {OUT}')
    for c in chosen:
        print(f"  {c['id']} [{c['leg']}] last run: {c['_age_hours'] or 'never'}h ago")
    for c in fresh:
        print(f"  (fresh) {c['id']} {c['_age_hours']}h ago — skipped")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
