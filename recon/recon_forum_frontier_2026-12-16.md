# R6 forum-frontier recon — 2026-12-16

Scope: all un-adjudicated cached competition forum topic bodies. Un-adjudicated set =
cache IDs minus col-2 IDs of work/harvest/TOPICS_ADOPTED.tsv = {768118, 768323, 768379, 768412}.
Read: work/recon/topics_cache/<id>.md for each + work/harvest/TOPICS.tsv.
No nP/product-count or chemistry-loader-cheaper-than-3,220-Toffoli/pass mechanism appears in ANY
un-adjudicated topic — the chemistry nP<=50 hypothesis is NOT sourced by the forum.

Format: topic id | mechanism | concrete number | applies-to leg | verdict

768118 | "One Free Slot": fixed-direction multiply-and-add (Bernstein-Yang division) sweep in a reversible RS decoder; one empty slot per array lets sweep direction be fixed at build time (no input read); relabel-turn on the idle array, final remainder = error evaluator at locator scale | 1,062,266 Toffoli-like gates/shot at Q=1,832; 5.75x improvement vs Google reference on DQI cost metric; a public 892q decoder reports 65.21x on same metric | DQI | NEGATIVE (numbered): Q~2x our 889-892q family, T/shot 1.06e6 => Q^2*T ~3.6e12, ~12-14x worse than our 2.58e11 baseline; ~11x worse than the cited 892q/65.21x decoder. Consistent with ledger "no Pareto point under 865q". Structure only, no released bytes. Not a gap-spanning route.

768323 | manwithacat RezOps briefing 2026-12-15: "quadratic filter takes 16 units off invsqrt" (mechanism named only in TITLE; cached body = "I like this post^^ lol", no write-up; 2 comments not captured) | title numbers: 33.63898 silver line; "16 units" (presumably Toffoli) off invsqrt | invsqrt / score | LEAD-WITH-NUMBER but UNVERIFIABLE: body unavailable, no bytes/source released; 33.63898 already known as a lucky private-draw silver (KERNEL_WATCH 04:2x), not a circuit gain. "16 units" too vague to price without the write-up. Do not treat as a confirmed invsqrt cut.

768379 | "Will submissions that finish after the deadline count? The NeuroGolf case" — deadline/rules question | NONE (body unavailable: Kaggle 429 rate-limit) | none | OUT-OF-SCOPE: no mechanism, no number, no score lever.

768412 | "Clarification regarding AI coding agents and competition data" — rules/eligibility question | NONE (body unavailable: Kaggle 429 rate-limit) | none | OUT-OF-SCOPE: no mechanism, no number, no score lever.

Bottom line: no un-adjudicated forum topic explains score >=34, gives a loader cheaper than 3,220 Toffoli/pass, or reports nP<=80. The #1=36.40 / #4=35.96 jump remains unsourced in the forum; only 768118 (rejected, too wide/costly) and 768323 (title-only "16 units off invsqrt", no bytes) carry any number.
