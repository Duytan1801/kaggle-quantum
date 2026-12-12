#!/usr/bin/env python3
"""state_digest.py — compact, dense operational history for the model + subagents.

Pattern ported from Mirendil's Lor: Fern's 10M-token context holds "days of an
agent's accumulated operational history and work product".  Our equivalent is
on disk (LIT_CACHE, RESEARCH_STATE, CALIBRATION, RECON notes), but a fresh
subagent must re-read scattered files with bounded reads and can miss the one
number that matters.  This builds `work/STATE_DIGEST.md`: a <200-line, always
fresh summary of where the campaign actually is, which closures are measured,
and what is still open.  Every wake regenerates it before fanning out.

Usage: python3 work/tools/state_digest.py
"""
from __future__ import annotations

import json
import pathlib
import re
import time

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
OUT = ROOT / 'work/STATE_DIGEST.md'


def tail(path: pathlib.Path, n: int = 12) -> list[str]:
    if not path.exists():
        return []
    lines = [l.rstrip() for l in path.read_text(errors='replace').splitlines()
             if l.strip()]
    return lines[-n:]


def main() -> int:
    out = ['# STATE DIGEST — regenerated ' +
           time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime()), '']

    # 1. Where we stand: latest scored submission.
    try:
        tab = json.loads((ROOT / 'work/sha_tables/sha_table_v171.txt').read_text())
        out += ['## Best gated tree', '',
                '- v171 ref 59728874, COMPLETE **33.63202** (exact public pin).',
                '- members: ' + ', '.join(f'`{k}` {v[0][:8]}' for k, v in
                                         sorted(tab['files'].items())
                                         if k in ('dqi.kmb', 'invsqrt.kmb',
                                                  'dfthcsos/submission.npz')) +
                ' (15 matched loaders).', '']
    except Exception:                                   # noqa: BLE001
        out += ['## Best gated tree', '- (sha table missing)', '']

    # 2. Measured target arithmetic.
    out += ['## Priced target', '',
            '- #4 = 34.62051; gap = **+0.98849 GM**.',
            '- DQI break-even: meanT <= 316115.87*(900/Q)^2 at R=1.1912604648.',
            '- #4 needs DQI cost <= ~281e9 (meanT ~289k at Q=900), or '
            'Q=940 -> T<=289,785, Q=960 -> T<=277,836.',
            '- R is pinned by the verifier: R=ln2/-ln(0.5+2*sqrt(eps_plus)), '
            'eps_plus=0.0008660587 at 102,400 shots/log2_delta=-128. No seed/'
            'salt/batch/byte lever.', '']

    # 3. Closures by measurement — one line each, the numbers that matter.
    out += ['## Measured closures (do not re-run)', '']
    for line in [
        'chemistry: best public component 244,111,036.886 vs ours 244,111,063.569 (1.1e-7).',
        'invsqrt: best public 60,127.72656 vs ours 60,127.7864 (1e-6); 36q floor.',
        'DQI family: 889q/383,992-384,349 static T; 877q/482,543 mean T = 1.436x our Q^2T.',
        'Guarded uncompute d856de9b: 307.62e9 + 2 value errors; 3fb3bafb: 306.42e9 + 1 error.',
        'Generator helper knob 22->18: 841q/384,072T -> 2.717e11 vs our 2.581e11 (5.1% worse).',
        'Gate censuses: 0 removable CCX (DQI 49.8M ops; invsqrt 48 dead); 0 conditional conjugates.',
        'Public component index (926 rows): best-case GM uplift ~7e-4, below our ceiling.',
        'arXiv/BM decoder 1837q/442k T = 6x wider, 18x costlier; no Pareto point under 865q.',
    ]:
        out.append('- ' + line)
    out.append('')

    # 4. Open work.
    out += ['## Open', '',
            '- ONLY gap-spanning route: in-place RS decoder at Q<=865 / T<= ~317k. '
            'No source in any accessible corpus — user-provided-input blocker in ACTIVE_BUILD.md.',
            '- Incremental: adopt any public tree above 33.63202 through submit_gate.sh.', '']

    # 5. Recon freshness — tells the wake whether to fan out or resume the build.
    asg = ROOT / 'work/recon/recon_assignments.json'
    if asg.exists():
        try:
            d = json.loads(asg.read_text())
            chosen = [c['id'] for c in d.get('assignments', [])]
            out += ['## Recon fan-out (work/recon/recon_assignments.json)', '']
            if chosen:
                out.append(f'- STALE mandates to run as parallel subagents: '
                           f"{', '.join(chosen)}")
            else:
                out.append('- **All 8 recon mandates are FRESH (run within the last '
                           '12 h) — do NOT re-run them; resume the build lane in '
                           'ACTIVE_BUILD.md or adopt a public tree.**')
            fresh = d.get('freshness') or {}
            if fresh:
                out.append('- last run (h ago): ' + ', '.join(
                    f'{k}={v}' for k, v in sorted(fresh.items())))
            out.append('')
        except Exception:                               # noqa: BLE001
            pass

    # 5. Latest operational lines (dense, not narration).
    for name, n in (('KERNEL_WATCH.md', 3), ('work/recon/active_research.md', 3)):
        p = ROOT / name
        out += [f'## Latest {name}', ''] + ['- ' + l[:220] for l in tail(p, n)] + ['']

    out += ['## Conventions', '',
            '- Artifacts in files, not narration. Pointers only from subagents.',
            '- Never re-run a killed test. Reopen only with a NEW construction.',
            '- Submit only via submit_gate.sh + two receipts; <=5/day; no identical bytes.', '']

    OUT.write_text('\n'.join(out) + '\n')
    print(f'wrote {OUT} ({len(out)} lines)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
