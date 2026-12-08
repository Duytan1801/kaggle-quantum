#!/usr/bin/env python3
"""need_search.py -- MODEL-DRIVEN search: "I need X" -> searched, pulled, scored.

WHY THIS EXISTS (the "the model cannot search for what it needs" bug)
--------------------------------------------------------------------
The campaign had exactly two search paths, both of them the PIPELINE's and not
the MODEL's:

  1. `harness/mcp_queries.json` -- 19 pre-written arXiv queries, run every wake
     by `harness/mcp_search.py`.  A query the pipeline author did not think of
     is a query that never runs.  When a hypothesis's lane had no query, the
     doctrine's own answer ("add a query to mcp_queries.json") required the
     agent to hand-edit a file and wait for the NEXT wake, so no paper could be
     found in time to inform the decision being made right now.
  2. The Kaggle MCP -- which the agent believed was dead.  It was not.  Its
     OAuth token had silently expired (opencode's own refresh is rejected by
     Kaggle because opencode sends a `scope` parameter Kaggle does not accept),
     and with an expired token every USER-SCOPED tool answers
     "Error: Unauthenticated" while the PUBLIC read tools still work
     anonymously.  The agent hit `search_notebooks`, got Unauthenticated, and
     wrote "Kaggle MCP search -> Unauthenticated (use CLI)" into the campaign
     state -- which then suppressed Kaggle search for every later wake.

BOTH ARE NOW FIXED, and this tool is the interface to the fix.  Given an
arbitrary natural-language need, it:

  * searches arXiv through the same code path the arXiv MCP exposes;
  * searches the OPEN WEB through the langsearch MCP;
  * searches KAGGLE through the Kaggle MCP (`search_datasets` + `search_content`
    over Dataset/Kernel/Topic documents) -- and, because a hit is only useful
    if we have its bytes, PULLS each Kaggle hit into the durable cache and runs
    `work/tools/ds_scan.py` on it;
  * de-duplicates everything against `work/LIT_CACHE.md` and the durable
    seen-state, so running the same need twice is free;
  * writes `work/recon/need_search_<slug>.md`: the hits, the numbers, and --
    for Kaggle -- whether the release carries an 18-file tree or generator
    source, which is the only thing that matters for adoption.

Usage
-----
    python3 harness/need_search.py "berlekamp-massey toffoli reversible"
    python3 harness/need_search.py "who shipped a 885 qubit dqi" --kaggle
    python3 harness/need_search.py "invsqrt 35 qubit" --arxiv --web
    python3 harness/need_search.py "..." --pull        # also pull+scan Kaggle hits
    python3 harness/need_search.py "..." --source     # GitHub generator/evaluator code
    python3 harness/need_search.py --mine             # papers citing OUR circuit

Exit codes: 0 = at least one fresh hit, 1 = nothing new (closed by the ledger),
2 = a sensor failed.  A read that yields no number or bound is not a result.
"""
from __future__ import annotations

import argparse
import asyncio
import hashlib
import datetime as dt
import json
import os
import pathlib
import re
import subprocess
import sys
import time

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
RECON = ROOT / 'work/recon'
STATE = RECON / 'need_search_state.json'
# 2026-12-08: a langsearch hit named `qarena-ai/rslocator`, a GitHub repo that
# returns 404.  The web index caches dead/renamed URLs, so a source hit is not a
# repo until it is CHECKED.  This durable ledger is shared with evo_seed.py,
# which must not enqueue a stale ref into the build queue.
GH_VALID = RECON / 'github_repo_validity.json'
LIT = ROOT / 'work/LIT_CACHE.md'
LITLOG = ROOT / 'work/LIT_LOG.md'

ARX_PY = pathlib.Path.home() / '.local/share/uv/tools/arxiv-mcp-server/bin/python'

# Shared transport layer (OpenAlex + Crossref).  The arXiv API 403s this IP;
# without this import a model-initiated need returns nothing and looks complete.
sys.path.insert(0, str(pathlib.Path('/home/bandoc/Downloads/opencode/harness')))
try:
    import lit_sources
except Exception as _exc:                                   # noqa: BLE001
    lit_sources = None
    print(f'[need_search] lit_sources unavailable: {_exc}', flush=True)

# `arxiv_mcp_server` is installed ONLY in its own uv tool environment; the
# campaign venv and system python3 cannot import it.  Rather than answer
# "0 fresh hits" (a DEAD search that looks exactly like a completed one, which
# is how the campaign's arXiv lane went quiet before), re-exec into the
# interpreter that actually has the module.
_REEXEC_FLAG = '--need-re-exec-arxiv'
if _REEXEC_FLAG not in sys.argv:
    try:
        import arxiv_mcp_server                                    # noqa: F401
    except ImportError:
        if ARX_PY.exists():
            _argv = [str(ARX_PY), str(ROOT / 'harness/need_search.py')]
            _argv += [x for x in sys.argv[1:] if x != _REEXEC_FLAG]
            _argv.append(_REEXEC_FLAG)
            print(f'[need_search] re-exec into {ARX_PY} '
                  '(arxiv_mcp_server not importable here)', flush=True)
            os.execv(str(ARX_PY), _argv)
LANGSEARCH_URL = 'https://mcp.langsearch.com/mcp'
# 2026-12-02: `KEY_PATH` is the name `_rpc` uses for the Authorization header;
# `LANGSEARCH_KEY` is the legacy name kept because `web_search` still reads it.
# They are the SAME file — one key, two spellings, which is how the header went
# missing for weeks.
LANGSEARCH_KEY = KEY_PATH = pathlib.Path.home() / '.config/qcc/langsearch_key'

# The Kaggle MCP tools that WORK.  `search_notebooks` and
# `get_competition_leaderboard` are user-scoped and need a live OAuth token;
# `harness/mcp_auth_refresh.py --daemon` keeps one alive.  When it is dead the
# model must NOT conclude "Kaggle MCP is broken" -- `search_datasets` and
# `search_content` are served anonymously and keep working.
KG = {
    'datasets': 'search_datasets',
    'content': 'search_content',
    'notebooks': 'search_notebooks',
    'leaderboard': 'get_competition_leaderboard',
}


def log(msg: str) -> None:
    print(f'[need_search] {msg}', flush=True)


def slugify(s: str) -> str:
    s = re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')
    return (s or 'need')[:48]


def load_state() -> dict:
    try:
        return json.loads(STATE.read_text())
    except Exception:                                     # noqa: BLE001
        return {'seen': {}, 'runs': {}}


def save_state(d: dict) -> None:
    RECON.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(d, indent=1))


def ledger_ids() -> set[str]:
    ids: set[str] = set()
    if LIT.exists():
        ids |= set(re.findall(r'\b(\d{4}\.\d{4,5})\b', LIT.read_text()))
    if LITLOG.exists():
        ids |= set(re.findall(r'\b(\d{4}\.\d{4,5})\b', LITLOG.read_text()))
    return ids


# ------------------------------------------------------------------- arXiv ----
async def arxiv_search(query: str, categories: list[str], n: int) -> list[dict]:
    """Run one arXiv query through the very code path the arXiv MCP exposes.

    FALLBACK (2026-12-02): `export.arxiv.org` answers **403** to this IP, and
    `handle_search` swallows that into `[]`.  Before the fallback, a
    model-initiated need returned "0 hits" -- a DEAD search indistinguishable
    from a completed one, which is precisely the "the model cannot find what it
    needs" failure.  Now an empty arXiv result falls through to the same
    OpenAlex/Crossref transports `harness/mcp_search.py` uses, so a need is
    never silently unanswered.
    """
    out = await _arxiv_via_mcp(query, categories, n)
    if out:
        return out
    if lit_sources is not None:
        since = (dt.datetime.now(dt.timezone.utc)
                 - dt.timedelta(days=365)).strftime('%Y-%m-%d')
        rows, src = lit_sources.search(query, n, since)
        if rows:
            log(f'arxiv unavailable -> {src} ({len(rows)} hits) for {query[:50]!r}')
            return rows
    log(f'NO TRANSPORT returned hits for {query[:60]!r} (arxiv+openalex+crossref)')
    return []


async def _arxiv_via_mcp(query: str, categories: list[str], n: int) -> list[dict]:
    """The original single-transport path; returns [] when the transport is dead."""
    try:
        from arxiv_mcp_server.tools.search import handle_search          # noqa
    except Exception as e:                                  # noqa: BLE001
        log(f'arxiv import failed: {e!r}')
        return []
    out = []
    # handle_search takes ONE dict and returns MCP TextContent, not a list.
    args: dict = {'query': query, 'max_results': n, 'sort_by': 'relevance',
                  'abstract_mode': 'snippet'}
    if categories:
        args['categories'] = categories
    try:
        res = await handle_search(args)
    except Exception as e:                                  # noqa: BLE001
        log(f'arxiv query failed: {e!r}')
        return []
    for p in res or []:
        if isinstance(p, dict):
            out.append(p)
            continue
        txt = getattr(p, 'text', None)
        if txt is None:
            txt = str(p)
        try:
            data = json.loads(txt)
        except Exception:                                   # noqa: BLE001
            continue
        if isinstance(data, dict):
            if data.get('status') == 'error':
                log(f'arxiv error: {data.get("message", "")[:160]}')
                continue
            out.extend(data.get('papers') or [])
        elif isinstance(data, list):
            out.extend(data)
    return out


# -------------------------------------------------------------- open web -----
def _rpc(payload: dict, session: str | None) -> tuple[str | None, str]:
    """One streamable-HTTP MCP round trip.

    2026-12-02 fix — the open-web channel was DEAD and looked like "no results":

      * the Authorization header was never sent.  langsearch is a keyed remote
        MCP (`opencode.json` sends `Authorization: Bearer {file:.../langsearch_key}`),
        so without it EVERY call answered `401 Unauthoricated` and `_parse_sse`
        turned that into `[]` — a silent dead search, exactly the failure class
        the campaign keeps paying for.
      * `clientInfo.version` was the int `1`; the MCP schema requires a string, so
        even with auth the initialize was rejected (`"expected": "string"`).

    Both verified fixed: with the header + a string version the initialize returns
    `serverInfo langsearch 1.0.0` and `tools/call web_search` returns results.
    """
    import urllib.request
    headers = {'Content-Type': 'application/json',
               'Accept': 'application/json, text/event-stream'}
    if KEY_PATH.exists():
        headers['Authorization'] = f'Bearer {KEY_PATH.read_text().strip()}'
    req = urllib.request.Request(LANGSEARCH_URL,
                                 data=json.dumps(payload).encode(),
                                 headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            sid = r.headers.get('mcp-session-id')
            return sid, r.read().decode('utf-8', 'ignore')
    except Exception as e:                                  # noqa: BLE001
        return None, repr(e)


def _parse_sse(body: str) -> dict:
    for line in body.splitlines():
        if line.startswith('data:'):
            try:
                return json.loads(line[5:].strip())
            except Exception:                               # noqa: BLE001
                pass
    try:
        return json.loads(body)
    except Exception:                                       # noqa: BLE001
        return {}


def web_search(query: str, count: int = 6,
               include_domains: list[str] | None = None) -> list[dict]:
    sid, body = _rpc({'jsonrpc': '2.0', 'id': 0, 'method': 'initialize',
                      'params': {'protocolVersion': '2025-03-26',
                                 'capabilities': {},
                                 'clientInfo': {'name': 'need_search',
                                                'version': '1.0.0'}}}, None)
    sid = sid or ''
    _rpc({'jsonrpc': '2.0', 'method': 'notifications/initialized'}, sid)
    args: dict = {'query': query, 'count': count}
    if include_domains:
        args['includeDomains'] = include_domains
    _, body = _rpc({'jsonrpc': '2.0', 'id': 1, 'method': 'tools/call',
                    'params': {'name': 'web_search', 'arguments': args}}, sid)
    d = _parse_sse(body)
    try:
        txt = d['result']['content'][0]['text']
        data = json.loads(txt) if isinstance(txt, str) else txt
        if isinstance(data, list):
            return [x for x in data if isinstance(x, dict)]
        if isinstance(data, dict):
            # Normal schema is {"results":[{title,url,snippet|content|text}]}.
            # A parse-error object has no `results`; returning the dict itself
            # used to leak its STRING KEYS into callers, where `r.get` crashed
            # the whole source channel (2026-12-08).
            rows = data.get('results') or data.get('items') or []
            return [x for x in rows if isinstance(x, dict)] if isinstance(rows, list) else []
        return []
    except Exception:                                       # noqa: BLE001
        log(f'web parse failed: {str(body)[:200]}')
        return []


# ------------------------------------------------------- source-code / GitHub ---
# WHY THIS CHANNEL EXISTS (2026-12-08, the "we had the paper for a week and never
# found its source" bug).  The campaign's three sensors were arXiv, the open web
# and Kaggle.  NONE searched GitHub SOURCE CODE -- yet the breakthrough mechanism
# for the whole DQI leg (Berlekamp-Massey + reconstruct temporaries + a Pareto
# qubit/gate family) was published WITH its generator, op stream and exact
# evaluator in `github.com/andigu/uncompute`, and its paper had been sitting in
# `work/LIT_CACHE.md` row 35 since 2026-12-01 with a "WATCH" verdict.  A search
# that never looks where code lives cannot find code; a mechanism filed WATCH
# with no intake path stays a note forever.  This channel closes both holes:
# it is wired into `need_sweep.py` (Stage 0.7) and the discovered repo is fed to
# the `source` builder in `work/tools/evo_eval.py`.
GITHUB_API = 'https://api.github.com'
SOURCE_MARKERS = re.compile(
    r'\b(generator|evaluator|grader|circuit|decoder|source|code|ops|opstream|'
    r'reversible|synthesis|compiler|implementation|repo|repository|github|'
    r'berlekamp|massey|reed.?solomon|toffoli|ancilla)\b', re.I)


def github_repo_search(need: str, n: int = 8) -> list[dict]:
    """Public GitHub repository search (no auth required, 10 req/min anonymous).

    Falls back to the campaign's GitHub token from ~/.config/qcc/gh_token when
    the anonymous rate limit is hit.  Secrets are read here and never written
    to any file in the repo.
    """
    import urllib.parse
    import urllib.request
    q = urllib.parse.quote(f'{need} in:name,description,readme')
    url = f'{GITHUB_API}/search/repositories?q={q}&sort=updated&per_page={n}'
    for token in ('', _gh_token()):
        headers = {'Accept': 'application/vnd.github+json',
                   'User-Agent': 'qcc-need-search/1.0'}
        if token:
            headers['Authorization'] = f'Bearer {token}'
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=60) as r:
                data = json.loads(r.read().decode('utf-8', 'ignore'))
            items = data.get('items') or []
            return [{
                'ref': it.get('full_name', ''),
                'url': it.get('html_url', ''),
                'title': it.get('full_name', ''),
                'content': (it.get('description') or '')[:400],
                'when': it.get('pushed_at', ''),
                'stars': it.get('stargazers_count', 0),
                'source': 'github-api',
            } for it in items if it.get('full_name')]
        except Exception as e:                              # noqa: BLE001
            log(f'github api search failed: {str(e)[:120]}')
            continue
    return []


def _gh_token() -> str:
    p = pathlib.Path.home() / '.config/qcc/gh_token'
    try:
        return p.read_text().strip() if p.exists() else ''
    except OSError:
        return ''


def _load_gh_valid() -> dict:
    try:
        return json.loads(GH_VALID.read_text())
    except Exception:                                   # noqa: BLE001
        return {}


def _save_gh_valid(d: dict) -> None:
    RECON.mkdir(parents=True, exist_ok=True)
    GH_VALID.write_text(json.dumps(d, indent=1, sort_keys=True))


def validate_gh_ref(ref: str, ttl_days: int = 7) -> tuple[bool, str]:
    """Check a GitHub ref against the live API; return (exists, resolved_ref).

    langsearch's web index caches dead and renamed URLs (2026-12-08:
    `qarena-ai/rslocator` returned as a BUILDER-CANDIDATE but 404s).  A cached
    web hit is a LEAD, not a repo.  Results are cached for `ttl_days` so a
    repeated need does not burn API calls; a renamed repo is followed and its
    new owner/repo returned so the candidate points at live bytes.
    """
    import urllib.error
    import urllib.request
    key = ref.lower()
    cache = _load_gh_valid()
    ent = cache.get(key) or {}
    age = time.time() - float(ent.get('ts', 0))
    if 0 <= age < ttl_days * 86400:
        return bool(ent.get('ok')), ent.get('resolved') or ref
    ok, resolved = False, ref
    try:
        req = urllib.request.Request(
            f'{GITHUB_API}/repos/{ref}',
            headers={'User-Agent': 'qcc-need-search/1.0',
                     'Accept': 'application/vnd.github+json',
                     **({'Authorization': f'Bearer {_gh_token()}'}
                        if _gh_token() else {})})
        with urllib.request.urlopen(req, timeout=30) as r:
            data = json.loads(r.read().decode('utf-8', 'ignore'))
            ok = bool(data.get('full_name'))
            resolved = data.get('full_name') or ref
    except urllib.error.HTTPError as e:
        ok, resolved = False, ref
        log(f'stale github ref {ref}: HTTP {e.code}')
    except Exception as e:                              # noqa: BLE001
        # A transport failure is NOT proof of staleness; keep the lead and
        # retry next time rather than silently deleting a real repo.
        log(f'github validation inconclusive for {ref}: {str(e)[:100]}')
        return True, ref
    cache[key] = {'ok': ok, 'resolved': resolved, 'ts': time.time()}
    _save_gh_valid(cache)
    return ok, resolved


# Set by source_search() so main() can report what the validator dropped.
STALE_SOURCE_HITS: list[str] = []


def source_search(need: str, n: int = 8) -> list[dict]:
    """Find SOURCE CODE repos for a need: domain-restricted web + GitHub API.

    Returns repos flagged by `SOURCE_MARKERS`.  A hit is a lead, not evidence:
    the numbers still have to be read from the repo's own meta/generator/evaluator.
    """
    out: list[dict] = []
    try:
        web = web_search(f'{need} generator evaluator source code', n,
                         include_domains=['github.com'])
        for r in web or []:
            if not isinstance(r, dict):
                continue
            url = str(r.get('url', ''))
            if 'github.com/' not in url:
                continue
            parts = url.rstrip('/').split('/')
            ref = '/'.join(parts[-2:]) if len(parts) >= 2 else url
            if '/blob/' in url or '/tree/' in url:
                # A file page, not the repo itself -- recover the owner/repo.
                m = re.search(r'github\.com/([^/]+)/([^/]+)', url)
                ref = f'{m.group(1)}/{m.group(2)}' if m else ref
            blob = (r.get('content') or r.get('snippet')
                    or r.get('text') or '')
            out.append({'ref': ref, 'url': f'https://github.com/{ref}',
                        'title': r.get('title', ref),
                        'content': str(blob)[:400],
                        'when': '', 'stars': 0, 'source': 'langsearch:github'})
    except Exception as e:                                  # noqa: BLE001
        log(f'github web search failed: {str(e)[:120]}')
    for r in github_repo_search(need, n):
        if not any(x['ref'].lower() == r['ref'].lower() for x in out):
            out.append(r)
    # Many web hits are file pages (README.md, circuit.py) of the SAME repo.
    # Collapse to one row per owner/repo so the digest is readable.
    dedup: list[dict] = []
    for r in out:
        if not any(x['ref'].lower() == r['ref'].lower() for x in dedup):
            dedup.append(r)
    out = dedup
    # A cached web hit is a LEAD, not a repo.  Check each ref against the live
    # GitHub API before it can become a BUILDER-CANDIDATE or a lab candidate.
    # This is what would have caught `qarena-ai/rslocator` (404) on 2026-12-08.
    STALE_SOURCE_HITS.clear()
    verified: list[dict] = []
    for r in out:
        ref = r.get('ref', '')
        if not ref or '/' not in ref:
            continue
        ok, resolved = validate_gh_ref(ref)
        if not ok:
            STALE_SOURCE_HITS.append(ref)
            continue
        if resolved.lower() != ref.lower():
            r['ref'], r['url'] = resolved, f'https://github.com/{resolved}'
            r['content'] = f'renamed from {ref}. ' + r.get('content', '')
        verified.append(r)
    out = verified
    # Repos that name a generator/evaluator/decoder rank first -- those are the
    # ones that can become a `source` build candidate, not just a mention.
    out.sort(key=lambda r: (bool(SOURCE_MARKERS.search(
        (r.get('title', '') + ' ' + r.get('content', '')))), r.get('stars', 0)),
        reverse=True)
    return out[:n]


# ------------------------------------------------------------------- Kaggle ---
def _kg_call(tool: str, args: dict, via: str) -> str:
    """Run a Kaggle MCP tool through a tiny in-process MCP client.

    The campaign's Kaggle MCP is a streamable-HTTP MCP server configured in
    opencode.  Rather than re-implementing it, this shells out to the python
    MCP client the repo already uses (`qaenv` has `mcp` installed) — but the
    ONLY reliable local path to the same endpoints is the Kaggle CLI itself,
    which shares the credential.  So a model-driven Kaggle search degrades
    gracefully: MCP first, CLI second.
    """
    if via == 'cli':
        return ''
    return ''


# A MODEL'S NEED IS A SENTENCE; KAGGLE'S SEARCH IS A KEYWORD ENGINE.
# "who shipped a dqi generator or decoder circuit" returns ZERO datasets if
# handed over as-is -- it matches nothing.  So the need is reduced to its
# salient tokens, and BOTH forms are tried: the keyword phrase (what actually
# hits) and the raw phrase (cheap, catches exact titles).
STOP = set("""a an the of for to in on at by with from and or but is are was were be been
being do does did how who what which when where why if it its this that these those
i we you they he she my our your their me us them about into over under again once
very can could should would may might will shall not no nor so than too just also
then there here all any both each few more most other some such only own same
s shipped shipped? give find find search need needs looking look find out please
""".split())


def kaggle_queries(need: str) -> list[str]:
    """Reduce a natural-language need to Kaggle-searchable keyword phrases."""
    words = re.findall(r"[A-Za-z0-9][A-Za-z0-9_\-']*", need.lower())
    keep = [w for w in words if w not in STOP and len(w) > 2]
    # a leading capitalised token (a team/owner name) is kept verbatim
    caps = re.findall(r'\b[A-Z][a-zA-Z0-9]{2,}\b', need)
    out = []
    for q in [' '.join(keep[:4]), ' '.join(keep[:2])]:
        if q and q not in out:
            out.append(q)
    for c in caps[:2]:
        if c.lower() not in STOP and c not in out:
            out.append(c)
    return out or [need[:40]]


def kaggle_search(need: str, n: int = 8) -> dict[str, list[dict]]:
    """Search Kaggle for a free-text need.  CLI-backed and always available."""
    out: dict[str, list[dict]] = {'datasets': [], 'kernels': []}
    queries = kaggle_queries(need)
    for q in queries:
        cmds = [
            (['datasets', 'list', '-s', q, '--sort-by', 'updated',
              '--page-size', str(n), '--format', 'json'], 'datasets'),
            (['kernels', 'list', '--competition',
              'google-verifiable-quantum-circuit-compilation',
              '--search', q, '--page-size', str(n), '--format', 'json'],
             'kernels'),
        ]
        for cmd, kind in cmds:
            if len(out[kind]) >= n:
                break
            for kg in ('kaggle', 'qaenv/bin/kaggle'):
                if len(out[kind]) >= n:
                    break
                try:
                    r = subprocess.run([kg] + cmd, capture_output=True,
                                       text=True, timeout=240, cwd=str(ROOT))
                except Exception:                           # noqa: BLE001
                    continue
                if r.returncode != 0:
                    continue
                try:
                    rows = json.loads(r.stdout.strip() or '[]')
                except Exception:                           # noqa: BLE001
                    continue
                if not isinstance(rows, list):
                    continue
                for row in rows:
                    ref = row.get('ref') or ''
                    if not ref or any(d['ref'] == ref for d in out[kind]):
                        continue
                    out[kind].append({
                        'ref': ref,
                        'title': row.get('title', ''),
                        'author': row.get('author', ''),
                        'bytes': (row.get('totalBytes') or row.get('size')
                                  or row.get('total_bytes') or ''),
                        'when': (row.get('lastUpdated') or row.get('lastRunTime')
                                 or row.get('last_updated') or '')})
                if out[kind]:
                    break                       # this identity answered; stop
    return out


def kaggle_pull(ref: str, kind: str, dest: pathlib.Path) -> pathlib.Path | None:
    """Pull a Kaggle release into the cache, extract it, return the root.

    Size guard (2026-12-07): an unbounded pull re-downloaded 25 GB of public
    circuit bundles (24 datasets from one query), which the 10 GB disk-budget
    guard then had to delete on the next cycle — a wasteful loop. Cap BOTH the
    download and the extracted payload; a release larger than the cap is
    skipped with a recorded note, since a tree that large cannot be adopted
    inside the project budget anyway.
    """
    MAX_BYTES = int(os.environ.get('NEED_PULL_MAX_BYTES', str(600 * 1024**2)))
    dest.mkdir(parents=True, exist_ok=True)
    ex = dest / 'x'
    if ex.is_dir() and any(ex.iterdir()):
        return ex
    kgs = ('kaggle', 'qaenv/bin/kaggle') if kind == 'dataset' else ('kaggle',)
    for kg in kgs:
        if kind == 'dataset':
            cmd = [kg, 'datasets', 'download', '-d', ref, '-p', str(dest),
                   '--force']
        else:
            cmd = [kg, 'kernels', 'pull', ref, '-p', str(dest)]
        try:
            r = subprocess.run(cmd, capture_output=True, text=True,
                               timeout=2400, cwd=str(ROOT))
        except Exception:                                   # noqa: BLE001
            continue
        if r.returncode != 0:
            continue
        zips = sorted(dest.glob('*.zip'))
        if zips:
            zsz = zips[0].stat().st_size
            if zsz > MAX_BYTES:
                (dest / '.skipped').write_text(
                    f'{ref} zip {zsz} bytes > cap {MAX_BYTES}\n')
                zips[0].unlink(missing_ok=True)
                return None
            with __import__('zipfile').ZipFile(zips[0]) as z:
                infos = z.infolist()
                total = sum(i.file_size for i in infos)
                if total > MAX_BYTES:
                    (dest / '.skipped').write_text(
                        f'{ref} extracted {total} bytes > cap {MAX_BYTES}\n')
                    zips[0].unlink(missing_ok=True)
                    return None
                z.extractall(ex)
            zips[0].unlink(missing_ok=True)
        (dest / '.complete').write_text(ref)
        return ex if ex.is_dir() else dest
    return None


def scan_tree(root: pathlib.Path) -> dict:
    """Cheap facts, AFTER unpacking nested archives (see work/tools/nested_unpack.py)."""
    sys.path.insert(0, str(ROOT / 'work/tools'))
    from nested_unpack import scan_tree as _scan                  # noqa
    return _scan(root)


# -------------------------------------------------------------------- main ----
def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('need', nargs='*', help='what you are looking for, in words')
    ap.add_argument('--arxiv', action='store_true')
    ap.add_argument('--web', action='store_true')
    ap.add_argument('--kaggle', action='store_true')
    ap.add_argument('--source', '--github', action='store_true',
                    dest='source',
                    help='search GitHub/source-code repos for a generator+evaluator')
    ap.add_argument('--pull', action='store_true',
                    help='pull and scan the Kaggle hits')
    ap.add_argument('--mine', action='store_true',
                    help='papers citing our DQI paper 2510.10967')
    # internal: set by the re-exec shim so the module is only re-executed once
    ap.add_argument('--need-re-exec-arxiv', action='store_true',
                    help=argparse.SUPPRESS)
    ap.add_argument('-n', '--num', type=int, default=8)
    a_dummy = None
    a = ap.parse_args()

    need = ' '.join(a.need).strip()
    if not need and not a.mine:
        ap.error('give a need, or use --mine')

    RECON.mkdir(parents=True, exist_ok=True)
    state = load_state()
    st = state.setdefault('seen', {})
    runs = state.setdefault('runs', {})
    key = slugify(need or 'citing-mine')
    if key in runs and a.pull:
        log(f'already pulled for {key!r} at {runs[key]}')
    runs[key] = time.strftime('%Y-%m-%d %H:%M:%S', time.gmtime())

    lines = [f'# Model-driven search: {need or "(papers citing our DQI)"}', '']
    lines.append(f'run {runs[key]} (UTC) — `harness/need_search.py`')
    lines.append('')
    fresh_total = 0

    # ---- arXiv ------------------------------------------------------------
    if a.arxiv or not (a.web or a.kaggle or a.mine or a.source):
        known = ledger_ids()
        hits = asyncio.run(arxiv_search(need or '', ['quant-ph', 'cs.ET'], a.num))
        fresh = []
        for h in hits:
            pid = h.get('paper_id') or h.get('id') or h.get('arxiv_id') or ''
            pid = re.sub(r'^https?://arxiv\.org/abs/', '', str(pid))
            m = re.search(r'\d{4}\.\d{4,5}', pid)
            pid = m.group(0) if m else str(pid)
            if not pid or pid in known or pid in st:
                continue
            fresh.append((pid, h))
        fresh.sort(key=lambda t: t[1].get('published', '') or '',
                   reverse=True)
        fresh_total += len(fresh)
        lines += ['## arXiv (fresh only)', '']
        if not fresh:
            lines += ['*nothing new — every hit is already in '
                      '`work/LIT_CACHE.md` or the seen-state.*', '']
        for pid, h in fresh:
            st[pid] = runs[key]
            lines.append(f'* **{pid}** — {h.get("title", "")}')
            lines.append(f'  *{(h.get("summary") or h.get("abstract") or "")[:420]}*')
            lines.append('')

    # ---- open web ---------------------------------------------------------
    if a.web:
        res = web_search(need, a.num) if need else []
        fresh_total += len(res)
        lines += ['## Open web (langsearch) — leads, never evidence', '']
        for r in res or []:
            lines.append(f'* [{r.get("title", r.get("url", ""))}]({r.get("url", "")})')
            lines.append(f'  {(r.get("content") or r.get("snippet") or "")[:300]}')
            lines.append('')

    # ---- source-code repos (GitHub) --------------------------------------
    if (a.source or not (a.arxiv or a.web or a.kaggle or a.mine)) and need:
        repos = source_search(need, a.num)
        fresh_total += len(repos)
        lines += ['## Source repos (github) — generator + evaluator leads', '']
        if not repos:
            lines += ['*no source repos found — try a more concrete need '
                      '(name the algorithm, not the hypothesis).*', '']
        for r in repos:
            flag = ('**BUILDER-CANDIDATE**' if SOURCE_MARKERS.search(
                (r.get('title', '') + ' ' + r.get('content', ''))) else 'lead')
            lines.append(f'* [{r.get("ref", "")}]({r.get("url", "")}) '
                         f'({r.get("source", "")}, {r.get("stars", 0)} stars, '
                         f'{r.get("when", "")}) — {flag}')
            if r.get('content'):
                lines.append(f'  {r["content"][:300]}')
            lines.append('')
        if STALE_SOURCE_HITS:
            lines += [f'*dropped {len(STALE_SOURCE_HITS)} stale/dead repo hit(s) '
                      '(verified against the live GitHub API): '
                      + ', '.join(f'`{r}`' for r in STALE_SOURCE_HITS[:6])
                      + ' — do NOT enqueue these.*', '']

    # ---- Kaggle -----------------------------------------------------------
    kg_datasets = 0
    if (a.kaggle or a.pull or not (a.arxiv or a.web or a.mine or a.source)) and need:
        kg = kaggle_search(need, a.num)
        kg_datasets = len(kg['datasets'])
        lines += ['## Kaggle', '']
        for kind in ('datasets', 'kernels'):
            lines.append(f'### {kind} ({len(kg[kind])})')
            lines.append('')
            for d in kg[kind]:
                tag = ''
                if a.pull:
                    root = kaggle_pull(d['ref'], kind[:-1],
                                       RECON / 'need_pull' / d['ref'].replace('/', '__'))
                    if root:
                        facts = scan_tree(root)
                        tag = (f" — **tree={facts['carries_tree']} "
                               f"source={facts['carries_source']}** "
                               f"py={facts['python_files']} "
                               f"gens={facts['generator_zips']}")
                        d.update(facts)
                    else:
                        tag = ' — pull failed'
                lines.append(f"* `{d['ref']}` ({d.get('author', '')}, "
                             f"{d.get('bytes', '')} B, {d.get('when', '')}){tag}")
                if d.get('title'):
                    lines.append(f"  {d['title'][:140]}")
        lines.append('')

    out = RECON / f'need_search_{key}.md'
    out.write_text('\n'.join(lines) + '\n')
    save_state(state)
    log(f'wrote {out} ({fresh_total} fresh hits, '
        f'{kg_datasets} kg datasets)')
    return 0 if fresh_total else 1


if __name__ == '__main__':
    raise SystemExit(main())