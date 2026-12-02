# Public component audit — Olaf Lundström and Apache v172 (2026-11-22)

## Olaf Lundström `notebook15e18f5413`

The kernel output was pulled and its 13-member partial tree was audited
byte-for-byte.

* `invsqrt.kmb` SHA-256
  `60b72e79470a3cda7d1575fa46a6a178172abfde6adf74d6253b57ca54ab62f1`
  (555,984 bytes, 239 q).  The kernel's own unchanged verifier measured
  cost **1,839,899** at 239 q after a 4,194,304-shot PASS.  This is
  dominated by the current 37 q inverse-square-root cost
  **60,927.57739905387** by a factor of about 30.2.
* `dqi.kmb` SHA-256
  `959471d05a26373b4f14ca0cae2d8639ea25f18170d9f6532139aa51ccc04995`
  (886,118,180 bytes).  It does not match any member of any static SHA
  table in `work/sha_tables/`, but the release has no complete 18-file
  tree and no source-measured DQI score that beats the current
  305,041,647,011.3978.
* Chemistry is incomplete: only `angle_k_0.kmb` through
  `angle_k_9.kmb` plus `submission.npz` are present (five loader files
  absent).  None of the ten loader hashes or the NPZ hash
  `14d5cc25eb3bf82a9ccb87c811db28d127bef6d28697dd190dc1e875de3bfe69`
  matches a static SHA table or Apache-v172 manifest row.  The missing
  five files make a local official chemistry verification impossible;
  the partial family is therefore not an adoptable component.

**Verdict:** `parts-dominated`.  No unique usable component and no
submission candidate.

## Apache public-circuits v172

The 687-row manifest was queried for every current and newly relevant
member.

* The catalog's best inverse-square-root row remains
  `52e8d4e6649b` at **60,955.29842169718** (37 q); the next row
  `d2148a7cd7a4` is 60,955.32670759028 and therefore slightly worse.
* The catalog's best DQI row remains `4b572141` at
  **305,041,647,011.3978** (900 q).
* The catalog's best chemistry row is Leo Tang's `4ce4c58c5d0a` at
  **251,690,221.89594275** (405 q).  This is the exact chemistry member
  already adopted and submitted as v142.  The new group-compression row
  `004d3c3d0ae4` scores **331,076,721.7501548** at 428 q and is strictly
  dominated.  All other chemistry rows have larger costs than Leo's row.

The subsequently published `bb676b95f94c` three-T phase compiler is not
in Apache v172, but was independently audited and adopted as v143 after a
full official local verifier PASS and the fail-closed two-receipt gate.

**Verdict:** `component-adopted`; no additional Apache-v172 submission.
