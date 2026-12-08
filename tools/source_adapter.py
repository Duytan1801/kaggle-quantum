#!/usr/bin/env python3
"""source_adapter.py -- ingest an EXTERNAL generator/evaluator repo as numbers.

WHY THIS EXISTS (2026-12-08)
----------------------------
`harness/need_search.py --source` now finds generator+evaluator source repos
(e.g. `andigu/uncompute`, the code behind arXiv 2610.22367's 12x decoder gain).
But a discovered repo used to become a note in `work/recon/` and nothing else:
the build lab only had builders for byte artifacts (artifact/isr/syed/dqi_edit),
so no source could ever enter the scoring cascade.  This adapter is the missing
bridge: it reads a repo's own published metrics (meta.json / contract.json /
op stream), converts them into the lab's feature vocabulary (Q, ops, Toffoli),
and records whether the circuit fits the competition contract.

It is deliberately READ-ONLY and produces NO submission bytes.  A source
candidate is scored as research only; it can never reach the official gate.
If a compatible .kmb is later produced from the generator, promote the candidate
to builder `artifact` and run the real gate.

Usage:
  python3 work/tools/source_adapter.py --repo /path/to/uncompute --work /tmp/x
"""
from __future__ import annotations

import argparse
import hashlib
import json
import lzma
import pathlib
import re
import sys

# Competition DQI contract, measured on the shipped v165 tree (work/ACTIVE_BUILD.md).
DQI_PEAK_Q = 900
DQI_TOFFOLI = 316_000
DQI_T_BUDGET = 345_100
DQI_Q_BUDGET = 865


def _sha(paths: list[pathlib.Path]) -> str:
    h = hashlib.sha256()
    for p in sorted(paths):
        h.update(str(p.name).encode())
        with p.open("rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
    return h.hexdigest()


def resolve_repo(spec: str, cache_root: pathlib.Path,
                 max_zip: int = 250 * 1024**2,
                 max_extract: int = 600 * 1024**2) -> pathlib.Path | None:
    """Resolve a local path OR a GitHub URL to a local directory.

    GitHub URLs are downloaded into `cache_root` with BOTH compressed and
    extracted size caps, so an auto-discovered repo can never blow the 10 GB
    project budget.  Re-running a candidate reuses the cached extraction.
    """
    if not spec.startswith(('http://', 'https://')):
        p = pathlib.Path(spec)
        return p if p.is_dir() else None
    slug = re.sub(r'[^A-Za-z0-9_.-]+', '_', spec.replace('https://', '')
                  .replace('http://', '').rstrip('/'))[:90]
    dest = cache_root / slug
    ex = dest / 'x'
    if ex.is_dir() and any(ex.iterdir()):
        return ex
    import urllib.request
    import zipfile
    import io
    base = spec.rstrip('/')
    url = f'{base}/archive/refs/heads/main.zip'
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'qcc-source-adapter/1.0'})
        with urllib.request.urlopen(req, timeout=240) as r:
            data = r.read(max_zip + 1)
    except Exception as e:                              # noqa: BLE001
        print(f'[source_adapter] fetch {url} failed: {str(e)[:160]}',
              file=sys.stderr)
        return None
    if len(data) > max_zip:
        print(f'[source_adapter] {slug} zip too large ({len(data)} B)', file=sys.stderr)
        return None
    try:
        z = zipfile.ZipFile(io.BytesIO(data))
        total = sum(i.file_size for i in z.infolist())
        if total > max_extract:
            print(f'[source_adapter] {slug} extracts to {total} B > cap',
                  file=sys.stderr)
            return None
        dest.mkdir(parents=True, exist_ok=True)
        z.extractall(ex)
    except Exception as e:                              # noqa: BLE001
        print(f'[source_adapter] unzip failed: {str(e)[:160]}', file=sys.stderr)
        return None
    return ex


def _op_count(p: pathlib.Path) -> int:
    try:
        opener = lzma.open if p.suffix == ".xz" else open
        with opener(p, "rt", errors="replace") as f:
            return sum(1 for line in f
                       if line.split("#", 1)[0].strip())
    except Exception:                                   # noqa: BLE001
        return 0


def adapt(repo: pathlib.Path, task_hint: str = "") -> dict:
    """Read a source repo and return the lab's feature dict + fit verdict."""
    metas = sorted(repo.glob("**/circuits/*/meta.json"))
    if not metas:
        metas = sorted(repo.glob("**/meta.json"))
    if task_hint:
        want = [p for p in metas if task_hint.lower() in str(p).lower()]
        if want:
            metas = want
    if not metas:
        return {"status": "NO_METRICS",
                "note": "no meta.json under a circuits/ directory -- cannot price"}
    meta = metas[0]
    try:
        m = json.loads(meta.read_text())
    except Exception as e:                              # noqa: BLE001
        return {"status": "BAD_META", "note": str(e)[:200]}
    exp = m.get("expected") or {}
    Q = int(exp.get("qubits") or m.get("qubits") or 0)
    T = int(exp.get("toffoli") or m.get("toffoli") or 0)
    d = meta.parent
    ops_files = sorted(d.glob("*.ops.xz")) + sorted(d.glob("*.ops"))
    ops = _op_count(ops_files[0]) if ops_files else 0
    contracts = sorted(repo.glob("**/contract.json"))
    contract = {}
    if contracts:
        try:
            contract = json.loads(contracts[0].read_text())
        except Exception:                               # noqa: BLE001
            pass
    synd = 0
    if contract.get("n_synd") and contract.get("b"):
        synd = int(contract["n_synd"]) * int(contract["b"])
    tags = [str(x) for x in (m.get("phase_labels") or {}).values()]
    identity = [meta, *ops_files[:1], *contracts[:1]]
    task = str(d.relative_to(repo))
    low = task.lower()
    leg = ("dqi" if "dqi" in low or "reed" in low else
           "chemistry" if "chem" in low or "fe2s2" in low or "hhl" in low else
           "invsqrt" if "sqrt" in low or "inverse" in low else "all")
    fit = False
    reasons = []
    if leg == "dqi":
        fit = bool(Q and T and Q <= DQI_Q_BUDGET and T <= DQI_T_BUDGET)
        if Q > DQI_Q_BUDGET:
            reasons.append(f"Q={Q} > {DQI_Q_BUDGET} (peak live {DQI_PEAK_Q})")
        if T > DQI_T_BUDGET:
            reasons.append(f"T={T} > {DQI_T_BUDGET}")
    else:
        reasons.append(f"leg={leg}: DQI Q/T budget does not price this task")
    return {
        "status": "PRICED",
        "source_only": True,                 # never a submission candidate
        "leg": leg,
        "task": task,
        "Q": Q, "toffoli_like": T, "ops": ops,
        "syndrome_qubits": synd,
        "mechanism_tags": tags,
        "competition_fit": fit,
        "fit_note": ("fits DQI Q/T budget -- needs contract adaptation"
                     if fit else "; ".join(reasons) + " -- mechanism study only"),
        "sha256": _sha([p for p in identity if p.exists()]),
        "meta": str(meta.relative_to(repo)),
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--work", required=True)
    ap.add_argument("--task", default="",
                    help="prefer the circuit whose path contains this string "
                         "(e.g. dqi-reed-solomon)")
    a = ap.parse_args()
    out = pathlib.Path(a.work)
    out.mkdir(parents=True, exist_ok=True)
    if a.repo.startswith(('http://', 'https://')):
        cache = pathlib.Path('/home/bandoc/Downloads/opencode/work/harvest/source_cache')
        repo = resolve_repo(a.repo, cache)
    else:
        repo = pathlib.Path(a.repo)
    res = adapt(repo, a.task) if repo and repo.is_dir() else {
        "status": "NO_REPO", "note": f"{a.repo} could not be resolved to a directory"}
    out.mkdir(parents=True, exist_ok=True)   # re-create: a worker may wipe it
    (out / "source_result.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))
    return 0 if res.get("status") == "PRICED" else 2


if __name__ == "__main__":
    raise SystemExit(main())
