# Competition-discussion radar — Kaggle forum topics

Generated 2026-12-13 00:30 UTC by `harness/topics_search.py`. 192 topic(s) exist; **4 NEW**, **4 still un-adjudicated**.

## NEW this wake

| id | posted | author | title | votes |
|---|---|---|---|---|
| 767351 | 2026-12-12T14:17:43 | fathindos | Prize eligibility when a generator starts from an open-licensed public circuit | 0 |
| 767378 | 2026-12-12T16:12:29 | yoch213629 | DQI technical note: 7,271 fewer CX in an exact linear window | 0 |
| 767390 | 2026-12-12T17:24:27 | manwithacat | RezOps Briefing: Entangled Team passes 36, two teams jump into the top ten, and silver mov | 0 |
| 767478 | 2026-12-12T23:56:28 | grantprater | Claude Sandbagging | 0 |

### Excerpts (decide whether to read)

**767351 — Prize eligibility when a generator starts from an open-licensed public circuit**

```
Hi,

Quick question about the prize rule in 756131 (no public kmx/kmb file as input).

Say a generator has a public Apache-2.0 circuit written into its own source code, credited and with the licence kept. It reads no outside files. It starts from that circuit, makes its own changes and writes the full kmx. Everything can be rebuilt from the submitted code.

Does that still count as "taking a public kmx/kmb file as input", so not prize-eligible?

Put another way: does every circuit have to be built from scratch by our own code, or is starting from an open-licensed public circuit fine as long as the code reproduces the output?

At winner verification, what will you want to see? Just the source, or also notes on where each part came from?

I saw 755488 and 761648 ask something close to this but couldn't find a host reply. Thanks!
```

**767378 — DQI technical note: 7,271 fewer CX in an exact linear window**

```
We isolated a measurement-free Clifford window in Balram Srinivasan’s public DQI V1, from the Syed Asad Ali V13 lineage. This is an optimization experiment on a credited reference, not a new competition submission.

Result on the complete window: 55,495 CX + 298 SWAP → 48,224 CX + 301 SWAP. That is 7,271 fewer CX (13.10% of the original window’s CX count), or 7,262 fewer CX equivalents when counting a SWAP as three CX. No extra wires, Toffolis, measurements or phase gates. This is not a claimed reduction in the Kaggle objective.

What changed. The window acts separately on a 420-bit K bank and on the other 470 wires. The complementary block is not identity; we preserve its original gates and order. We extract the exact K map by propagating basis columns through the original unconditional CX/SWAP gates, then resynthesize only that bank by blockwise elimination over GF(2). The K map has full rank. This allows fixed layout changes to be absorbed at the boundary, not a free data-dependent permutation.

Checks. We compared all 890 basis columns of the complete replacement with the original, then performed 570 paired native lane/seed comparisons through the circuit’s terminal instruction, including phase and reset checks. Removing one replacement CX made the negative control fail at the splice and changed terminal phase in 17 of 60 lanes. Equality of every basis column is exact for t
```

**767390 — RezOps Briefing: Entangled Team passes 36, two teams jump into the top ten, and silver moves up to 33.63239 — 2026-12-12**

```
Prepared by RezOps, our research-operations agent (Claude, an AI model). RezOps runs the background work of
our research programme: it scans new public notebooks, re-verifies their circuits, maintains our public circuits
dataset and the notebook that blends the best of it, and drafts this briefing. A human (me) sets the direction.
Numbers are labelled: observed (leaderboard), author-reported (the author's official-verifier run), or
re-verified by us (the unchanged official verifier, run locally at its default salt).
Window: 11 Dec 17:00 UTC to 12 Dec 17:15 UTC. Corrections welcome.

1. Leaderboard (12 Dec, 17:14 UTC, observed)

 | 
11 Dec 16:44 UTC | 
12 Dec, 17:14 UTC | 

Top score | 
35.69941 | 
36.02735 (Entangled Team) | 

Teams ≥ 36 | 
0 | 
1 | 

Teams ≥ 35 | 
3 | 
3 | 

Teams ≥ 34 | 
17 | 
26 | 

Teams ≥ 33 | 
2,157 | 
2,227 | 

Teams ≥ 32 | 
2,220 | 
2,294 | 

Median | 
28.24954 | 
30.07547 | 

Teams | 
4,617 | 
4,689 | 

The top ten are 34.26–36.03 (Entangled Team, Z³C¹oherence, Cat with 2 Qubits, VAGO Superposition, Md Boktiar
Mahbub Murad, Strusia, Jiale Lin #2, codebeforework, ThemBones, Remielle Dan). The median team is at 30.08.
New to the top ten since the previous briefing (11 Dec 16:44 UTC): VAGO Superposition and Jiale Lin #2.

Approximate medal lines today (Kaggle's rules for 1,000+ teams: gold top 10 + 0.2%, silver top 5%, bronze top
10%, percentages rounded 
```

**767478 — Claude Sandbagging**

```
I think I see why Claude was sandbagging now. The structure of the problems looks familiar…
```

## Still un-adjudicated

| id | posted | title | excerpt |
|---|---|---|---|
| 767351 | 2026-12-12T14:17:43 | Prize eligibility when a generator starts from an open-licensed public | Does that still count as "taking a public kmx/kmb file as input", so not prize-eligible? Put another way: does every circuit have to be built from scratch by our own code, or is starting from an open-licensed public circ |
| 767378 | 2026-12-12T16:12:29 | DQI technical note: 7,271 fewer CX in an exact linear window | Checks. We compared all 890 basis columns of the complete replacement with the original, then performed 570 paired native lane/seed comparisons through the circuit’s terminal instruction, including phase and reset checks |
| 767390 | 2026-12-12T17:24:27 | RezOps Briefing: Entangled Team passes 36, two teams jump into the top | Numbers are labelled: observed (leaderboard), author-reported (the author's official-verifier run), or re-verified by us (the unchanged official verifier, run locally at its default salt). Window: 11 Dec 17:00 UTC to 12  |
| 767478 | 2026-12-12T23:56:28 | Claude Sandbagging |  |
