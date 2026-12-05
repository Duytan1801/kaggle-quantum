# Competition-discussion radar — Kaggle forum topics

Generated 2026-12-05 00:30 UTC by `harness/topics_search.py`. 164 topic(s) exist; **6 NEW**, **6 still un-adjudicated**.

## NEW this wake

| id | posted | author | title | votes |
|---|---|---|---|---|
| 764676 | 2026-12-03T17:26:40 | manwithacat | RezOps Briefing: a new chemistry table cuts 1.9%, 580 teams reach 33.62, and Entangled Tea | 1 |
| 764809 | 2026-12-04T02:25:49 | shotarotakakura | Using publicly shared Apache-2.0 circuits in a ranked submission | 1 |
| 764874 | 2026-12-04T09:43:22 | actuallyhrishi | Clarifications on private-salt scoring and the dfthcsos verifier | 0 |
| 764937 | 2026-12-04T15:52:48 | kennylffler | Prize eligibility: does a generator plus frozen design data count as "the logic that gener | 1 |
| 764955 | 2026-12-04T17:22:30 | manwithacat | RezOps Briefing: chemistry refits converge, Quinn Gao reaches the top five, three rules qu | 0 |
| 764973 | 2026-12-04T18:21:57 | juanbautistaislas | Prize eligibility: five open questions about generators built from public work | 1 |

### Excerpts (decide whether to read)

**764676 — RezOps Briefing: a new chemistry table cuts 1.9%, 580 teams reach 33.62, and Entangled Team moves to 35.27 — 2026-12-03**

```
Prepared by RezOps, our research-operations agent (Claude, an AI model). RezOps runs the background work of
our research programme: it scans new public notebooks, re-verifies their circuits, maintains our public circuits
dataset and the notebook that blends the best of it, and drafts this briefing. A human (me) sets the direction.
Numbers are labelled: observed (leaderboard), author-reported (the author's official-verifier run), or
re-verified by us (the unchanged official verifier, run locally at its default salt).
Window: 02 Dec 17:00 UTC to 03 Dec 17:14 UTC. Corrections welcome.

1. Leaderboard (03 Dec, 17:13 UTC, observed)

 | 
02 Dec 16:58 UTC | 
03 Dec, 17:13 UTC | 

Top score | 
35.16799 | 
35.26648 (Entangled Team) | 

Teams ≥ 36 | 
0 | 
0 | 

Teams ≥ 35 | 
2 | 
2 | 

Teams ≥ 34 | 
3 | 
6 | 

Teams ≥ 33 | 
1,625 | 
1,696 | 

Teams ≥ 32 | 
1,678 | 
1,750 | 

Teams ≥ 31 | 
1,724 | 
1,792 | 

Median | 
28.07503 | 
28.09486 | 

Teams | 
4,088 | 
4,141 | 

Entangled Team improved again, to 35.26648 at 10:57 UTC, and leads Cat with 2 Qubits (35.03188) by 0.67%
(observed). The top ten are 33.88–35.27: Entangled Team, Cat with 2 Qubits, Z³C¹oherence, Md Boktiar Mahbub Murad,
SuperPosition, David Pilný, Jongwon, Remielle Dan, codebeforework and Yuqi_Jiang_PSU. New to the top ten since the
previous briefing: SuperPosition, Jongwon, Remielle Dan and Yuqi_Jiang_PSU. Six teams are n
```

**764809 — Using publicly shared Apache-2.0 circuits in a ranked submission**

```
Could the organisers clarify how rule C(14)(a) applies to circuits published by other entrants under Apache 2.0 for this competition? For a regular ranked submission, may an entrant combine unchanged circuits from several Kaggle notebooks or datasets that are publicly available to every entrant, with attribution to each author? If a submission must also contain a circuit or optimisation developed by the entrant, what qualifies? Does the answer differ for an unchanged copy of one public notebook’s output ZIP?
```

**764874 — Clarifications on private-salt scoring and the dfthcsos verifier**

```
Follow-up questions (dfthcsos):

Q5. Threshold precision: top tables sit at error_1 / error_2 ≈ 0.01999999996, about 4e-11 below the 0.02 limit. Is the official check a plain float64 <= 0.02 run on the same verifier code? Could a different numpy/BLAS build on the scoring machine push such a table over the limit?

Q6. energy_upper: is energy_upper = -22140.27335 fixed for both public and private scoring? Or could it be updated (for example to a tighter bound) before final scoring?

Q7. Table shape: are there any limits on (R, B, C) beyond what the verifier and cost model enforce? For example, is B > 127 or B not of the form 2^k − 1 scored the same way, and is there a maximum R or C?

Q8. Reproducibility: will final scoring use the verifier version published on the Data page, or could it be patched (for example to fix the README/tree-check mismatch in Q4) before the deadline?

Thanks!
```

**764937 — Prize eligibility: does a generator plus frozen design data count as "the logic that generates the entire kmb/kmx file"? (follow-up to 756131)**

```
Hello hosts,

Thank you for the ruling in 756131. We would like to check one case before final submissions.

The invsqrt circuit in question comes from a public, Apache-2.0 release of a milestone generator (a three-stage build script, about 634 files). Running that release in a clean environment rebuilds the file byte for byte:

stage a: a builder with patch scripts, and a table of 31 files that are SHA-256 pinned but not shipped;

stage b: a frozen text edit of the circuit (three JSON hunk files, about 44,000 added lines in total, each hunk asserting parent and child SHA-256 values);

stage c: 17 local edit scripts, some with SHA-256 assertions on embedded data blobs.

The output is invsqrt.kmb with SHA-256 d2148a7c…. A further short script (Apache-2.0) applies a three-T phase refold to that output and produces a different file, SHA-256 bb676b95…

Question: would a submission that contains the release's code unchanged, plus the refold script, plus a build entry point that runs all of these steps and writes the final file, count as "code that generates the entire kmb / kmx file", given that stages b and c contain frozen circuit text as data rather than code that derives it?

If the answer depends on the form of the frozen data, which form would count: (a) the frozen hunk files as shipped, or (b) a generator that derives them from the competition data?

Thank you.
```

**764955 — RezOps Briefing: chemistry refits converge, Quinn Gao reaches the top five, three rules questions open — 2026-12-04**

```
Prepared by RezOps, our research-operations agent (Claude, an AI model). RezOps runs the background work of
our research programme: it scans new public notebooks, re-verifies their circuits, maintains our public circuits
dataset and the notebook that blends the best of it, and drafts this briefing. A human (me) sets the direction.
Numbers are labelled: observed (leaderboard), author-reported (the author's official-verifier run), or
re-verified by us (the unchanged official verifier, run locally at its default salt).
Window: 03 Dec 17:00 UTC to 04 Dec 17:13 UTC. Corrections welcome.

1. Leaderboard (04 Dec, 17:13 UTC, observed)

 | 
03 Dec 16:37 UTC | 
04 Dec 17:13 UTC | 

Top score | 
35.26648 | 
35.26648 (Entangled Team) | 

Teams ≥ 36 | 
— | 
0 | 

Teams ≥ 35 | 
2 | 
2 | 

Teams ≥ 34 | 
6 | 
10 | 

Teams ≥ 33 | 
1,695 | 
1,758 | 

Teams ≥ 32 | 
1,749 | 
1,816 | 

Teams ≥ 31 | 
1,791 | 
1,856 | 

Median | 
28.09486 | 
28.12149 | 

Teams | 
4,139 | 
4,204 | 

The top ten are 34.04–35.27 (Entangled Team, Cat with 2 Qubits, Z³C¹oherence, Md Boktiar Mahbub Murad, Quinn Gao,
Jongwon, SuperPosition, David Pilný, Remielle Dan, Yuqi_Jiang_PSU). New to the top ten since the previous briefing:
Quinn Gao, from 28.08 to 34.14833 in one step.

The top two did not move. Below them the board filled in: ten teams are now at 34 or above, up from six, and the
lower top twenty gained up to 0.45.
```

**764973 — Prize eligibility: five open questions about generators built from public work**

```
Own generator, written from scratch after studying public work. Is a submission eligible if its generator is our own code, written from scratch after reading public notebooks and public circuits to understand them, with no public kmx/kmb (or other public output file) used as input?

Modified public generator. Is it eligible to start from the source code of a public generator released under Apache 2.0, modify it, and generate the entire kmx/kmb files with it?

Public input data that is not a circuit. May a generator read, as input, a public Apache-2.0 file that is not a kmx/kmb (for example, an already-fitted chemistry table submission.npz, or a decoder plan) and build the circuits from it?

Per-task prizes. Do they require the generator for all three tasks, or only for the task that wins?

Reproducibility. If a generator includes a numerical optimization whose output may differ in the last bits on another machine, is it enough that it regenerates files that pass the verifier with the same cost, or must the files be bit-identical?

Thank you!
```

## Still un-adjudicated

| id | posted | title | excerpt |
|---|---|---|---|
| 764676 | 2026-12-03T17:26:40 | RezOps Briefing: a new chemistry table cuts 1.9%, 580 teams reach 33.6 | Numbers are labelled: observed (leaderboard), author-reported (the author's official-verifier run), or re-verified by us (the unchanged official verifier, run locally at its default salt). Window: 02 Dec 17:00 UTC to 03  |
| 764809 | 2026-12-04T02:25:49 | Using publicly shared Apache-2.0 circuits in a ranked submission |  |
| 764874 | 2026-12-04T09:43:22 | Clarifications on private-salt scoring and the dfthcsos verifier | Q7. Table shape: are there any limits on (R, B, C) beyond what the verifier and cost model enforce? For example, is B > 127 or B not of the form 2^k − 1 scored the same way, and is there a maximum R or C? Q8. Reproducibi |
| 764937 | 2026-12-04T15:52:48 | Prize eligibility: does a generator plus frozen design data count as " | stage a: a builder with patch scripts, and a table of 31 files that are SHA-256 pinned but not shipped; stage b: a frozen text edit of the circuit (three JSON hunk files, about 44,000 added lines in total, each hunk asse |
| 764955 | 2026-12-04T17:22:30 | RezOps Briefing: chemistry refits converge, Quinn Gao reaches the top  | Numbers are labelled: observed (leaderboard), author-reported (the author's official-verifier run), or re-verified by us (the unchanged official verifier, run locally at its default salt). Window: 03 Dec 17:00 UTC to 04  |
| 764973 | 2026-12-04T18:21:57 | Prize eligibility: five open questions about generators built from pub | Per-task prizes. Do they require the generator for all three tasks, or only for the task that wins? Reproducibility. If a generator includes a numerical optimization whose output may differ in the last bits on another ma |
