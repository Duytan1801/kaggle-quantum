# Apache public-circuits v170 provenance audit — invsqrt `52e8d4e6649b`

**Audit date:** 2026-11-22  
**Target:** `52e8d4e6649b30ff7b46f173cffc1ea47566ff11a841520484f0d6cf08777f54`  
**Catalog:** `manwithacat/vqcc-apache-public-circuits`, version 170

## Bottom line

There are two distinct verdicts, and conflating them would be wrong:

1. **Apache v170 is a partial/parts corpus, not a submission-ready tree.**
   **Tree-level verdict: rejected as a complete tree** (more precisely,
   `partial`/`components-only`). Version 170 contains no `submission.zip`, no
   top-level 18-file QCC tree, and no archive of the upstream notebook's output.
2. **The specific invsqrt member is an adopted component candidate.**
   **Member-level verdict: adopted as a component candidate**, suitable for a
   one-member graft onto the v139 frontier tree. This is not approval of the
   Apache catalog, the upstream notebook's complete tree, or an attribution of
   the underlying circuit design to the catalog publisher.

The member is operationally the v139 invsqrt circuit
`d2148a7cd7a4...` plus one appended KMX instruction line,
`INFO_TAG "reroll:b"`. Its local official-verifier cost is lower than v139's
by only `0.02828589310` (`4.6404300703e-7` relative), so it is effectively a
tie at the circuit-design level, but it is a real byte-distinct member.

## 1. Dataset and version provenance

| field | value |
|---|---|
| Kaggle dataset | `manwithacat/vqcc-apache-public-circuits` |
| dataset publisher | `manwithacat` |
| title | `VQCC public circuits (Apache-2.0)` |
| current version | 170, status `Ready` |
| version creation time | `2026-11-22T00:18:50.2Z` |
| total bytes | `88,377,019,908` |
| dataset licence | Apache 2.0 |

The relevant version history is:

- **v168**, `2026-11-21T19:19:34.667Z`: added
  `invsqrt/52e8d4e6649b`, plus chemistry families `e99779f090f8` and
  `6d43bbb23e4d`; chemistry parts were updated.
- **v169**, `2026-11-21T21:37:46.86Z`: added chemistry family
  `637d59faa216`; chemistry parts were updated.
- **v170**, `2026-11-22T00:18:50.2Z`: added chemistry family
  `116842f33c40` and updated chemistry parts. **It did not introduce or alter
  the target invsqrt member.** The member was inherited unchanged from v168.

Thus “from Apache v170” is an accurate catalog-location statement, but v170
is not the member's originating release.

## 2. Exact member provenance

The authoritative v170 manifest row records:

| field | value |
|---|---|
| task / qubits | `invsqrt` / 37 |
| dataset path | `circuits/invsqrt/52e8d4e6649b.kmb` |
| source notebook | `https://www.kaggle.com/code/sachchidanandadaki/vqcc-spliced-loader` |
| notebook title / version | `Vqcc spliced loader` / 5 |
| credited author | `Sachidanand` |
| release recorded | `2026-11-21 17:29` |
| source output path | `submission.zip:invsqrt.kmb` |
| licence | Apache-2.0; notebook footer/owner flag read 2026-11-21 |
| disclosure | `live` |
| catalog score | `60955.29842169718` |
| score tier | `local official verifier, default salt` |
| local report SHA-256 | `33f821168be719c3d1ea7083d92335308135b953ba3b98cf11072da6f60a5628` |

The manifest's `notes`, `core_design`, `core_author`, and `change_summary`
fields are blank, and `source_kind` is `unclassified`. Accordingly, the
supported provenance statement is **“Sachidanand's public source notebook
published this member”**. No stronger core-design or authorship claim is
supported by this row.

### Structural lineage is not a credit claim

Apache's structural catalog gives `d2148a7cd7a4` as the target's **unique
immediate parent** and classifies the target as an `edit` with the same
37-qubit width, 1,512 static Toffolis, and cost ratio 1.0. The target and its
parent also map to Syed Asad Ali's `321aff836362` as a
`transferred-semantic` region reference. These are similarity/lineage
records, not evidence that Sachidanand or the Apache publisher designed the
underlying regions. They should not be used to override the publication
credit in the manifest.

## 3. Official-verifier score lineage

Three independent pieces of evidence converge on the same target result:

1. **Source notebook, in-kernel:** the upstream notebook's unchanged verifier
   printed `PASS original circuit + INFO_TAG "reroll:b"`, cost
   `60,955.2984`, SHA-256 prefix `52e8d4e6649b`.
2. **Apache catalog:** the manifest records the full local official-verifier
   result `60955.29842169718` at the default salt and pins report SHA-256
   `33f821168be719c3d1ea7083d92335308135b953ba3b98cf11072da6f60a5628`.
3. **Independent local receipt:** `work/receipts/V140_LOCAL_INVSQRT_VERIFY.log`
   records `PASS`, score `60955.29842169718`, 37 qubits,
   `200,540,928` verified shots, and the exact target circuit SHA-256.

This is an **official-verifier implementation result at the default salt**, not
a Kaggle leaderboard score and not a guarantee under the private final salt.
The upstream notebook's separately printed composite `33.13518` belongs to its
**entire 18-file tree**; it is not the target member's score.

## 4. Exact member lineage and semantic difference

Decoding the v139 KMB and the target KMB to KMX instruction text gives 60,790
and 60,791 lines respectively. The complete instruction-level diff is one
insertion at target line 60,791:

```text
INFO_TAG "reroll:b"
```

No gate, angle, register, condition, or classical-bit operation differs. The
binary KMB files are of course not raw-byte appends (523,348 bytes versus
523,365 bytes), but their decoded KMX operation streams differ by exactly
that one metadata instruction. This agrees with the source notebook's own
in-kernel label, “original circuit + `INFO_TAG "reroll:b"`”.

Against the v139 invsqrt parent:

| member | SHA-256 prefix | qubits | static Toffolis | local official-verifier cost |
|---|---|---:|---:|---:|
| v139 parent | `d2148a7cd7a4` | 37 | 1,512 | `60955.32670759028` |
| Apache target | `52e8d4e6649b` | 37 | 1,512 | `60955.29842169718` |

The target cost is lower by `0.02828589310`, or `0.000046404300703%`
(`4.6404300703e-7` relative). The operation-level design is unchanged; the
benefit comes from the verifier-visible `reroll:b` marker on this default-salt
draw.

## 5. Apache v170 is not the upstream notebook's 18-file tree

The v170 file inventory contains **8,274 entries: 8,273 files plus
`NOTICE`** (the file count includes `manifest.csv`). Its layout is:

- `circuits/invsqrt/`: 127 invsqrt component files;
- `circuits/dqi/`: 149 DQI component files;
- `circuits/chemistry/`: 6,607 chemistry-family component files;
- `factorizations/`: 408 standalone chemistry factorizations;
- the remainder: 229 region sidecars, 689 structure files, 62 parts files, a
  leaderboard summary, the manifest, and `NOTICE`.

The manifest has 684 unique scored component rows (127 invsqrt, 149 DQI, 408
chemistry). There is **no** inventory entry for `submission.zip`, and no
top-level `invsqrt.kmb`, `dqi.kmb`, and `dfthcsos/` tree. The catalog's
`parts/assembly_best.json` is explicitly a chemistry-only recipe (`task:
"chemistry"`) selecting a word table, 15 loader slots, and an NPZ; it is not
a complete three-leg submission archive. A consumer can assemble components,
but the dataset version itself is not a ready-to-submit tree.

By contrast, the upstream notebook output was a 74.4 MiB `submission.zip` with
exactly 18 members: the target invsqrt, DQI `4b572141...`, chemistry NPZ
`508364c7...`, and 15 chemistry loaders. Its source-reported composite was
`33.13518`, and its chemistry cost was `251,774,848.45254695`, which is
`82,770.73759595` worse than v139's `251,692,077.714951`. Therefore the
upstream notebook's **full tree is rejected wholesale**: its tiny invsqrt gain
does not compensate for the dominated chemistry leg. Only its invsqrt member
is worth grafting onto v139.

## 6. Adoption decision

- **Apache v170:** retain as a **partial parts/component catalog**. Do not
  label or submit it as a complete tree.
- **Upstream notebook tree:** reject as a wholesale v139 replacement because
  its chemistry is worse.
- **Target member `52e8d4e6649b`:** adopt as an **invsqrt component
  candidate**, replacing only v139's `d2148a7cd7a4` member and preserving all
  other v139 bytes.

The one-member graft is already staged as `v140` in
`work/sha_tables/sha_table_v140.txt`, with predicted GM
`33.1388155155283337620293485875` versus v139's
`33.13881038958233` (a predicted delta of about `+0.000005125946`). This is
staging evidence, not a claim of a Kaggle leaderboard submission.

## Evidence index and scope

- `/tmp/opencode/apache_view_full.json` — v170 dataset metadata and v168–v170
  version notes.
- `/tmp/opencode/apache_current/manifest.csv` — authoritative member
  provenance and score fields.
- `/tmp/opencode/apache_current/structure/structure/index.csv` and
  `/tmp/opencode/apache_current/regions/index.csv` — parent and
  transferred-semantic reference records.
- `work/recon/apache_public_circuits_2026-11-22_files.txt` — complete v170
  inventory used for the layout and counts above.
- `/tmp/opencode/apache_current/parts/parts/assembly_best.json` — chemistry-only
  assembly recipe.
- `/tmp/opencode/apache_v170/circuits/invsqrt/circuits/invsqrt/52e8d4e6649b.kmb`
  — exact downloaded member bytes (SHA-256 verified).
- `/tmp/opencode/d214.kmx` and `/tmp/opencode/52e8.kmx` — decoded instruction
  streams used for the one-line semantic diff.
- `work/receipts/V140_LOCAL_INVSQRT_VERIFY.log` — independent local
  official-verifier PASS.
- `work/recon/queue_byte_triage_2026-11-22.json` — upstream notebook's
  18-member hashes and in-kernel verifier evidence.
- `work/recon/public_harvest_2026-11-22_v139.md` — v139 frontier measurements
  and upstream-tree rejection.
- `work/sha_tables/sha_table_v140.txt`, `work/tools/build_v140_tree.py`, and
  `/tmp/opencode/snap_v140/CREDITS.md` — staged one-member graft.

This audit used the already-downloaded manifests, metadata, inventories, and
member bytes. It did not wholesale-download the approximately 88 GB dataset.
