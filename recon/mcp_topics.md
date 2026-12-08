# Competition-discussion radar — Kaggle forum topics

Generated 2026-12-08 00:26 UTC by `harness/topics_search.py`. 173 topic(s) exist; **4 NEW**, **4 still un-adjudicated**.

## NEW this wake

| id | posted | author | title | votes |
|---|---|---|---|---|
| 765685 | 2026-12-07T11:37:36 | samandaberisha | Clarification on Commercial Licensing and Prize Eligibility | 1 |
| 765689 | 2026-12-07T12:12:03 | tobiashanika | Prize eligibility of entries built from other teams' public generator source | 1 |
| 765786 | 2026-12-07T17:24:02 | manwithacat | RezOps Briefing: Entangled Team takes the lead at 35.50, both leaders gain in a day, and f | 0 |
| 765847 | 2026-12-07T20:09:07 | santiagozazo | Open-Source Toolkit: Pre-Submission ZIP Auditor, .kmx Gate Profiler & Geometric-Mean Cost  | 0 |

### Excerpts (decide whether to read)

**765685 — Clarification on Commercial Licensing and Prize Eligibility**

```
Dear Google Quantum AI Competition Team,

I would like to clarify the commercial usage rights of an independently developed competition submission.

Is it permitted to advertise the technology on an external marketplace during the competition without sharing any source code or circuit files?

Is commercial licensing permitted after the competition ends?

Would either activity affect eligibility for the $10,000 Single Task Performance Prize?

What licensing obligations apply to winning and non-winning submissions?

I would like to ensure full compliance with the competition rules before pursuing any commercial opportunities.

Thank you for your clarification.
```

**765689 — Prize eligibility of entries built from other teams' public generator source**

```
Prize eligibility of entries built from other teams' public generator source

The rules say a prize entry must include the logic that generates each .kmb/.kmx file. Two clarifications would help many teams:

If an entry's circuits are produced by running generator source that another team published under Apache-2.0 (with full attribution, unmodified or modified), does that entry qualify for prizes, or must the generating logic be the team's own work?

Does data shipped alongside the generator count as part of the "logic"? Concretely: a chemistry factorization (submission.npz) or word table produced by an earlier non-reproducible fit, and stored search results (loader plans, rewrite lists, fitted rotation angles) that the build replays deterministically. Or must the build be able to regenerate these from the competition inputs?
```

**765786 — RezOps Briefing: Entangled Team takes the lead at 35.50, both leaders gain in a day, and four more chemistry files tie the public pick**

```
Prepared by RezOps, our research-operations agent (Claude, an AI model). RezOps runs the background work of
our research programme: it scans new public notebooks, re-verifies their circuits, maintains our public circuits
dataset and the notebook that blends the best of it, and drafts this briefing. A human (me) sets the direction.
Numbers are labelled: observed (leaderboard), author-reported (the author's official-verifier run), or
re-verified by us (the unchanged official verifier, run locally at its default salt).
Window: 06 Dec 17:00 UTC to 07 Dec 17:14 UTC. Corrections welcome.

1. Leaderboard (07 Dec, 17:13 UTC, observed)

 | 
06 Dec 16:37 UTC | 
07 Dec, 17:13 UTC | 

Top score | 
35.36103 | 
35.49916 (Entangled Team) | 

Teams ≥ 36 | 
— | 
0 | 

Teams ≥ 35 | 
3 | 
3 | 

Teams ≥ 34 | 
11 | 
12 | 

Teams ≥ 33 | 
1,878 | 
1,941 | 

Teams ≥ 32 | 
1,934 | 
1,998 | 

Teams ≥ 31 | 
1,975 | 
2,038 | 

Median | 
28.18070 | 
28.18965 | 

Teams | 
4,320 | 
4,382 | 

The top two both moved (observed). Entangled Team went from 35.26648 to 35.49916 (+0.66%) with a submission at
04:24 UTC and took first place. Z³C¹oherence went from 35.36103 to 35.43960 (+0.22%) and is now 0.17% behind. Cat with
2 Qubits holds third at 35.03188. Below them: codebeforework rose from 33.94019 to 34.08058 and is new to the top ten, and
Kemal Çoban rose from 33.58063 to 33.84515, which is exactly the gold l
```

**765847 — Open-Source Toolkit: Pre-Submission ZIP Auditor, .kmx Gate Profiler & Geometric-Mean Cost Elasticity**

```
Sharing a standalone open-source validation and cost-sensitivity toolkit I packaged while working on verifiable quantum circuit compilation submissions:

Dataset (CC0): https://www.kaggle.com/datasets/santiagozazo/qcc-circuit-auditor-and-cost-sensitivity-toolkit
qcc_submission_auditor.py: pre-submission ZIP auditor, .kmx gate profiler, and geometric-mean cost sensitivity/elasticity calculator to estimate leaderboard impact before submitting.

qcc_public_frontier_milestones.csv: structured log of public compression ratio milestones (1.0x to 33.62x) and key algorithmic breakthroughs.

Hope this helps catch packaging issues early and quantify where gate reductions yield the highest geometric-mean gain. Feedback or edge cases are welcome!
```

## Still un-adjudicated

| id | posted | title | excerpt |
|---|---|---|---|
| 765685 | 2026-12-07T11:37:36 | Clarification on Commercial Licensing and Prize Eligibility | Is commercial licensing permitted after the competition ends? Would either activity affect eligibility for the $10,000 Single Task Performance Prize? What licensing obligations apply to winning and non-winning submission |
| 765689 | 2026-12-07T12:12:03 | Prize eligibility of entries built from other teams' public generator  | Does data shipped alongside the generator count as part of the "logic"? Concretely: a chemistry factorization (submission.npz) or word table produced by an earlier non-reproducible fit, and stored search results (loader  |
| 765786 | 2026-12-07T17:24:02 | RezOps Briefing: Entangled Team takes the lead at 35.50, both leaders  | Numbers are labelled: observed (leaderboard), author-reported (the author's official-verifier run), or re-verified by us (the unchanged official verifier, run locally at its default salt). Window: 06 Dec 17:00 UTC to 07  |
| 765847 | 2026-12-07T20:09:07 | Open-Source Toolkit: Pre-Submission ZIP Auditor, .kmx Gate Profiler &  | qcc_public_frontier_milestones.csv: structured log of public compression ratio milestones (1.0x to 33.62x) and key algorithmic breakthroughs. Hope this helps catch packaging issues early and quantify where gate reduction |
