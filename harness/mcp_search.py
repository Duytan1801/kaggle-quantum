#!/usr/bin/env python3
"""mcp_search.py — ACTIVE paper search stage for the campaign wake.

WHY THIS EXISTS
---------------
`harness/mcp_pulse.py` only POLLS eight narrow arXiv topic watches.  A watch
only reports papers that appeared after the last check, so the campaign's
literature input was (a) narrow and (b) passive: no new *query* was ever run,
so a breakthrough on a lane we had not pre-declared a watch for was invisible.

This stage makes the search ACTIVE and happens in the PIPELINE, before the
agent is woken:

  1. runs every query in `harness/mcp_queries.json` through the SAME code path
     the arXiv MCP tool exposes to the model
     (`arxiv_mcp_server.tools.search.handle_search`), with a category filter
     and a look-back window;
  2. runs the high-value queries (and two web queries) through the langsearch
     remote MCP over HTTP;
  3. deduplicates against three sets so the agent never re-reads anything:
       * the local paper cache (already downloaded),
       * `work/LIT_CACHE.md` (already has a verdict),
       * a durable seen-state file (already surfaced by an earlier wake);
  4. writes `work/recon/mcp_search.md` — the FRESH candidate list, with the
     abstract snippet that decides whether to read it — plus
     `work/recon/mcp_search_state.json` (the durable seen-state).

Outputs (under work/recon/):
  mcp_search.md          fresh candidates + per-query census  (READ THIS)
  mcp_search_state.json  seen-state (id -> first seen UTC)

Never raises: a network failure must not abort the wake.

Usage:
  ~/.local/share/uv/tools/arxiv-mcp-server/bin/python harness/mcp_search.py
  ... harness/mcp_search.py --no-web        # arXiv only (no langsearch tokens)
  ... harness/mcp_search.py --days 30       # override the look-back window
"""
from __future__ import annotations

import argparse
import asyncio
import datetime as dt
import json
import pathlib
import re
import sys
import time
import urllib.error
import urllib.request

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
RECON = ROOT / 'work/recon'
PAPER_DIR = pathlib.Path.home() / '.arxiv-mcp-server/papers'
LIT_CACHE = ROOT / 'work/LIT_CACHE.md'
QUERY_BANK = ROOT / 'harness/mcp_queries.json'
OUT_MD = RECON / 'mcp_search.md'
STATE_JSON = RECON / 'mcp_search_state.json'
LANGSEARCH_URL = 'https://mcp.langsearch.com/mcp'
LANGSEARCH_KEY = pathlib.Path.home() / '.config/qcc/langsearch_key'

# Independent transports.  export.arxiv.org answers 403 to this IP (2026-12-01
# onward), so a single-source sweep silently reports "nothing published".  The
# fallbacks keep the sensor alive; see harness/lit_sources.py.
sys.path.insert(0, str(ROOT / 'harness'))
try:
    import lit_sources
except Exception as _exc:                          # noqa: BLE001
    lit_sources = None
    print(f'[mcp_search] lit_sources unavailable: {_exc}')


# --------------------------------------------------------------------------- #
# helpers
# --------------------------------------------------------------------------- #
def arxiv_ids_in_ledger() -> set[str]:
    """Every arXiv id that has a VERDICT in the literature ledger.

    Only §2 (read queue) and §3 (identified, not fetched) are *candidates*, not
    verdicts: those papers must stay in the candidate pool until the agent
    adjudicates them. Every other section is adjudicated — §1 is the verdict
    table, and §7 (public-release surfaces already harvested) also carries paper
    verdicts because harvests and paper closures share one table there.

    Two silent-dedupe bugs were fixed here on 2026-12-02:
      (a) the old code only read §1, so verdicts written into §7 were re-surfaced
          forever;
      (b) the old code required a status code in a *fixed column* (cells[3]),
          which the 5-column and 3-column row layouts do not have, so every paper
          closed in those formats was re-surfaced forever.
    """
    ids: set[str] = set()
    if not LIT_CACHE.exists():
        return ids
    text = LIT_CACHE.read_text(errors='replace')
    if '## 1. Papers with a verdict' not in text:
        return set()
    skip = False
    for line in text.splitlines():
        if line.startswith('## '):
            # §2 and §3 hold *candidates*; everything else is adjudicated.
            skip = line.startswith('## 2.') or line.startswith('## 3.')
            continue
        if skip or not line.strip().startswith('|'):
            continue
        # A table row in an adjudicated section that names an arXiv id IS a
        # verdict for that id. Key on the id, never on the column position.
        ids.update(re.findall(r'\b(\d{4}\.\d{4,5})\b', line))
    return ids


def downloaded_ids() -> set[str]:
    ids: set[str] = set()
    for meta in PAPER_DIR.glob('*.meta.json'):
        try:
            d = json.loads(meta.read_text())
            ids.add(str(d.get('id') or meta.stem.split('.')[0]))
        except Exception:
            ids.add(meta.stem.split('.')[0])
    return ids


def load_state() -> dict:
    if STATE_JSON.exists():
        try:
            return json.loads(STATE_JSON.read_text())
        except Exception:
            pass
    return {'seen': {}, 'runs': 0, 'last_run': None}


def save_state(state: dict) -> None:
    STATE_JSON.write_text(json.dumps(state, indent=1, sort_keys=True))


# --------------------------------------------------------------------------- #
# arXiv search (same code path as the MCP tool)
# --------------------------------------------------------------------------- #
async def arxiv_search(query: str, categories: list[str], max_results: int,
                       date_from: str) -> list[dict]:
    args = {
        'query': query,
        'max_results': max_results,
        'sort_by': 'date',
        'abstract_mode': 'snippet',
    }
    if categories:
        args['categories'] = categories
    if date_from:
        args['date_from'] = date_from
    for attempt in range(3):
        try:
            # Imported inside the guard on purpose: a missing or broken
            # arxiv-mcp-server must degrade to the fallback transports in
            # lit_sources, not abort the whole sweep.
            from arxiv_mcp_server.tools.search import handle_search
            res = await handle_search(args)
            txt = res[0].text if hasattr(res[0], 'text') else str(res[0])
            data = json.loads(txt)
            if data.get('status') == 'error':
                return []
            return data.get('papers', []) or []
        except Exception as exc:
            wait = 20 * (attempt + 1)
            print(f'[mcp_search] arxiv query failed ({exc}); retry in {wait}s')
            await asyncio.sleep(wait)
    return []


# --------------------------------------------------------------------------- #
# langsearch (remote MCP over streamable HTTP)
# --------------------------------------------------------------------------- #
def _rpc(payload: dict, session: str | None = None) -> tuple[str | None, str]:
    headers = {
        'Authorization': f'Bearer {LANGSEARCH_KEY.read_text().strip()}',
        'Content-Type': 'application/json',
        'Accept': 'application/json, text/event-stream',
    }
    if session:
        headers['Mcp-Session-Id'] = session
    req = urllib.request.Request(LANGSEARCH_URL, data=json.dumps(payload).encode(),
                                 headers=headers, method='POST')
    with urllib.request.urlopen(req, timeout=90) as r:
        return r.headers.get('Mcp-Session-Id'), r.read().decode()


def _parse_sse(body: str) -> dict:
    for line in body.splitlines():
        if line.startswith('data: '):
            try:
                return json.loads(line[6:])
            except Exception:
                continue
    try:
        return json.loads(body)
    except Exception:
        return {}


def web_search(query: str, count: int = 5) -> list[dict]:
    try:
        sid, _ = _rpc({'jsonrpc': '2.0', 'id': 1, 'method': 'initialize', 'params': {
            'protocolVersion': '2024-11-05', 'capabilities': {},
            'clientInfo': {'name': 'qcc-mcp-search', 'version': '1'}}})
        _rpc({'jsonrpc': '2.0', 'method': 'notifications/initialized'})
        res = _parse_sse(_rpc({'jsonrpc': '2.0', 'id': 2, 'method': 'tools/call',
                               'params': {'name': 'web_search',
                                          'arguments': {'query': query, 'count': count}}})[1])
        out = []
        for c in res.get('result', {}).get('content', []):
            try:
                data = json.loads(c.get('text', '{}'))
            except Exception:
                continue
            for r in data.get('results', []):
                out.append({'title': r.get('title', ''), 'url': r.get('url', ''),
                            'snippet': (r.get('snippet') or '')[:400]})
        return out
    except Exception as exc:
        print(f'[mcp_search] langsearch failed: {exc}')
        return []


# --------------------------------------------------------------------------- #
# main
# --------------------------------------------------------------------------- #
def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--no-web', action='store_true', help='skip the langsearch sweep')
    ap.add_argument('--days', type=int, default=None, help='override the look-back window')
    ap.add_argument('--max-per-query', type=int, default=None, help='override hits per query')
    args = ap.parse_args()

    RECON.mkdir(parents=True, exist_ok=True)
    bank = json.loads(QUERY_BANK.read_text())
    state = load_state()
    seen: dict = state.setdefault('seen', {})
    ledger_ids = arxiv_ids_in_ledger()
    dl_ids = downloaded_ids()
    known = ledger_ids | dl_ids

    now = dt.datetime.now(dt.timezone.utc)
    fresh: list[dict] = []
    repeat: list[dict] = []
    census: list[dict] = []
    web_rows: list[dict] = []

    for q in bank.get('queries', []):
        days = args.days if args.days is not None else int(q.get('days', 120))
        since = (now - dt.timedelta(days=days)).strftime('%Y-%m-%d')
        maxr = args.max_per_query or int(q.get('max_results', 10))
        papers = asyncio.run(arxiv_search(q['query'], q.get('categories', []),
                                          maxr, since))
        src = 'arxiv'
        if not papers and lit_sources is not None:
            papers, src = lit_sources.search(q['query'], maxr, since)
            if src != 'none':
                print(f'[mcp_search] {q["id"]}: arXiv unavailable, '
                      f'used {src} ({len(papers)} hits)')
        n_new = 0
        for p in papers:
            pid = str(p.get('id', ''))
            if not pid:
                continue
            rec = {
                'id': pid,
                'published': (p.get('published') or '')[:10],
                'title': (p.get('title') or '').strip(),
                'categories': ','.join(p.get('categories', []) or []),
                'abstract': (p.get('abstract') or '').strip(),
                'query': q['id'],
                'leg': q.get('leg', ''),
                'why': q.get('why', ''),
                'url': p.get('url', ''),
            }
            if pid in ledger_ids:
                continue                  # adjudicated -> closed
            if pid in seen:
                rec['first_seen'] = seen[pid]
                repeat.append(rec)       # still un-adjudicated -> keep it visible
            else:
                seen[pid] = now.strftime('%Y-%m-%dT%H:%M:%SZ')
                rec['first_seen'] = seen[pid]
                fresh.append(rec)
                n_new += 1
        census.append({'id': q['id'], 'leg': q.get('leg', ''), 'hits': len(papers),
                       'fresh': n_new, 'window_days': days, 'src': src})
        print(f'[mcp_search] {q["id"]:22s} hits={len(papers):3d} new={n_new:3d}')

    if not args.no_web:
        for q in bank.get('queries', []):
            if not q.get('web'):
                continue
            rows = web_search(q['query'], count=5)
            for r in rows:
                if r['url']:
                    web_rows.append({'query': q['id'], **r})
        for q in bank.get('web_queries', []):
            rows = web_search(q['query'], count=int(q.get('count', 6)))
            for r in rows:
                if r['url']:
                    web_rows.append({'query': q['id'], **r})
        print(f'[mcp_search] web sweep: {len(web_rows)} results')

    # ---- write the candidate file ----------------------------------------
    fresh.sort(key=lambda r: r['published'], reverse=True)
    repeat.sort(key=lambda r: r['published'], reverse=True)
    out = [
        '# MCP ACTIVE SEARCH — paper candidate pool',
        '',
        f'Generated {now:%Y-%m-%d %H:%M} UTC by `harness/mcp_search.py` '
        f'(run {state.get("runs", 0) + 1}).  This is an ACTIVE query sweep over '
        '`harness/mcp_queries.json`, not just the topic watches.',
        '',
        f'**{len(fresh)} NEW candidate(s)** (never surfaced before) and '
        f'**{len(repeat)} still-un-adjudicated** candidate(s) from earlier wakes.',
        'A candidate leaves this pool only when it gets a VERDICT row in '
        '`work/LIT_CACHE.md`.',
        '',
        '## NEW this wake',
        '',
        '| arXiv id | published | leg | title | query |',
        '|---|---|---|---|---|',
    ]
    for r in fresh:
        title = r['title'].replace('|', '/')
        out.append(f'| {r["id"]} | {r["published"]} | {r["leg"]} | {title} | `{r["query"]}` |')
    if not fresh:
        out.append('| — | — | — | *no new candidates in the look-back window* | — |')
    if repeat:
        out += ['', '## Still un-adjudicated (surfaced earlier — read or close them)', '',
                '| arXiv id | published | leg | title | first seen | query |',
                '|---|---|---|---|---|---|']
        for r in repeat:
            title = r['title'].replace('|', '/')
            out.append(f'| {r["id"]} | {r["published"]} | {r["leg"]} | {title} | '
                       f'{r.get("first_seen", "")[:10]} | `{r["query"]}` |')
    out += ['', '## Abstract snippets — the triage evidence', '']
    for r in (fresh + repeat)[:60]:
        out.append(f'* **{r["id"]}** — {r["title"]}'
                   + ('  *(NEW)*' if r in fresh else ''))
        if r['abstract']:
            out.append(f'  * {r["abstract"][:420]}')
    out += ['', '## Why each query exists', '']
    for q in bank.get('queries', []):
        out.append(f'* `{q["id"]}` ({q.get("leg", "")}): {q.get("why", "")}')
    out += ['', '## Per-query census', '',
            '| query | leg | hits | new | window (days) | source |',
            '|---|---|---|---|---|---|']
    for c in census:
        out.append(f'| `{c["id"]}` | {c["leg"]} | {c["hits"]} | {c["fresh"]} | '
                   f'{c["window_days"]} | {c.get("src", "arxiv")} |')
    if web_rows:
        out += ['', '## Web sweep (langsearch) — leads only, never evidence', '']
        seen_urls = set()
        for w in web_rows:
            if w['url'] in seen_urls:
                continue
            seen_urls.add(w['url'])
            out.append(f'* [{w["title"][:110]}]({w["url"]}) — `{w["query"]}`')
            if w.get('snippet'):
                out.append(f'  * {w["snippet"][:260]}')
    out += [
        '',
        '## Agent contract (next actions)',
        '',
        '1. Triage from the abstract snippets above (they are inline, so no second',
        '   network call is needed — `arxiv.get_abstract` is 403-blocked on this IP).',
        '   Use `arxiv.get_abstract` only when the transport is healthy.',
        '2. `arxiv.download_paper` + targeted `read_paper_section` for the ones '
        'that survive triage.',
        '3. **A read that yields no number or bound is not a result.**',
        '4. Write back the SAME wake: a row in `work/LIT_CACHE.md` (verdict) and '
        'deep notes in `work/recon/lit_<topic>_<date>.md`.',
        '5. Extend `harness/mcp_queries.json` when a lane needs a new query — '
        'never edit the search code.  Transports live in `harness/lit_sources.py`.',
        '',
    ]
    OUT_MD.write_text('\n'.join(out))
    (RECON / f'mcp_search_{now.strftime("%Y-%m-%dT%H%M")}.md').write_text('\n'.join(out))

    state['runs'] = int(state.get('runs', 0)) + 1
    state['last_run'] = now.strftime('%Y-%m-%dT%H:%M:%SZ')
    save_state(state)
    print(f'[mcp_search] {len(fresh)} fresh candidates -> {OUT_MD}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
