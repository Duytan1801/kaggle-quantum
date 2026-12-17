# SYNTHESIS QUEUE — research questions + cross-paper bridges

Generated 2026-12-17 09:58 UTC from 16 technique cards. A bridge is a LEAD, not a result.

## Research questions (from literature Limits + lane blockers)
- **LANE DQI: in-place RS decoder Q<=865 / T<=317k** (the only gap-spanning lever; no public construction (LIT_CACHE 33-115))
  - RQ from 2603.21499: given its limit — "## Limits - Optimizes **depth**, not Toffoli count (our scored metric is Toffoli count). - SMT scaling: window-sized subproblems only; whole-circuit intractable. - qLDPC stabilizer setting ≠ our Reed–Solomon decoder arit…" — what is the cheapest artifact that tests whether the mechanism transfers to this lane?
  - RQ from 2603.29894: given its limit — "## Limits - Clifford+T / T-count objective — our scored primitive is Toffoli count (the paper itself notes §V.1: for arithmetic problems, direct Toffoli/CCZ synthesis can beat a T-count-first decomposition when CCZ resou…" — what is the cheapest artifact that tests whether the mechanism transfers to this lane?
  - RQ from 2609.40319: given its limit — "## Limits - Depth-only objective (our metric is Toffoli count); single-ancilla-per-check model. - CSS stabilizer setting; our RS decoder syndrome block is a plain CNOT network from the parity-check matrix — edge-coloring…" — what is the cheapest artifact that tests whether the mechanism transfers to this lane?
  - RQ from 2610.22367: given its limit — "## Limits - BYTES DEAD: the lab-priced constructions are 6x wider / 18x costlier than the frontier (LIT_CACHE rows 33-35) — the mechanism is active but its arithmetic is not competitive. - The generator's parameterizatio…" — what is the cheapest artifact that tests whether the mechanism transfers to this lane?
  - RQ from 2611.12718: given its limit — "## Limits - Random D-regular k-sparse instances — **our competition uses the specific Bivariate Reed–Solomon code** (efficient classical polynomial decoding exists), so the obstruction does not directly bound our circuit…" — what is the cheapest artifact that tests whether the mechanism transfers to this lane?
  - RQ from 2612.20052: given its limit — "## Limits - The exact fixed-point surrogate is hand-written per benchmark (no released code); reimplementing it for another leg costs a day (BUILD budget). - The LLM proposer needs an OpenAI-compatible endpoint and syste…" — what is the cheapest artifact that tests whether the mechanism transfers to this lane?
- **LANE DQI: salt-robust cheap DQI (byte-distinct daily tickets)** (board draw lottery; de246c 3/3 board-proven, private variants 0/3)
  - RQ from 2603.21499: given its limit — "## Limits - Optimizes **depth**, not Toffoli count (our scored metric is Toffoli count). - SMT scaling: window-sized subproblems only; whole-circuit intractable. - qLDPC stabilizer setting ≠ our Reed–Solomon decoder arit…" — what is the cheapest artifact that tests whether the mechanism transfers to this lane?
  - RQ from 2603.29894: given its limit — "## Limits - Clifford+T / T-count objective — our scored primitive is Toffoli count (the paper itself notes §V.1: for arithmetic problems, direct Toffoli/CCZ synthesis can beat a T-count-first decomposition when CCZ resou…" — what is the cheapest artifact that tests whether the mechanism transfers to this lane?
  - RQ from 2609.40319: given its limit — "## Limits - Depth-only objective (our metric is Toffoli count); single-ancilla-per-check model. - CSS stabilizer setting; our RS decoder syndrome block is a plain CNOT network from the parity-check matrix — edge-coloring…" — what is the cheapest artifact that tests whether the mechanism transfers to this lane?
  - RQ from 2610.22367: given its limit — "## Limits - BYTES DEAD: the lab-priced constructions are 6x wider / 18x costlier than the frontier (LIT_CACHE rows 33-35) — the mechanism is active but its arithmetic is not competitive. - The generator's parameterizatio…" — what is the cheapest artifact that tests whether the mechanism transfers to this lane?
  - RQ from 2611.12718: given its limit — "## Limits - Random D-regular k-sparse instances — **our competition uses the specific Bivariate Reed–Solomon code** (efficient classical polynomial decoding exists), so the obstruction does not directly bound our circuit…" — what is the cheapest artifact that tests whether the mechanism transfers to this lane?
  - RQ from 2612.20052: given its limit — "## Limits - The exact fixed-point surrogate is hand-written per benchmark (no released code); reimplementing it for another leg costs a day (BUILD budget). - The LLM proposer needs an OpenAI-compatible endpoint and syste…" — what is the cheapest artifact that tests whether the mechanism transfers to this lane?
- **LANE CHEM/INV: chemistry / invsqrt micro-refits below display resolution** (hidden exact score matters only inside tie blocks)
- **LANE chemistry: GF(2) bilinear-rank reduction of the chemistry loader product set (H57)** (the saturated chemistry floor 244,110,464 is a decomposition, not a physics, limit)
  - RQ from 2502.04514: given its limit — "## Limits - Needs a **structured target** with a usable symmetry group; generic random tensors get no benefit (the old row-19 ABS verdict's premise). - Restriction to C₃ / C₃×Z₂ in the paper; our loader's symmetry may di…" — what is the cheapest artifact that tests whether the mechanism transfers to this lane?
  - RQ from 2612.20052: given its limit — "## Limits - The exact fixed-point surrogate is hand-written per benchmark (no released code); reimplementing it for another leg costs a day (BUILD budget). - The LLM proposer needs an OpenAI-compatible endpoint and syste…" — what is the cheapest artifact that tests whether the mechanism transfers to this lane?

## Bridges (card x card, card x lane)
- **2603.29894 × 2612.20052** (legs ['dqi', 'generator'], score 26): complementary [('surrogate', 'move set'), ('surrogate', 'search'), ('surrogate', 'tabu'), ('LLM', 'repair'), ('LLM', 'search'), ('parity', 'window'), ('surrogate', 'move set'), ('surrogate', 'search'), ('exact model', 'plan'), ('LLM', 'search')]. A: "LLM-Guided Evolutionary Search for Algebraic T-Count Optimization (Va. B: "Agentic AI Optimization of a Verifiable 1/sqrt(x) Quantum Circuit"
- **2502.04514 × 2612.20052** (legs ['chemistry', 'generator'], score 16): complementary [('LLM', 'repair'), ('LLM', 'search'), ('surrogate', 'search'), ('exact model', 'plan'), ('LLM', 'search')]. A: "Flip Graphs with Symmetry and New Matrix Multiplication Schemes". B: "Agentic AI Optimization of a Verifiable 1/sqrt(x) Quantum Circuit"
- **2603.29894 × 2610.22367** (legs ['dqi'], score 15): complementary [('surrogate', 'move set'), ('surrogate', 'search'), ('LLM', 'search'), ('parity', 'window'), ('LLM', 'search'), ('parity', 'window')]. A: "LLM-Guided Evolutionary Search for Algebraic T-Count Optimization (Va. B: "Discovering state-of-the-art quantum circuits with large language mod
- **2610.22367 × 2612.20052** (legs ['dqi'], score 15): complementary [('LLM', 'repair'), ('LLM', 'search'), ('parity', 'window'), ('surrogate', 'move set'), ('surrogate', 'search'), ('LLM', 'search')]. A: "Discovering state-of-the-art quantum circuits with large language mod. B: "Agentic AI Optimization of a Verifiable 1/sqrt(x) Quantum Circuit"
- **2603.21499 × 2603.29894** (legs ['dqi', 'generator'], score 14): complementary [('parity', 'window'), ('surrogate', 'search'), ('LLM', 'search'), ('parity', 'window')]. A: "Optimal Compilation of Syndrome Extraction Circuits for General Quant. B: "LLM-Guided Evolutionary Search for Algebraic T-Count Optimization (Va
- **2603.21499 × 2612.20052** (legs ['dqi', 'generator'], score 12): complementary [('parity', 'window'), ('surrogate', 'search'), ('LLM', 'search')]. A: "Optimal Compilation of Syndrome Extraction Circuits for General Quant. B: "Agentic AI Optimization of a Verifiable 1/sqrt(x) Quantum Circuit"
- **2603.29894 × 2609.40319** (legs ['dqi'], score 11): complementary [('surrogate', 'move set'), ('parity', 'window'), ('LLM', 'search'), ('parity', 'window')]. A: "LLM-Guided Evolutionary Search for Algebraic T-Count Optimization (Va. B: "Local Automorphism-Aware Syndrome Compilation for General Quantum LDP
- **2609.40319 × 2612.20052** (legs ['dqi'], score 11): complementary [('LLM', 'repair'), ('LLM', 'search'), ('parity', 'window'), ('surrogate', 'move set')]. A: "Local Automorphism-Aware Syndrome Compilation for General Quantum LDP. B: "Agentic AI Optimization of a Verifiable 1/sqrt(x) Quantum Circuit"
- **2502.04514 × 2603.29894** (legs ['generator'], score 9): complementary [('LLM', 'search'), ('surrogate', 'search'), ('LLM', 'search')]. A: "Flip Graphs with Symmetry and New Matrix Multiplication Schemes". B: "LLM-Guided Evolutionary Search for Algebraic T-Count Optimization (Va
- **2603.21499 × 2609.40319** (legs ['dqi'], score 9): complementary [('parity', 'window'), ('LLM', 'search'), ('parity', 'window')]. A: "Optimal Compilation of Syndrome Extraction Circuits for General Quant. B: "Local Automorphism-Aware Syndrome Compilation for General Quantum LDP
- **2603.21499 × 2610.22367** (legs ['dqi'], score 9): complementary [('parity', 'window'), ('LLM', 'search'), ('parity', 'window')]. A: "Optimal Compilation of Syndrome Extraction Circuits for General Quant. B: "Discovering state-of-the-art quantum circuits with large language mod
- **2603.29894 × 2611.12718** (legs ['dqi'], score 9): complementary [('surrogate', 'search'), ('LLM', 'search'), ('parity', 'window')]. A: "LLM-Guided Evolutionary Search for Algebraic T-Count Optimization (Va. B: "No Exponential Quantum Advantage for DQI with Local Quantum Decoders"

## Card x lane landings (pre-registered on --apply)
- **H-SYN-2603.214-3293** [1.66 GM] 2603.21499 → in-place RS decoder Q<=865 / T<=317k
  - Success: a BUILT artifact that passes the local official verifier and beats the lane's current best (banked 33.63512 for DQI tickets).
  - Kill: 500 proposals yield no model-passing candidate, or the surrogate diverges >5% from the official verifier on 20 known circuits.
- **H-SYN-2603.298-0318** [1.66 GM] 2603.29894 → in-place RS decoder Q<=865 / T<=317k
  - Success: a BUILT artifact that passes the local official verifier and beats the lane's current best (banked 33.63512 for DQI tickets).
  - Kill: 500 proposals yield no model-passing candidate, or the surrogate diverges >5% from the official verifier on 20 known circuits.
- **H-SYN-2609.403-6216** [1.66 GM] 2609.40319 → in-place RS decoder Q<=865 / T<=317k
  - Success: a BUILT artifact that passes the local official verifier and beats the lane's current best (banked 33.63512 for DQI tickets).
  - Kill: 500 proposals yield no model-passing candidate, or the surrogate diverges >5% from the official verifier on 20 known circuits.
- **H-SYN-2610.223-2432** [1.66 GM] 2610.22367 → in-place RS decoder Q<=865 / T<=317k
  - Success: a BUILT artifact that passes the local official verifier and beats the lane's current best (banked 33.63512 for DQI tickets).
  - Kill: 500 proposals yield no model-passing candidate, or the surrogate diverges >5% from the official verifier on 20 known circuits.
- **H-SYN-2611.127-8182** [1.66 GM] 2611.12718 → in-place RS decoder Q<=865 / T<=317k
  - Success: a BUILT artifact that passes the local official verifier and beats the lane's current best (banked 33.63512 for DQI tickets).
  - Kill: 500 proposals yield no model-passing candidate, or the surrogate diverges >5% from the official verifier on 20 known circuits.
- **H-SYN-2612.200-7476** [1.66 GM] 2612.20052 → in-place RS decoder Q<=865 / T<=317k
  - Success: a BUILT artifact that passes the local official verifier and beats the lane's current best (banked 33.63512 for DQI tickets).
  - Kill: 500 proposals yield no model-passing candidate, or the surrogate diverges >5% from the official verifier on 20 known circuits.
- **H-SYN-2603.214-4048** [0.0016 GM] 2603.21499 → salt-robust cheap DQI (byte-distinct daily tickets)
  - Success: a BUILT artifact that passes the local official verifier and beats the lane's current best (banked 33.63512 for DQI tickets).
  - Kill: 500 proposals yield no model-passing candidate, or the surrogate diverges >5% from the official verifier on 20 known circuits.
- **H-SYN-2603.298-4237** [0.0016 GM] 2603.29894 → salt-robust cheap DQI (byte-distinct daily tickets)
  - Success: a BUILT artifact that passes the local official verifier and beats the lane's current best (banked 33.63512 for DQI tickets).
  - Kill: 500 proposals yield no model-passing candidate, or the surrogate diverges >5% from the official verifier on 20 known circuits.
- **H-SYN-2609.403-8338** [0.0016 GM] 2609.40319 → salt-robust cheap DQI (byte-distinct daily tickets)
  - Success: a BUILT artifact that passes the local official verifier and beats the lane's current best (banked 33.63512 for DQI tickets).
  - Kill: 500 proposals yield no model-passing candidate, or the surrogate diverges >5% from the official verifier on 20 known circuits.
- **H-SYN-2610.223-2123** [0.0016 GM] 2610.22367 → salt-robust cheap DQI (byte-distinct daily tickets)
  - Success: a BUILT artifact that passes the local official verifier and beats the lane's current best (banked 33.63512 for DQI tickets).
  - Kill: 500 proposals yield no model-passing candidate, or the surrogate diverges >5% from the official verifier on 20 known circuits.
- **H-SYN-2611.127-3627** [0.0016 GM] 2611.12718 → salt-robust cheap DQI (byte-distinct daily tickets)
  - Success: a BUILT artifact that passes the local official verifier and beats the lane's current best (banked 33.63512 for DQI tickets).
  - Kill: 500 proposals yield no model-passing candidate, or the surrogate diverges >5% from the official verifier on 20 known circuits.
- **H-SYN-2612.200-9933** [0.0016 GM] 2612.20052 → salt-robust cheap DQI (byte-distinct daily tickets)
  - Success: a BUILT artifact that passes the local official verifier and beats the lane's current best (banked 33.63512 for DQI tickets).
  - Kill: 500 proposals yield no model-passing candidate, or the surrogate diverges >5% from the official verifier on 20 known circuits.
- **H-SYN-2502.045-0417** [0.0002 GM] 2502.04514 → GF(2) bilinear-rank reduction of the chemistry loader product set (H57)
  - Success: a BUILT artifact that passes the local official verifier and beats the lane's current best (banked 33.63512 for DQI tickets).
  - Kill: 500 proposals yield no model-passing candidate, or the surrogate diverges >5% from the official verifier on 20 known circuits.
- **H-SYN-2612.200-7351** [0.0002 GM] 2612.20052 → GF(2) bilinear-rank reduction of the chemistry loader product set (H57)
  - Success: a BUILT artifact that passes the local official verifier and beats the lane's current best (banked 33.63512 for DQI tickets).
  - Kill: 500 proposals yield no model-passing candidate, or the surrogate diverges >5% from the official verifier on 20 known circuits.

