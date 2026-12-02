#!/usr/bin/env python3
"""topics_queue.py — adjudicate the competition-discussion queue.

Same contract as harvest_queue.py, for the discussion radar:

    list
    take ID
    done ID VERDICT [NOTE]
    add ID [NOTE]

The radar (harness/topics_search.py) appends every unseen topic to
work/harvest/TOPICS.tsv; `done` removes the row and appends the verdict to
work/harvest/TOPICS_ADOPTED.tsv, so a topic is never rediscovered forever.
"""
from __future__ import annotations

import fcntl
import pathlib
import sys
import time

H = pathlib.Path('/home/bandoc/Downloads/opencode/work/harvest')
PENDING = H / 'TOPICS.tsv'
ADOPTED = H / 'TOPICS_ADOPTED.tsv'
LOCK = H / '.topics.lock'


class _QueueLock:
    def __enter__(self):
        LOCK.parent.mkdir(parents=True, exist_ok=True)
        self.fh = open(LOCK, 'a+')
        fcntl.flock(self.fh.fileno(), fcntl.LOCK_EX)
        return self

    def __exit__(self, *exc):
        fcntl.flock(self.fh.fileno(), fcntl.LOCK_UN)
        self.fh.close()
        return False


def read_pending() -> list[list[str]]:
    if not PENDING.exists():
        return []
    return [line.split('\t') for line in PENDING.read_text().splitlines() if line.strip()]


def write_pending(rows: list[list[str]]) -> None:
    PENDING.write_text('\n'.join('\t'.join(r) for r in rows) + ('\n' if rows else ''))


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__)
        return 2
    cmd = argv[1]
    rows = read_pending()

    if cmd == 'list':
        if not rows:
            print('TOPICS queue is EMPTY')
            return 0
        print(f'{len(rows)} pending topic(s):')
        for r in sorted(rows, key=lambda r: r[1] if len(r) > 1 else ''):
            print('  ' + '\t'.join(r[:5]))
        return 0

    if cmd == 'take':
        tid = argv[2]
        with _QueueLock():
            rows = read_pending()
            keep = [r for r in rows if len(r) < 1 or r[0] != tid]
            if len(keep) == len(rows):
                print(f'topic not in queue: {tid}')
                return 1
            write_pending(keep)
        print(f'taken: {tid}  (queue now {len(keep)})')
        return 0

    if cmd == 'done':
        tid, verdict = argv[2], argv[3]
        note = argv[4] if len(argv) > 4 else ''
        ts = time.strftime('%Y-%m-%d %H:%M:%S', time.gmtime())
        with _QueueLock():
            rows = read_pending()
            keep = [r for r in rows if len(r) < 1 or r[0] != tid]
            write_pending(keep)
        with open(ADOPTED, 'a') as f:
            f.write(f'{ts}\t{tid}\t{verdict}\t{note}\n')
        print(f'done: {tid} -> {verdict}  (logged in {ADOPTED.name})')
        return 0

    if cmd == 'add':
        tid = argv[2]
        note = argv[3] if len(argv) > 3 else ''
        with _QueueLock():
            rows = read_pending()
            if any(len(r) > 0 and r[0] == tid for r in rows):
                print(f'already queued: {tid}')
                return 1
            ts = time.strftime('%Y-%m-%d %H:%M:%S', time.gmtime())
            rows.append([tid, ts[:19], '', note, '', ts, ''])
            write_pending(rows)
        print(f'queued: {tid}')
        return 0

    print(__doc__)
    return 2


if __name__ == '__main__':
    raise SystemExit(main(sys.argv))
