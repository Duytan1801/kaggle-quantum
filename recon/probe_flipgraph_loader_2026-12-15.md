# H-SYN-2502.045-9152 probe (2026-12-15 04:5x) — symmetry premise CONFIRMED

Data: `work/recon/best_members/chem_0713afc3.npz` (official loader component, verifier
PASS 244,110,470.208). Keys: U (9,127,76), W (9,127,45), H2_I (9,45), Hsym_lower (2926),
tree_edges (75,2), angle_words (1219,75).

Test: `tree_edges` is a tree on **76 nodes / 75 edges**. Canonical rooted subtree
signatures give its automorphism partition:
- **32 automorphism classes covering all 76 nodes** (every node has a symmetric partner);
- examples: {0,4} (both degree 7), {1,13,41,72} (four interchangeable leaves),
  {2,22,25,42} (four leaves), {5,12} (degree 3);
- degree histogram: 44×deg1, 16×deg2, 4×deg3, 4×deg4, 4×deg5, 2×deg6, 2×deg7.

Verdict: the loader's underlying structure HAS a nontrivial symmetry group — the row-19
ABS verdict's premise ("a generic planted target has no symmetry ⇒ low priority") is
FALSE for our target. Symmetry-constrained flip/reduction moves (orbits of the tree's
automorphism group) are structurally applicable. Next build step: map tree automorphisms
to the 99×99×30 rank-one term tensor and run ≤2,000 orbit flips; success = fewer products
with official verifier PASS and cost < 244,110,464.141; kill = no rank reduction.

## Probe step 2 (2026-12-15 04:5x) — KILLED with numbers
The tree's 32 automorphism classes are NOT symmetries of the weighted loader: every
sampled class changes `Hsym` (76x76, full rank 76, 5,776 nonzero) by row-diff sums
0.204–0.457. Orbit moves would alter the loaded function → invalid.
The actual reducibility signal is also absent: the 127 rank-one terms in U (9,127,76)
and W (9,127,45) contain **0 exact duplicates, 0 negated duplicates, 0 near-cosine=1
pairs**. Under H-SYN-2502.045-9152's pre-registered kill criterion ("no nontrivial
symmetry of the target tensor, or 2,000 flips without rank reduction") the lane is
KILLED at this granularity. The chemistry floor 244,110,464.141 stands: no cheap
rank-reduction lever; micro-refits and public drops remain the only chemistry route.
