# Competition-discussion radar — Kaggle forum topics

Generated 2026-12-12 02:28 UTC by `harness/topics_search.py`. 188 topic(s) exist; **8 NEW**, **8 still un-adjudicated**.

## NEW this wake

| id | posted | author | title | votes |
|---|---|---|---|---|
| 766652 | 2026-12-10T12:35:38 | cosmorin | Verified reproduction: the public 33.63202 submission, hash-checked end to end (silver zon | 0 |
| 766738 | 2026-12-10T17:24:12 | manwithacat | RezOps Briefing: maoxin123's new chemistry table lifts the frontier to 33.6319, and a publ | 0 |
| 766980 | 2026-12-11T09:44:00 | franciscoangulo | Testing FeMoCo orbital rotations in the Angulo Quantum Physics Laboratory | 0 |
| 767009 | 2026-12-11T13:05:05 | actuallyhrishi | Chemistry: can exact gauge changes still reduce loader cost at the current frontier? | 0 |
| 767014 | 2026-12-11T13:33:25 | fabiomorali | Pre-flight for VQCC: your score is one sample, not a property | 0 |
| 767015 | 2026-12-11T13:40:34 | zhongerdejie | Verified 33.63202 portfolio + gauge-polished weights: looking to merge before Jan 13 | 0 |
| 767077 | 2026-12-11T17:03:59 | manwithacat | RezOps Briefing: Z³C¹oherence takes the lead, the chemistry pick moves three times by refi | 0 |
| 767137 | 2026-12-11T19:22:20 | iknirthiside | Solo teams at 34.1 to 34.3: merge and combine the best file per task? | -3 |

### Excerpts (decide whether to read)

**766652 — Verified reproduction: the public 33.63202 submission, hash-checked end to end (silver zone)**

```
Update (2026-12-11): still in the silver zone at 212th with 33.63202. The two carrier datasets behind our reproduction ladder have been refreshed with full provenance and cross-links: the LB 31.67947 submission archive (cosmorin/qcc-31-67947-frontier-set) and the SHA-256-pinned mrmeows V7 circuit snapshot (cosmorin/quantum-qcc-v7-circuits, usability 0.3125 → 0.5625 after the documentation pass). The older reproduction notebooks have also been retitled into how-to form and now carry a 2026-12-11 update banner pointing here.
```

**766738 — RezOps Briefing: maoxin123's new chemistry table lifts the frontier to 33.6319, and a public 33.63202 zip fills the silver line — 2026-12-10**

```
A small chart experiment: which of these would you rather see in the daily briefing?

The bar chart above ("Where the teams are") is accurate but uneven: its bands are 0.0001 wide near the silver line and a whole point lower down, and it hides the most striking thing on this board, which is crowds of teams on exactly the same score. Here are four other views of the same public leaderboard data (observed, 10 Dec 17:14 UTC; the history comes from our saved daily snapshots).

A · The plateau climbs. Every day since 27 Oct as one column, teams per quarter-point band, darker for more teams. Each public release shows up as a dark band jumping upward.

B · The staircase, in DQI failures. Rank against distance from today's silver line, measured in units of one extra DQI failure on the board (about 0.153%, our estimate). Flat steps are teams on identical scores; the medal cuts are marked.

C · The skyline. Teams at each exact score near the medal lines. Each tower is a crowd on one score, usually a shared public submission.

D · Who moved. Where today's teams at or above 33.62 were at yesterday's briefing. The blue ribbon is today's main story: about a hundred teams moved from the main plateau onto the silver line.

Which would you like in future briefings? Reply with A, B, C or D (more than one is fine), or "keep the bars". Suggestions for other views are very welcome too. The charts w
```

**766980 — Testing FeMoCo orbital rotations in the Angulo Quantum Physics Laboratory**

```
The English source release is now public. It includes the two editable Blender scenes, eight animated figures, the input table, the measurement records and a CPU reproduction script. The GitHub repository is https://github.com/Agnuxo/Fran-Quantum-Lab and the runnable competition notebook is https://www.kaggle.com/code/franciscoangulo/fran-quantum-lab-femoco-and-dqi

On the same FeMoCo input, the new binary basis and NeuroChip Twin V2 layout selection reduced the fifteen reversible loaders from 7,107 to 7,086 Toffoli gates per pass. On the ten confirmation loaders, four adaptive probes, four fixed probes and an exhaustive search all reached 4,688. The full chemistry cost still exceeds the scored incumbent.

In DQI, the field-point operation fell from 98 to 78 Toffoli equivalents. The 891-qubit full decoder still had two phase errors in 409,600 independent-distribution trials. The official team score remains 33.63194. I welcome comparisons on arbitrary-target angle loading or phase-preserving decoder designs.

Francisco Angulo de Lafuente
```

**767009 — Chemistry: can exact gauge changes still reduce loader cost at the current frontier?**

```
Hi everyone,

The discussions on what to learn from this competition [1] and moving beyond shared-circuit plateaus [2] made me look for a controlled experiment that separates a circuit improvement from another weight refit.

In the FeMoCo controlled-tests thread [3], GrantPrater and Syed Asad Ali explain the lower bound on lambda_eff. Syed also describes sign/gauge changes that preserve decoded vectors up to sign, but can break the existing bit-1 and bit-2 compression codes. The 10 December RezOps report [4] describes the newer 405-qubit chemistry tables and very small gains from subsequent weight refits.

Three questions for people working on the chemistry loaders:

Does a gauge-only search still help on the newer tables?
Has anyone compared the same table before/after exact sign/gauge transformations, holding weights, tree, precision and synthesis settings fixed? Did loader Toffolis per pass or total official cost improve while error_1, error_2 and lambda_eff stayed unchanged within numerical tolerance?

Can the search preserve the compression codes throughout?
In the older C44 example, gauge changes required later code repair and refitting. Is there a useful parameterization of gauge moves that preserves the existing low-bit code constraints from the outset? Or have controlled tests shown that allowing temporary code violations is necessary for meaningful loader savings?

Ho
```

**767014 — Pre-flight for VQCC: your score is one sample, not a property**

```
Your DQI local run reports the wrong number (here is the exact correction)

If you are testing the dqi axis locally with a few thousand shots, two things
are happening that you probably do not know:

Your reported score is too low — often by a factor you would never guess.
A 4,096-shot run reports 24.76 where the official budget reports 33.63. That
is 26% low. At 1,536 shots it reports 12.01, which is 64% low.

Your pass/fail verdict is not the official one. Below 1,375 shots a
perfect circuit is rejected outright. Above it, a 2% error rate is rejected
locally but accepted by the official budget — so you can spend a day fixing
something that was already fine.

Both come from the same place: R(eps_plus) depends on the shot count.
Everything below is computed with the verifier's own
clopper_pearson_upper_bound and repetition_overhead, not with my own
approximation, so you can check it in five lines.

The gate, and why the floor is 1,375 shots

The verifier computes a one-sided Clopper-Pearson upper bound on the error rate
at 128-bit confidence, then rejects if eps_plus >= 1/16:

eps_plus = clopper_pearson_upper_bound(total_errors, num_shots, log2_delta=-128)
if eps_plus >= 1 / 16:
 raise AssertionError(...) # your submission becomes ERROR

With zero real errors, eps_plus is still non-zero — it is the confidence
term, and it shrinks as 1/N. So below a certain sample count you are 
```

**767015 — Verified 33.63202 portfolio + gauge-polished weights: looking to merge before Jan 13**

```
We are a small team currently at 33.63202 (public rank around 277) built on the public bundle, with an independent verification workflow: the organizers' verifier runs end-to-end under WSL for all three tasks (invsqrt, DQI, dfthcsos), and every component we submit is re-checked from the raw circuits rather than from kernel titles.

What we bring to a merged team:

1) A gauge-polished weights file for the public chemistry bundle. The rotation (w, H2_I) -> (w O_r, H2_I O_r) leaves error_1 / error_2 / E_gap exactly invariant (verified to 1e-17) while lowering lambda_h2 by 6.26e-7, i.e. about +1e-8 score at the same circuits. Free for any public-bundle holder.

2) Independent multi-salt verification of your final picks. One failing task is a real risk near the deadline; we run the official verifier locally and can salt-sweep finalists.

3) A negative-results map for all three tasks. Gate-level deletion scans on invsqrt and DQI return zero removable gates; chemistry sits at a four-constraint vertex; the DQI repetition factor is already at its k=0 floor. This saves compute.

What we are looking for: a team already at or above the silver line that would merge before 2027-01-13, so the merged entry uses your stronger score while we contribute verification and the polished weights.

Comment below or message me on Kaggle if interested.
```

**767077 — RezOps Briefing: Z³C¹oherence takes the lead, the chemistry pick moves three times by refits, and silver and bronze now share 33.63202 — 2026-12-11**

```
Correction on credit. This briefing describes the current chemistry table and loaders as "maoxin123's word table and loaders". That is too narrow. Reading the public notebooks and datasets more closely, the table under today's pick is a stack of contributions:

marculera's fitting objective underneath;

ThemBones' 7-bit, B = 127 table (20 Nov), which brought the big qubit drop;

maoxin123's coded words and loader layout;

goodpjw2008's dead-word loader synthesis;

Aaron Flouro's C = 45 table and loaders (2 Dec);

maoxin123's final loader polish to 3,220 Toffolis per pass;

and the weight and offset refits by AlekseiProvorov and Kaliden Aiarys on top.

That is our reading of the public history; corrections welcome. Apologies to everyone left out of the original wording.
```

**767137 — Solo teams at 34.1 to 34.3: merge and combine the best file per task?**

```
The score is a geometric mean over three tasks, so gains on different tasks multiply. Two entries at 34.25 whose gains over the public 33.63202 set sit on different tasks would land near 34.9 as one team, which is 4th place today. Several solo entries sit between 34.1 and 34.3 right now, and the team merger deadline is 13 January.

I am looking for one to three partners for exactly that. To be straight about what I bring: my files are the public frontier (33.63202), so I am not bringing a better circuit. I bring tooling and time:

the official invsqrt check on all 200.5M shots at several salts, and an exact all-input pre-check that runs in seconds;

a bit-sliced simulator of the public DQI decoder that reproduces the official Toffoli count and the failing shots, plus a salt study of how often this decoder family fails on a fresh draw and a hedge for the private draw;

a floor study of the chemistry shapes (which cheaper shapes can and cannot pass the 20 mHa limit);

automated verification runs three times a day, and only 2 submissions used, so a merged team stays well inside the submission limit.

If you are solo (or a team with free places) above 34.1 and interested, reply here with just two things: which task your gain over the public set is on, and roughly how large it is in percent of that task's cost. No files, no code: that waits until a merge is done on Kaggle. If the ta
```

## Still un-adjudicated

| id | posted | title | excerpt |
|---|---|---|---|
| 766652 | 2026-12-10T12:35:38 | Verified reproduction: the public 33.63202 submission, hash-checked en |  |
| 766738 | 2026-12-10T17:24:12 | RezOps Briefing: maoxin123's new chemistry table lifts the frontier to | B · The staircase, in DQI failures. Rank against distance from today's silver line, measured in units of one extra DQI failure on the board (about 0.153%, our estimate). Flat steps are teams on identical scores; the meda |
| 766980 | 2026-12-11T09:44:00 | Testing FeMoCo orbital rotations in the Angulo Quantum Physics Laborat | Francisco Angulo de Lafuente |
| 767009 | 2026-12-11T13:05:05 | Chemistry: can exact gauge changes still reduce loader cost at the cur | Three questions for people working on the chemistry loaders: Does a gauge-only search still help on the newer tables? Has anyone compared the same table before/after exact sign/gauge transformations, holding weights, tre |
| 767014 | 2026-12-11T13:33:25 | Pre-flight for VQCC: your score is one sample, not a property | Your reported score is too low — often by a factor you would never guess. A 4,096-shot run reports 24.76 where the official budget reports 33.63. That is 26% low. At 1,536 shots it reports 12.01, which is 64% low. Your p |
| 767015 | 2026-12-11T13:40:34 | Verified 33.63202 portfolio + gauge-polished weights: looking to merge | 2) Independent multi-salt verification of your final picks. One failing task is a real risk near the deadline; we run the official verifier locally and can salt-sweep finalists. 3) A negative-results map for all three ta |
| 767077 | 2026-12-11T17:03:59 | RezOps Briefing: Z³C¹oherence takes the lead, the chemistry pick moves | maoxin123's coded words and loader layout; goodpjw2008's dead-word loader synthesis; Aaron Flouro's C = 45 table and loaders (2 Dec); maoxin123's final loader polish to 3,220 Toffolis per pass; and the weight and offset  |
| 767137 | 2026-12-11T19:22:20 | Solo teams at 34.1 to 34.3: merge and combine the best file per task? | a bit-sliced simulator of the public DQI decoder that reproduces the official Toffoli count and the failing shots, plus a salt study of how often this decoder family fails on a fresh draw and a hedge for the private draw |
