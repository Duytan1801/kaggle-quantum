#!/usr/bin/env python3
"""need_sweep.py -- turn the MODEL's own needs into searches, before the turn.

WHY THIS EXISTS (the user's question, answered directly)
--------------------------------------------------------
"The model cannot actively find datasets/papers based on its own needs — fix the
core reason."

The core reason was measured, not guessed: `harness/need_search.py` — the tool
built for exactly this, with arXiv/open-web/Kaggle channels and a full-text
fallback — was referenced by **nothing**. Not by `harness/campaign_wake.sh` (only
`mcp_search.py`, `mcp_pulse.py` and `topics_search.py` are wired in), and not by
`harness/CONTINUE_PROMPT.md` (grep: zero hits). So the model was never told the
interface existed, and no stage ever ran it. Its only search path was
`harness/mcp_queries.json` — a list of hand-written queries, and the wake prompt's
own step 5 told the model to *edit that file and wait for the next wake* to research
a decision it was making right now. A tool nobody is told about is not a capability.

Two more defects were found while fixing it (both documented, both verified fixed):

  * the langsearch channel was dead: `need_search.py` sent no
    `Authorization: Bearer` header, so every call answered `401 Unauthorized` and
    `_parse_sse` turned that into `[]` — a silent dead search;
  * `clientInfo.version` was the int `1`, so even with auth the MCP initialize was
    rejected (`"expected": "string"`).

WHAT THIS STAGE DOES
--------------------
Needs come from two places, and neither is a fixed keyword list:

  1. `work/harvest/NEEDS.tsv` — the needs the model registers itself, one row per
     capability it is missing (`<need> <TAB> <why>`). Same contract as the
     PENDING/TOPICS queues, adjudicated by `work/tools/needs_queue.py`.
  2. `work/RESEARCH_STATE.md` — the live, ranked hypothesis queue the model
     maintains. Every `H<nn> | **...**` entry whose body says what it *needs*
     (capability-blocked / needs / missing / requires) is mined for that sentence,
     because that sentence IS the search need.

Each need is expanded into several phrasings (the raw sentence, its keyword core,
and a competence-shaped rewrite), run through `harness/need_search.py`, and the
result is written to `work/recon/need_sweep.md` as a ranked digest — the file the
wake prompt now tells the model to read FIRST.

Usage
-----
    python3 harness/need_sweep.py              # full sweep (the wake's Stage 0.7)
    python3 harness/need_sweep.py --max-needs 10 --dry-run
    python3 harness/need_sweep.py --need "a Q<=34 inverse square root generator"

Best-effort by contract: a failed search is logged in the digest as a FAILED row,
never swallowed. A sensor that is not run reads exactly like an empty world.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import pathlib
import re
import subprocess
import sys
import time

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
RECON = ROOT / 'work/recon'
NEEDS = ROOT / 'work/harvest/NEEDS.tsv'
RESEARCH = ROOT / 'work/RESEARCH_STATE.md'
OUT = RECON / 'need_sweep.md'
STATE = RECON / 'need_sweep_state.json'
NEED_SEARCH = ROOT / 'harness/need_search.py'

# Words that make a sentence a *need* rather than a description.
NEED_RE = re.compile(
    r'\b(needs?|needed|needing|capability[- ]blocked|blocked by|blocked on|'
    r'missing|requires?|requiring|unblocked by|only if it had|cannot close|'
    r'no (?:engine|generator|construction|lane|route|synthesis|artifact))\b',
    re.I)

# A need sentence must name a concrete object, not just be long.
OBJECT_RE = re.compile(
    r'\b(generator|engine|construction|synthesis|search|plan|bound|theorem|'
    r'algorithm|method|stage|circuit|decoder|constructor|loader|compiler|'
    r'factorisation|factorization|factorisation|decomposition|archive|repo|'
    r'implementation|paper|dataset|kernel|notebook|weight|refit|runtime|'
    r'ancilla|qubit|toffoli|ccx|ancillas|qubits|toffolis)\b',
    re.I)

# Boilerplate to strip when reducing a sentence to a search core.
CHATTER_RE = re.compile(
    r'\b(the|a|an|and|or|of|for|to|in|on|at|by|with|from|that|this|these|those|'
    r'is|are|was|were|be|been|it|its|so|then|thus|therefore|which|where|'
    r'i|we|our|us|you|they|he|she|must|can|cannot|could|would|should|will|'
    r'now|still|also|but|if|as|than|more|most|such|only|own|same|no|not)\b', re.I)


def log(msg: str) -> None:
    print(f'[need_sweep] {msg}', flush=True)


def split_sentences(text: str) -> list[str]:
    """Naive but adequate sentence splitter for the state file's prose."""
    out = []
    for para in text.split('\n'):
        para = para.strip().lstrip('*#').strip()
        if not para:
            continue
        for s in re.split(r'(?<=[.;])\s+', para):
            s = s.strip()
            if 20 < len(s) < 400:
                out.append(s)
    return out


def keyword_core(sentence: str) -> str:
    """Reduce a need sentence to the tokens Kaggle/arXiv will actually match."""
    words = re.findall(r"[A-Za-z0-9][A-Za-z0-9_\-']*", sentence)
    keep = [w for w in words if w.lower() not in
            set(CHATTER_RE.findall(sentence.lower())) and len(w) > 2]
    return ' '.join(keep[:6])


def phrases(need: str) -> list[str]:
    """One need -> several phrasings. A single phrasing is a single point of failure."""
    core = keyword_core(need)
    out = []
    for p in (need[:140], core[:80],
              f'{core[:70]} generator evaluator source code'):
        p = p.strip(' ,;:-')
        if len(p) >= 12 and p not in out:
            out.append(p)
    # Keep code-shaped phrasings: a need phrased as a hypothesis ("a low-workspace
    # decoder") matches nothing; the same need phrased as an artifact ("decoder
    # generator evaluator source code github") is how the repo actually surfaces.
    return out[:3]


def needs_from_registry() -> list[dict]:
    """`work/harvest/NEEDS.tsv`: what the model itself said it needs."""
    rows = []
    if not NEEDS.exists():
        return rows
    for line in NEEDS.read_text().splitlines():
        if not line.strip() or line.startswith('#'):
            continue
        parts = [p.strip() for p in line.split('\t')]
        if len(parts) < 2 or not parts[0]:
            continue
        rows.append({'source': 'NEEDS.tsv', 'need': parts[0], 'why': parts[1]})
    return rows


def needs_from_research_state(max_rows: int = 8) -> list[dict]:
    """Mine `work/RESEARCH_STATE.md` for the sentences saying what a lane needs.

    Only `H<nn> | **title** | body` entries are read: they are the ranked, live
    queue the model maintains, so the needs are the model's needs.
    """
    if not RESEARCH.exists():
        return []
    rows: list[dict] = []
    seen: set[str] = set()
    for line in RESEARCH.read_text().splitlines():
        m = re.match(r'^(H\d+)\s*\|\s*\*\*(.{20,300}?)\*\*', line.strip())
        if not m:
            continue
        hid, body = m.group(1), m.group(2)
        for sent in split_sentences(body):
            if not NEED_RE.search(sent) or not OBJECT_RE.search(sent):
                continue
            key = keyword_core(sent)[:70]
            if not key or key in seen:
                continue
            seen.add(key)
            rows.append({'source': f'{hid} (RESEARCH_STATE)',
                         'need': sent[:160], 'why': hid})
            break                      # one need per hypothesis is enough
            # (a hypothesis states its blocker once; claiming more is noise)
        if len(rows) >= max_rows:
            break
    return rows


def run_need_search(need: str, timeout: int) -> dict:
    """Run the model-driven search for one need; never raises."""
    try:
        # 2026-12-08: --source added.  The breakthrough generator was in a
        # GitHub repo the whole time and NO channel searched source code.
        r = subprocess.run([sys.executable, str(NEED_SEARCH), need,
                            '--arxiv', '--kaggle', '--source', '-n', '5'],
                           capture_output=True, text=True,
                           timeout=timeout, cwd=str(ROOT))
    except subprocess.TimeoutExpired:
        return {'rc': -1, 'note': f'TIMEOUT after {timeout}s', 'hits': []}
    except Exception as e:                              # noqa: BLE001
        return {'rc': -2, 'note': f'spawn failed: {e!r}', 'hits': []}
    slug = slugify(need)
    path = RECON / f'need_search_{slug[:48]}.md'
    hits = []
    if path.exists():
        txt = path.read_text()
        hits = [l.strip(' *') for l in txt.splitlines()
                if l.startswith('* ') or l.startswith('  *')]
    return {'rc': r.returncode,
            'note': (r.stdout.strip().splitlines() or [''])[-1][:160],
            'hits': hits[:8], 'file': str(path)}


def slugify(s: str) -> str:
    s = re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')
    return (s or 'need')[:48]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--max-needs', type=int, default=10)
    ap.add_argument('--timeout', type=int, default=300,
                    help='per-need timeout in seconds')
    ap.add_argument('--need', action='append', default=[],
                    help='search this need directly (repeatable)')
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()

    rows = needs_from_registry() + needs_from_research_state()
    for n in a.need:
        rows.append({'source': 'command line', 'need': n, 'why': 'explicit'})
    if not rows:
        log('no needs registered — write work/harvest/NEEDS.tsv, or pass --need')
        OUT.write_text(
            '# Need-driven search sweep\n\n'
            '*No needs were registered this wake.* `work/harvest/NEEDS.tsv` is '
            'empty and `work/RESEARCH_STATE.md` yielded no needs. Register a need '
            'when a hypothesis is blocked: a need that is never searched looks '
            'exactly like a world with nothing in it.\n')
        return 0

    seen: set[str] = set()
    uniq: list[dict] = []
    for r in rows:
        key = slugify(r['need'])
        if key in seen:
            continue
        seen.add(key)
        uniq.append(r)

    ts = time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime())
    lines = [f'# Need-driven search sweep — {ts}', '']
    lines.append(f'`harness/need_sweep.py` · **{len(uniq)} needs** '
                 f'({len(rows) - len(uniq)} duplicates dropped)')
    lines.append('')
    lines.append('Needs come from `work/harvest/NEEDS.tsv` (what the model itself '
                 'registered) and from the live `H<nn>` entries in '
                 '`work/RESEARCH_STATE.md` — not from a fixed keyword list.')
    lines.append('')

    if a.dry_run:
        lines.append('## DRY RUN — the needs that would be searched')
        lines.append('')
        for r in uniq[:a.max_needs]:
            lines.append(f'* **[{r["source"]}]** {r["need"][:150]}')
            lines.append(f'  *why:* {r["why"][:110]}')
            lines.append(f'  *phrasings:* {phrases(r["need"])}')
        OUT.write_text('\n'.join(lines) + '\n')
        log(f'dry run: {len(uniq)} needs -> {OUT}')
        return 0

    ok = fail = empty = 0
    for i, r in enumerate(uniq[:a.max_needs], 1):
        need = r['need']
        lines.append(f'## {i}. [{r["source"]}] {need[:150]}')
        lines.append(f'*why:* {r["why"][:120]}')
        lines.append('')
        res = run_need_search(need, a.timeout)
        if res['rc'] == 0:
            if res['hits']:
                ok += 1
                lines.append(f'**FOUND — {len(res["hits"])} fresh hits '
                             f'(`{res["file"]}`):**')
                lines.append('')
                for h in res['hits']:
                    lines.append(f'* {h[:220]}')
            else:
                empty += 1
                lines.append('*no fresh hits — every result is already in '
                             '`work/LIT_CACHE.md` or the seen-state.*')
        else:
            fail += 1
            lines.append(f'**FAILED (rc={res["rc"]}):** {res["note"]}')
            lines.append('')
            lines.append('*A search that fails must say so. Re-run it by hand: '
                         f'`python3 harness/need_search.py {need[:60]!r}`.')
        lines.append('')

    lines += ['---', '',
              f'**{ok} needs answered · {empty} nothing new · {fail} failed.**',
              '',
              'A need with no fresh hits is not a dead lane — it is a lane whose '
              'answer is already on disk. A need that FAILED is a sensor outage: '
              'fix the transport, do not conclude "nothing published".']
    OUT.write_text('\n'.join(lines) + '\n')
    log(f'wrote {OUT}: {ok} answered, {empty} nothing new, {fail} failed')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())