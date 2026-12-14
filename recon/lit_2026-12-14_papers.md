# 2026-12-14 fresh-paper triage (5 new arXiv hits since the last ledger window)

Cheap abstract triage via arxiv.get_abstract (no downloads — none yielded a number applicable
to our three legs):

- **2612.17638** "XOR-SAT and Belief Propagation for Correlation Surfaces in Fault-Tolerant
  Quantum Circuits" — correlation surfaces of surface-code ZX diagrams as XOR-SAT solved by
  Gaussian elimination; no RS/BCH syndrome-decoder gate counts, no application to our
  Q=900 / 318,9xx-triple decoder. OFF-LANE.
- **2612.18734** "Gradual Patch Rotations: Logical Hadamards at a Quarter of the Space-Time
  Volume in the Rotated Surface Code" — logical Hadamard space-time tradeoffs inside the
  surface code; different architecture, no loader/invsqrt/RS-synthesis number. OFF-LANE.
- **2612.18015** "Hybrid quantum simulation of ultraweak bond-quadrupolar anisotropy in a
  spin-1/2 antiferromagnet" — 12-spin physics embedding with 3 bond terms; no chemistry
  loader construction for the 405q FeMoCo task. OFF-LANE.
- **2612.18831** "Size-precision Admissibility Criterion for Quantum Advantage in Quantum
  Linear Solvers" — complexity criterion, no circuit. OFF-LANE (title suffice).
- **2612.17727** "An efficient quantum Fourier transform over SU(2)" — QFT, not our
  angle-loader task. OFF-LANE (title suffice).

Consequence: the in-place RS-decoder blocker (LIT_CACHE rows 100-106) remains unchanged;
no new paper alters the DQI/invsqrt/chemistry component ceilings.
