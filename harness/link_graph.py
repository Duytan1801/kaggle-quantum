#!/usr/bin/env python3
"""link_graph.py — CROSS-RESOURCE LINK GRAPH + QUOTE-PER-CLAIM GATE.

WHY (user request 2026-12-17): the harness FINDS papers (mcp_search.py) and
closes them in LIT_CACHE.md, but never LINKS a paper's claim to the component
tree, the official score, the hypothesis and the calibration entry it affects.
Result: 135 of 148 ledger rows closed on the abstract alone; reads do not
accumulate into knowledge.

Pattern imported from other harnesses (researched 2026-12-17):
  * Elicit — every extracted claim ships with a VERBATIM quote + citation;
  * DeepMind AI Co-Scientist — a dedicated VERIFICATION role scores claims
    against the target; generation is cheap, verification is the bottleneck;
  * GPT Researcher — planner -> parallel per-source extraction -> publisher.

This stage extracts, from every durable source, (claim number, verbatim quote,
source path, line), links documents that share an entity (paper id, component
sha12, submission ref, tree id, leg), and writes:
  work/recon/link_graph.json   machine-readable graph
  work/recon/link_graph.md     readable cross-resource index + unlinked claims

Usage: python3 harness/link_graph.py
"""
from __future__ import annotations

import json
import pathlib
import re
from collections import defaultdict

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')

SOURCES = {
    'ledger': ROOT / 'work/LIT_CACHE.md',
    'calibration': ROOT / 'work/CALIBRATION.md',
    'state': ROOT / 'work/RESEARCH_STATE.md',
    'active': ROOT / 'work/ACTIVE_BUILD.md',
    'goals': ROOT / 'work/GOALS.md',
    'adopted': ROOT / 'work/harvest/ADOPTED.tsv',
}
CARD_DIR = ROOT / 'work/recon/technique_cards'
NOTES_DIR = ROOT / 'work/recon'

# Entity regexes. Deliberately strict: a false link is worse than a missing one.
RE_PAPER = re.compile(r'\b(?:\d{4}\.\d{4,5}|doi:10\.[^\s|]+)\b')
RE_SHA12 = re.compile(r'\b[0-9a-f]{12,16}\b')
RE_REF = re.compile(r'\b(?:59\d{6}|60\d{6})\b')
RE_TREE = re.compile(r'\bv\d{3}\b')
RE_HYP = re.compile(r'\bH(?:-SYN)?[-– ]?\d{2,3}[A-Za-z]?\b')
# Numbers with thousands separators or 5+ decimals — the campaign's evidence units.
RE_NUM = re.compile(r'\b\d{1,3}(?:,\d{3})+(?:\.\d+)?\b|\b\d+\.\d{4,}\b')
LEGS = ('invsqrt', 'dqi', 'dfthcsos', 'chemistr', 'rs decoder')


def sentence_with(line: str, span: tuple[int, int]) -> str:
    a, b = span
    # take the whole table cell / clause containing the number, bounded to 220 chars
    lo = max(0, a - 110)
    hi = min(len(line), b + 110)
    return line[lo:hi].strip()


def extract(path: pathlib.Path, kind: str) -> list[dict]:
    if not path.exists():
        return []
    claims: list[dict] = []
    for lineno, raw in enumerate(path.read_text(errors='replace').splitlines(), 1):
        if not raw.strip():
            continue
        entities = {
            'paper': sorted(set(RE_PAPER.findall(raw))),
            'sha12': sorted(set(RE_SHA12.findall(raw))),
            'ref': sorted(set(RE_REF.findall(raw))),
            'tree': sorted(set(RE_TREE.findall(raw))),
            'hyp': sorted(set(RE_HYP.findall(raw))),
            'leg': [x for x in LEGS if x in raw.lower()],
        }
        if not any(entities[k] for k in ('paper', 'sha12', 'ref', 'tree', 'hyp')):
            continue
        for m in RE_NUM.finditer(raw):
            claims.append({
                'kind': kind, 'source': str(path.relative_to(ROOT)),
                'line': lineno, 'number': m.group(0),
                'quote': sentence_with(raw, m.span()),
                'entities': entities,
            })
    return claims


def main() -> int:
    all_claims: list[dict] = []
    for kind, path in SOURCES.items():
        all_claims += extract(path, kind)
    for path in sorted(CARD_DIR.glob('*.md')):
        all_claims += extract(path, 'card')
    for path in sorted(NOTES_DIR.glob('lit_*.md')):
        all_claims += extract(path, 'note')

    # Link documents by shared entity; keep the strongest (most-connected) bridges.
    by_entity: dict[str, set[tuple[str, int]]] = defaultdict(set)
    for c in all_claims:
        key = (c['source'], c['line'])
        for group in ('paper', 'sha12', 'ref', 'tree', 'hyp'):
            for e in c['entities'][group]:
                by_entity[f'{group}:{e}'].add(key)
    bridges = [
        {'entity': e, 'n_claims': len(keys), 'n_docs': len({k[0] for k in keys}),
         'docs': sorted({k[0] for k in keys})}
        for e, keys in by_entity.items() if len({k[0] for k in keys}) >= 2
    ]
    bridges.sort(key=lambda b: (-b['n_docs'], -b['n_claims'], b['entity']))

    graph = {'n_claims': len(all_claims), 'n_entities': len(by_entity),
             'bridges': bridges[:200], 'claims': all_claims}
    (NOTES_DIR / 'link_graph.json').write_text(json.dumps(graph, indent=1))

    lines = [f'# Cross-resource link graph — {len(all_claims)} quoted claims, '
             f'{len(by_entity)} entities, {len(bridges)} shared bridges', '',
             '## Top bridges (paper ↔ component ↔ tree ↔ score ↔ hypothesis)', '']
    for b in bridges[:40]:
        lines.append(f"- **{b['entity']}** — {b['n_claims']} claims across "
                     f"{b['n_docs']} docs: {', '.join(b['docs'][:6])}")
    lines += ['', '## Unlinked claims (candidates for manual linking)', '']
    linked_keys = set()
    for b in bridges:
        linked_keys |= set(b.get('docs', []))
    kinds = defaultdict(int)
    for c in all_claims:
        if c['source'] not in linked_keys:
            kinds[c['source']] += 1
    for src, n in sorted(kinds.items(), key=lambda x: -x[1])[:20]:
        lines.append(f'- {src}: {n} unlinked quoted claims')
    (NOTES_DIR / 'link_graph.md').write_text('\n'.join(lines) + '\n')
    print(f'[link_graph] {len(all_claims)} claims, {len(by_entity)} entities, '
          f'{len(bridges)} bridges -> work/recon/link_graph.{{json,md}}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
