# R8 generator recon — discharged from prior measurements (subagent died on usage limit)

Mandate: find a re-composition of work/gens/b05204047elias_dqi_889q_generator/
reaching Q<=889 with static Toffoli < 383,992, or prove none exists.

## Verdict: CLOSED WITH NUMBERS (generator cannot beat our anchor; already measured)

- Rebuild of the pinned Apache-2.0 source (billedenfield/vqcc-generator-line-sources,
  137 s build, RSS 1.03 GB): **Q 889 / static Toffoli-like 384,003** (52,930,855 ops;
  measured independently with work/tools/kmb_cols.py; allocated_Q peaks 865 at the
  seams, last 24 qubits allocated after the last seam — not idle).
  => cost x1.185 = **+18.5% vs our 7bfa anchor (305.012e9)**.
- Even the mandate's own target (T<383,992 at Q<=889) would still be **+18.4% worse**
  than 7bfa: the binding gap is the ~65k-Toffoli arithmetic difference, not the last 11.
- All four published DQI profiles span 336.56–336.85e9 — **all >= 10% above our 305.02e9**.
- dfthcsos rebuild: 4,074 T/pass vs our 3,304 => +23%. invsqrt rebuild: Q 46 vs 36 => x1.28.
- **"No T-count knob remains in this source that its authors did not ship."** (H60)

Sources: work/RESEARCH_STATE.md lines ~2091-2175 (H60, the 166-public-circuit width
closure + the generator line-sources rebuild); work/evo/results.tsv (DQI-GATE-CENSUS:
49.8M ops, 0 degenerate CCX, 0 duplicate-control, 0 cancellations — gate structure clean).
