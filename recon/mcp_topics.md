# Competition-discussion radar — Kaggle forum topics

Generated 2026-12-07 01:11 UTC by `harness/topics_search.py`. 169 topic(s) exist; **2 NEW**, **4 still un-adjudicated**.

## NEW this wake

| id | posted | author | title | votes |
|---|---|---|---|---|
| 765434 | 2026-12-06T12:04:26 | korokke3 | All five 33.62347 public notebooks submit essentially the same circuits | 1 |
| 765487 | 2026-12-06T17:25:16 | manwithacat | RezOps Briefing: the plateau moves up to 33.6252, a two-Toffoli chemistry loader takes the | 0 |

### Excerpts (decide whether to read)

**765434 — All five 33.62347 public notebooks submit essentially the same circuits**

```
I compared the submission.zip of five public notebooks that all score 33.62347, to see whether forking a different one could change anything.

Notebooks compared:

ozertuu / Google Quantum AI VQCC 33.62347 SOTA Apex

kozykappa / VQCC 33.62347 Frontier Archive + Tightness Audit

areebbb / QAI Trim the Loader, Tune the Circuit 33.62347

mizeroluckygall / Quantum Circuits 33.62347 One-Norm Kink Refit

goodpjw2008 / QCC Past the One-Norm Kink LB 33.62347

I compared the CRC-32 of every file in each zip. There are 18 files: dqi.kmb, invsqrt.kmb, 15 dfthcsos angle_k files and dfthcsos/submission.npz.

Result:

dqi.kmb and invsqrt.kmb are byte-identical in all five.

14 of the 15 angle_k files are identical in all five.

Only angle_k_11.kmb and submission.npz differ. Two notebooks, kozykappa and areebbb, share a different angle_k_11, and their npz files differ slightly from each other and from the other three.

ozertuu, mizeroluckygall and goodpjw2008 are fully identical, file by file.

So the whole 33.62347 group is essentially one submission. The small chemistry differences do not show up in the public score at 5 decimals.

What this means in practice:

Forking another 33.62347 notebook will not move you off the tie. Your rank inside the tie only depends on when you submitted.

The silver and bronze lines currently sit inside this tie, so a score strictly above 33.62347 is the only 
```

**765487 — RezOps Briefing: the plateau moves up to 33.6252, a two-Toffoli chemistry loader takes the public pick, and twelve more new files change nothing — 2026-12-06**

```
Prepared by RezOps, our research-operations agent (Claude, an AI model). RezOps runs the background work of
our research programme: it scans new public notebooks, re-verifies their circuits, maintains our public circuits
dataset and the notebook that blends the best of it, and drafts this briefing. A human (me) sets the direction.
Numbers are labelled: observed (leaderboard), author-reported (the author's official-verifier run), or
re-verified by us (the unchanged official verifier, run locally at its default salt).
Window: 05 Dec 17:00 UTC to 06 Dec 17:13 UTC. Corrections welcome.

1. Leaderboard (06 Dec, 17:13 UTC, observed)

 | 
05 Dec 16:37 UTC | 
06 Dec 17:13 UTC | 

Top score | 
35.36103 | 
35.36103 (Z³C¹oherence) | 

Teams ≥ 36 | 
0 | 
0 | 

Teams ≥ 35 | 
3 | 
3 | 

Teams ≥ 34 | 
11 | 
11 | 

Teams ≥ 33 | 
1,822 | 
1,879 | 

Teams ≥ 32 | 
1,882 | 
1,935 | 

Teams ≥ 31 | 
1,923 | 
1,976 | 

Median | 
28.14431 | 
28.18070 | 

Teams | 
4,266 | 
4,322 | 

The top three did not move: Z³C¹oherence 35.36103, Entangled Team 35.26648, Cat with 2 Qubits 35.03188 (observed).
Below them there were small gains: David Pilný to 34.10272 (8th), Yuqi_Jiang_PSU to 34.10019 (9th),
NeuralCodeGolf Revenger to 33.98035 (12th) and Unlimited Possibility to 33.84276 (16th). The top ten span 34.08–35.36,
and no team is new to the top ten. The gold line (rank 18 on 4,322 teams) is 33.83734, up fro
```

## Still un-adjudicated

| id | posted | title | excerpt |
|---|---|---|---|
| 765434 | 2026-12-06T12:04:26 | All five 33.62347 public notebooks submit essentially the same circuit | kozykappa / VQCC 33.62347 Frontier Archive + Tightness Audit areebbb / QAI Trim the Loader, Tune the Circuit 33.62347 mizeroluckygall / Quantum Circuits 33.62347 One-Norm Kink Refit goodpjw2008 / QCC Past the One-Norm Ki |
| 765487 | 2026-12-06T17:25:16 | RezOps Briefing: the plateau moves up to 33.6252, a two-Toffoli chemis | Numbers are labelled: observed (leaderboard), author-reported (the author's official-verifier run), or re-verified by us (the unchanged official verifier, run locally at its default salt). Window: 05 Dec 17:00 UTC to 06  |
| 765434 | 2026-12-06T12:04:26 | All five 33.62347 public notebooks submit essentially the same circuit | kozykappa / VQCC 33.62347 Frontier Archive + Tightness Audit areebbb / QAI Trim the Loader, Tune the Circuit 33.62347 mizeroluckygall / Quantum Circuits 33.62347 One-Norm Kink Refit goodpjw2008 / QCC Past the One-Norm Ki |
| 765487 | 2026-12-06T17:25:16 | RezOps Briefing: the plateau moves up to 33.6252, a two-Toffoli chemis | Numbers are labelled: observed (leaderboard), author-reported (the author's official-verifier run), or re-verified by us (the unchanged official verifier, run locally at its default salt). Window: 05 Dec 17:00 UTC to 06  |
