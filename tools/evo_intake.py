#!/usr/bin/env python3
"""evo_intake.py — the missing discovery -> build-lane adapter (architecture audit G1).

WHY
---
The campaign's verdict queues are terminal states. `ADOPTED.tsv`,
`TOPICS_ADOPTED.tsv`, `NEEDS_DONE.tsv` and the verdict rows in `LIT_CACHE.md` are
written and never consumed. `work/tools/evo_engine.py` has a restart-safe SQLite
population with a status ladder (PROPOSED -> BUILT -> ... -> OFFICIAL_PASS), and
`work/tools/evo_worker.py` can claim and evaluate PROPOSED rows — but **nothing in
harness/ invokes either** (architecture audit, grep: zero hits). So a mechanism can
be found and can be built, but no stage connects them; every "adopted-knowledge"
verdict is a dead end.

This tool is that connection. It reads the durable verdict queues, extracts the
ones that carry an actionable artifact (a generator path, a Kaggle ref, a parent
digest, a source archive), dedupes on provenance, and inserts them into the build
population. A finding that cannot yet be mapped to a knob diff is inserted as
`NEEDS_SPEC` with the exact missing spec recorded — never silently dropped.

Usage
-----
    python work/tools/evo_intake.py                 # all queues, idempotent
    python work/tools/evo_intake.py --since 24h     # only recent rows
    python work/tools/evo_intake.py --ref <ref>     # one named finding

State: work/evo/evo.sqlite3 (WAL, via evo_engine). Every insert is keyed by
provenance so the same ref can never be proposed twice.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import pathlib
import re
import sqlite3
import sys
import time

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
sys.path.insert(0, str(ROOT / 'work/tools'))
import evo_engine as E                                          # noqa: E402

QUEUES = {
    'release': ROOT / 'work/harvest/ADOPTED.tsv',
    'topic': ROOT / 'work/harvest/TOPICS_ADOPTED.tsv',
    'need': ROOT / 'work/harvest/NEEDS_DONE.tsv',
}
ACTION_VERDICTS = ('adopted', 'research-ledger', 'adopted-knowledge', 'answered')
ARTIFACT_RE = re.compile(
    r'(?:kaggle\.com/(?:code|datasets)/)?'
    r'([A-Za-z0-9_.-]{2,}/[A-Za-z0-9_.-]{2,})|'
    r'((?:work|/tmp)/[A-Za-z0-9_./-]+\.(?:py|zip|kmb|tar\.xz|json))|'
    r'\b([0-9a-f]{8,64})\b', re.I)


def parse_since(s: str) -> float:
    n = int(re.sub(r'[^0-9]', '', s) or '24')
    unit = s[-1].lower()
    mult = {'h': 3600, 'd': 86400, 'm': 60}.get(unit, 3600)
    return time.time() - n * mult


def rows_since(path: pathlib.Path, since: float | None):
    if not path.exists():
        return []
    out = []
    for line in path.read_text(errors='ignore').splitlines():
        if not line.strip() or line.startswith('#'):
            continue
        parts = line.split('\t')
        if since is not None:
            ts = parts[0]
            try:
                t = dt.datetime.fromisoformat(ts.replace('Z', '+00:00')).timestamp()
            except Exception:                           # noqa: BLE001
                m = re.search(r'20\d\d-\d\d-\d\d[ T]\d\d:\d\d', ts)
                t = (dt.datetime.strptime(m.group(0), '%Y-%m-%d %H:%M').timestamp()
                     if m else 0)
            if t < since:
                continue
        out.append(parts)
    return out


def provenance_seen(con: sqlite3.Connection, prov: str) -> bool:
    """Provenance is stored in a side table, created here if absent."""
    con.execute('CREATE TABLE IF NOT EXISTS provenance ('
                'key TEXT PRIMARY KEY, candidate_id INTEGER, when_utc TEXT, note TEXT)')
    return con.execute('SELECT 1 FROM provenance WHERE key=?', (prov,)).fetchone() is not None


def leg_of(text: str) -> str:
    t = text.lower()
    if 'dqi' in t or 'syndrome' in t or 'decoder' in t:
        return 'dqi'
    if 'chem' in t or 'femoco' in t or 'loader' in t or 'lambda_eff' in t:
        return 'chemistry'
    return 'invsqrt'


def intake(since: float | None = None, ref: str | None = None) -> list[int]:
    E.init_db()
    con = E.connect()
    new_ids: list[int] = []
    candidates: list[tuple[str, str, str, str]] = []

    for kind, path in QUEUES.items():
        for parts in rows_since(path, since):
            if kind == 'release':
                if len(parts) < 3 or parts[2].lower() not in ACTION_VERDICTS:
                    continue
                name = parts[1]
                note = '\t'.join(parts[3:])[:400]
            elif kind == 'need':
                if len(parts) < 4 or parts[2].lower() not in ('answered', 'adopted-knowledge'):
                    continue
                name, note = parts[1][:120], parts[3][:400]
            else:
                if len(parts) < 3 or parts[2].lower() not in ('adopted-knowledge', 'research-ledger'):
                    continue
                name, note = parts[1][:120], parts[2][:400]
            if ref and ref not in name and ref not in note:
                continue
            candidates.append((kind, name, note, json.dumps(parts[:4])[:500]))

    for kind, name, note, raw in candidates:
        hits = [m.group(0) for m in ARTIFACT_RE.finditer(f'{name} {note}')]
        prov = f'{kind}:{name}'
        prov_key = __import__('hashlib').sha256(prov.encode()).hexdigest()
        if provenance_seen(con, prov):
            continue
        if not hits:
            # A verdict with no artifact is recorded as NEEDS_SPEC, not dropped:
            # the missing spec is itself an actionable finding.
            if not re.search(r'\b(killed|closed|dominated|out-of-scope|failed)\b', note, re.I):
                hits = [f'NEEDS_SPEC:{leg_of(note)}:no-artifact-in-verdict']
            else:
                continue
        leg = leg_of(f'{name} {note}')
        config = {'provenance': prov, 'artifacts': hits[:6],
                  'verdict_note': note[:300], 'raw': raw,
                  'intake_utc': dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')}
        # evo_eval.build() accepts ONLY {artifact, isr, syed, dqi_edit}. A
        # verdict that names an existing .kmb is an 'artifact'; everything else
        # needs a builder to be authored, so it is NEEDS_SPEC -- never PROPOSED
        # with builder=None (that is the 'unknown builder None' worker crash).
        kmb = next((h for h in hits if h.endswith('.kmb')), None)
        if kmb:
            config['builder'] = 'artifact'
            config['kmb'] = kmb
        else:
            config['builder'] = None
        status = ('PROPOSED' if kmb else 'NEEDS_SPEC')
        # candidates.name is UNIQUE in evo_engine; the same public ref can be
        # adjudicated several times, so disambiguate by provenance hash while
        # keeping the human-readable name readable.
        uname = f'{name[:90]}#{prov_key[:8]}' if len(name) > 90 else f'{name}#{prov_key[:8]}'
        cid, created = E.add(leg, uname, config, mechanism=kind,
                             note=hits[0][:120], status=status, con=con)
        con.execute('INSERT OR REPLACE INTO provenance VALUES (?,?,?,?)',
                    (prov, int(cid), config['intake_utc'], status))
        if created:
            new_ids.append(int(cid))
    con.commit()
    return new_ids


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--since', default=None, help='e.g. 24h, 2d, 30m')
    ap.add_argument('--ref', default=None, help='intake one named finding')
    ap.add_argument('--status', action='store_true')
    a = ap.parse_args()
    if a.status:
        E.init_db()
        for row in E.rows():
            print(f'  {row["id"]:>5} {row["status"]:<14} {row["leg"]:<10} '
                  f'{str(row["name"])[:70]}')
        return 0
    new = intake(parse_since(a.since) if a.since else None, a.ref)
    print(f'evo_intake: {len(new)} new candidates -> work/evo/evo.sqlite3')
    for cid in new[:20]:
        row = E.get(cid)
        if row:
            print(f'  #{cid} [{row["status"]}] {row["leg"]}: {row["name"][:70]}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())