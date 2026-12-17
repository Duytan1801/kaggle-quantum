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

    # 1-4. Current operational state, from the maintained JSON record.
    cur_path = ROOT / 'work/recon/current_state.json'
    if cur_path.exists():
        c = json.loads(cur_path.read_text())
        out += ['## Best banked score (maintained record)', '',
                f"- **{c['banked_best']}** banked (refs {', '.join(str(r) for r in c['banked_refs'])}); "
                f"hidden-exact best {c['hidden_exact_best']}.",
                '- best trees: ' + '; '.join(c['best_trees']) + '.',
                f"- rank {c['rank']}/{c['teams']}; leader {c['leader']}; #4 {c['top4']}; "
                f"gap **+{c['gap_to_top4']} GM**.",
                '- best members: ' + '; '.join(f'{k}={v}' for k, v in c['best_members'].items()) + '.',
                f"- as of {c['as_of_utc']}.", '']
        out += ['## Closed lanes (do not re-run)', '']
        out += ['- ' + x + '.' for x in c['closed_lanes']]
        out += ['', '## Next actions', '']
        out += ['- ' + x + '.' for x in c['next_actions']]
        out += ['- reset queue (next 00:00 UTC): ' + ' -> '.join(c['reset_queue_dec18']) + '.', '']
    else:
        out += ['## Current state', '- work/recon/current_state.json missing — read CALIBRATION.md tail.', '']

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
