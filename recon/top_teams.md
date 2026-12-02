# Public artifact audit — current QCC top 10

**Snapshot:** 2026-11-26 03:10 UTC. Competition: [Google Quantum AI — Verifiable Quantum Circuit Compilation](https://www.kaggle.com/competitions/google-verifiable-quantum-circuit-compilation) (`competitionId=161954`).

## Verdict

**No public tree above 33.26 exists for any current top-10 team.** Their current leaderboard entries are private/unpublished trees, not public kernels or datasets.

- The live public leaderboard's top ten all score above 33.26 (33.38296–34.50408), but that says nothing about artifact visibility.
- A complete web sweep found **728 unique public competition notebooks** (331 scored). **Zero** score above 33.26; the public-notebook ceiling is **33.25733**, already-audited account intentionally not re-reported here.
- The newly reportable scored public trees belonging to top-10 members are only **31.45096** (Schrodingers Cats Lived) and **31.67924** (ThemBones), plus David's three unscored analysis notebooks.
- In particular, rank 1 now has **34.50408**, while its newest public tree remains **31.45096** (run 2026-11-20). No public notebook or dataset contains the 34.50408 tree.

## Team and public-artifact map

“Current LB” is the team's live leaderboard score, not the score of the listed public artifact. Artifacts for accounts explicitly excluded by the request are omitted rather than repeated.

| # | Team (team ID), current LB | Kaggle members | Newly reportable public QCC kernels / datasets | Finding |
|---:|---|---|---|---|
| 1 | **Schrodingers Cats Lived** (`17194321`), **34.50408** | `dziyanavalenta`, `pjmathematician`, `cody11null`, `syed3000` | [`dziyanavalenta/31-45-every-circuit-generated-submission`](https://www.kaggle.com/code/dziyanavalenta/31-45-every-circuit-generated-submission) — **31.45096**; [`dziyanavalenta/q2026-v154-submission-nb`](https://www.kaggle.com/code/dziyanavalenta/q2026-v154-submission-nb) — **31.42215**; datasets `q2026-v156-submission`, `q2026-v155-isr-generator`, `q2026-v156-dqi-generator`, `q2026-v154-chemistry-generator` | Public v156 tree plus generator sources. No public artifact for the current 34.50408 submission. |
| 2 | **Entangled Team** (`17180610`), **34.34445** | `tonylica`, `maciejsypetkowski`, `jsday96`, `yeoyunsianggeremie`, `jackvd` | No newly reportable ref (previously audited member artifacts omitted; other members: none) | Current tree is not public. |
| 3 | **David Pilný** (`17206741`), **33.79598** | `davidpiln` | [`vqcc-sat-certificates-and-dqi-failure-classes`](https://www.kaggle.com/code/davidpiln/vqcc-sat-certificates-and-dqi-failure-classes); [`submission-preflight-the-metric-s-file-checks`](https://www.kaggle.com/code/davidpiln/submission-preflight-the-metric-s-file-checks); [`what-didn-t-work-dead-ends`](https://www.kaggle.com/code/davidpiln/what-didn-t-work-dead-ends) | Analysis/tooling only; no scored public tree and no QCC dataset. |
| 4 | **Z³C¹oherence** (`17182480`), **33.73402** | `honganzhu`, `yannan90`, `cudacoding`, `shanzhong8` | None found | No public QCC kernel or dataset. |
| 5 | **codebeforework** (`17238733`), **33.70868** | `codebeforework` | None found | No public QCC kernel or dataset. |
| 6 | **Yicheng Guang & Taiseiu** (`17234112`), **33.49005** | `yichengguang`, `taiseiu` | None found | No public QCC kernel or dataset. |
| 7 | **VAGO Superposition** (`17188282`), **33.45960** | `dariushennekeuser`, `deepmount`, `davidgolchinfar` | None found | No public QCC kernel or dataset. |
| 8 | **Max Jeblick** (`17209769`), **33.45878** | `maxjeblick` | None found | No public QCC kernel or dataset. |
| 9 | **Honey, I Shrunk the Qubits** (`17224192`), **33.41633** | `davidsarrat`, `coolinlai` | None found | No public QCC kernel or dataset. |
| 10 | **ThemBones** (`17339411`), **33.38296** | `danishlynxthembones` | [`danishlynxthembones/gift-from-thembones-vqcc-31-67924`](https://www.kaggle.com/code/danishlynxthembones/gift-from-thembones-vqcc-31-67924) — **31.67924**; datasets [`vqcc-thembones-milestone-set`](https://www.kaggle.com/datasets/danishlynxthembones/vqcc-thembones-milestone-set), [`vqcc-thembones-milestone-generators`](https://www.kaggle.com/datasets/danishlynxthembones/vqcc-thembones-milestone-generators) | Public set **s108** and generator sources. No public artifact for the current 33.38296 submission. |

## Public trees: identities, metrics, and mechanisms

### Schrodingers Cats Lived — Quantum 2026 v156 (31.45096)

**Release identity.** The public notebook checks and republishes four inputs. The submission archive is byte-identical to the advertised object:

- `q2026-v156-submission`: `submission_zip.bin`, SHA-256 `9ef248303b4d44ad282d34e2df9ef9d49290282efa7ace18373e5152ad5724ad`.
- The zip has 18 competition members (1 invsqrt, 1 DQI, 15 chemistry loaders + table) plus 18 `LICENSES/` files.
- Embedded member hashes: invsqrt `b4ba2126a1ac435a…`, DQI `1abd01dedaeaad131…`, chemistry table `b65e208ec40c877d…`.
- Generator archives: ISR `5d34399e67740209…`, DQI `55da8b50e5b20a76…`, chemistry `cbfc4d50ce5a8a97…`.

**Measured task evidence.**

| leg | published-tree metric | source receipt |
|---|---|---|
| invsqrt | **Q=39**, cost **62,993.51131455**, Toffoli-equivalent **1,615.2182388**, 1,376.3745 shot-mean Toffolis, T=1, 33 rotations, ε=`2.00789768e-13` | two official salts PASS; billed value is the worse salt |
| DQI | **Q=890**, native mean T **359,300.734** (static T 360,498), zero value/phase failures in 4,096 diagnostic shots | two official runs exited 0; the archive omits their JSON receipt. The published composite and the two exact other-leg receipts imply DQI cost **≈3.3903587e11**, within 1.9e-6 relative of the native common-R diagnostic `3.3903524e11`. |
| dfthcsos | **Q=405**, T **13,486**, λ_eff **46.9320713779**, cost **256,334,995.4141029**, 15 loaders | both declared official salts PASS |

The three ratios are approximately invsqrt **32.96807**, DQI **72.08519**, chemistry **13.09068**; their geometric mean is the published **31.45096**.

**Mechanism.**

- **ISR:** runs the ThemBones generator end to end, then adds Quantum 2026's unpublished-digit phase form, affine rewrite of the last DIV2 carry, phase-dial rewrite, and angle refit. The traced dial recipe applies the `w8` phase as an S gate to the already-present parity `q24^q32^q33` (one fewer Toffoli and two fewer T gates per run) and refits 33 angles.
- **DQI:** lineage is Syed Asad Ali's v12 builder → Areeb Ali's public v8 retained products → Ertuğrul Özer's extractor cutoff → Atakan Aldemir et al.'s source bundle → ThemBones' published DQI modules → Quantum 2026 later stages. The published candidate is `d80_006_virtual_compact` (`transpose11_scalar_leaf_loan_compact`): transpose at frame 11, scalar-leaf rescheduling around its pivot, and compact source/RHS border arithmetic. It ships the raw candidate hash `1abd01de…`, with no ThemBones-style reroll tag.
- **Chemistry:** a deterministic exact loader generator runs on ThemBones' table data and loader tools; the loader-tools port is patched for exact reproduction and does not read a public `.kmx` or `.kmb` circuit. It assembles all 15 loaders from the table data.

### ThemBones — milestone set s108 (31.67924)

**Release identity.** The public notebook and two datasets provide a hash-checked three-task tree, the DQI re-roll tool, and most generator inputs.

- `vqcc-thembones-milestone-set`, version 1 (2026-11-20 14:05 UTC): invsqrt `c639a045edc8…`, DQI file A `2c043a9afc55…`, chemistry table `e05fb18f808e…`, and 15 loaders.
- `vqcc-thembones-milestone-generators`, version 2 (16:02 UTC): invsqrt generator/config; DQI chain modules and re-roll tool; `kv_unfused5` plus its byte-exact maker from `kv_unfused4_z2`; zero-trace oracle; chemistry loaders/table/tools.

**Measured task evidence (ticket `r46zd20Aa`, salt `""`).**

| leg | cost | resource metric |
|---|---:|---|
| invsqrt | **63,055.04435976** | **Q=39**, 1,379.3751 shot-mean Toffolis, Toffoli-equivalent 1,616.7960, T=3, 33 rotations, ε=`2.67934183e-13` |
| DQI | **332,668,953,071.89014** | **Q=901**, mean T **343,998.0341**, 0 value / 0 phase errors in 102,400 shots |
| dfthcsos | **255,384,620.96869984** | **Q=405**, T **13,436**, λ_eff 46.9320713779, 15 loaders |

The task ratios are invsqrt **32.93589**, DQI **73.46482**, chemistry **13.13940**, giving **31.67923948** (published 31.67924). The alternate salt gives 31.67924–31.67925.

**Mechanism.**

- **ISR:** a fork of Syed's public builder with ThemBones' q11-lent/H1 word-un-add patch, FC's s19 pipeline, R59 router/angles, measure-first undo, exact affine/post passes, and LP angle fitting. The carried `srcM` state rebuilds byte-for-byte.
- **DQI:** their own rework of the public Atakan bundle adds projective finish/CRT closing, cached pivot inverses, two-term product reuse, direct-product dot kernels, measured quotient-head restore, and exact zero-interval wire reassignment. The released `kv_unfused5` kit is remade byte-for-byte from `kv_unfused4_z2`; the chain reads the included zero-trace oracle.
- **DQI tickets:** file A plus one trailing `INFO_TAG` `reroll:<label>` changes the hash and therefore the verifier's random draw without changing gates. Public tickets `r46zd20Aa`, `r46zd20Af`, and `r46zd20Ag` are checked individually.
- **Chemistry:** a GPU-fit-race double-factorized table with staged rounding, wired loader relations and a finishing chain; a custom loader compiler uses 68-AND high-cache forms and a rank-additive cubic block. A channel gauge rotates only `W` and `H2_I`. The 15 loaders rebuild byte-for-byte from `.kmx`, but the `.kmx`/table themselves are pinned inputs because their randomized searches and GPU race are not replayable.

### David Pilný — public analysis, no public tree

- **`vqcc-sat-certificates-and-dqi-failure-classes`:** CNF encoding of “at most `k−1` CSWAPs plus free SWAPs” with CaDiCaL LRAT proofs independently checked by `lrat-check`; also replays DQI failing shots across candidate/reference/contrast decoders to classify input-caused versus circuit-specific failures.
- **`submission-preflight-the-metric-s-file-checks`:** reproduces the leaderboard metric's archive/file checks before upload (exact file counts/names, no gaps/links/strays, ID/register limits, NPZ keys/dtypes/shapes/size).
- **`what-didn-t-work-dead-ends`:** measured dead ends for 61-qubit invsqrt, DQI width/product caching and salt sensitivity, and the chemistry λ_eff floor. This is useful negative evidence, not a submission.

## Method and scope notes

- **Web-only:** no Kaggle CLI commands were run. Sources were Kaggle's public web/internal endpoints: leaderboard `POST competitions.LeaderboardService/GetLeaderboard`; kernels `POST kernels.KernelsService/ListKernels` (`group=EVERYONE`, pages 1–8, plus per-user `group=PROFILE`); datasets `POST datasets.DatasetService/SearchDatasets` and public dataset view/list/download endpoints; notebook source `GET /api/v1/kernels/pull/{owner}/{slug}`.
- **Coverage:** all 24 accounts named by the live top ten were queried for competition kernels and QCC datasets. The global kernel sweep yielded 728 unique public competition notebooks, 331 with scores, and zero scores above 33.26. Dataset searches were additionally filtered for VQCC/Q2026/quantum-circuit/invsqrt terms and checked by metadata and file availability.
- **Artifact visibility:** a public dataset page or downloadable file was required; author-labelled “Private” generator datasets were not treated as public release artifacts. No top-team public dataset contains a tree above 33.26.
- **Exclusions honored:** artifacts for the already-checked accounts named in the request are not re-reported. This is why excluded members' older refs do not appear in the team table.
- **Bottom line:** the useful public top-team references are Diana's `31-45-every-circuit-generated-submission` generator-backed tree and ThemBones' `gift-from-thembones-vqcc-31-67924` set/generator pair, but **neither any top-team public tree nor any public competition notebook exceeds 33.26**.
