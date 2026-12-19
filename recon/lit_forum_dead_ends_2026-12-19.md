# Forum intel 2026-12-19: draw-selection frontier + measured dead ends

## Topic 769306 — RezOps briefing (2026-12-17)
Verbatim: "The gain over 33.64235 came from a stricter verification pass over the best
public members, not a new method." Their 33.64318 = bronze zone (333rd/5,107).
Cross-link: our own 8-salt moat receipts killed the same family's DQI legs
(480869d9 errors at private-1/2/4/5/7; 52c16613 at 1/2/3/4/5/7). The family's
"gain" is verification/draw selection on fragile members, not a circuit improvement.

## Topic 769382 — four dead ends, measured with the official verifier
- Chemistry loaders, local resynthesis: ZERO gain (15 loaders extracted as XOR-AND
  graphs, bit-for-bit checked).
- Cheaper (R,C) shapes with words fixed: 49 tested; none under the 20 mHa error_2
  cap; best R9 C44 = 20.998 mHa.
- DQI peak 900→899 live qubits: NOT reachable by erase-and-recompute. Peak = 900
  live qubits near instruction 82.4M with 692 births.
- Dead Toffolis by constant propagation: DQI 0 candidates; invsqrt 1, which the
  verifier rejects with a 0.5-turn phase error at x=65540.

Mapping to our ledger: confirms closed lanes H-sub-900-Q (register contract fixes
840 syndrome qubits), loader resynthesis (BLTC kit negative), FGS multiplier plateau,
and the normal-basis free-squaring closure. No new number changes the three legs;
no new build lane opened. Adjudicated via topics_queue.py; LIT_CACHE row 142.
