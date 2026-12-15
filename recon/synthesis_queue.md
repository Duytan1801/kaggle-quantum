# SYNTHESIS QUEUE — research questions + cross-paper bridges

Generated 2026-12-15 03:44 UTC from 2 technique cards. A bridge is a LEAD, not a result.

## Research questions (from literature Limits + lane blockers)
- **LANE DQI: in-place RS decoder Q<=865 / T<=317k** (the only gap-spanning lever; no public construction (LIT_CACHE 33-115))
  - RQ from 2610.22367: given its limit — "## Limits - BYTES DEAD: the lab-priced constructions are 6x wider / 18x costlier than the frontier (LIT_CACHE rows 33-35) — the mechanism is active but its arithmetic is not competitive. - The generator's parameterizatio…" — what is the cheapest artifact that tests whether the mechanism transfers to this lane?
  - RQ from 2612.20052: given its limit — "## Limits - The exact fixed-point surrogate is hand-written per benchmark (no released code); reimplementing it for another leg costs a day (BUILD budget). - The LLM proposer needs an OpenAI-compatible endpoint and syste…" — what is the cheapest artifact that tests whether the mechanism transfers to this lane?
- **LANE DQI: salt-robust cheap DQI (byte-distinct daily tickets)** (board draw lottery; de246c 3/3 board-proven, private variants 0/3)
  - RQ from 2610.22367: given its limit — "## Limits - BYTES DEAD: the lab-priced constructions are 6x wider / 18x costlier than the frontier (LIT_CACHE rows 33-35) — the mechanism is active but its arithmetic is not competitive. - The generator's parameterizatio…" — what is the cheapest artifact that tests whether the mechanism transfers to this lane?
  - RQ from 2612.20052: given its limit — "## Limits - The exact fixed-point surrogate is hand-written per benchmark (no released code); reimplementing it for another leg costs a day (BUILD budget). - The LLM proposer needs an OpenAI-compatible endpoint and syste…" — what is the cheapest artifact that tests whether the mechanism transfers to this lane?
- **LANE CHEM/INV: chemistry / invsqrt micro-refits below display resolution** (hidden exact score matters only inside tie blocks)

## Bridges (card x card, card x lane)
- **2610.22367 × 2612.20052** (legs ['dqi'], score 15): complementary [('LLM', 'repair'), ('LLM', 'search'), ('parity', 'window'), ('surrogate', 'move set'), ('surrogate', 'search'), ('LLM', 'search')]. A: "Discovering state-of-the-art quantum circuits with large language mod. B: "Agentic AI Optimization of a Verifiable 1/sqrt(x) Quantum Circuit"

## Card x lane landings (pre-registered on --apply)
- **H-SYN-2610.223-3328** [1.66 GM] 2610.22367 → in-place RS decoder Q<=865 / T<=317k
  - Success: a BUILT artifact that passes the local official verifier and beats the lane's current best (banked 33.63512 for DQI tickets).
  - Kill: 500 proposals yield no model-passing candidate, or the surrogate diverges >5% from the official verifier on 20 known circuits.
- **H-SYN-2612.200-7704** [1.66 GM] 2612.20052 → in-place RS decoder Q<=865 / T<=317k
  - Success: a BUILT artifact that passes the local official verifier and beats the lane's current best (banked 33.63512 for DQI tickets).
  - Kill: 500 proposals yield no model-passing candidate, or the surrogate diverges >5% from the official verifier on 20 known circuits.
- **H-SYN-2610.223-7664** [0.0016 GM] 2610.22367 → salt-robust cheap DQI (byte-distinct daily tickets)
  - Success: a BUILT artifact that passes the local official verifier and beats the lane's current best (banked 33.63512 for DQI tickets).
  - Kill: 500 proposals yield no model-passing candidate, or the surrogate diverges >5% from the official verifier on 20 known circuits.
- **H-SYN-2612.200-5754** [0.0016 GM] 2612.20052 → salt-robust cheap DQI (byte-distinct daily tickets)
  - Success: a BUILT artifact that passes the local official verifier and beats the lane's current best (banked 33.63512 for DQI tickets).
  - Kill: 500 proposals yield no model-passing candidate, or the surrogate diverges >5% from the official verifier on 20 known circuits.

