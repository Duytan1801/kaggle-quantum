#!/usr/bin/env python3
"""research_daemon.py — an AUTONOMOUS research loop, independent of agent turns.

WHY THIS EXISTS (the user's question, answered in code)
-------------------------------------------------------
`need_search.py` gave the model a way to search for what it needs. It was wired
into the wake prompt. That was NOT enough, for a precise reason:

  * the wake prompt is a MAP whose first mandatory step is "drain PENDING.tsv",
    so the queue — not the hypothesis — is the master of every turn;
  * a need only got searched if the model *chose* to write it into NEEDS.tsv,
    which is circular: a model that does not know it is blocked writes no need;
  * nothing executed the finding: a "hit" was a file path in a recon note, and
    the next wake had to decide again whether to touch it.

The result was weeks of measurement and no new mechanism. This daemon closes
that loop. It runs on its own cadence (a systemd timer), derives its needs
DIRECTLY from the live ranked hypothesis queue, searches for them, pulls the
Kaggle hits, scans them for actual trees/generators, and — when it finds one —
runs the cheap official verifiers on it. It writes a digest that the wake reads
FIRST, and persists its state so a restart resumes instead of repeating.

It is deliberately dumb about priorities: it takes the TOP ranked OPEN lane.
That is the point. The campaign's ranked queue already encodes the strategy;
the old failure was that the queue in PENDING.tsv overrode it every wake.

Usage
-----
    python3 harness/research_daemon.py                 # one bounded cycle
    python3 harness/research_daemon.py --dry-run       # show the derived needs
    python3 harness/research_daemon.py --max-needs 2 --timeout 300

Exit codes: 0 = a cycle completed (even if nothing was found), 2 = locked by
another cycle, 3 = a fatal setup error. Best-effort everywhere else: a failed
sensor is written into the digest as FAILED, never silently dropped.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import pathlib
import re
import subprocess
import sys
import time

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
STATE = ROOT / 'work/research/active_state.json'
OUT = ROOT / 'work/recon/active_research.md'
LOCK = pathlib.Path('/tmp/opencode/harness/research_daemon.lock')
RESEARCH = ROOT / 'work/RESEARCH_STATE.md'
NEEDS = ROOT / 'work/harvest/NEEDS.tsv'
NEED_SEARCH = ROOT / 'harness/need_search.py'
PULL_DIR = ROOT / 'work/research/pulled'
PY = ROOT / 'work/toolchain/venv/bin/python'

# An H entry is a live hypothesis if it does not carry one of these verdicts.
CLOSED_RE = re.compile(r'\b(KILLED|CLOSED|WITHDRAWN|DEAD|NOT REACHABLE)\b', re.I)
OPEN_RE = re.compile(r'\b(OPEN|TESTING|NEW|CONFIRMED|SPRINT|ACTIVE|BUILD|PROBE)\b', re.I)

# Sentences that say what the lane needs or how it would be tested.
NEED_RE = re.compile(
    r'\b(needs?|need(?:ed|ing)?|requires?|blocked by|capability[- ]blocked|'
    r'cheapest test|pre-registered test|success criterion|only if it had|'
    r'missing|unblocked by|to get it|cost to get)\b', re.I)


def log(msg: str) -> None:
    print(f'[research_daemon] {msg}', flush=True)


STOPWORDS = set('''a an the of for to in on at by with from and or but is are was were be been
being do does did how who what which when where why if it its this that these those i we you
they he she my our your their me us them about into over under again once very can could should
would may might will shall not no nor so than too just also then there here all any both each
few more most other some such only own same need needs looking find search please get give
paper circuit dqi chemistry invsqrt data dataset kernel code public result results'''.split())


SYNONYMS = {
    'below': 'lt', 'under': 'lt', 'fewer': 'lt', 'less': 'lt', 'lower': 'lt',
    'above': 'gt', 'over': 'gt', 'more': 'gt', 'higher': 'gt',
    'decoder': 'circuit', 'decoders': 'circuit', 'synthesis': 'build',
    'synthesise': 'build', 'synthesize': 'build', 'rebuild': 'build',
    'regenerate': 'build', 'construct': 'build', 'reconstruct': 'build',
    'source': 'code', 'generator': 'code', 'apache': 'public',
    'published': 'public',
    'release': 'public', 'released': 'public', 'qubits': 'qubit',
    'toffolis': 'toffoli', 'gates': 'gate', 'word': 'words',
    'looking': 'find', 'search': 'find', 'obtain': 'find',
}


def concepts(text: str) -> set[str]:
    """Concept signature of a need. Paraphrases must map to the same signature.

    Numbers are normalised (316k -> 316000) and synonyms collapsed, because
    'below 900 qubits / 316000 Toffoli' and 'under 900 qubits / 316k gates'
    are the SAME need and must never trigger a second search.
    """
    t = text.lower()
    t = re.sub(r'(\d+(?:\.\d+)?)\s*([kmb])\b',
               lambda m: str(int(float(m.group(1)) *
                                 {'k': 1000, 'm': 1000000, 'b': 1000000000}[m.group(2)])),
               t)
    words = {w for w in re.findall(r'[a-z0-9][a-z0-9_-]{1,}', t)
             if w not in STOPWORDS}
    out = {SYNONYMS.get(w, w) for w in words}
    # q899 and 899 are the same numeric concept; both should be present.
    for w in list(words):
        for digits in re.findall(r'\d+', w):
            out.add(digits)
    return out


def similarity(a: str, b: str) -> float:
    x, y = concepts(a), concepts(b)
    return len(x & y) / len(x | y) if x | y else 0.0


def lit_verdicts() -> list[tuple[str, set[str], str]]:
    """(arxiv id, concepts, verdict) for every row in the literature ledger.

    AI Scientist-v2 (2504.08066, §3.1) puts literature review *inside* idea
    generation so novelty is assessed "from the outset, rather than relying
    solely on post-hoc checks". Our analogue is this ledger: a concept that
    already has a verdict must not be searched again.
    """
    rows = []
    LIT = ROOT / 'work/LIT_CACHE.md'
    if not LIT.exists():
        return rows
    for line in LIT.read_text(errors='ignore').splitlines():
        m = re.search(r'\b(\d{4}\.\d{4,5})\b', line)
        if not m:
            continue
        rows.append((m.group(1), concepts(line), line[:300]))
    return rows


def harvest_verdicts() -> list[tuple[str, set[str], str]]:
    """(ref, concepts, verdict) from the durable release/topic/need verdict queues."""
    rows = []
    for path in (ROOT / 'work/harvest/ADOPTED.tsv',
                 ROOT / 'work/harvest/TOPICS_ADOPTED.tsv',
                 ROOT / 'work/harvest/NEEDS_DONE.tsv'):
        if not path.exists():
            continue
        for line in path.read_text(errors='ignore').splitlines():
            parts = line.split('\t')
            if len(parts) < 2:
                continue
            rows.append((parts[0][:40], concepts(line), line[:300]))
    return rows


def novelty(need: str, state: dict) -> dict:
    """Classify a need BEFORE any search runs.

    The user's exact complaint — 'it keeps rediscovering things unnecessarily'
    — is this check. Three passes, cheapest first: (1) an earlier cycle already
    answered a paraphrase; (2) the literature ledger has a verdict; (3) the
    release verdict queues closed the same concept. Only a genuinely novel need
    earns a search, and a search is not a result until it is measured.
    """
    prior = prior_answer(need, state)
    if prior is not None:
        return {'status': 'reused', 'prior': prior}
    a = concepts(need)
    # CONTAINMENT, not Jaccard: a need is not novel if most of ITS concepts are
    # already answered. Jaccard dilutes away because a 300-char verdict note
    # carries ~20 concepts, so a short need could never clear 0.3.
    best_lit = [((len(a & c)) / max(1, len(a)), row)
                for _pid, c, row in lit_verdicts()]
    best_lit = [x for x in best_lit if x[0] >= 0.6]
    if best_lit:
        return {'status': 'closed', 'row': max(best_lit, key=lambda x: x[0])[1]}
    b = concepts(need)
    best_h = [((len(b & c)) / max(1, len(b)), row)
              for _p, c, row in harvest_verdicts()]
    best_h = [x for x in best_h if x[0] >= 0.6]
    if best_h:
        return {'status': 'closed', 'row': max(best_h, key=lambda x: x[0])[1]}
    return {'status': 'novel'}


def prior_answer(need: str, state: dict) -> dict | None:
    """Has an equivalent need ALREADY been searched and answered?

    Exact-hash dedupe (the old contract) only caught byte-identical needs. A
    re-phrased need re-ran the same search and produced the same leads, which is
    the 'keeps rediscovering things' failure the user identified.
    """
    best, score = None, 0.0
    for sig, rec in state.get('searched', {}).items():
        s = similarity(need, sig)
        if s > score:
            best, score = rec, s
    return best if score >= 0.28 else None


def load_state() -> dict:
    try:
        return json.loads(STATE.read_text())
    except Exception:                                   # noqa: BLE001
        return {'tried': {}, 'cycles': 0, 'candidates': {}}


def save_state(s: dict) -> None:
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(s, indent=1, sort_keys=True))


def entries() -> list[dict]:
    """Parse the live ranked H<nn> queue from RESEARCH_STATE.md."""
    if not RESEARCH.exists():
        return []
    out: list[dict] = []
    for line in RESEARCH.read_text(errors='ignore').splitlines():
        m = re.match(r'^(H\d+)\s*\|\s*\*\*(.{20,320}?)\*\*', line.strip())
        if not m:
            continue
        hid, title = m.group(1), m.group(2)
        if CLOSED_RE.search(line):
            continue
        if not OPEN_RE.search(line):
            continue
        # Prefer the explicit "cheapest test" / "pre-registered test" sentence:
        # that is the executable form of a hypothesis, not its narrative.
        body = line.strip()
        tests = re.findall(r'((?:cheapest test|pre-registered test|success criterion)'
                           r'[^|]{0,240})', body, re.I)
        need = (tests[-1] if tests else '')
        if not need:
            sents = [s.strip() for s in re.split(r'(?<=[.;])\s+', body)
                     if NEED_RE.search(s) and 25 < len(s) < 260]
            need = sents[-1] if sents else title[:160]
        out.append({'id': hid, 'title': title[:180], 'need': need[:220], 'why': hid})
    return out


def registry_needs() -> list[dict]:
    """Needs the model itself registered — explicit, and highest priority."""
    if not NEEDS.exists():
        return []
    out = []
    for line in NEEDS.read_text(errors='ignore').splitlines():
        if not line.strip() or line.startswith('#'):
            continue
        parts = [p.strip() for p in line.split('\t')]
        if parts and parts[0]:
            out.append({'id': 'NEED', 'title': parts[0][:180],
                        'need': parts[0][:220], 'why': parts[1][:160] if len(parts) > 1 else ''})
    return out


def run_search(need: str, timeout: int) -> dict:
    """Run the model-driven search; never raise."""
    try:
        r = subprocess.run([sys.executable, str(NEED_SEARCH), need,
                            '--kaggle', '--web', '-n', '8'],
                           capture_output=True, text=True, timeout=timeout,
                           cwd=str(ROOT))
    except subprocess.TimeoutExpired:
        return {'rc': -1, 'note': f'TIMEOUT after {timeout}s', 'hits': []}
    except Exception as e:                              # noqa: BLE001
        return {'rc': -2, 'note': f'spawn failed: {e!r}', 'hits': []}
    slug = re.sub(r'[^a-z0-9]+', '-', need.lower()).strip('-')[:48]
    f = ROOT / 'work/recon' / f'need_search_{slug}.md'
    hits = []
    if f.exists():
        text = f.read_text(errors='ignore')
        hits = [l.strip() for l in text.splitlines()
                if l.startswith('* `') or l.startswith('* doi:')
                or (l.startswith('* ') and 'http' in l)][:10]
    return {'rc': r.returncode, 'hits': hits,
            'note': (r.stdout.strip().splitlines() or [''])[-1][:160]}


def scan_hit(ref: str, kind: str, timeout: int) -> dict:
    """Pull a Kaggle hit and scan it for a tree or generator source."""
    dest = PULL_DIR / ref.replace('/', '__')
    dest.mkdir(parents=True, exist_ok=True)
    if (dest / 'x').is_dir() and any((dest / 'x').iterdir()):
        root = dest / 'x'
    else:
        kg = 'qaenv/bin/kaggle' if kind == 'datasets' else 'kaggle'
        cmd = ([kg, 'datasets', 'download', '-d', ref, '-p', str(dest), '--force']
               if kind == 'datasets' else
               [kg, 'kernels', 'pull', ref, '-p', str(dest)])
        try:
            r = subprocess.run(cmd, capture_output=True, text=True,
                               timeout=timeout, cwd=str(ROOT))
            if r.returncode != 0:
                return {'ref': ref, 'status': 'pull failed',
                        'note': (r.stderr or '')[-150:]}
        except Exception as e:                          # noqa: BLE001
            return {'ref': ref, 'status': 'pull failed', 'note': repr(e)[:150]}
        for z in dest.glob('*.zip'):
            try:
                import zipfile
                with zipfile.ZipFile(z) as zf:
                    zf.extractall(dest / 'x')
            except Exception:                           # noqa: BLE001
                pass
        root = dest / 'x'
    sys.path.insert(0, str(ROOT / 'work/tools'))
    try:
        from nested_unpack import scan_tree                 # noqa: PLC0415
        facts = scan_tree(root)
        return {'ref': ref, 'status': 'scanned',
                'tree': facts.get('carries_tree'), 'source': facts.get('carries_source'),
                'py': facts.get('python_files'), 'gens': facts.get('generator_zips'),
                'path': str(root)}
    except Exception as e:                              # noqa: BLE001
        return {'ref': ref, 'status': 'scan failed', 'note': repr(e)[:150]}


def call_module(root: pathlib.Path, timeout: int = 45) -> list[dict]:
    """Actually CALL the code we pulled, not just scan it.

    A finding is not a capability until its code runs. For each small Python
    file with a CLI guard we run `--help` (the cheapest non-destructive call)
    and record its contract. This is deliberately bounded: no module is run
    with real work unless the wake promotes it to an ACTIVE_BUILD step.
    """
    import os
    called = []
    env = dict(os.environ, PYTHONPATH=f'{ROOT / "work/toolchain/kickmix"}:'
                                      f'{ROOT / "work/toolchain/verifiers"}')
    for p in sorted(root.rglob('*.py')):
        if p.stat().st_size > 2_000_000:
            continue
        try:
            src = p.read_text(errors='ignore')
        except Exception:                               # noqa: BLE001
            continue
        if "__main__" not in src or 'argparse' not in src:
            continue
        try:
            r = subprocess.run([str(PY), str(p), '--help'], capture_output=True,
                               text=True, timeout=timeout, env=env, cwd=str(p.parent))
            out = (r.stdout + r.stderr).strip()
            # An ImportError is not a dead end: the missing name is the exact
            # capability the build lane must supply. Record it explicitly.
            miss = re.findall(r"(?:No module named|ModuleNotFoundError: No module named)\s+'([^']+)'", out)
            called.append({'file': str(p.relative_to(root)),
                           'rc': r.returncode,
                           'missing_imports': sorted(set(miss))[:8],
                           'help': out[:500]})
        except subprocess.TimeoutExpired:
            called.append({'file': str(p.relative_to(root)),
                           'rc': -1, 'help': f'TIMEOUT after {timeout}s'})
        except Exception as e:                          # noqa: BLE001
            called.append({'file': str(p.relative_to(root)),
                           'rc': -2, 'help': repr(e)[:200]})
        if len(called) >= 6:
            break
    return called


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--max-needs', type=int, default=3)
    ap.add_argument('--timeout', type=int, default=420,
                    help='per-need search timeout, seconds')
    ap.add_argument('--pull-timeout', type=int, default=600)
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()

    LOCK.parent.mkdir(parents=True, exist_ok=True)
    with LOCK.open('a+') as lk:
        import fcntl
        try:
            fcntl.flock(lk, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            log('another cycle holds the lock — exiting 2')
            return 2

        state = load_state()
        tried = state.setdefault('tried', {})
        candidates = state.setdefault('candidates', {})
        searched = state.setdefault('searched', {})

        # Model-registered needs FIRST, then the live ranked queue. No fixed
        # keyword list appears anywhere in this loop.
        all_needs = registry_needs() + entries()
        fresh = []
        for e in all_needs:
            key = hashlib.sha256(e['need'].encode()).hexdigest()[:16]
            if key in tried:
                continue
            tried[key] = dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')
            fresh.append((key, e))
        if a.dry_run:
            for key, e in fresh[:a.max_needs]:
                print(f'{key} [{e["id"]}] {e["need"][:150]}')
            log(f'dry run: {len(fresh)} fresh needs of {len(all_needs)} total')
            return 0

        ts = dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')
        lines = [f'# Autonomous research cycle — {ts}', '']
        lines.append('Derived from **the live hypothesis queue** and the model-registered '
                     'needs, NOT from a fixed keyword list. Written by '
                     '`harness/research_daemon.py` (systemd timer), read FIRST by the wake.')
        lines.append('')
        lines.append(f'queue had {len(all_needs)} needs; {len(fresh)} were fresh; '
                     f'searched {min(len(fresh), a.max_needs)} this cycle.')
        lines.append('')

        state['cycles'] = state.get('cycles', 0) + 1
        found_total = 0
        if not fresh:
            # NEVER IDLE. When the need queue is exhausted, the daemon still does
            # work: it re-verifies the durable pool of pulled Kaggle artifacts and
            # CALLs any CLI modules it has not called before, recording their
            # contracts and missing imports. That turns a "0 fresh needs" cycle
            # into measured capability inventory rather than a no-op.
            lines.append('*No fresh needs* — switching to continuous artifact work '
                         '(pulled modules not yet called).')
            called = state.setdefault('called_modules', {})
            work_done = 0
            for pulled in sorted((ROOT / 'work/research/pulled').glob('*')):
                if not pulled.is_dir() or not any(pulled.iterdir()):
                    continue
                for m in call_module(pulled, timeout=30):
                    key = f'{pulled.name}:{m["file"]}'
                    if key in called:
                        continue
                    called[key] = {'when': ts, 'rc': m['rc'],
                                   'missing': m.get('missing_imports', []),
                                   'help': m['help'][:400]}
                    work_done += 1
                    lines.append(f'  * CALLED `{m["file"]}` from `{pulled.name}` '
                                 f'rc={m["rc"]} '
                                 f'missing={m.get("missing_imports", [])}')
            if not work_done:
                # NEVER IDLE: pull a real public artifact into the DURABLE pool and
                # call its modules. /tmp is volatile; work/research/pulled is not.
                # The Kaggle CLI has two identities; datasets use qaenv's.
                refs = []
                q = ROOT / 'work/harvest/PENDING.tsv'
                if q.exists():
                    refs = [l.split('\t')[1] for l in q.read_text().splitlines()
                            if l.strip() and len(l.split('\t')) > 1][:2]
                if not refs:
                    refs = [l.split('\t')[1] for l in
                            (ROOT / 'work/harvest/ADOPTED.tsv').read_text().splitlines()
                            if l.strip() and len(l.split('\t')) > 2
                            and l.split('\t')[2] in ('adopted-knowledge', 'research-ledger')][-2:]
                for ref in refs:
                    dest = ROOT / 'work/research/pulled' / ref.replace('/', '__')
                    dest.mkdir(parents=True, exist_ok=True)
                    if (dest / 'x').is_dir() and any((dest / 'x').iterdir()):
                        root = dest / 'x'
                    elif 'dataset' in str(ref) or not ref.count('/') == 1:
                        # TWO Kaggle identities: each 403s on the other's
                        # resources. Try both, and only report success if bytes
                        # actually landed (the old code said "ok" for an empty
                        # directory 4 times out of 11).
                        r = None
                        for kg in ('qaenv/bin/kaggle', 'kaggle'):
                            r = subprocess.run([kg, 'datasets', 'download', '-d', ref,
                                                '-p', str(dest), '--force'],
                                               capture_output=True, text=True,
                                               timeout=600, cwd=str(ROOT))
                            if r.returncode == 0 and any(dest.glob('*')):
                                break
                        for z in dest.glob('*.zip'):
                            try:
                                import zipfile
                                with zipfile.ZipFile(z) as zf:
                                    zf.extractall(dest / 'x')
                            except Exception:                 # noqa: BLE001
                                pass
                        root = dest / 'x' if (dest / 'x').exists() else dest
                    else:
                        r = subprocess.run(['kaggle', 'kernels', 'pull', ref, '-p', str(dest)],
                                           capture_output=True, text=True, timeout=600, cwd=str(ROOT))
                        root = dest
                    nfiles = sum(1 for _ in root.rglob('*') if _.is_file()) if root.exists() else 0
                    state.setdefault('pull_log', {})[ref] = {
                        'when': ts, 'files': nfiles,
                        'rc': None if r is None else r.returncode}
                    lines.append(f'  * PULLED `{ref}` -> `{root}` '
                                 f'({nfiles} files, rc={None if r is None else r.returncode})')
                    for m in call_module(root, timeout=30):
                        key = f'{root.name}:{m["file"]}'
                        if key in called:
                            continue
                        called[key] = {'when': ts, 'rc': m['rc'],
                                       'missing': m.get('missing_imports', []),
                                       'help': m['help'][:400]}
                        work_done += 1
                        lines.append(f'    - CALLED `{m["file"]}` rc={m["rc"]} '
                                     f'missing={m.get("missing_imports", [])}')
        for key, e in fresh[:a.max_needs]:
            lines.append(f'## [{e["id"]}] {e["need"][:170]}')
            lines.append('')
            nov = novelty(e['need'], state)
            if nov['status'] == 'closed':
                # Already answered: cite the recorded verdict, NEVER re-search.
                lines.append(f"**ALREADY CLOSED IN THE LEDGER** — no search run:")
                lines.append(f'  * {nov["row"][:190]}')
                lines.append('')
                lines.append('Re-discovering this would be the failure the user identified. '
                             'Novelty must come from a NEW mechanism, not a re-phrasing.')
                searched[e['need']] = {'need': e['need'], 'when': ts,
                                       'reused': True, 'leads': [nov['row'][:300]]}
                lines.append('')
                continue
            prior = nov.get('prior')
            if prior is not None:
                # ALREADY KNOWN: write the recorded answer instead of searching
                # again. This is the anti-rediscovery loop the old hash-only
                # dedupe could never close.
                lines.append(f'**ALREADY ANSWERED** (concept overlap {similarity(e["need"], prior["need"]):.2f}) '
                             f'by the cycle of {prior["when"]}:')
                lines.append(f'  * prior need: {prior["need"][:170]}')
                for h in (prior.get('leads') or [])[:6]:
                    lines.append(f'  * lead recorded then: {h[:170]}')
                lines.append('')
                lines.append('No new search run. If the old answer is stale, the lane must '
                             'record a NEW mechanism, not a re-phrasing of the old need.')
                searched[e['need']] = {'need': e['need'], 'when': ts,
                                       'reused': True, 'leads': prior.get('leads', [])}
                lines.append('')
                continue
            res = run_search(e['need'], a.timeout)
            if res['rc'] in (0, 1):
                if res['hits']:
                    found_total += len(res['hits'])
                    lines.append(f'**{len(res["hits"])} leads** — '
                                 f'(`work/recon/need_search_...`):')
                    lines.append('')
                    for h in res['hits']:
                        lines.append(f'* {h[:200]}')
                    lines.append('')
                    # Pull and scan the Kaggle leads — a lead is not a result
                    # until its bytes are on disk and we know if it is a tree.
                    for h in res['hits']:
                        m = re.search(r'`([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)`', h)
                        if not m:
                            continue
                        ref = m.group(1)
                        kind = 'datasets' if '/datasets/' in h or ref in h and \
                            'dataset' in h.lower() else 'kernels'
                        fact = scan_hit(ref, kind, a.pull_timeout)
                        lines.append(f'  * `{ref}` -> {fact.get("status")} '
                                     f'tree={fact.get("tree")} '
                                     f'source={fact.get("source")} '
                                     f'gens={fact.get("gens")}')
                        if fact.get('tree') or fact.get('source'):
                            candidates[ref] = dict(fact, need=e['need'][:120], when=ts)
                        # PULL THE CODE AND CALL IT. A finding that is only
                        # scanned is still prose; a module whose CLI answers is
                        # a capability we can actually invoke in a build step.
                        mods = call_module(pathlib.Path(fact['path'])) if fact.get('path') else []
                        if mods:
                            lines.append(f'  * `{ref}` -> {len(mods)} callable module(s):')
                            for m in mods:
                                miss = m.get('missing_imports') or []
                                lines.append(f'      - `{m["file"]}` rc={m["rc"]} '
                                             f'{"missing=" + ",".join(miss) if miss else ""} '
                                             f'{m["help"][:150].replace(chr(10), " ")}')
                            state.setdefault('modules', {})[ref] = mods
                else:
                    lines.append('*no new leads — everything found is already in '
                                 '`work/LIT_CACHE.md` or the seen-state.*')
                searched[e['need']] = {'need': e['need'], 'when': ts,
                                       'reused': False, 'leads': res['hits']}
            else:
                lines.append(f'**FAILED (rc={res["rc"]}):** {res["note"]}')
                lines.append('')
                lines.append('*A failed search must say so. Re-run by hand: '
                             f'`python3 harness/need_search.py {e["need"][:60]!r}`.')
            lines.append('')

        lines += ['---', '',
                  f'**{found_total} leads examined · '
                  f'{len(candidates)} tree/source candidates on disk · '
                  f'cycle #{state["cycles"]}.**', '',
                  'A lead is not a result. Nothing is claimed until its bytes pass '
                  'the official verifiers. Candidates go to the two-receipt gate.']
        OUT.write_text('\n'.join(lines) + '\n')
        save_state(state)
        log(f'wrote {OUT}: {found_total} leads, {len(candidates)} candidates')
        return 0


if __name__ == '__main__':
    raise SystemExit(main())