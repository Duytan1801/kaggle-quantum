#!/usr/bin/env python3
"""auto_harvest.py -- the public-release radar's MISSING PULL STAGE.

WHY THIS EXISTS (the "you cannot pull kernels" bug)
---------------------------------------------------
`harness/watch_public.py` is a pure LISTER.  It polls `kaggle kernels list` /
`kaggle datasets list`, writes every new ref to `work/harvest/PENDING.tsv`, and
stops.  Nothing in the pipeline has ever PULLED anything, so the campaign's
entire public-tree acquisition was a MANUAL, ad-hoc, foreground step done by
the wake agent with `kaggle kernels pull <ref> -p /tmp/opencode/...`.  Three
consequences, all of which cost us days:

1. **The kernel channel never produced a tree.**  A Kaggle notebook here is a
   front-end: it reads `/kaggle/input/<dataset>` and packs the 18 files into
   `submission.zip`.  The payload -- the circuits AND, in the good releases,
   the three from-source generators -- lives in the DATASET the kernel points
   at.  The agent pulled `syed3000/vqcc-own-circuit-portfolio-notebook`, got
   a 2,921-byte two-cell stub, concluded "no tree", and nearly never opened the
   `syed3000/vqcc-own-circuit-portfolio` dataset (183 MB, 4,088 files of
   generator source for all three legs).  **The pipeline had no code to follow
   the kernel -> dataset link, so the link was never followed.**

2. **Pulls were starved of the rate limit.**  `watch_public.py` channel 4 polls
   235 authors with `datasets list --user` AND `kernels list --user` = ~470 API
   calls per full cycle, and the log shows 22 x "429 Too Many Requests" per
   400 lines.  The listing burn left no budget for the download that the list
   was for.

3. **Nothing was durable.**  Pulls went to `/tmp/opencode`, which is volatile
   scratch, so a pull had to be repeated by hand or it was lost.

WHAT THIS FIXES
---------------
* A real pull stage, in the pipeline, running on a schedule like the lister.
* **Stub resolution**: a pulled notebook is parsed for `/kaggle/input/<ref>`
  and `/kaggle/input/<ref>/` references, and those datasets are pulled too
  (bounded BFS, depth 2).  A <25 KB kernel with a dataset reference is
  *expected*, not a failure.
* A **rate budget** (default 40 Kaggle API calls per cycle) with durable
  back-off on 429, so listing can never again starve pulling.
* A **durable cache** under `work/harvest/cache/`, and a `MANIFEST.tsv` that
  records, per ref: bytes, file count, whether an 18-file tree was found, the
  sha12 of each candidate member, and the stub datasets that were followed.
* An ordered **`PULLABLE.tsv`** -- only refs that actually contain something
  adoptable (a tree, or generator source) -- which is what the wake agent
  should read instead of the raw noisy queue.

Usage
-----
    auto_harvest.py --once          # one cycle (what campaign_wake.sh calls)
    auto_harvest.py --loop          # forever
    auto_harvest.py --once --dry    # plan only, no downloads
"""
from __future__ import annotations

import argparse
import fcntl
import gzip
import hashlib
import io
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import time
import zipfile

# ONE gate, shared with the lister, so the two halves of the pipeline can never
# disagree again about what is ours.  Imported from watch_public.py (which owns
# the definition); if that import ever fails we fall back to the local copy so
# the pull stage still runs.
try:
    from watch_public import qcc_relevant, kernel_relevant        # noqa: E402
except Exception:                                                # noqa: BLE001
    def qcc_relevant(ref: str, title: str) -> bool:              # noqa: E731
        s = f'{ref} {title or ""}'
        return bool(re.search(r'qcc|quantum|invsqrt|dqi|dfthc|toffoli|qubit|'
                              r'chemistr|reversib|circuit', s, re.I))

    def kernel_relevant(ref: str, title: str) -> bool:           # noqa: E731
        return not re.search(r'\b(?:santa|hiep|ngon|divine)\b',
                             f'{ref} {title or ""}', re.I)


def _relevance(ref: str, title: str, kind: str = 'dataset') -> bool:
    if kind == 'kernel':
        return kernel_relevant(ref, title)
    return qcc_relevant(ref, title)


ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
H = ROOT / 'work/harvest'
CACHE = H / 'cache'
KERNEL_CACHE = CACHE / 'kernels'
DATASET_CACHE = CACHE / 'datasets'
PENDING = H / 'PENDING.tsv'
SEEN = H / 'SEEN.tsv'
MANIFEST = CACHE / 'MANIFEST.tsv'
PULLABLE = CACHE / 'PULLABLE.tsv'
STATE = CACHE / 'state.json'
LOG = CACHE / 'auto_harvest.log'

# The two Kaggle identities (AGENTS.md): the global CLI owns kernels and
# competitions; the qaenv venv owns datasets.  Each 403s on the other's
# resources, so a pull uses BOTH and keeps whichever answered.
KAGGLES = ('kaggle', 'qaenv/bin/kaggle')

# A notebook that reads /kaggle/input/<owner>/<slug> is a front-end.  This is
# the literal text of the mechanism that cost us the syed3000 harvest.
#
# CAUTION: `/kaggle/input/` also addresses BUILT-IN trees --
# `/kaggle/input/competitions/<slug>/...`, `/kaggle/input/datasets/<owner>/...`
# -- so the first segment must not be one of the reserved names, or the
# pipeline tries to download `datasets/evgendvorkin` and `competitions/enveda-
# CASMI26-...` (403 Forbidden, wasted calls).
RESERVED_INPUT = {'competitions', 'datasets', 'kernels', 'models', 'working',
                   'output', 'input', 'usr', 'lib', 'site-packages', 'config',
                   'notebooks'}
KAGGLE_INPUT_RE = re.compile(
    r'/kaggle/input/([A-Za-z0-9_.\-]+)/([A-Za-z0-9_.\-]+)')
# A dataset ref written as `syed3000/vqcc-own-circuit-portfolio` in prose
# (README tables, code strings).  Requires a QCC-ish token to stay precise.
DS_REF_RE = re.compile(r'\b([A-Za-z0-9_][A-Za-z0-9_\-]{2,30}/'
                       r'(?:v?qcc|vqcc|qcc|circuit|portfolio|atlas|frontier|'
                       r'decoder|chemistry|chem|invsqrt|dqi)[A-Za-z0-9_\-]{0,60})\b')

# A competition tree is exactly 18 files: 15 angle loaders + the npz + the two
# task circuits.  Anything with these three members is a candidate.
TREE_MEMBERS = ('dqi.kmb', 'invsqrt.kmb', 'dfthcsos/submission.npz')
LOADER_RE = re.compile(r'^dfthcsos/angle_k_\d+\.kmb$')

# A notebook smaller than this cannot carry a tree; it is a front-end and its
# payload is a dataset.
STUB_BYTES = 25_000

# Budget: one cycle may spend at most this many Kaggle API calls.  The lister
# spends ~470 per cycle over 235 authors and was starving every pull.
CALL_BUDGET = 40
MAX_NEW_PER_CYCLE = 6
MAX_BFS_DEPTH = 2


def log(msg: str) -> None:
    line = f"{time.strftime('%Y-%m-%d %H:%M:%S', time.gmtime())} {msg}"
    print(line, flush=True)
    try:
        CACHE.mkdir(parents=True, exist_ok=True)
        with open(LOG, 'a') as f:
            f.write(line + '\n')
    except OSError:
        pass


# ---------------------------------------------------------------- rate budget
class Budget:
    """A durable, cycle-scoped API call budget with 429 back-off."""

    def __init__(self, total: int):
        state = _load_state()
        # The budget is CYCLE-scoped: it resets every cycle.  Only the
        # rate-limit back-off is durable -- a 429 must still be honoured after
        # a restart, but a spent budget must not silently disable the puller
        # on the next wake.
        self.left = total
        self.blocked_until = float(state.get('blocked_until', 0.0) or 0.0)

    def wait_out(self) -> None:
        now = time.time()
        if self.blocked_until > now:
            time.sleep(min(self.blocked_until - now, 120.0))

    def spend(self, n: int = 1) -> bool:
        now = time.time()
        if self.blocked_until > now or self.left < n:
            return False
        self.left -= n
        return True

    def throttled(self, seconds: float) -> None:
        self.blocked_until = max(self.blocked_until, time.time() + seconds)
        _save_state({'calls_left': self.left,
                     'blocked_until': self.blocked_until})

    def save(self) -> None:
        _save_state({'calls_left': self.left,
                     'blocked_until': self.blocked_until})


def _load_state() -> dict:
    try:
        return json.loads(STATE.read_text())
    except Exception:
        return {}


def _save_state(d: dict) -> None:
    try:
        CACHE.mkdir(parents=True, exist_ok=True)
        STATE.write_text(json.dumps(d, indent=1))
    except OSError:
        pass


# ------------------------------------------------------------------- the pull
def _run(cmd: list[str], timeout: int) -> tuple[int, str, str]:
    try:
        r = subprocess.run(cmd, capture_output=True, text=True,
                           timeout=timeout, cwd=str(ROOT))
        return r.returncode, r.stdout or '', r.stderr or ''
    except subprocess.TimeoutExpired:
        return 124, '', 'timeout'
    except Exception as e:                                  # noqa: BLE001
        return 1, '', repr(e)


def _is_throttle(text: str) -> bool:
    t = (text or '').lower()
    return ('429' in t or 'too many requests' in t
            or 'rate limit' in t or 'denominator' in t)


def pull_kernel(ref: str, dest: pathlib.Path, b: Budget) -> bool:
    """Fetch a notebook with both identities; return True if we got bytes."""
    if dest.exists() and any(dest.iterdir()):
        return True
    dest.mkdir(parents=True, exist_ok=True)
    for kg in KAGGLES:
        b.wait_out()
        if not b.spend():
            return False
        rc, out, err = _run([kg, 'kernels', 'pull', ref, '-p', str(dest)],
                            900)
        if rc == 0:
            log(f'kernels pull {ref}: ok ({kg})')
            return True
        if _is_throttle(err) or _is_throttle(out):
            log(f'kernels pull {ref}: THROTTLED ({kg}) :: '
                f'{(err or out).strip()[:160]}')
            b.throttled(900)
            continue                     # the other identity may not be limited
        log(f'kernels pull {ref}: rc={rc} ({kg}) :: '
            f'{(err or out).strip()[:200]}')
    return False


def pull_dataset(ref: str, dest: pathlib.Path, b: Budget) -> bool:
    """Download + extract a dataset with both identities."""
    mark = dest / '.complete'
    if mark.exists():
        return True
    dest.mkdir(parents=True, exist_ok=True)
    for kg in KAGGLES:
        for attempt in (1, 2):
            b.wait_out()
            if not b.spend():
                return False
            rc, out, err = _run([kg, 'datasets', 'download', '-d', ref,
                                 '-p', str(dest), '--force'], 2400)
            if rc == 0:
                break
            if _is_throttle(err) or _is_throttle(out):
                log(f'datasets download {ref}: THROTTLED ({kg}) :: '
                    f'{(err or out).strip()[:160]}')
                b.throttled(900)
                if attempt < 2:
                    continue
            log(f'datasets download {ref}: rc={rc} ({kg}) :: '
                f'{(err or out).strip()[:200]}')
        else:
            continue                                    # both attempts failed
        zips = sorted(dest.glob('*.zip'))
        if not zips:
            log(f'datasets download {ref}: no zip from {kg}')
            continue
        rc, out, err = _run([sys.executable, '-m', 'zipfile',
                             '-e', str(zips[0]), str(dest / 'x')], 900)
        if rc != 0:
            _safe_unzip(zips[0], dest / 'x')
        zips[0].unlink(missing_ok=True)
        mark.write_text(json.dumps(
            {'ref': ref, 'identity': kg,
             'when': time.strftime('%Y-%m-%d %H:%M:%S', time.gmtime())}))
        log(f'datasets download {ref}: ok ({kg})')
        return True
    return False


def _safe_unzip(zip_path: pathlib.Path, out: pathlib.Path) -> None:
    with zipfile.ZipFile(zip_path) as z:
        bad = z.testzip()
        if bad:
            log(f'corrupt member {bad} in {zip_path.name}; extracting anyway')
        z.extractall(out)


# ------------------------------------------------------------------ inspection
def notebook_texts(path: pathlib.Path) -> list[str]:
    if path.suffix != '.ipynb':
        return [path.read_text(errors='ignore')] if path.is_file() else []
    try:
        nb = json.loads(path.read_text(errors='ignore'))
    except Exception:                                     # noqa: BLE001
        return [path.read_text(errors='ignore')]
    out = []
    for c in nb.get('cells', []) or []:
        src = c.get('source')
        if isinstance(src, list):
            out.append(''.join(src))
        elif isinstance(src, str):
            out.append(src)
        for k in ('outputs',):
            o = c.get(k)
            if isinstance(o, list):
                try:
                    out.append(json.dumps(o))
                except Exception:                         # noqa: BLE001
                    pass
    return out


def _sha(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def _is_archive(name: str) -> bool:
    return name.lower().endswith(('.zip', '.tar', '.gz', '.tgz', '.7z'))


def _nested_scan(root: pathlib.Path) -> dict:
    sys.path.insert(0, str(ROOT / 'work/tools'))
    from nested_unpack import scan_tree as _scan                  # noqa
    d = _scan(root)
    # normalise the two vocabularies: nested_unpack says `carries_tree`,
    # auto_harvest says `has_tree`; `generator_zips` vs `generator_archives`.
    d['has_tree'] = bool(d.get('carries_tree'))
    d['generator_archives'] = list(d.get('generator_zips') or [])
    return d


def inspect_tree(root: pathlib.Path) -> dict:
    """Look for an 18-file competition tree, or a generator source archive."""
    members = []
    loaders = 0
    for p in sorted(root.rglob('*')):
        if not p.is_file() or p.is_symlink():
            continue
        rel = str(p.relative_to(root))
        if rel.endswith('.complete'):
            continue
        if p.name in TREE_MEMBERS or LOADER_RE.match(rel):
            members.append(rel)
        if rel.endswith('dqi.kmb') or rel.endswith('invsqrt.kmb'):
            members.append(rel)
    loaders = sum(1 for m in members if LOADER_RE.match(m))
    gens = sorted({p.name for p in root.rglob('*')
                   if p.is_file() and _is_archive(p.name)
                   and ('generator' in p.name.lower() or 'source' in p.name.lower())})
    src_files = sum(1 for p in root.rglob('*.py')
                    if p.is_file() and not p.is_symlink())
    return {'tree_members': sorted(set(members)), 'loaders': loaders,
            'generator_archives': gens, 'python_files': src_files,
            'has_tree': len(set(members)) >= 3 and loaders >= 10}


def record(kind: str, ref: str, root: pathlib.Path, extra: dict) -> None:
    """Append one manifest row; the newest row for a ref wins."""
    row = {'kind': kind, 'ref': ref,
           'when': time.strftime('%Y-%m-%d %H:%M:%S', time.gmtime()),
           'path': str(root)}
    row.update(extra)
    CACHE.mkdir(parents=True, exist_ok=True)
    with open(MANIFEST, 'a') as f:
        f.write(json.dumps(row) + '\n')


def read_manifest() -> dict[str, dict]:
    best: dict[tuple[str, str], dict] = {}
    if not MANIFEST.exists():
        return {}
    for line in MANIFEST.read_text().splitlines():
        if not line.strip():
            continue
        try:
            d = json.loads(line)
        except Exception:                                 # noqa: BLE001
            continue
        k = (d.get('kind'), d.get('ref'))
        if k not in best or d.get('when', '') >= best[k].get('when', ''):
            best[k] = d
    return {f'{k[0]}|{k[1]}': v for k, v in best.items()}


# ----------------------------------------------------------------- the queue
def queue_refs() -> list[dict]:
    """Everything the radar has queued, newest first, noise first to drop.

    The queue is filtered with the SAME gate the lister uses, so a row that the
    lister let through before the gate was fixed (the `pec` -> "specs" bug put
    every `*hardware-specs` dataset on Kaggle into the queue) is dropped here
    instead of being pulled.
    """
    rows: list[dict] = []
    if PENDING.exists():
        for line in PENDING.read_text().splitlines():
            f = line.split('\t')
            if len(f) < 2 or not f[0].strip():
                continue
            kind, ref = f[0].strip(), f[1].strip()
            title = f[3] if len(f) > 3 else ''
            if not _relevance(ref, title, kind):
                continue                       # noise the lister let through
            rows.append({'kind': kind, 'ref': ref,
                         'title': title,
                         'author': f[4] if len(f) > 4 else '',
                         'version': f[5] if len(f) > 5 else ''})
    # also pull anything a human queued by hand in the cache wishlist
    wish = CACHE / 'WISHLIST.txt'
    if wish.exists():
        for line in wish.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith('#') and '/' in line:
                k = line.split('\t')[0]
                kind = 'dataset' if 'dataset' in line.split('\t')[-1:] else 'kernel'
                rows.append({'kind': k if k in ('kernel', 'dataset') else kind,
                             'ref': line.split('\t')[1] if len(line.split('\t')) > 1 else line,
                             'title': 'wishlist', 'author': '', 'version': ''})
    return rows


# --------------------------------------------------------------- stub resolution
# A ref found in notebook prose can be EITHER a dataset or a notebook: the
# competition's own notebooks are referenced as `owner/slug` in credit lines
# just as often as datasets are.  Downloading a notebook ref as a dataset is a
# guaranteed 403.  So every owner is classified ONCE (two CLI calls, cached for
# the life of the process) and every ref is then routed to the right puller.
_OWNER_CACHE: dict[str, dict[str, set[str]]] = {}


def _list_slugs(owner: str, sub: str) -> set[str]:
    key = f'{owner}/{sub}'
    if key not in _OWNER_CACHE:
        rows: list[dict] = []
        for kg in KAGGLES:
            rc, out, err = _run([kg, sub, 'list', '--user', owner,
                                 '--page-size', '100', '--format', 'json'], 240)
            if rc == 0:
                try:
                    rows = json.loads(out.strip() or '[]')
                except Exception:                            # noqa: BLE001
                    rows = []
                if rows:
                    break
        _OWNER_CACHE[key] = {str(r.get('ref', '')).split('/')[-1]
                             for r in rows if isinstance(r, dict)}
    return _OWNER_CACHE[key]


def classify_ref(ref: str) -> str:
    """'dataset' or 'kernel' for an `owner/slug` ref found in notebook text."""
    owner, _, slug = ref.partition('/')
    if not slug:
        return 'dataset'
    ds = _list_slugs(owner, 'datasets')
    if slug in ds:
        return 'dataset'
    kn = _list_slugs(owner, 'kernels')
    if slug in kn:
        return 'kernel'
    # Not listed (new, private, or the listing was rate-limited).  A ref whose
    # slug smells like a notebook title is a kernel; otherwise a dataset.
    if re.search(r'(?:^|-)(?:lb|v\d+|qcc)-|\d{2}-\d{2}|portfolio-notebook',
                 slug):
        return 'kernel'
    return 'dataset'


def resolve_kernel(ref: str, root: pathlib.Path, b: Budget,
                   depth: int) -> list[str]:
    """Follow a front-end notebook to the datasets it reads."""
    followed: list[str] = []
    if depth > MAX_BFS_DEPTH:
        return followed
    for nb in sorted(root.rglob('*.ipynb')):
        text = '\n'.join(notebook_texts(nb))
        if not text:
            continue
        cands: list[str] = []
        for owner, slug in KAGGLE_INPUT_RE.findall(text):
            if owner.lower() in RESERVED_INPUT:
                continue          # a built-in Kaggle tree, not a dataset
            ref2 = f'{owner}/{slug}'
            if ref2 not in cands:
                cands.append(ref2)
        if nb.stat().st_size < STUB_BYTES:
            for m in DS_REF_RE.findall(text):
                if m not in cands and m != ref:
                    cands.append(m)
        else:
            # A BIG notebook still names other people's releases in its credit
            # lines, and those are leads.  Follow a few of them (the prose
            # pattern already requires a QCC-ish slug), but cap the fan-out so
            # a 1 MB EDA notebook cannot turn into 40 downloads.
            prose = [m for m in DS_REF_RE.findall(text)
                     if m not in cands and m != ref]
            cands.extend(prose[:5])
        for ds in cands:
            if ds == ref:
                continue
            kind = classify_ref(ds)
            dest = (DATASET_CACHE if kind == 'dataset' else KERNEL_CACHE) \
                / ds.replace('/', '__')
            ok = (pull_dataset(ds, dest, b) if kind == 'dataset'
                  else pull_kernel(ds, dest, b))
            if not ok and kind == 'dataset':
                # the listing may have been stale -- try the other identity
                kind = 'kernel'
                dest = KERNEL_CACHE / ds.replace('/', '__')
                ok = pull_kernel(ds, dest, b)
            if not ok:
                continue
            followed.append(f'{kind}:{ds}')
            base = dest / 'x' if kind == 'dataset' else dest
            info = _nested_scan(base)
            if info['has_tree'] or info['generator_archives'] \
                    or info.get('python_files', 0) > 20:
                record(kind, ds, base, info)
                # a stub dataset can itself point at another
                followed.extend(resolve_kernel(ds, base, b, depth + 1))
    return followed


def emit_pullable(manifest: dict[str, dict]) -> None:
    """The actionable list: only refs that carry a tree or generator source."""
    lines = ['ref\tkind\tbytes\tfiles\ttree\tgens\tpy\twhen']
    for key, d in manifest.items():
        if not (d.get('has_tree') or d.get('generator_archives')
                or (d.get('python_files') or 0) > 20):
            continue
        kind = key.split('|', 1)[0]
        ref = key.split('|', 1)[1]
        lines.append('\t'.join([
            ref, kind, str(d.get('bytes', '')), str(d.get('files', '')),
            'yes' if d.get('has_tree') else 'no',
            ','.join(d.get('generator_archives') or [])[:120],
            str(d.get('python_files', '')), d.get('when', '')]))
    PULLABLE.write_text('\n'.join(lines) + '\n')


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--once', action='store_true')
    ap.add_argument('--loop', action='store_true')
    ap.add_argument('--dry', action='store_true', help='plan only')
    ap.add_argument('--budget', type=int, default=CALL_BUDGET)
    ap.add_argument('--interval', type=int, default=600)
    a = ap.parse_args()

    CACHE.mkdir(parents=True, exist_ok=True)
    KERNEL_CACHE.mkdir(parents=True, exist_ok=True)
    DATASET_CACHE.mkdir(parents=True, exist_ok=True)

    manifest = read_manifest()
    lock = open(CACHE / 'lock', 'w')
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        log('another auto_harvest cycle holds the lock; exiting')
        return 0

    if a.once or a.dry:
        b = Budget(a.budget)
        run_cycle(b, a.dry)
        b.save()
        return 0
    while True:
        b = Budget(a.budget)
        try:
            run_cycle(b, False)
        except Exception as e:                          # noqa: BLE001
            log(f'EXCEPTION: {e!r}')
        b.save()
        time.sleep(a.interval)


def run_cycle(b: Budget, dry: bool) -> int:
    refs = queue_refs()
    manifest = read_manifest()
    # The kernel channel first: a kernel is the only thing that can introduce a
    # dataset we have never seen (it names it in /kaggle/input/...).
    refs.sort(key=lambda r: (0 if r['kind'] == 'kernel' else 1,
                             r.get('version') or '', r['ref']))
    taken = 0
    for r in refs:
        if taken >= MAX_NEW_PER_CYCLE:
            break
        key = f"{r['kind']}|{r['ref']}"
        if key in manifest:
            continue                       # already pulled / recorded
        # Spend the budget ONLY for work that is actually going to happen: an
        # already-pulled ref must not consume the call budget, or a long
        # backlog starves the pull stage before it fetches anything.
        if not b.spend():
            # A spent budget is NOT a rate limit: do NOT extend the durable
            # back-off, or the puller deadlocks itself (the block made the
            # next cycle skip, which extended the block again...).  A real 429
            # calls b.throttled() from inside the pull functions.
            log('budget exhausted for this cycle; will resume next cycle')
            break
        if dry:
            log(f'[dry] would pull {r["kind"]} {r["ref"]} ({r.get("title","")[:60]})')
            continue
        taken += 1
        ref = r['ref']
        if r['kind'] == 'kernel':
            dest = KERNEL_CACHE / ref.replace('/', '__')
            if not pull_kernel(ref, dest, b):
                record('kernel', ref, dest, {'error': 'pull failed'})
                continue
            info = {'files': sum(1 for p in dest.rglob('*') if p.is_file()),
                    'bytes': 0, **_nested_scan(dest)}
            biggest = max((p for p in dest.rglob('*') if p.is_file()),
                          key=lambda p: p.stat().st_size, default=None)
            info['bytes'] = int(biggest.stat().st_size) if biggest else 0
            followed = resolve_kernel(ref, dest, b, 1)
            info['stub_datasets'] = followed
            record('kernel', ref, dest, info)
            log(f'kernel {ref}: files={info["files"]} '
                f'bytes={info["bytes"]} tree={info["has_tree"]} '
                f'followed={followed}')
        else:
            dest = DATASET_CACHE / ref.replace('/', '__')
            if not pull_dataset(ref, dest, b):
                record('dataset', ref, dest, {'error': 'download failed'})
                continue
            info = {'files': sum(1 for p in (dest / 'x').rglob('*')
                                 if p.is_file()),
                    **_nested_scan(dest / 'x')}
            biggest = max((p for p in (dest / 'x').rglob('*') if p.is_file()),
                          key=lambda p: p.stat().st_size, default=None)
            info['bytes'] = int(biggest.stat().st_size) if biggest else 0
            record('dataset', ref, dest / 'x', info)
            log(f'dataset {ref}: files={info["files"]} bytes={info["bytes"]} '
                f'tree={info["has_tree"]} gens={info["generator_archives"]}')
        manifest = read_manifest()

    emit_pullable(manifest)
    try:                                    # prune huge extracted payloads
        total = _dir_size(CACHE)
        if total > 6 * (1 << 30):
            log(f'cache is {total / (1 << 30):.1f} GB; pruning oldest rows')
            _prune_to_bytes(3 * (1 << 30))
    except Exception as e:                              # noqa: BLE001
        log(f'prune skipped: {e!r}')
    log(f'cycle done: pulled={taken} '
        f'calls_left={b.left} blocked={b.blocked_until > time.time()}')
    return taken


def _dir_size(root: pathlib.Path) -> int:
    total = 0
    for p in root.rglob('*'):
        try:
            if p.is_file():
                total += p.stat().st_size
        except OSError:
            pass
    return total


def _prune_to_bytes(limit: int) -> int:
    """Delete the oldest cached refs until the cache is under `limit`."""
    rows = read_manifest()
    order = sorted(rows.values(), key=lambda d: d.get('when', ''))
    freed = 0
    keep: dict[str, dict] = {}
    for d in order:
        key = f"{d.get('kind')}|{d.get('ref')}"
        if freed >= _dir_size(CACHE) - limit:
            keep[key] = d
            continue
        p = pathlib.Path(d.get('path', ''))
        if p.exists() and (CACHE in p.parents):
            shutil.rmtree(p, ignore_errors=True)
            freed += int(d.get('bytes') or 0)
        else:
            keep[key] = d
    if MANIFEST.exists():
        with open(MANIFEST, 'w') as f:
            for k, d in keep.items():
                f.write(json.dumps(d) + '\n')
    return freed


if __name__ == '__main__':
    raise SystemExit(main())