# H63 — the HMR-uncomputation census: KILLED on our own bytes (2026-12-01)

**Tool:** `work/tools/dqi_hmr_census.py` (new this wake).
**Verdict: KILL.  The lever cannot close the top-4 gap.**  Do not re-run it.

## The mechanism under test

arXiv 2610.23832 — *the seed paper of our own competition* — §I:

> "uncomputing a temporary logical-AND wire |x₁ ∧ x₂⟩ needs one HMR + a
> classically controlled CZ instead of a Toffoli ⇒ **saves 1 Toffoli per
> temporary-AND wire**"

i.e. the *uncompute* half of a compute/uncompute pair of a temporary AND wire
can be replaced by `HMR(t)` + `CZ(x₁,x₂) if <measured bit>`, removing one
Toffoli from the cost metric with **no width change**.

The DQI score is `rep · Q² · mean_Toffoli`; one Toffoli is worth **2.94e-5 GM**
at the current board, so the lever needs **≥ 12,590** convertible pairs to close
the **+0.45370 GM** gap to the top-4 line (33.85905).

**Pre-registered criterion (written before the run):** SUCCESS if the level-L2
count ≥ 12,590; KILL otherwise.

## The measurement

Our shipped DQI `6f292c66` is **97,486,121 ops** (318,962 Toffoli-like:
312,246 CCX + 6,716 CCZ, 0 CSWAP; 41,187,478 two-qubit ops).

| level | definition | count |
|---|---|---:|
| L0 | two CCX on the same unordered control pair and the same target, with no other Toffoli on that triple in between | **126,668** |
| L1 | L0 + neither control nor target is **written** between the two ops (so the second really is the inverse of the first) | **153** |
| L2 | L1 + the controls are provably unchanged between (so the phase (−1)^(x₁x₂) the uncompute would cancel is the one `CZ(x₁,x₂)` cancels) | **153** |

**153 ≪ 12,590 ⇒ KILL.**  Priced: 153 Toffolis/shot = **+0.0045 GM**, i.e. 1.0 %
of the gap, and 82× short of the threshold.  L1 = L2, meaning that in every
surviving pair the target was also untouched between the two ops.

## Why the first two runs of the tool produced nothing (recorded so nobody repeats them)

* **Run 1 (silent death):** the tool built per-op Python dictionaries over all
  900 wires.  With 41 M two-qubit ops that is ~124 M list appends ⇒ OOM on a
  7 GB box, with the buffered stdout lost so the log stayed empty.  The fix
  was to make everything vectorised: the write events are sorted by
  `(wire, position)`, so the composite key `wire·2³² + position` is globally
  sorted and one `np.searchsorted` answers "last write to wire w at position
  ≤ p" for a whole batch of queries at once.
* **Run 2 (IndexError):** `c3a/c3b/c3t` are indexed by **3-qubit-op index**, not
  by global op position.  `c3a[p3]` was wrong; it must be `c3a` directly.
* **The DQI is 97 M ops, not 1.2 M.**  Any DQI analysis that assumes a
  per-op Python object model will die.  This is the single most important
  operational fact about this circuit.

## What this closes, and what it does not

**Closed:** the *per-wire* version of the HMR+CZ uncomputation lever, on our
exact bytes, with a passing measurement.  The stage-level versions were
already priced and killed by the public ledger (NR-0084: replay/HMR of the
`unextract` stage, 118,546 static T → kill; NR-0081: HMR release/recompute,
889→888 q at +424 T → partial).  The per-wire census was the last unpriced
variant, and it is now priced: **153**.

**Not closed:** HMR/CZ as a *structural* replacement — i.e. changing the
DECODER so that temporary AND wires are actually created and un-computed at
the points where the replacement applies.  Our decoder simply does not build
that pattern often: of 185,578 distinct CCX triples, 36,932 carry more than
one CCX, and almost every such pair has the target written in between (the
workspace wire is reused).  A ledger that *avoids* reusing a workspace wire so
that the AND can be uncomputed with HMR+CZ is a different mechanism (it trades
width for gates — and at the DQI leg **one extra qubit costs 702 Toffolis**,
which kills it immediately).

**Consequence for the ranked queue:** H63 was the only mechanism priced above
+0.05 GM in the previous wake.  It is now dead.  The live lanes are H59
(watch yalickj's release stream — blocked on a missing artifact), H64 (the
conditional-routing lever from arXiv 2610.22367: a factor-2 cut on any
branch-dependent multiply-accumulate, `T_naive(n)=3n²+17n−2 → /2`), H48 (the
bilinear-rank search for a static chemistry plan on the four group-start
loaders, +0.205 GM), and H49 (a new invsqrt architecture, +0.31 GM).
