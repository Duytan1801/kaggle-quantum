#!/usr/bin/env python3
"""lit_sources.py — independent literature transports for `harness/mcp_search.py`.

WHY THIS EXISTS
---------------
The campaign's paper sensor had a single transport: the `arxiv-mcp-server` code
path, which queries `https://export.arxiv.org/api/query`.  From 2026-12-01 that
host answers **403 Forbidden** for this IP on every request, with and without a
browser User-Agent, over https and http (http 301-redirects into the 403).
`handle_search` swallows the error and returns `[]`, so `mcp_search.py` wrote
"0 new candidates" every wake — the pipeline reported "nothing published"
when in fact it could not see anything.  That is the failure mode the user
called out: the model cannot find papers it needs.

Semantic Scholar is also unusable here (`429`), so this module adds two
transports that DO answer from this box (verified 2026-12-02):

    OpenAlex  https://api.openalex.org/works        -> 200
    Crossref  https://api.crossref.org/works        -> 200

OpenAlex indexes arXiv preprints and, crucially, ships the **abstract** as an
inverted index, so a candidate can be triaged from the search file itself with
no second network call (the `arxiv.get_abstract` step is also 403-blocked).

The return shape is exactly what `mcp_search.py` consumes:
    {'id', 'published', 'title', 'categories', 'abstract', 'url'}

`id` is the arXiv id when the work has an arXiv landing page (so the ledger
dedupe in `arxiv_ids_in_ledger()` keeps working), otherwise `openalex:W…` or
`doi:…`.

QUERIES ARE NOT DEFINED HERE.  The query bank stays in
`harness/mcp_queries.json`; this module only transports.
"""
from __future__ import annotations

import datetime as dt
import json
import pathlib
import re
import urllib.parse
import urllib.request

UA = 'qcc-recon/1.0 (mailto:qcc-campaign@example.org)'
OPENALEX = 'https://api.openalex.org/works'
CROSSREF = 'https://api.crossref.org/works'
ARXIV_RE = re.compile(r'arxiv\.org/(?:abs|pdf)/([0-9]{4}\.[0-9]{4,5})(?:v\d+)?')
DOI_RE = re.compile(r'10\.\d{4,9}/[^\s"<>]+')


def _get(url: str, timeout: int = 45) -> dict | None:
    req = urllib.request.Request(url, headers={'User-Agent': UA,
                                               'Accept': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode('utf-8', 'replace'))
    except Exception as exc:                      # noqa: BLE001 - transport layer
        print(f'[lit_sources] {url.split("?")[0]} failed: {exc}')
        return None


def _abstract(inv: dict | None) -> str:
    """Rebuild OpenAlex's inverted index into running text."""
    if not inv:
        return ''
    slots: list[tuple[int, str]] = []
    for word, positions in inv.items():
        for p in positions or []:
            slots.append((int(p), word))
    slots.sort()
    return ' '.join(w for _, w in slots)


def _arxiv_id(work: dict) -> str | None:
    cands = []
    for loc in (work.get('locations') or []) + [work.get('primary_location') or {}]:
        for key in ('landing_page_url', 'pdf_url'):
            v = loc.get(key) if isinstance(loc, dict) else None
            if v:
                cands.append(v)
    cands.append(work.get('doi') or '')
    for v in cands:
        m = ARXIV_RE.search(v)
        if m:
            return m.group(1)
    return None


def openalex_search(query: str, max_results: int = 10,
                    date_from: str = '') -> list[dict]:
    """OpenAlex work search.  `query` is the same free-text string the arXiv
    transport takes; boolean operators are not honoured, so the caller's
    AND/OR syntax degrades to keyword matching (still effective: OpenAlex
    ranks on title+abstract)."""
    terms = re.sub(r'["()]', ' ', query)
    terms = re.sub(r'\b(AND|OR|NOT)\b', ' ', terms)
    terms = re.sub(r'\s+', ' ', terms).strip()
    params = {
        'search': terms,
        'per-page': str(max(1, min(50, max_results))),
        'mailto': 'qcc-campaign@example.org',
    }
    if date_from:
        params['filter'] = f'from_publication_date:{date_from}'
    url = OPENALEX + '?' + urllib.parse.urlencode(params)
    data = _get(url)
    if not data:
        return []
    out = []
    for w in data.get('results', []) or []:
        aid = _arxiv_id(w)
        doi = (w.get('doi') or '').replace('https://doi.org/', '')
        wid = w.get('id', '').rsplit('/', 1)[-1]
        pid = aid or (f'doi:{doi}' if doi else f'openalex:{wid}')
        url_out = (w.get('primary_location') or {}).get('landing_page_url') or ''
        out.append({
            'id': pid,
            'published': (w.get('publication_date') or '')[:10],
            'title': (w.get('title') or w.get('display_name') or '').strip(),
            'categories': ','.join(
                t.get('display_name', '') for t in (w.get('topics') or [])[:3]),
            'abstract': _abstract(w.get('abstract_inverted_index')),
            'url': url_out or (f'https://arxiv.org/abs/{aid}' if aid else ''),
        })
    return out


def crossref_search(query: str, max_results: int = 10,
                    date_from: str = '') -> list[dict]:
    """Crossref fallback.  Mostly published papers (no arXiv preprints), so it
    is a third tier only."""
    params = {'query': query, 'rows': str(max(1, min(50, max_results))),
              'select': 'DOI,title,abstract,published,URL,container-title'}
    if date_from:
        params['filter'] = f'from-pub-date:{date_from}'
    url = CROSSREF + '?' + urllib.parse.urlencode(params)
    data = _get(url)
    if not data:
        return []
    out = []
    for w in (data.get('message') or {}).get('items', []) or []:
        title = ' '.join(w.get('title') or [])
        doi = w.get('DOI') or ''
        parts = (w.get('published') or {}).get('date-parts') or [[None]]
        published = '-'.join(str(x) for x in parts[0] if x)
        abstract = re.sub(r'<[^>]+>', ' ', w.get('abstract') or '')
        out.append({
            'id': f'doi:{doi}' if doi else f'crossref:{title[:40]}',
            'published': published,
            'title': title.strip(),
            'categories': ' '.join(w.get('container-title') or []),
            'abstract': re.sub(r'\s+', ' ', abstract).strip(),
            'url': w.get('URL') or '',
        })
    return out


STOP = {'and', 'or', 'not', 'the', 'for', 'with', 'from', 'that', 'this',
        'quantum', 'circuit', 'circuits'}


def _keywords(query: str) -> set[str]:
    words = re.findall(r'[A-Za-z][A-Za-z0-9\-]{3,}', query.lower())
    return {w for w in words if w not in STOP}


def _relevant(rec: dict, kws: set[str], need: int = 2) -> bool:
    """A fallback hit must actually mention the query, and must carry an
    abstract (triage evidence).  Without this, Crossref's relevance ranking
    happily returns "Additive Manufacturing of Children's Foods" for a DQI
    query -- 34 such rows polluted the 2026-12-02 sweep."""
    if not rec.get('abstract'):
        return False
    text = (rec.get('title', '') + ' ' + rec['abstract']).lower()
    return sum(1 for k in kws if k in text) >= need


def search(query: str, max_results: int = 10, date_from: str = '',
           sources: tuple[str, ...] = ('openalex', 'crossref')) -> tuple[list[dict], str]:
    """Try each transport in order; return (records, source_used).

    Records are relevance-filtered (see `_relevant`) so a degraded transport
    cannot flood the candidate pool with off-topic DOI rows."""
    kws = _keywords(query)
    need = 2 if len(kws) >= 3 else 1
    for name in sources:
        fn = {'openalex': openalex_search, 'crossref': crossref_search}[name]
        rows = [r for r in fn(query, max_results, date_from)
                if _relevant(r, kws, need)]
        if rows:
            return rows, name
    return [], 'none'


# --------------------------------------------------------------------------- #
# Full text: the MCP's fetch path 403s, the PDF endpoint does not
# --------------------------------------------------------------------------- #
# Measured 2026-12-02: `arxiv.download_paper` fails with "arXiv API HTTP error
# (HTTP 403)" and `https://arxiv.org/html/<id>` 404s, but
# `https://arxiv.org/pdf/<id>` returns a 24-page PDF in <1 s.  Finding a paper
# and then being unable to read it is the same failure as not finding it, so the
# sensor gets its own PDF transport.  Text extraction uses poppler's pdftotext
# (installed at /usr/bin/pdftotext); no Python dependency is added.
PDF_CACHE = pathlib.Path.home() / '.cache/qcc/papers'


def _curl_pdf(arxiv_id: str, dest: pathlib.Path) -> bool:
    import subprocess
    for url in (f'https://arxiv.org/pdf/{arxiv_id}',
                f'https://arxiv.org/pdf/{arxiv_id}v1'):
        r = subprocess.run(['curl', '-sL', '--max-time', '120',
                            '-A', UA, '-o', str(dest), url],
                           capture_output=True)
        if r.returncode == 0 and dest.exists() and dest.stat().st_size > 20000:
            return True
    return False


def fulltext(arxiv_id: str, refresh: bool = False) -> str:
    """Return the paper's plain text, or '' if it cannot be fetched.

    Cached as ``<id>.txt`` so a re-read is free and survives a restart.
    """
    import subprocess
    PDF_CACHE.mkdir(parents=True, exist_ok=True)
    txt = PDF_CACHE / f'{arxiv_id}.txt'
    if txt.exists() and not refresh and txt.stat().st_size > 2000:
        return txt.read_text(errors='replace')
    pdf = PDF_CACHE / f'{arxiv_id}.pdf'
    if not pdf.exists() or refresh:
        if not _curl_pdf(arxiv_id, pdf):
            return ''
    r = subprocess.run(['pdftotext', '-layout', str(pdf), str(txt)],
                       capture_output=True)
    if r.returncode != 0 or not txt.exists():
        return ''
    return txt.read_text(errors='replace')


def grep(text: str, pattern: str, ctx: int = 0) -> list[str]:
    """Case-insensitive context lines — the triage primitive for a long paper."""
    out, lines = [], text.splitlines()
    rx = re.compile(pattern, re.I)
    for i, ln in enumerate(lines):
        if rx.search(ln):
            lo, hi = max(0, i - ctx), min(len(lines), i + ctx + 1)
            out.append('\n'.join(lines[lo:hi]))
    return out


if __name__ == '__main__':                       # tiny self-test
    import sys
    q = sys.argv[1] if len(sys.argv) > 1 else 'Toffoli gate count minimization reversible'
    since = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=120)).strftime('%Y-%m-%d')
    rows, src = search(q, 5, since)
    print(f'source={src} rows={len(rows)}')
    for r in rows:
        print(f"  {r['published']}  {r['id']:22s}  {r['title'][:80]}")
        if r['abstract']:
            print(f"      {r['abstract'][:160]}")
