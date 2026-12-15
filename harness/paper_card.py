#!/usr/bin/env python3
"""paper_card.py — summarize a paper into a TECHNIQUE CARD (methods/results/limits).

Usage:
  ~/.local/share/uv/tools/arxiv-mcp-server/bin/python harness/paper_card.py <arxiv_id> [leg]

Writes work/recon/technique_cards/<id>.md with the structure the synthesis stage
needs: Mechanism (the math), Key numbers, Results, Limits, Applicability to our
legs, Cross-links, Transfer proposal. Auto-fills what can be extracted
mechanically (abstract, outline, numeric hits per section); the wake agent fills
the insight fields (marked `TODO(agent)`) — those are the parts that require
actually reading the math.

This stage exists because the ledger had 129 rows of which 67 were closed on
the abstract alone and ZERO cross-paper synthesis artifacts existed.
"""
from __future__ import annotations

import asyncio
import json
import pathlib
import re
import sys

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
CARDS = ROOT / 'work/recon/technique_cards'

LEG_HINTS = {
    'invsqrt': ['invsqrt', 'inverse square', '1/sqrt', 'sqrt(x)', 'kickmix', 'horner'],
    'dqi': ['reed-solomon', 'berlekamp', 'syndrome', 'decoder', 'dqI', 'lattice', 'logarithmic'],
    'chemistry': ['loader', 'chemistry', 'femoco', 'angle', 'hamiltonian', 'preparation'],
    'generator': ['generator', 'synthesis', 'compilation', 'transpile'],
}


def texts(res):
    return '\n'.join(getattr(x, 'text', str(x)) for x in res)


async def main(arxiv_id: str, leg: str | None) -> int:
    from arxiv_mcp_server.tools import (handle_download, handle_get_abstract,
                                        handle_get_paper_outline,
                                        handle_read_paper_section)

    meta = texts(await handle_get_abstract({'paper_id': arxiv_id}))
    try:
        jd = json.loads(meta)
        title = jd.get('title', '')
        abstract = jd.get('abstract', '')
        published = (jd.get('published') or '')[:10]
        authors = ', '.join(jd.get('authors', [])[:4])
    except Exception:
        title, abstract, published, authors = meta[:400], meta, '', ''

    await handle_download({'paper_id': arxiv_id})
    outline = texts(await handle_get_paper_outline({'paper_id': arxiv_id}))
    try:
        sections = json.loads(outline).get('sections', [])
    except Exception:
        sections = []

    # numeric density per section: pick the sections that actually carry the math
    scored = []
    for s in sections[:20]:
        body = texts(await handle_read_paper_section({'paper_id': arxiv_id, 'section_id': s['id']}))
        try:
            content = json.loads(body).get('section', {}).get('content', '')
        except Exception:
            content = body
        nums = len(re.findall(r'\b\d{2,}\b|\b\d+\.\d+\b|\d+\s*%', content))
        big = len(re.findall(r'Toffoli|qubit|gate|cost|score|salt|verif|error', content, re.I))
        scored.append((nums + big, s['id'], s['title'], len(content), content))
    scored.sort(reverse=True)

    CARDS.mkdir(parents=True, exist_ok=True)
    out = CARDS / f'{arxiv_id}.md'
    if not leg:
        low = (title + ' ' + abstract).lower()
        leg = next((k for k, hints in LEG_HINTS.items() if any(h.lower() in low for h in hints)), 'all')

    parts = [f"""---
id: {arxiv_id}
title: "{title}"
author: {authors}
published: {published}
read_depth: abstract + outline + top-{min(4, len(scored))} sections by numeric density
status: TODO(agent) — fill Mechanism/Limits/Applicability from the section excerpts below
legs: [{leg}]
---

# Technique card — {arxiv_id}

## Abstract
{abstract}

## Top sections by numeric density
"""]
    for score, sid, stitle, ln, content in scored[:4]:
        parts.append(f"### §{sid} {stitle} (score {score}, {ln} chars)\n```\n{content[:2600]}\n```\n")

    parts.append(f"""## Mechanism TODO(agent)
(one paragraph: what the paper actually DOES, in our vocabulary — move set, surrogate,
fitness, verifier gate)

## Key numbers TODO(agent)
(table: setting | ref | theirs | delta — with Q / Toffoli / cost)

## Results TODO(agent)
(table or bullets with the paper's measured end-states)

## Limits TODO(agent)
(what it does NOT solve; preconditions; scale caveats)

## Applicability to our legs
- invsqrt (36 q / ~60,112 T): ...
- chemistry (405 q / 244,110,464 floor): ...
- DQI (900 q / 305.0e9, blocker Q<=865 / T<=317k): ...

## Cross-links TODO(agent)
(paper ids / campaign rows this bridges with — e.g. row 35 LLM-discovery, row 16
tensor-ANF NO-GO, our window-rewrite move set, the salt model rows 107/109)

## Transfer proposal TODO(agent)
(one original candidate: the combined mechanism, the pre-registered success
criterion, and the cheapest discriminating test)
""")
    out.write_text('\n'.join(parts))
    print(f'wrote {out} (leg={leg}); fill the TODO(agent) fields, then run harness/synthesize.py')
    return 0


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    sys.exit(asyncio.run(main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)))
