#!/usr/bin/env python3
"""watch_seed.py — idempotently register BREAKTHROUGH-oriented arXiv watches.

WHY (diagnosis 2026-12-15): the wake's "mandatory MCP sensor" checked 0 topics —
`arxiv.list_watches` returned watch_count: 0 — so `mcp_alerts.md` was empty every
wake. The 26 queries in mcp_queries.json are all phrased in the competition's
saturated vocabulary (loader/DQI/invsqrt/chemistry); a new mechanism that solves
the blocker in different terms ("ancilla-free decoding", "mid-circuit feedback",
"reversible superoptimization") would never reach the agent.

This registers watches OUTSIDE that vocabulary and self-heals an empty watch
store. Call from mcp_pulse.py before run_alerts(); safe to run every wake —
handle_watch_topic updates an existing topic instead of duplicating it.
"""
from __future__ import annotations

import asyncio

# (topic, categories, max_results) — query syntax is arXiv search_papers syntax.
WATCHES = [
    (
        '("in-place" OR "ancilla-free" OR "dirty ancilla") AND '
        '(decoder OR decoding OR syndrome) AND ("GF(2" OR "finite field" OR quantum)',
        ['quant-ph', 'cs.ET'], 10,
    ),
    (
        '("early measurement" OR "mid-circuit measurement" OR "qubit reuse" OR '
        '"measurement-based uncompute") AND (Toffoli OR "gate count") AND quantum',
        ['quant-ph'], 10,
    ),
    (
        '("finite field" OR "GF(2^m)") AND (multiplication OR inversion OR squaring) '
        'AND (quantum OR reversible) AND (Toffoli OR CNOT)',
        ['quant-ph', 'cs.ET'], 10,
    ),
    (
        '(superoptimization OR "e-graph" OR "program synthesis" OR "automatic '
        'differentiation") AND ("reversible circuit" OR "quantum circuit")',
        ['quant-ph', 'cs.ET', 'cs.PL'], 10,
    ),
    (
        '("Berlekamp-Massey" OR "Reed-Solomon" OR BCH OR "error locator") AND '
        '(quantum OR reversible) AND (gate OR Toffoli OR qubit)',
        ['quant-ph', 'cs.ET'], 10,
    ),
]


async def seed() -> str:
    from arxiv_mcp_server.tools import handle_list_watches, handle_watch_topic

    def text(res):
        return '\n'.join(getattr(x, 'text', str(x)) for x in res)

    before = text(await handle_list_watches({}))
    added = []
    for topic, categories, n in WATCHES:
        res = await handle_watch_topic({
            'topic': topic,
            'categories': categories,
            'max_results': n,
        })
        added.append(f"- {topic[:110]}… -> {text(res)[:100]}")
    after = text(await handle_list_watches({}))
    return ('watch_seed: registered/updated %d breakthrough watches\n' % len(WATCHES)
            + '\n'.join(added) + '\n(before: ' + before[:160].replace('\n', ' ')
            + ' | after: ' + after[:160].replace('\n', ' ') + ')\n')


if __name__ == '__main__':
    print(asyncio.run(seed()))
