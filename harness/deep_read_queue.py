#!/usr/bin/env python3
"""deep_read_queue.py — rank the unread literature by CROSS-RESOURCE leverage.

WHY (user request 2026-12-17): synthesize.py --coverage ranked the unread
backlog by title keywords only. A paper whose abstract mentions "decoder" but
whose mechanism cannot touch our score (R(eps)·Q²·meanT with a fixed exact
contract) was treated as equally urgent as one that actually links to a component,
a tree, a score and an open hypothesis. That is why reads never became breaks.

This stage:
  1. loads work/recon/link_graph.json (quote-per-claim cross-resource graph);
  2. scores each abstract-closed ledger row by
       * bridges to other durable docs (accumulated evidence),
       * concrete numbers in the verdict (Elicit-style claim gate),
       * relevance to the OPEN lanes in ACTIVE_BUILD.md,
       * a VERIFIER-CONTRACT GATE: which of R / Q / meanT does the mechanism
         touch? (DeepMind AI Co-Scientist: verification is a dedicated role.)
  3. writes work/recon/deep_read_queue.md with a verbatim quote per candidate
     and the specific section to read.

Usage: python3 harness/deep_read_queue.py [--top N]
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
from collections import defaultdict

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
LG = ROOT / 'work/recon/link_graph.json'
LIT = ROOT / 'work/LIT_CACHE.md'
ACTIVE = ROOT / 'work/ACTIVE_BUILD.md'
OUT = ROOT / 'work/recon/deep_read_queue.md'

RE_NUM = re.compile(r'\b\d[\d,]*(?:\.\d+)?\s*(?:Toffoli|qubits?|T gates?|CNOT|cost|GM|%|\b)')
LANE_WORDS = {
    'DQI': ['reed', 'solomon', 'decoder', 'berlekamp', 'syndrome', 'dqi', 'gf(2', 'finite field'],
    'INV': ['invsqrt', 'sqrt', 'kickmix', 'horner', 'phase oracle'],
    'CHEM': ['loader', 'chem', 'femoco', 'givens', 'low-rank'],
    'GEN': ['synthesis', 'llm', 'agentic', 'superoptim', 'e-graph', 'flip graph'],
}
# Verifier-contract gate: score = R(eps)·Q²·meanT, with an EXACT function contract.
CONTRACT_GATE = {
    'R': ['acceptance', 'failure rate', 'error rate', 'eps', 'success probability', 'draw'],
    'Q': ['qubit reuse', 'ancilla', 'width', 'in-place', 'dirty', 'measurement-based uncompute'],
    'T': ['toffoli', 't gate', 'multiplication', 'bilinear', 'rank', 'gate count', 'swap'],
}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--top', type=int, default=15)
    args = ap.parse_args()

    graph = json.loads(LG.read_text()) if LG.exists() else {}
    bridges = defaultdict(int)
    docs_by_paper = defaultdict(set)
    for b in graph.get('bridges', []):
        e = b.get('entity', '')
        if not e.startswith('paper:'):
            continue
        pid = e[6:]
        bridges[pid] += b['n_claims']
        docs_by_paper[pid].update(b.get('docs', []))
    quotes = defaultdict(list)
    for c in graph.get('claims', []):
        for pid in c.get('entities', {}).get('paper', []):
            if len(quotes[pid]) < 3:
                quotes[pid].append(c)

    active = ACTIVE.read_text() if ACTIVE.exists() else ''
    rows = [l for l in LIT.read_text().splitlines() if re.match(r'^\| \d+ \|', l)]
    cand = []
    deep = 0
    for line in rows:
        p = [x.strip() for x in line.split('|')]
        if len(p) < 6:
            continue
        rid, pid, title, verdict = p[1], p[2], p[3], (p[5] if len(p) > 5 else p[4])
        # Verdict may spill into later cells; scan all trailing cells for closure.
        v = ' '.join(x.strip('* ') for x in p[5:]).upper()
        # Anti-rediscovery: any SUBSTANTIVE verdict (>20 chars) is CLOSED — the
        # paper was triaged to a number/verdict. The true un-read backlog is a
        # BARE "ABS"/"same" verdict with no linked technique card/lit note.
        if len(v) > 20 or v.startswith(('DEAD', 'OUT-OF-SCOPE', 'NEGATIVE', 'KILLED')):
            deep += 1
            continue
        linked_notes = [d for d in docs_by_paper.get(pid, ())
                        if '/technique_cards/' in d or '/lit_' in d]
        if linked_notes:
            deep += 1
            continue
        legs = [k for k, w in LANE_WORDS.items() if any(x in title.lower() for x in w)]
        if not legs:
            continue
        # Elicit-style claim gate: numbers in the verdict + verbatim quotes.
        nnums = len(RE_NUM.findall(verdict))
        nq = len(quotes.get(pid, []))
        # AI Co-Scientist-style verification: which part of R·Q²·T can it touch?
        t = (title + ' ' + verdict).lower()
        gate = [mode for mode, words in CONTRACT_GATE.items()
                if any(w in t for w in words)]
        score = 3 * bridges.get(pid, 0) + 2 * len(docs_by_paper.get(pid, ())) \
            + 2 * nnums + 3 * nq + 5 * len(gate)
        cand.append((score, rid, pid, legs, title, verdict[:130], gate,
                     nq, bridges.get(pid, 0)))

    cand.sort(key=lambda x: -x[0])
    lines = [f'# DEEP-READ QUEUE — ranked by cross-resource leverage '
             f'(regenerated from link_graph.json)', '',
             f'- ledger rows {len(rows)}; already deep-read {deep}; '
             f'on-lane abstract-closed {len(cand)}',
             '- score = 3·bridges + 2·linked-docs + 2·numbers + 3·quotes + 5·contract-gates', '',
             '## Top candidates (read the named section; quote every number)', '']
    for score, rid, pid, legs, title, verdict, gate, nq, nb in cand[:args.top]:
        lines.append(f'- **{rid} {pid}** score {score} [{",".join(legs)}] '
                     f'contract={gate or "NONE — likely OUT-OF-SCOPE"} '
                     f'bridges={nb} quotes={nq}')
        lines.append(f'  - title: {title[:120]}')
        lines.append(f'  - verdict (verbatim): {verdict}')
        qs = quotes.get(pid, [])
        qs = sorted(qs, key=lambda c: (c['source'].endswith('LIT_CACHE.md'), c['source']))[:1]
        for c in qs:
            lines.append(f'  - quoted claim at {c["source"]}:{c["line"]}: "{c["quote"][:180]}"')
        lines.append('')
    lines += ['## Verification rule (dedicated role)', '',
              'A paper with contract=NONE cannot change our score and must be '
              'closed OUT-OF-SCOPE without a download. A paper with contract=T/Q/R '
              'must yield a number AND a verbatim quote in a technique card before '
              'closing. Section targets: §Results / §Resource estimates / §Method.', '']
    OUT.write_text('\n'.join(lines) + '\n')
    print(f'[deep_read_queue] {len(cand)} ranked, {deep} already deep-read -> {OUT}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
