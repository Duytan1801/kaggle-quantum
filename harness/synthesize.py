#!/usr/bin/env python3
"""synthesize.py — CROSS-PAPER TECHNIQUE SYNTHESIS (the missing harness stage).

WHY (diagnosis 2026-12-15): the literature loop was find -> triage -> close.
129 ledger rows: 67 closed on the abstract alone, 36 DEAD, 29 OUT-OF-SCOPE,
0 mechanism cards, 0 cross-paper bridges, 0 generated candidates. The doctrine
("synthesis is the prerequisite for creating new knowledge") was never implemented.

This stage makes aggregation MECHANICAL:
  1. reads every technique card in work/recon/technique_cards/*.md
  2. reads the campaign's OPEN LANES from work/ACTIVE_BUILD.md headings
  3. emits research questions per lane (from cards' Limits + the lane blocker)
  4. generates pairwise bridges (card x card, card x lane) ranked by
     shared-leg x complementary-win-class x novelty
  5. writes work/recon/synthesis_queue.md; with --apply appends NEW
     pre-registered hypotheses (H-SYN-*, dedup by id) to work/RESEARCH_STATE.md

A bridge is a LEAD, not a result. It becomes a hypothesis only with a
pre-registered test and a built artifact. This file never edits trees/receipts.
"""
from __future__ import annotations

import argparse
import datetime as dt
import pathlib
import re

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
CARDS = ROOT / 'work/recon/technique_cards'
QUEUE = ROOT / 'work/recon/synthesis_queue.md'
STATE = ROOT / 'work/RESEARCH_STATE.md'

# Complementary win-classes (from 2612.20052's hybrid finding: LLM semantics x
# search feasibility; surrogate x move set; fitness x verifier gate).
COMPLEMENTARY = [
    ('surrogate', 'move set'), ('surrogate', 'search'), ('surrogate', 'tabu'),
    ('exact model', 'plan'), ('fixed-point', 'WIDTHS'), ('LLM', 'repair'),
    ('LLM', 'search'), ('set-bit', 'refit'), ('parity', 'window'),
    ('linear code', 'window'), ('census', 'ticket'),
]

STANDING_BLOCKERS = [
    ('in-place RS decoder Q<=865 / T<=317k', 'DQI', 1.66,
     'the only gap-spanning lever; no public construction (LIT_CACHE 33-115)'),
    ('salt-robust cheap DQI (byte-distinct daily tickets)', 'DQI', 0.0016,
     'board draw lottery; de246c 3/3 board-proven, private variants 0/3'),
    ('chemistry / invsqrt micro-refits below display resolution', 'CHEM/INV', 0.00002,
     'hidden exact score matters only inside tie blocks'),
    ('GF(2) bilinear-rank reduction of the chemistry loader product set (H57)', 'chemistry', 0.0002,
     'the saturated chemistry floor 244,110,464 is a decomposition, not a physics, limit'),
]


def parse_card(path: pathlib.Path) -> dict:
    text = path.read_text()
    m = re.match(r'^---\n(.*?)\n---\n(.*)$', text, re.S)
    meta, body = {}, (m.group(2) if m else text)
    if m:
        for line in m.group(1).splitlines():
            if ':' in line:
                k, v = line.split(':', 1)
                meta[k.strip()] = v.strip()
    legs = [x.strip() for x in str(meta.get('legs', '')).strip('[]').split(',') if x.strip()]
    limits = ''
    mm = re.search(r'## Limits.*?(?=\n## |\Z)', body, re.S)
    if mm:
        limits = mm.group(0)
    return {'id': meta.get('id', path.stem), 'title': meta.get('title', ''),
            'legs': legs, 'status': meta.get('status', ''), 'body': body,
            'limits': limits, 'path': str(path)}


def has(text: str, *words: str) -> bool:
    t = text.lower()
    return all(w.lower() in t for w in words)


def open_lanes(active_text: str):
    lanes = []
    for name, leg, gap, note in STANDING_BLOCKERS:
        lanes.append((name, leg, gap, note))
    for line in active_text.splitlines():
        mm = re.match(r'^#+\s*(.*33\.6\d{3}.*)$', line)
        if mm:
            lanes.append((mm.group(1).strip(), 'ALL', 0.001, 'active build lane'))
    return lanes


def coverage() -> str:
    """Deep-read coverage: which ledger papers were closed without a deep read?
    ABS-first verdicts that are keyword-on-lane form the DEEP-READ BACKLOG (ranked)."""
    lit = ROOT / 'work/LIT_CACHE.md'
    s = lit.read_text()
    rows = [l for l in s.splitlines() if re.match(r'^\| \d+ \|', l)]
    LANES = {
        'DQI': ['reed', 'solomon', 'decoder', 'berlekamp', 'syndrome', 'dqi', 'lattice',
                'gf(2', 'finite field', 'qldpc', 'window', 'parity'],
        'INV': ['invsqrt', 'sqrt', 'kickmix', 'horner'],
        'CHEM': ['loader', 'chem', 'femoco', 'preparation'],
        'GEN': ['synthesis', 'llm', 'agentic', 'superoptim', 'e-graph', 'search'],
    }
    backlog = []
    deep = 0
    for l in rows:
        p = [x.strip() for x in l.split('|')]
        if len(p) < 6:
            continue
        rid, ref, title, verdict = p[1], p[2], p[3], p[4]
        v = verdict.upper()
        is_deep = v.startswith(('READ', 'DEEP', 'MEASURED', 'OFFICIAL')) or '§' in verdict
        if is_deep:
            deep += 1
            continue
        t = title.lower()
        legs = [k for k, h in LANES.items() if any(h2 in t for h2 in h)]
        if legs and 'WATCH' not in v.split()[0]:
            backlog.append((rid, ref, legs, title[:90], verdict[:70]))
    cov = f"{deep}/{len(rows)} deep-read ({100*deep//max(1,len(rows))}%)"
    lines = ['# DEEP-READ COVERAGE', '',
             f'- ledger rows: {len(rows)}; deep-read: {cov}',
             f'- abstract-closed on-lane backlog: {len(backlog)} (ranked below)', '']
    for rid, ref, legs, title, verdict in backlog[:20]:
        lines.append(f'- {rid} [{",".join(legs)}] {ref} — {title} | {verdict}')
    lines.append('')
    lines.append('Rule: an ABS verdict is allowed only if the paper fails the mechanical '
                 'lane bar (no decoder/RS/GF(2^m)/Toffoli/LLM-search signal in the title). '
                 'Otherwise it needs a technique card (harness/paper_card.py) before closing.')
    (ROOT / 'work/recon/deep_read_backlog.md').write_text('\n'.join(lines) + '\n')
    return f'coverage {cov}; backlog {len(backlog)} -> work/recon/deep_read_backlog.md'


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true',
                    help='append new H-SYN hypotheses to RESEARCH_STATE.md')
    ap.add_argument('--coverage', action='store_true',
                    help='report deep-read coverage and the abstract-closed backlog')
    args = ap.parse_args()

    if args.coverage:
        print(coverage())
        return 0

    cards = [parse_card(p) for p in sorted(CARDS.glob('*.md'))]
    active = (ROOT / 'work/ACTIVE_BUILD.md').read_text() if (ROOT / 'work/ACTIVE_BUILD.md').exists() else ''
    lanes = open_lanes(active)

    out = ['# SYNTHESIS QUEUE — research questions + cross-paper bridges',
           '',
           f'Generated {dt.datetime.now(dt.timezone.utc):%Y-%m-%d %H:%M} UTC from '
           f'{len(cards)} technique cards. A bridge is a LEAD, not a result.', '']

    # 1. Research questions per lane, formulated from the cards' Limits sections.
    out.append('## Research questions (from literature Limits + lane blockers)')
    rq_n = 0
    for name, leg, gap, note in lanes:
        leg_l = leg.lower()
        rel = [c for c in cards if leg_l in [x.lower() for x in c['legs']] or leg == 'ALL']
        out.append(f'- **LANE {leg}: {name}** ({note})')
        for c in rel:
            lim = re.sub(r'\s+', ' ', c['limits'])[:220]
            if lim:
                out.append(f'  - RQ from {c["id"]}: given its limit — "{lim}…" — what is the '
                           f'cheapest artifact that tests whether the mechanism transfers to this lane?')
                rq_n += 1
    out.append('')

    # 2. Pairwise bridges ranked by complementary win-classes + lever landing.
    out.append('## Bridges (card x card, card x lane)')
    bridges = []
    for i, a in enumerate(cards):
        for b in cards[i + 1:]:
            shared = set(a['legs']) & set(b['legs'])
            if not shared:
                continue
            comp = [(x, y) for x, y in COMPLEMENTARY
                    if has(a['body'], x) and has(b['body'], y)]
            comp += [(x, y) for x, y in COMPLEMENTARY
                     if has(b['body'], x) and has(a['body'], y)]
            if not comp:
                continue
            score = 3 * len(shared) + 2 * len(comp)
            bridges.append((score, a, b, shared, comp))
    bridges.sort(key=lambda t: -t[0])
    for score, a, b, shared, comp in bridges[:12]:
        out.append(f"- **{a['id']} × {b['id']}** (legs {sorted(shared)}, score {score}): "
                   f"complementary {comp}. A: {a['title'][:70]}. B: {b['title'][:70]}")
    out.append('')

    # 3. Card x lane landing spots with pre-registered criteria.
    out.append('## Card x lane landings (pre-registered on --apply)')
    hyps = []
    for name, leg, gap, note in lanes:
        leg_l = leg.lower()
        for c in cards:
            if leg_l not in [x.lower() for x in c['legs']] and leg != 'ALL':
                continue
            hid = f"H-SYN-{c['id'][:8]}-{abs(hash((c['id'], name))) % 9999:04d}"
            out.append(f"- **{hid}** [{gap} GM] {c['id']} → {name}")
            out.append(f"  - Success: a BUILT artifact that passes the local official verifier "
                       f"and beats the lane's current best (banked 33.63512 for DQI tickets).")
            out.append(f"  - Kill: 500 proposals yield no model-passing candidate, or the "
                       f"surrogate diverges >5% from the official verifier on 20 known circuits.")
            hyps.append((hid, c['id'], name, gap))
    out.append('')

    QUEUE.write_text('\n'.join(out) + '\n')
    print(f"synthesis: {len(cards)} cards, {rq_n} research questions, "
          f"{len(bridges)} bridges, {len(hyps)} landings -> {QUEUE}")

    if args.apply and hyps:
        state = STATE.read_text()
        new = [h for h in hyps if h[0] not in state]
        if not new:
            print('no new hypotheses to apply')
            return 0
        stamp = dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%d %H:%M UTC')
        block = [f"\n### SYNTHESIS {stamp} — pre-registered cross-paper hypotheses\n"]
        for hid, cid, name, gap in new:
            block.append(f"- **{hid}** [{gap} GM] bridge {cid} → '{name}'. "
                         "Success = built artifact passing the local official verifier, beating "
                         "the lane best; kill = no model-passing candidate in 500 proposals. "
                         "See work/recon/synthesis_queue.md.")
        with STATE.open('a') as f:
            f.write('\n'.join(block) + '\n')
        print(f"applied {len(new)} hypotheses -> {STATE}")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
