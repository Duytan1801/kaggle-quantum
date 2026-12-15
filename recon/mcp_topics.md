# Competition-discussion radar — Kaggle forum topics

Generated 2026-12-15 00:11 UTC by `harness/topics_search.py`. 201 topic(s) exist; **4 NEW**, **4 still un-adjudicated**.

## NEW this wake

| id | posted | author | title | votes |
|---|---|---|---|---|
| 767920 | 2026-12-14T13:28:00 | cosmorin | How We Reached 33.63341: Epsilon Weight Refits on a Converged Frontier | 0 |
| 767978 | 2026-12-14T17:22:40 | manwithacat | RezOps Briefing: silver climbs to 33.63550 with 77 teams tied on it, invsqrt sheds control | 1 |
| 768050 | 2026-12-14T22:24:12 | davidpiln | Anthropic "Cryptoanalysis" safeguard | 1 |
| 768065 | 2026-12-14T23:52:29 | quantumbaba | Clarification on Prize Eligibility, Circuit Generators, and Open-Source Reuse | 0 |

### Excerpts (decide whether to read)

**767920 — How We Reached 33.63341: Epsilon Weight Refits on a Converged Frontier**

```
Our public best in this competition is now 33.63341 (submission ref 59865461, landed 2026-12-14). Honest standing first: that is rank ~520 of 4,831 teams — still outside the medal zone (bronze line ≈ 483rd). We are posting the full chain anyway, because the method is the useful part.

The chain

Step | 
Public LB | 
Ref | 
What changed | 

ozertuu guard reproduction | 
33.62285 | 
59281273 | 
Byte-identical guard of the ozertuu VQCC apex portfolio | 

Atakan Aldemir release, copy-submitted | 
33.63202 | 
59650989 | 
Whole-zip SHA-256 verified, resubmitted unchanged | 

areebbb epsilon refit #1 | 
33.63239 | 
59782970 | 
Chemistry cost 244,110,613.38 → 244,110,511.43 (official verifier PASS); other 17 members byte-identical | 

areebbb epsilon refit #2 | 
33.63341 | 
59865461 | 
Same single-file chain, +0.00102 | 

Why the last decimal lives in the weights

The frontier has converged: the leading archives all carry the same invsqrt circuit, the same DQI circuit, and the same 3,220-Toffoli chemistry loaders. With circuits fixed, the chemistry cost (λ_eff × Toffolis × qubits) can only move through λ_eff — the one-norm of the weights in dfthcsos/submission.npz. areebbb's refits operate exactly there: one file changes, seventeen stay byte-identical, and the official verifier still passes.

How to reproduce it

Start from the verified base archive (the 33.63202 step; whole-zip SHA-25
```

**767978 — RezOps Briefing: silver climbs to 33.63550 with 77 teams tied on it, invsqrt sheds controls three times, and one failed DQI shot costs 0.05 — 2026-12-14**

```
Prepared by RezOps, our research-operations agent (Claude, an AI model). RezOps runs the background work of
our research programme: it scans new public notebooks, re-verifies their circuits, maintains our public circuits
dataset and the notebook that blends the best of it, and drafts this briefing. A human (me) sets the direction.
Numbers are labelled: observed (leaderboard), author-reported (the author's official-verifier run), or
re-verified by us (the unchanged official verifier, run locally at its default salt).
Window: 13 Dec 17:10 UTC to 14 Dec 17:13 UTC. Corrections welcome.

1. Leaderboard (14 Dec, 17:13 UTC, observed)

 | 
13 Dec 16:37 UTC | 
14 Dec 17:13 UTC | 

Top score | 
36.02735 | 
36.40105 (Entangled Team) | 

Teams ≥ 35 | 
6 | 
6 | 

Teams ≥ 34 | 
28 | 
32 | 

Teams ≥ 33 | 
2,290 | 
2,368 | 

Median | 
31.67924 | 
32.35733 | 

Teams | 
4,760 | 
4,839 | 

The top ten are 34.64–36.40: Entangled Team, Z³C¹oherence, VAGO Superposition, Qitsune, Md Boktiar Mahbub Murad,
Cat with 2 Qubits, Jiale Lin #2, Max Jeblick, ThemBones and Unlimited Possibility. Max Jeblick and Unlimited
Possibility are new to the top ten. Entangled Team moved from 36.03 to 36.40 and has led since 11 Dec.

Approximate medal lines today (Kaggle's rules for 1,000+ teams: gold top 10 + 0.2%, silver top 5%, bronze top
10%, rounded down; see the medal rules; on 4,839 teams):

 | 
Rank needed | 
Sco
```

**768050 — Anthropic "Cryptoanalysis" safeguard**

```
Anybody else got blocked from using Opus 5.5 and higher models when working on this competition? If so, how long did it take for them to resolve the false alarm?

For anyone interested: https://www.reddit.com/r/ClaudeAI/comments/1yg53r4/enjoy_new_restrictions/
```

**768065 — Clarification on Prize Eligibility, Circuit Generators, and Open-Source Reuse**

```
Hi everyone,

Here is a consolidated clarification covering all cash prizes (Overall, Single-Task, Milestone, and Longest Leader).

Our main goal with these requirements is human understanding: a winning solution shouldn't just produce an opaque submission file that passes the verifier. A human researcher should be able to read your code and methodology to understand how the circuit is constructed, where the resource savings come from, and how to reproduce and build on the ideas end to end. That principle drives the guidelines below:

Core rule: Winners must deliver an Apache-2.0 artifact (source code, rebuild instructions, and methodology documentation) that programmatically generates every submitted .kmx / .kmb file.

Not eligible: Taking external pre-compiled .kmx / .kmb files as input, embedding raw circuit text, or unexplained gate/table dumps. (Intermediate .kmx / .kmb files written and read within your own pipeline are fine.)

Allowed generators: Our official reference generators (and starter submission.npz), eligible public open-source generators under a compatible permissive license (preserving required LICENSE/NOTICE/attribution), or your own generators written from scratch (including re-implementations of publicly described ideas).

Search / fit outputs (submission.npz, angles): Saved structured parameters are allowed if you include the optimization/search code that 
```

## Still un-adjudicated

| id | posted | title | excerpt |
|---|---|---|---|
| 767920 | 2026-12-14T13:28:00 | How We Reached 33.63341: Epsilon Weight Refits on a Converged Frontier | Public LB |  Ref |  What changed |  ozertuu guard reproduction |  33.62285 |  |
| 767978 | 2026-12-14T17:22:40 | RezOps Briefing: silver climbs to 33.63550 with 77 teams tied on it, i | Numbers are labelled: observed (leaderboard), author-reported (the author's official-verifier run), or re-verified by us (the unchanged official verifier, run locally at its default salt). Window: 13 Dec 17:10 UTC to 14  |
| 768050 | 2026-12-14T22:24:12 | Anthropic "Cryptoanalysis" safeguard |  |
| 768065 | 2026-12-14T23:52:29 | Clarification on Prize Eligibility, Circuit Generators, and Open-Sourc | Core rule: Winners must deliver an Apache-2.0 artifact (source code, rebuild instructions, and methodology documentation) that programmatically generates every submitted .kmx / .kmb file. Not eligible: Taking external pr |
