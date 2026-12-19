# Dream-RSI replay digest

- generated: 2026-12-19T06:54:49+00:00
- source: /home/bandoc/Downloads/opencode/work/evo/evo.sqlite3 (read-only), 2609.14858v2 Eq. (1)
- worlds: 3 | max nodes/world: 300 | lambda: 0.1 | rho sweep: [0.0, 0.25, 0.5, 0.75, 1.0]
- note: leg scores are costs -> quality=(worst-cost)/(worst-best) clipped [0,1]

## Ranked candidate policies (V = mean replay score, higher better)

| rank | order | bias | W | stop | V | vs deployed |
|---|---|---|---|---|---|---|
| 1 | source_first | 0.0 | 2 | 3 | +0.933309 | +0.025794 |
| 2 | diverse | 0.0 | 2 | 10 | +0.932667 | +0.025152 |
| 3 | source_first | 0.0 | 2 | 10 | +0.907514 | +0.000000 |
| 4 | source_first | 0.5 | 2 | 10 | +0.907514 | +0.000000 |
| 5 | source_first | 1.0 | 2 | 10 | +0.907514 | +0.000000 |
| 6 | source_first | 0.0 | 4 | 10 | +0.891059 | -0.016455 |
| 7 | best_first | 0.0 | 2 | 10 | +0.890000 | -0.017514 |
| 8 | recorded | 0.0 | 2 | 10 | +0.890000 | -0.017514 |
| 9 | source_first | 0.0 | 1 | 10 | +0.873343 | -0.034172 |
| 10 | source_first | 0.0 | 2 | 0 | +0.601667 | -0.305848 |

deployed: {"batch": 2, "branch_bias": 0.0, "order": "source_first", "stagnation": 10, "version": 0} V=+0.907514
selected: {"batch": 2, "branch_bias": 0.0, "order": "source_first", "stagnation": 3, "version": 0} V=+0.933309
world fingerprint(s): c52e58175650, 042e2fccf14d, 92ad886192b0

**APPLIED** -> /home/bandoc/Downloads/opencode/work/evo/replay_policy.json (version 1)
