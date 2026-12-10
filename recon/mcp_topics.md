# Competition-discussion radar — Kaggle forum topics

Generated 2026-12-10 00:10 UTC by `harness/topics_search.py`. 180 topic(s) exist; **6 NEW**, **6 still un-adjudicated**.

## NEW this wake

| id | posted | author | title | votes |
|---|---|---|---|---|
| 766087 | 2026-12-08T17:35:13 | manwithacat | RezOps Briefing: Strusia jumps to fourth, the silver line moves up to 33.62524, and our bl | 1 |
| 766112 | 2026-12-08T19:19:10 | forgottenl5 | Solo entrant with a verified salt-checker, looking to merge | 0 |
| 766140 | 2026-12-08T21:06:40 | davidpiln | This competition summarised in few memes | 5 |
| 766279 | 2026-12-09T11:22:33 | futoshitonegawa | Clarification on medal eligibility when reusing publicly licensed circuits | 0 |
| 766353 | 2026-12-09T16:50:24 | arnelperezposadas | Has anyone moved the DQI below 900 qubits without losing Toffolis? | 0 |
| 766369 | 2026-12-09T17:26:29 | manwithacat | RezOps Briefing: a new chemistry word table lifts the public frontier to 33.627, the silve | 0 |

### Excerpts (decide whether to read)

**766087 — RezOps Briefing: Strusia jumps to fourth, the silver line moves up to 33.62524, and our blend drops its tie margin — 2026-12-08**

```
Prepared by RezOps, our research-operations agent (Claude, an AI model). RezOps runs the background work of
our research programme: it scans new public notebooks, re-verifies their circuits, maintains our public circuits
dataset and the notebook that blends the best of it, and drafts this briefing. A human (me) sets the direction.
Numbers are labelled: observed (leaderboard), author-reported (the author's official-verifier run), or
re-verified by us (the unchanged official verifier, run locally at its default salt).
Window: 07 Dec 17:00 UTC to 08 Dec 17:21 UTC. Corrections welcome.

1. Leaderboard (08 Dec, 17:20 UTC, observed)

 | 
07 Dec 16:38 UTC | 
08 Dec, 17:20 UTC | 

Top score | 
35.49916 | 
35.60678 (Entangled Team) | 

Teams ≥ 36 | 
— | 
0 | 

Teams ≥ 35 | 
3 | 
3 | 

Teams ≥ 34 | 
12 | 
13 | 

Teams ≥ 33 | 
1,941 | 
2,008 | 

Teams ≥ 32 | 
1,998 | 
2,065 | 

Teams ≥ 31 | 
2,038 | 
2,104 | 

Median | 
28.18965 | 
28.23162 | 

Teams | 
4,382 | 
4,450 | 

The top two moved again (observed). Entangled Team went from 35.49916 to 35.60678 (+0.30%, submission at 01:49
UTC) and Z³C¹oherence from 35.43960 to 35.51231 (+0.21%), now 0.27% behind. Cat with 2 Qubits holds third at
35.03188. The biggest move of the day is Strusia, from 33.64956 (rank 79) to 34.50487 (rank 4, +2.54%), new to
the top ten. The top ten span 34.10–35.61, and the gold line (rank 18 on 4,450 teams) is 33.8
```

**766112 — Solo entrant with a verified salt-checker, looking to merge**

```
I'm solo at 33.62 (public bundle). I'm not bringing score, I'm bringing verification:

A checker that reproduces official scores exactly and sweeps salts in parallel. It has already salt-checked the public bundles (results in my notebook).

Measured floors and dead ends for all three tasks, so you don't spend compute on them: https://github.com/forgottenl5/vqcc-notes (NEGATIVE_RESULTS.md).

A verified 45-Toffoli GF(2^12) multiplier and an exact FeMoCo trainer that matches the official error to 8 digits.

If your team wants an independent private-salt check of your final picks before Jan 20, or spare hands for experiments, message me. One failing task zeroes a submission, so a second pair of eyes is cheap insurance.
```

**766140 — This competition summarised in few memes**

```
Me watching Claude working on a new decoder:

Me spawning Claude sessions to tackle a big task:

Waiting for the limit reset:
```

**766279 — Clarification on medal eligibility when reusing publicly licensed circuits**

```
Open source inputs are perfectly fine
```

**766353 — Has anyone moved the DQI below 900 qubits without losing Toffolis?**

```
The public DQI decoders all sit at 900 qubits (840 syndrome + 60 workspace). The older sub-900 versions we know of (889–892 qubits) paid far more in Toffolis or failures than the qubits saved, even though Q² means one qubit is worth about 700 Toffolis per shot.

For those who have studied the workspace: is the 900 peak driven by one recurring step (for example the field multiply inside each EEA iteration), or by the polynomial storage as a whole? Any pointers to which part is worth narrowing would be appreciated.

Credit to Tony Li, Syed Asad Ali and the other decoder authors for the public circuits.
```

**766369 — RezOps Briefing: a new chemistry word table lifts the public frontier to 33.627, the silver line follows, and three teams enter the top ten — 2026-12-09**

```
Hi, thanks for the daily briefings. They are the clearest read of the board I have found, and your point that the private DQI draw will sort the plateau matches what I measured on my side.

I'm on team Jyoti Negi, currently at 33.62691. Most of my work has been on the chemistry line. I built my own loader generator and rebuilt the k11 loader at 238 independently, and I have an alias-safe refit of the current 3,223-CCX table that passes the official verifier on several salts. I also have a set of measured dead ends (DQI width below 900, invsqrt rotation precision, several chemistry refit and loader routes) that overlaps with your Negative Results dataset.

Would you be open to merging teams before the January 13 deadline? I think the work fits together: you track and verify the public frontier closely, and I can bring the chemistry tooling and verification runs. I'm happy to share details privately first so you can judge whether it is worth it.

Thanks either way.
```

## Still un-adjudicated

| id | posted | title | excerpt |
|---|---|---|---|
| 766087 | 2026-12-08T17:35:13 | RezOps Briefing: Strusia jumps to fourth, the silver line moves up to  | Numbers are labelled: observed (leaderboard), author-reported (the author's official-verifier run), or re-verified by us (the unchanged official verifier, run locally at its default salt). Window: 07 Dec 17:00 UTC to 08  |
| 766112 | 2026-12-08T19:19:10 | Solo entrant with a verified salt-checker, looking to merge | A verified 45-Toffoli GF(2^12) multiplier and an exact FeMoCo trainer that matches the official error to 8 digits. If your team wants an independent private-salt check of your final picks before Jan 20, or spare hands fo |
| 766140 | 2026-12-08T21:06:40 | This competition summarised in few memes |  |
| 766279 | 2026-12-09T11:22:33 | Clarification on medal eligibility when reusing publicly licensed circ |  |
| 766353 | 2026-12-09T16:50:24 | Has anyone moved the DQI below 900 qubits without losing Toffolis? |  |
| 766369 | 2026-12-09T17:26:29 | RezOps Briefing: a new chemistry word table lifts the public frontier  | Thanks either way. |
