# Un-adjudicated candidate triage — 2026-12-06

Anti-rediscovery check first: `grep` on `work/LIT_CACHE.md` showed 2610.37847 and
2612.03014 had no verdict; 2611.02345 already has row 4. Abstracts fetched via the
arXiv MCP (`get_abstract`). No paper downloaded — the verdict is decidable from the
abstract plus the official verifier's own cost formula.

## 2610.37847 — Givens verification / fused masked addition (Fu & Shang)

Claim: for FeMoco and other iron-sulfur clusters, replacing only the Givens rotation
term lowers total QPE Toffoli counts by **9.5-14.3%** under the published error budget,
with the walk operator unchanged. On its face this is gap-spanning: our chemistry leg
has a 1,950-Toffoli Givens term.

Decisive counter-measurement: the competition's score is computed by the **unmodified
official verifier**, whose `SpinFreeData_V1.givens_rotations()` is
`2 * (N - 1) * (2 * beta - 1)` (`scoreinfra/costs_prepare.py:141-147`). With N=76
(orbitals) and beta=7 (brot) both fixed by the task, that is exactly **1,950 T**, and
no submitted byte enters the formula. A better real-world adder cannot lower a
scored term the verifier derives solely from fixed constants. Verdict: DEAD as an
adoption lever; keep as background literature only.

## 2612.03014 — constant adder with one dirty ancilla

O(n) gates, O(log n) depth, one dirty ancilla, worst-case optimal. Our DQI register
contract fixes 70 syndrome registers x 12 = 840 syndrome qubits; the other 60 are
decoder ancillas and **all 60 are used** (stage census). A cleaner adder does not
remove a fixed syndrome register, and no number in the abstract connects it to our
316,113-Toffoli decoder. Verdict: OUT-OF-SCOPE.

## 2612.06204 — shallow circuits vs prime modular circuits

Complexity-separation result (QNC^0 vs AC^0[p] board games). No gate count, ancilla
count or rate applicable to our three legs. Verdict: OUT-OF-SCOPE.

## 2611.02345 — MBUndo

Already in `LIT_CACHE.md` row 4; not re-read.

## Meta

The one-dirty-ancilla and fused-adder results are real advances, but this competition
scores a **fixed cost model**, not an implementation. A paper can only affect our score
if it changes a quantity the verifier derives from submitted bytes (R, B, C, words,
circuit gate counts). Neither paper does.
