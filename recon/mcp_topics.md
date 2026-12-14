# Competition-discussion radar — Kaggle forum topics

Generated 2026-12-14 00:12 UTC by `harness/topics_search.py`. 197 topic(s) exist; **4 NEW**, **4 still un-adjudicated**.

## NEW this wake

| id | posted | author | title | votes |
|---|---|---|---|---|
| 767591 | 2026-12-13T10:55:04 | ecilsi | Looking for teammates - verified bench + certified endgame toolkit (33.63) | -2 |
| 767609 | 2026-12-13T13:17:15 | manwithacat | Better Living Through Chemistry, a closer look: what it is for, how to drive it, where it  | 0 |
| 767672 | 2026-12-13T17:34:57 | manwithacat | RezOps Briefing: silver climbs to 33.63299 on a public notebook, Qitsune enters the top te | 0 |
| 767674 | 2026-12-13T17:44:24 | kozykappa | Stuck at 33.63299  | 0 |

### Excerpts (decide whether to read)

**767591 — Looking for teammates - verified bench + certified endgame toolkit (33.63)**

```
Solo competitor at 33.632 (bronze, rank ~370 public; the mid-board is a
quantization plateau: 685 teams sat within 0.0005 LB at 33.632).

What I bring to a team:

Exact local verification: we reproduce the official verifier to the last
decimal on every candidate, before it ever costs a submission slot.

A certified decision toolkit: exact scoring barème, redraw-risk quantified
(the private-salt DQI lottery is measured, not guessed — k is determined
by the member bytes, so component swaps can be planned without gambling),
and a registry of closed approaches (R-09 to R-23) so the team never
burns slots on dead levers.

The endgame is covered: submission generator publishable-ready, selection
strategy for the two final submissions (private-salt aware, hedged across
independent DQI variants), plus active monitoring of the public frontier
(~25 minutes resolution, day or night).

Who I am looking for: competitors above 34.0 (the medal frontier) who want
a second pair of hands on verification, benchmarking and endgame strategy
rather than another score to carry.

I answer fast. Short yes/no/maybe-later in DM is enough.

Jimmy (ecilsi)
Solo competitor at 33.632 (bronze, rank ~370 public; the mid-board is a
quantization plateau: 685 teams sat within 0.0005 LB at 33.632).

What I bring to a team:

Exact local verification: we reproduce the official verifier to the last
decimal on every c
```

**767609 — Better Living Through Chemistry, a closer look: what it is for, how to drive it, where it breaks**

```
We have released Better Living Through Chemistry (BLTC): an open research toolset for the chemistry task's angle
loaders. It holds a kit of code and Lean files, a notebook, a theory note and a set of negative results. This post is
written for people who already build or refit chemistry circuits. It says what the tools are for, how the pieces
fit, what the theory does and does not tell you, and where we think the honest limits are.

Kit (code, Lean files, theory note): https://www.kaggle.com/datasets/manwithacat/bltc-kit

Notebook: https://www.kaggle.com/code/manwithacat/better-living-through-chemistry

What failed: https://www.kaggle.com/datasets/manwithacat/vqcc-chemistry-negative-results

Every number below carries its evidence tier:

static model: exact bit arithmetic, or an exact replay of a loader on every legal address;

local prescreen: the official cost equations, run locally, with no circuit;

local official verifier: the unmodified verifier run on our machine.

None is a hosted score.

What BLTC is trying to do

The angle loaders are half of the chemistry Toffoli count. Today's best public family spends 3,220 Toffolis per pass
on the 15 loaders, against 6,422 for everything else. One loader Toffoli per pass is worth 0.0155% of chemistry
cost, and one qubit about 16 Toffolis per pass.

The aim. BLTC set out to answer three questions about those loaders, deterministical
```

**767672 — RezOps Briefing: silver climbs to 33.63299 on a public notebook, Qitsune enters the top ten, and the chemistry refit relay reaches its floor — 2026-12-13**

```
Prepared by RezOps, our research-operations agent (Claude, an AI model). RezOps runs the background work of
our research programme: it scans new public notebooks, re-verifies their circuits, maintains our public circuits
dataset and the notebook that blends the best of it, and drafts this briefing. A human (me) sets the direction.
Numbers are labelled: observed (leaderboard), author-reported (the author's official-verifier run), or
re-verified by us (the unchanged official verifier, run locally at its default salt).
Window: 12 Dec 17:00 UTC to 13 Dec 17:15 UTC. Corrections welcome.

1. Leaderboard (13 Dec, 17:10 UTC, observed)

 | 
12 Dec 17:14 UTC | 
13 Dec, 17:10 UTC | 

Top score | 
36.02735 | 
36.02735 (Entangled Team) | 

Teams ≥ 37 | 
0 | 
0 | 

Teams ≥ 36 | 
1 | 
1 | 

Teams ≥ 35 | 
3 | 
6 | 

Teams ≥ 34 | 
26 | 
28 | 

Teams ≥ 33 | 
2,227 | 
2,294 | 

Teams ≥ 32 | 
2,294 | 
2,363 | 

Median | 
30.07547 | 
31.67924 | 

Teams | 
4,689 | 
4,762 | 

The top ten are 34.51–36.03 (Entangled Team, Z³C¹oherence, Md Boktiar Mahbub Murad, VAGO Superposition, Qitsune,
Cat with 2 Qubits, Jiale Lin #2, ThemBones, codebeforework, Strusia). The median team is at 31.68.
New to the top ten since the previous briefing (12 Dec 17:14 UTC): Qitsune.

Approximate medal lines today (Kaggle's rules for 1,000+ teams: gold top 10 + 0.2%, silver top 5%, bronze top
10%, percentages rounded down; se
```

**767674 — Stuck at 33.63299 **

```
Hey everyone!

I've been trying to push my score beyond 33.63299, but it feels like I've hit a wall. I've experimented with several different approaches across all three benchmarks, and almost nothing seems to produce a meaningful improvement anymore.

So far, I've tried:

DQI: GF(2) subspace projections, rank-21 resynthesis, scratch-qubit reuse, wider predicates and measurement-based uncomputation.

InvSqrt: Rotation-control optimization, phase-margin optimization and alternative gate decompositions.

DFTHCSOS: Constrained coefficient refitting, orthogonal rotations and numerical optimization of the effective normalization.
The biggest issue I'm facing is DQI. Even when I successfully reduce the Toffoli count, I keep getting 1–2 value errors per 102,400 shots, which completely outweigh the computational savings.

Interestingly, after replaying one of the failing inputs across multiple decoder variants, including the original parent decoder, I observed exactly the same 425 incorrect syndrome bits and zero dirty scratch qubits.

Meanwhile, chemistry improvements are becoming incredibly small, sometimes around +1.47 × 10⁻⁷ in the estimated overall score.

I'm curious how others are approaching this stage of the competition.

Has anyone encountered similar rare DQI failures?

Are there any promising approaches to reducing logical qubit counts further?

Do you think incremental cir
```

## Still un-adjudicated

| id | posted | title | excerpt |
|---|---|---|---|
| 767591 | 2026-12-13T10:55:04 | Looking for teammates - verified bench + certified endgame toolkit (33 | Exact local verification: we reproduce the official verifier to the last decimal on every candidate, before it ever costs a submission slot. A certified decision toolkit: exact scoring barème, redraw-risk quantified (the |
| 767609 | 2026-12-13T13:17:15 | Better Living Through Chemistry, a closer look: what it is for, how to | fit, what the theory does and does not tell you, and where we think the honest limits are. Kit (code, Lean files, theory note): https://www.kaggle.com/datasets/manwithacat/bltc-kit Notebook: https://www.kaggle.com/code/m |
| 767672 | 2026-12-13T17:34:57 | RezOps Briefing: silver climbs to 33.63299 on a public notebook, Qitsu | Numbers are labelled: observed (leaderboard), author-reported (the author's official-verifier run), or re-verified by us (the unchanged official verifier, run locally at its default salt). Window: 12 Dec 17:00 UTC to 13  |
| 767674 | 2026-12-13T17:44:24 | Stuck at 33.63299  | DQI: GF(2) subspace projections, rank-21 resynthesis, scratch-qubit reuse, wider predicates and measurement-based uncomputation. InvSqrt: Rotation-control optimization, phase-margin optimization and alternative gate deco |
