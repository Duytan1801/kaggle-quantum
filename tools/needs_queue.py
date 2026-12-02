#!/usr/bin/env python3
"""needs_queue.py -- the NEED queue for model-driven search.

Same contract as `work/tools/harvest_queue.py` (public releases) and
`work/tools/topics_queue.py` (forum topics): a durable TSV queue the wake reads
FIRST, adjudicated only through this tool. Hand-editing the queue is how a
release gets rediscovered forever; marking it is how we learn.

WHAT IS A NEED
--------------
A need is a sentence naming a capability the campaign does not have:
"a <=34-qubit inverse-square-root generator", "a better plan search than
ThemBones' C-4 closure", "papers citing our DQI paper 2510.10967".

`harness/need_sweep.py` (Stage 0.7 of the wake pipeline) turns these rows into
searches, so a registered need is searched before the turn starts — the model
does not have to wait a wake to find out whether someone already solved its
blocker.

Verdicts
--------
  answered   the sweep found fresh, on-lane material (dictate what happened next)
  nothing    every hit was already known (the lane's answer is on disk)
  failed     the search itself failed (a sensor outage — fix the transport)
  withdrawn  the need is no longer needed (superseded, hypothesis closed)

Usage
-----
  python work/tools/needs_queue.py add "<need>" "<why / which hypothesis>"
  python work/tools/needs_queue.py list
  python work/tools/needs_queue.py done "<need>" <verdict> "<note>"
"""
from __future__ import annotations

import argparse
import pathlib
import sys
import time

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
Q = ROOT / 'work/harvest/NEEDS.tsv'
DONE = ROOT / 'work/harvest/NEEDS_DONE.tsv'
VERDICTS = ('answered', 'nothing', 'failed', 'withdrawn')


def rows() -> list[list[str]]:
    if not Q.exists():
        return []
    out = []
    for line in Q.read_text().splitlines():
        if not line.strip() or line.startswith('#'):
            continue
        parts = [p.strip() for p in line.split('\t')]
        if len(parts) >= 2 and parts[0]:
            out.append([parts[0], parts[1]])
    return out


def save(r: list[list[str]]) -> None:
    Q.parent.mkdir(parents=True, exist_ok=True)
    Q.write_text(''.join(f'{a}\t{b}\n' for a, b in r))


def main() -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)

    a = sub.add_parser('add')
    a.add_argument('need')
    a.add_argument('why', nargs='?', default='')

    sub.add_parser('list')

    d = sub.add_parser('done')
    d.add_argument('need')
    d.add_argument('verdict', choices=VERDICTS)
    d.add_argument('note', nargs='?', default='')

    a = ap.parse_args()

    if a.cmd == 'add':
        r = rows()
        if any(n == a.need for n, _ in r):
            print(f'already queued: {a.need[:70]}')
            return 1
        r.append([a.need, a.why])
        save(r)
        print(f'queued need: {a.need[:70]}')
        print(f'  why: {a.why[:110]}')
        print('  Stage 0.7 (harness/need_sweep.py) will search it before the '
              'next turn; run it now with:')
        print(f'    python3 harness/need_search.py {a.need[:60]!r}')
        return 0

    if a.cmd == 'list':
        r = rows()
        if not r:
            print('NEEDS queue is empty. Register the capability your top '
                  'hypothesis is missing — that is the whole point of the queue.')
            return 0
        for n, why in r:
            print(f'* {n[:90]}')
            print(f'    why: {why[:100]}')
        print(f'\n{len(r)} need(s) queued; Stage 0.7 sweeps them.')
        return 0

    if a.cmd == 'done':
        r = rows()
        keep = [x for x in r if x[0] != a.need]
        if len(keep) == len(r):
            print(f'not queued: {a.need[:70]}')
            return 1
        save(keep)
        ts = time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime())
        DONE.parent.mkdir(parents=True, exist_ok=True)
        with DONE.open('a') as fh:
            fh.write(f'{ts}\t{a.need}\t{a.verdict}\t{a.note}\n')
        print(f'adjudicated: {a.need[:70]} -> {a.verdict}')
        print(f'  {a.note[:200]}')
        print(f'  appended to work/harvest/NEEDS_DONE.tsv; {len(keep)} need(s) left')
        return 0

    return 0


if __name__ == '__main__':
    raise SystemExit(main())