#!/usr/bin/env python3
"""mcp_pulse.py — MECHANICAL MCP stage for the campaign wake.

WHY THIS EXISTS
---------------
Asking the model "please use the MCP servers" is a request, not a guarantee.
This script makes the MCP pull happen in the PIPELINE, before the agent is
even woken, so new literature and the local paper cache are on disk and the
agent only has to read them.

It calls the SAME code path the arXiv MCP server exposes to the model
(`arxiv_mcp_server.tools.alerts.handle_check_alerts`), so there is exactly one
implementation of a topic watch and no drift between the CLI and the tool.

Outputs (all under work/recon/):
  mcp_alerts.md            — latest check_alerts result (new papers per watch)
  mcp_alerts_<stamp>.md    — dated archive
  mcp_paper_cache.md       — index of every paper already downloaded locally
                              (id | title | published) so the agent never
                              re-downloads or re-reads one of them
  mcp_search.md            — ACTIVE query sweep (harness/mcp_search.py): the
                              fresh paper candidates the agent must triage.
                              The watches alone are passive and narrow; this
                              stage is what makes the campaign RESEARCH.

Usage:
  ~/.local/share/uv/tools/arxiv-mcp-server/bin/python harness/mcp_pulse.py
  harness/mcp_pulse.py --no-alerts     # cache index only (no network)
  harness/mcp_pulse.py --no-search     # skip the active query sweep
"""
from __future__ import annotations

import argparse
import asyncio
import datetime as dt
import json
import pathlib
import sys

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
RECON = ROOT / 'work/recon'
PAPER_DIR = pathlib.Path.home() / '.arxiv-mcp-server/papers'
ALERTS = RECON / 'mcp_alerts.md'
CACHE_INDEX = RECON / 'mcp_paper_cache.md'


def cache_index() -> str:
    """Index of every paper already downloaded by the arXiv MCP."""
    rows = []
    for meta in sorted(PAPER_DIR.glob('*.meta.json')):
        try:
            d = json.loads(meta.read_text())
        except Exception:
            continue
        rows.append((d.get('id', meta.stem.split('.')[0]),
                     (d.get('published') or '')[:10],
                     (d.get('title') or '').strip()))
    rows.sort(key=lambda r: r[1], reverse=True)
    out = ['# MCP paper cache — papers already downloaded (do NOT re-read)',
           '',
           f'Generated {dt.datetime.now(dt.timezone.utc):%Y-%m-%d %H:%M} UTC from '
           f'`{PAPER_DIR}` ({len(rows)} papers).',
           '',
           '| arXiv id | published | title |', '|---|---|---|']
    for rid, pub, title in rows:
        out.append(f'| {rid} | {pub} | {title} |')
    out += ['', 'Deep read notes live in `work/recon/lit_*.md` and the index '
            '`work/LIT_CACHE.md`.', '']
    return '\n'.join(out)


async def run_alerts() -> str:
    # Self-heal an empty watch store (2026-12-15: 0 watches => 0 alerts every wake).
    from harness.watch_seed import seed as seed_watches
    seed_note = await seed_watches()

    from arxiv_mcp_server.tools import alerts as al
    res = await al.handle_check_alerts({})
    parts = []
    for item in res:
        text = getattr(item, 'text', None)
        parts.append(text if text is not None else str(item))
    return seed_note + '\n' + '\n\n'.join(parts)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--no-alerts', action='store_true',
                    help='only refresh the local paper-cache index')
    ap.add_argument('--no-search', action='store_true',
                    help='skip the ACTIVE query sweep (harness/mcp_search.py)')
    args = ap.parse_args()

    RECON.mkdir(parents=True, exist_ok=True)
    stamp = dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H%M')

    body = cache_index()
    CACHE_INDEX.write_text(body)
    print(f'[mcp_pulse] paper cache index -> {CACHE_INDEX}')

    if args.no_alerts:
        return 0

    try:
        raw = asyncio.run(run_alerts())
    except Exception as exc:  # never break the wake over the network
        raw = json.dumps({'status': 'error', 'message': f'mcp_pulse: {exc}'})
        print(f'[mcp_pulse] alerts failed: {exc}')

    head = (f'# MCP alerts — arXiv topic watches '
            f'({dt.datetime.now(dt.timezone.utc):%Y-%m-%d %H:%M} UTC)\n\n'
            'Produced mechanically by `harness/mcp_pulse.py` (same code path as '
            'the `arxiv` MCP `check_alerts` tool). Topics are registered with '
            '`arxiv.watch_topic`; add more with the MCP tool, not by editing '
            '`watched_topics.json`.\n\n')
    ALERTS.write_text(head + raw + '\n')
    (RECON / f'mcp_alerts_{stamp}.md').write_text(head + raw + '\n')
    print(f'[mcp_pulse] alerts -> {ALERTS}')

    # ---- Stage 2: the ACTIVE query sweep (the research engine) -------------
    # The watches above are passive: they only report papers published since
    # the last check, on eight narrow topics.  The campaign's literature input
    # must be a live SEARCH, so the pipeline runs every query in
    # harness/mcp_queries.json and hands the agent a fresh candidate list.
    search_py = ROOT / 'harness/mcp_search.py'
    if not args.no_search and search_py.exists():
        try:
            import subprocess
            subprocess.run([sys.executable, str(search_py)], check=False,
                           timeout=900)
            print(f'[mcp_pulse] active search -> {RECON / "mcp_search.md"}')
        except Exception as exc:
            print(f'[mcp_pulse] active search failed: {exc}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
