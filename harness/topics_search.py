#!/usr/bin/env python3
"""topics_search.py -- the competition-DISCUSSION radar.

WHY THIS EXISTS
---------------
The campaign's sensors were: arXiv (papers), Kaggle kernels + datasets (public
trees), and the web.  The one channel that carried the highest-value intel of
the 2026-12-02 wake -- a competition *discussion topic* with the frontier's own
score decomposition and a mechanism with numbers (ACC1's shared denominator,
-31.6k DQI Toffolis for +24 qubits; deferred phase repair as a generic pass) --
was simply not polled by any harness script.  A sensor that is not there reads
exactly like "nothing published", which is the same failure class as the dead
arXiv transport (2026-12-02 00:5x) and the silent need_search fallback.

It is available headlessly: `kaggle competitions topics list` (paginated) and
`kaggle competitions topic-messages` (the body).  No MCP needed, so it runs in
the pre-turn pipeline like every other radar.

WHAT IT DOES
------------
1. Lists every competition topic (following the page token).
2. A topic is NEW if its id is in neither work/harvest/TOPICS.tsv (pending) nor
   work/harvest/TOPICS_ADOPTED.tsv (adjudicated) -- the same
   "never rediscover forever" contract as the kernel/dataset radar.
3. For every NEW topic it caches the body under work/recon/topics_cache/<id>.md
   (HTML -> text) and appends a row to work/harvest/TOPICS.tsv.
4. It writes work/recon/mcp_topics.md: the NEW topics (with an excerpt that
   decides whether to read) and the still-un-adjudicated backlog.

Adjudication is mechanical, like every other queue:
    work/toolchain/venv/bin/python work/tools/topics_queue.py done <id> <verdict> <note>
"""
from __future__ import annotations

import html
import json
import pathlib
import re
import subprocess
import sys
import time

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
COMP = 'google-verifiable-quantum-circuit-compilation'
H = ROOT / 'work/harvest'
PENDING = H / 'TOPICS.tsv'
ADOPTED = H / 'TOPICS_ADOPTED.tsv'
CACHE = ROOT / 'work/recon/topics_cache'
OUT = ROOT / 'work/recon/mcp_topics.md'
SEEN = ROOT / 'work/recon/topics_seen.json'


def kaggle(*args: str, timeout: int = 180) -> tuple[int, str, str]:
    cmd = ['kaggle', *args]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return r.returncode, r.stdout, r.stderr
    except subprocess.TimeoutExpired:
        return 124, '', f'timeout after {timeout}s'
    except FileNotFoundError:
        return 127, '', 'kaggle CLI not found'


def list_topics() -> tuple[list[dict], str]:
    """Every topic of the competition, following the page token."""
    topics: list[dict] = []
    token = None
    for _ in range(40):                       # 40 pages x 20 = 800 topics, far above the real count
        args = ['competitions', 'topics', 'list', COMP, '--format', 'json']
        if token:
            args += ['--page-token', str(token)]
        rc, out, err = kaggle(*args)
        if rc != 0:
            return topics, f'kaggle topics list failed rc={rc}: {(err or out)[-300:]}'
        body = out
        m = re.search(r'Next Page Token\s*=\s*(\S+)', body)
        body = body[:m.start()] if m else body
        body = body[body.find('['):]
        try:
            page = json.loads(body)
        except json.JSONDecodeError as e:
            return topics, f'cannot parse topics json: {e}'
        topics.extend(page)
        if not m:
            break
        token = m.group(1)
    return topics, ''


def topic_body(topic_id: int) -> tuple[str, str]:
    """The first message of a topic, as text.  Returns (text, error)."""
    rc, out, err = kaggle('competitions', 'topic-messages', COMP, str(topic_id),
                          '--format', 'json', '-n', '1')
    if rc != 0:
        return '', f'rc={rc}: {(err or out)[-200:]}'
    try:
        msgs = json.loads(out[out.find('['):])
    except json.JSONDecodeError as e:
        return '', f'parse: {e}'
    if not msgs:
        return '', 'no messages'
    return html_to_text(msgs[0].get('content', '')), ''


def html_to_text(s: str) -> str:
    s = re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', s, flags=re.S | re.I)
    s = re.sub(r'</(p|div|tr|h[1-6]|li|table|blockquote)>', '\n', s, flags=re.I)
    s = re.sub(r'<br\s*/?>', '\n', s, flags=re.I)
    s = re.sub(r'</t[dh]>', ' | ', s, flags=re.I)
    s = re.sub(r'<[^>]+>', '', s)
    s = html.unescape(s)
    s = re.sub(r'[ \t]+', ' ', s)
    s = re.sub(r'\n{3,}', '\n\n', s)
    return s.strip()


def read_ids(path: pathlib.Path, col: int = 1) -> set[str]:
    if not path.exists():
        return set()
    ids = set()
    for line in path.read_text().splitlines():
        if line.strip():
            f = line.split('\t')
            if len(f) > col:
                ids.add(f[col].strip())
    return ids


def main() -> int:
    t0 = time.time()
    topics, err = list_topics()
    if err:
        OUT.write_text(f'# Competition-discussion radar — ERROR\n\n{err}\n')
        print(err)
        return 1

    pending = read_ids(PENDING)
    done = read_ids(ADOPTED)
    known = pending | done
    CACHE.mkdir(parents=True, exist_ok=True)
    H.mkdir(parents=True, exist_ok=True)

    rows = []
    new_topics = []
    for t in sorted(topics, key=lambda x: x.get('postDate', '')):
        tid = str(t['id'])
        if tid in known:
            continue
        text, berr = topic_body(int(tid))
        if berr:
            text = f'(body unavailable: {berr})'
        (CACHE / f'{tid}.md').write_text(
            f'# {t.get("title", "")}\n\n'
            f'- topic id: {tid}\n- author: {t.get("authorName", "")}\n'
            f'- posted: {t.get("postDate", "")}\n'
            f'- votes: {t.get("votes", "")}  comments: {t.get("commentCount", "")}\n'
            f'- url: https://www.kaggle.com/competitions/{COMP}/discussion/{tid}\n\n'
            f'{text}\n')
        ts = time.strftime('%Y-%m-%d %H:%M:%S', time.gmtime())
        rows.append([tid, t.get('postDate', '')[:19], t.get('authorName', ''),
                     t.get('title', '').replace('\t', ' '),
                     f'https://www.kaggle.com/competitions/{COMP}/discussion/{tid}', ts, ''])
        new_topics.append((t, text))

    if rows:
        with open(PENDING, 'a') as f:
            for r in rows:
                f.write('\t'.join(r) + '\n')

    # still-un-adjudicated backlog (with an excerpt, so the wake can triage it)
    backlog = []
    for line in (PENDING.read_text().splitlines() if PENDING.exists() else []):
        if not line.strip():
            continue
        f = line.split('\t')
        tid = f[0]
        cached = CACHE / f'{tid}.md'
        body = cached.read_text() if cached.exists() else ''
        excerpt = ''
        if body:
            lines = [x for x in body.splitlines() if x.strip()]
            excerpt = ' '.join(lines[9:14])[:400]
        backlog.append((f, excerpt))

    out = ['# Competition-discussion radar — Kaggle forum topics',
           '',
           f'Generated {time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime())} by '
           f'`harness/topics_search.py`. {len(topics)} topic(s) exist; '
           f'**{len(new_topics)} NEW**, **{len(backlog)} still un-adjudicated**.',
           '']
    if err:
        out += [f'> ERROR: {err}', '']
    out += ['## NEW this wake', '']
    if new_topics:
        out += ['| id | posted | author | title | votes |', '|---|---|---|---|---|']
        for t, text in new_topics:
            out.append(f'| {t["id"]} | {t.get("postDate", "")[:19]} | {t.get("authorName", "")} | '
                       f'{t.get("title", "")[:90]} | {t.get("votes", "")} |')
        out += ['', '### Excerpts (decide whether to read)', '']
        for t, text in new_topics:
            body = (CACHE / f'{t["id"]}.md')
            first = text[:1400] if text else ''
            out += [f'**{t["id"]} — {t.get("title", "")}**', '', '```', first, '```', '']
    else:
        out += ['(none — every topic already has a verdict or is queued)', '']
    out += ['## Still un-adjudicated', '']
    if backlog:
        out += ['| id | posted | title | excerpt |', '|---|---|---|---|']
        for f, excerpt in backlog:
            out.append(f'| {f[0]} | {f[1][:19]} | {f[3][:70]} | {excerpt[:220]} |')
    else:
        out += ['(none)', '']
    OUT.write_text('\n'.join(out) + '\n')
    SEEN.write_text(json.dumps({str(t['id']): t.get('postDate', '') for t in topics}, indent=1))
    print(f'topics={len(topics)} new={len(new_topics)} backlog={len(backlog)} '
          f'({time.time() - t0:.1f}s) -> {OUT}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
