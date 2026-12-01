#!/usr/bin/env python3
"""mini_corpus.py — build a loader-corpus directory for ONE family, so that the
loader workbench's exact scans (redundancy / merge) can run on it.

The workbench's `loader_corpus.py` builds a corpus over a whole public dataset
stage.  We want the same corpus format for a single hand-picked family (ours),
so we can run the exact scans against it.

    python3 mini_corpus.py FAMILY_KMX_DIR OUT_CORPUS_DIR

FAMILY_KMX_DIR holds angle_k_0.kmx .. angle_k_14.kmx (chain order).
"""
from __future__ import annotations

import gzip
import json
import pathlib
import sys

WB = pathlib.Path(__file__).resolve().parents[1] / 'gens' / (
    'manwithacat_vqcc-loader-workbench_2026-11-30/tools')
sys.path.insert(0, str(WB))

import loader_corpus as LC  # noqa: E402
import loader_ir  # noqa: E402


def main() -> int:
    fam_dir = pathlib.Path(sys.argv[1]).resolve()
    out = pathlib.Path(sys.argv[2]).resolve()
    (out / 'families').mkdir(parents=True, exist_ok=True)
    (out / 'loaders').mkdir(parents=True, exist_ok=True)

    loaders = []
    for k in range(15):
        p = fam_dir / f'angle_k_{k}.kmx'
        if not p.exists():
            raise SystemExit(f'missing {p}')
        loaders.append(p)

    # family_job wants (sha12, loaders, kmx_dir, have); it reads <sha>.kmx from
    # kmx_dir, so give it a directory of sha-named symlinks.
    stage = out / '_stage'
    stage.mkdir(exist_ok=True)
    names = []
    import hashlib
    for p in loaders:
        sha = hashlib.sha256(p.read_bytes()).hexdigest()
        names.append(sha)
        link = stage / f'{sha}.kmx'
        if not link.exists():
            link.symlink_to(p)

    sha12, chain, recs, err = LC.family_job(('ourshipped', names, stage, set()))
    if err:
        raise SystemExit(f'family_job failed: {err}')
    for key, rec in recs.items():
        with gzip.open(out / 'loaders' / f'{key}.json.gz', 'wt') as fh:
            fh.write(json.dumps(rec, separators=(',', ':')) + '\n')

    summaries = []
    ok = True
    for key in chain:
        with gzip.open(out / 'loaders' / f'{key}.json.gz', 'rt') as fh:
            rec = json.load(fh)
        checks = all(v for v in rec['checks'].values() if isinstance(v, bool))
        ok &= checks
        summaries.append(dict(key=key, checks_pass=checks,
                              toffolis=rec['circuit']['toffolis'],
                              qubits=rec['circuit']['qubits'], **rec['summary']))
    fam_rec = dict(schema='vqcc.loader_corpus.family/0.1', family=sha12, loaders=chain,
                   all_checks_pass=ok, manifest={},
                   loader_summaries=summaries,
                   angle_toffolis_per_pass=sum(s['toffolis'] for s in summaries),
                   status='ok' if ok else 'failed')
    (out / 'families' / f'{sha12}.json').write_text(json.dumps(fam_rec, indent=1) + '\n')
    print(f'family {sha12}: all_checks_pass={ok}  '
          f'angle_toffolis_per_pass={fam_rec["angle_toffolis_per_pass"]}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
