#!/usr/bin/env python3
"""nested_unpack.py -- unpack archives that sit inside a Kaggle release.

WHY THIS EXISTS
---------------
Kaggle hard-limits a single dataset file to 10 MB in some upload paths, and
competitors routinely ship their 18-file submission tree as a nested archive:

    /kaggle/input/<ref>/baseline-v14.zip.bin     <- 32 MB, actually a zip
        invsqrt.kmb  dqi.kmb  dfthcsos/*         <- the whole competition tree

or as a `submission.zip` next to the circuits, or as `x.zip` inside `x.zip`.
Any scanner that only looks at the top level of the extracted dataset reports
"no tree here" and the release is closed as out of scope -- which is exactly
what happened to `sigmaborov/qcc-frozen-alex-v83-public-baseline` on
2026-12-01: it carries a complete, verified 18-file tree and was classified as
carrying nothing.

API
---
    unpack_nested(root) -> list[Path]     # roots of every unpacked archive
    scan_tree(root) -> dict               # cheap facts about a release

`unpack_nested` is idempotent (a `.done` marker per archive) and depth-limited,
so a self-referential archive cannot loop.
"""
from __future__ import annotations

import json
import pathlib
import zipfile

MAX_DEPTH = 3
# things that look like archives but are not (our own markers)
SKIP_NAMES = {'.complete', '.done', '.gitkeep'}


def _try_zip(path: pathlib.Path, dest: pathlib.Path) -> int:
    """Extract a zip (even if misnamed .bin/.zip.bin).  Return member count."""
    try:
        with zipfile.ZipFile(path) as z:
            names = z.namelist()
            if not names:
                return 0
            # only unpack if it looks like OUR payload; a random zip inside a
            # dataset should not be exploded into the tree
            dest.mkdir(parents=True, exist_ok=True)
            z.extractall(dest)
            return len(names)
    except Exception:                                      # noqa: BLE001
        return 0


def looks_like_our_zip(path: pathlib.Path) -> bool:
    """Is this archive plausibly a circuit tree rather than, say, a wheel?"""
    try:
        with zipfile.ZipFile(path) as z:
            names = z.namelist()
    except Exception:                                      # noqa: BLE001
        return False
    if not names:
        return False
    return any(n.endswith(('.kmb', '.kmx', '.npz')) for n in names)


def unpack_nested(root: pathlib.Path, depth: int = 0) -> list[pathlib.Path]:
    """Unpack every our-looking archive under `root` (depth-limited).

    Returns the extraction roots created.  Idempotent: an archive that has
    already been unpacked is skipped via a `.done` marker.
    """
    created: list[pathlib.Path] = []
    if depth > MAX_DEPTH or not root.is_dir():
        return created
    for p in sorted(list(root.rglob('*.zip')) + list(root.rglob('*.zip.bin'))
                    + list(root.rglob('*.bin'))):
        if not p.is_file() or p.name in SKIP_NAMES:
            continue
        if p.name.endswith('.tar') or p.name.endswith('.gz'):
            continue
        if p.stat().st_size < 512:
            continue
        marker = p.with_name(p.name + '.done')
        if marker.exists():
            continue
        if not looks_like_our_zip(p):
            continue
        dest = p.with_name('_unpacked_' + p.stem.replace('.zip', ''))
        n = _try_zip(p, dest)
        if n:
            created.append(dest)
            marker.write_text(json.dumps({'members': n}))
            # recurse: archives inside archives
            created.extend(unpack_nested(dest, depth + 1))
    return created


def scan_tree(root: pathlib.Path) -> dict:
    """Cheap facts about a release, including after nested unpacking."""
    root = pathlib.Path(root)
    if root.is_dir() and not (root / '.nested_done').exists():
        unpack_nested(root)
        try:
            (root / '.nested_done').write_text('1')
        except OSError:
            pass
    py = sum(1 for p in root.rglob('*.py') if p.is_file())
    kmb = sorted({p.name for p in root.rglob('*')
                  if p.is_file() and p.name.endswith('.kmb')})
    gens = sorted({p.name for p in root.rglob('*.zip')
                   if p.is_file() and 'generator' in p.name.lower()})
    return {
        'python_files': py,
        'kmb': kmb[:8],
        'kmb_count': len(kmb),
        'generator_zips': gens,
        'carries_tree': len(kmb) >= 3,
        'carries_source': py > 20 or bool(gens),
        'unpacked': sorted(p.name for p in root.rglob('_unpacked_*')
                           if p.is_dir()),
    }


if __name__ == '__main__':
    import argparse
    import json as _json
    ap = argparse.ArgumentParser()
    ap.add_argument('path', type=pathlib.Path)
    a = ap.parse_args()
    print(_json.dumps(scan_tree(a.path), indent=1))