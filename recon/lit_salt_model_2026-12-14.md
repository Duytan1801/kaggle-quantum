# Salt model — deep notes (2026-12-14)

## The verifier
`verify_submission_dqi.py <kmb> [--salt STR]` — RNG seed = sha256(circuit_sha256 + salt).
Default salt ''. Each (circuit, salt) pair is a DETERMINISTIC draw over the 102,400 shots:
identical bytes at the same salt always give the same value/phase error counts and cost
(our de246c receipt 307,598,800,549.546 == manwithacat manifest local EXACTLY; 46b9 and
82c2 matched the same way).

## The public board
The board evaluates each submission ONCE at submit time with its own private salt
(none of alexchilton's private-1..7, same generator family). Identical bytes evaluated in
the same period score identically (113 teams held exactly 33.63299). Periods turn on
~30-120 min scales (v179 passed at 00:50, v180 failed at 01:35, v182 passed at 02:51).
Kaggle does NOT re-evaluate old submissions — a banked score is permanent.

## Per-salt screen (8 salts x 3 frontier DQIs, kernel qcc-salt-screen-1)
see work/recon/salt_screen_2026-12-14.json. Clean-pass counts:
- 45782483c18a: 5/8 (default, private-1, -3, -5, -7) — the ROBUST frontier circuit.
- 59c9f83e7dca: 2/8 (default, private-4) — cheapest zero-failure cost but fragile.
- de246c6aac93: 2/8 (private-2, -6) — NOT the default salt; its two board passes
  (kalidenaiarys 11:51 UTC + our v179/v182) were ~25% draws.
- Sample baseline 959471d05a26 (24.4e9): 8/8 — margin dominates everything.
Default-salt cleanliness does NOT predict board survival.

## Failure penalty structure (measured)
1 error → cost ×~1.00459 (GM −~0.050); 2 errors → ×~1.0085; 3 → ×~1.0120.
Every drawn error moves GM by about −0.05 (matches alexchilton's salt study and the
-0.15% per-error note for the 24.94-portfolio DQIs).

## Endgame consequence (from alexchilton 33.63 LB notebook)
The PRIVATE board re-runs the official verifiers with an unknown salt and a failed task
scores the whole submission 0. Public-board fragility is therefore an endgame risk:
anchor the selection with a v175-class (7bfa-margin, passes every observed salt) tree and
only spend additional selection slots on fragile high draws if the rules allow 2 selections.

## Open lane: window-rewrite tooling
kalidenaiarys' lineage (46b9 → de246c: 4 rewritten windows, −486 ops, −38 Toffoli triples)
proves windows of the decoder can be rewritten for fewer Toffolis at fixed Q. An automated
"rewrite → verify at 8 salts → keep if cheaper AND >=4/8 clean" loop is the cheapest
identified route to a salt-ROBUST cheaper DQI (target: 45782483-class robustness at
59c9f83e-class cost → zero-fail GM 33.6336+ with ~0.6 pass probability).
