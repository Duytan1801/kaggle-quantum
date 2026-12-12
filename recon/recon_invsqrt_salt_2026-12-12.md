# Breadth-first recon: invsqrt cost floor + DQI repetition factor (2026-12-12)

Mandate: (1) find any invsqrt circuit with official `verify_submission_invsqrt.py` cost
**>0.01% below 60,127.7864** in accessible public sources; (2) determine rigorously whether
any circuit- or submission-level choice can lower the DQI `rep_factor` below **1.19126**
without adding errors. No trees/gate/tools modified; nothing submitted.

---

## 1. invsqrt: NEGATIVE. Best accessible cost = 60,127.72656482887 (gap 0.05982 = 9.95e-7 relative)

**Threshold for a positive result:** `60,127.786384860774 × (1 − 0.0001) = 60,121.77362136`.
**No circuit at or below that threshold exists in any accessible source.**

### 1a. Largest public component index (`manwithacat/vqcc-apache-public-picks`, v7, 2026-12-11T21:24Z)

Fetched `manifest.csv` via Kaggle MCP (`download_dataset`, raw). Parsed 166 rows with
`task == invsqrt` (925 circuits total in the manifest). Sorted by `local_task_score`
("local official verifier, default salt"):

| rank | sha12 | Q | official cost | source |
|---:|---|---:|---:|---|
| 1 | `1e3077c34b08` | 36 | **60,127.72656482887** | mos3santos/quantum-ai-vqcc-33-62344 |
| 2 | `39725af871d0` | 36 | 60,127.749136279774 | nicks037/eigenos-quantum-vqcc-verified-variant |
| 3 | `c24e7dbf0f9c` | 36 | 60,127.75116088894 | mos3santos/google-quantum-ai-test2 |
| 4 | `b7cafe54cb18` | 36 | 60,127.76177203461 | dzung271828/vqcc-frontier-portfolio-verification |
| 5 | `648b715b4653` | 36 | 60,127.7627607106 | kozykappa/vqcc-33-6232-private-salt-survivors-audit |
| 6 | `4d2bea2f3389` | 36 | 60,127.774100370894 | jazivxt/quantum-ready-payments |
| 7 | `dc99b31b98cb` | 36 | 60,127.785618943744 | thomasgamet/quantum-attempt-reset |
| 8 | `19ac00a3612d` | 36 | 60,127.786384860774 | **our shipped invsqrt (v171)** |
| 9 | `788824162e7b` | 36 | 60,127.78751322882 | qiuqiuh/qcc-verified-frontier-portfolio |

- Only **8** circuits are below ours; the maximum improvement is **0.05982**
  (= **0.00009949%**, i.e. 1.05e-6 relative), **100× too small** for the >0.01% bar.
- The 10th entry jumps to **60,145.7627** — i.e. *worse* than ours by 18.0 (0.03%).
  The entire public invsqrt population is one tightly clustered 36-qubit family
  (static max Toffoli 1762, 33 rotations, 200,540,928 verified shots).
- **0 of 166** circuits are below 60,121.77362136.

### 1b. Local re-verification of the best public bytes (the mandate's "verify locally" clause)

Downloaded `circuits/invsqrt/1e3077c34b08.kmb` from the picks dataset through the Kaggle MCP
signed URL to `/tmp/opencode/recon_best_public_invsqrt.kmb` (300,783 B).
`sha256sum` = `1e3077c34b0888390dbaeff60eda4748d7e47a14359cff04137bda3495743019` (prefix matches).

```
PYTHONPATH=$PWD/work/toolchain/kickmix:$PWD/work/toolchain/verifiers \
  work/toolchain/venv/bin/python \
  work/toolchain/verifiers/invsqrt/verify_submission_invsqrt.py \
  /tmp/opencode/recon_best_public_invsqrt.kmb
```
Result (unmodified official verifier):
```
status PASS, score 60127.72656482887, num_qubits 36,
toffoli_equivalent 1670.2146268008019, toffoli_count 1433.2489099681438,
max_toffoli_count 1762, rotation_count 33, verified_shots 200540928,
rotation_eps 3.0347144704407255e-13, worst_error_over_tolerance 0.9988234
```
So the manifest number is confirmed: the best public circuit is real, and it is
**0.05982 (1e-6 relative) cheaper** than our 19ac00a3 — far below the 0.01% bar.

### 1c. Second index (`asteriospanoras/qcc-circuit-atlas`, v11, 2026-12-04Z)

Fetched `circuits.csv` (2,606 rows) via Kaggle MCP. **129** `invsqrt` rows, **9** at Q=36;
the minimum static Toffoli count among the 36-qubit rows is **1762** — identical to our
shipped circuit's `max_toffoli_count`. Only 4 invsqrt rows carry a `verified_score`, and the
best of them is **78,673.5692** (1ba197b02771), ~31% *worse* than ours; the rest are older
62-qubit families at 78k–94k. No new construction.

### 1d. GitHub code

`github.com/alexon-v8/quantum-circuit-compilation-invsqrt` claims Q=51, C=439.45,
**Q×C = 22,411.95** ("92.66× over Google's 2,076,774.23 baseline", README badge
"Official Verifier: PASS"). Its actual `invsqrt.kmb` (7,016 B,
sha256 `8ffcd4da89fd3c7270005a364e8840b795d209cec8d830e93fe7486cd8e2e7b2`)
**FAILS the official verifier**:
```
status FAIL, error "x=1: phase error -3.119e-01 turns exceeds tolerance 5.960e-08."
```
The claimed 51-qubit/22k construction therefore yields **no official cost** — a
claimed-record that does not survive the unmodified verifier. Other GitHub hits
(`jday96314/QuantumAI-archive`, `Inzainos/quantum-circuit-compilation`,
`ashedrack/vqcc-circuit-audit`, `manas-vamsi/quantum-circuit-compilation`,
`zjukop3/google-quantum-circuit-compilation-2026-support`) are archives/reposts of the
same public circuit pool already indexed in 1a/1c.

### 1e. Literature / open web (anti-rediscovery observed)

- `LIT_CACHE.md` rows 1–5, 32–34, 98, 125 close the invsqrt mechanism lanes (angle price
  `0.56·log2(1/eps)+5.3`; ring obstruction; quspect A*; seed paper's own Q260/7,735-Toffoli
  reference is 40× worse than our 36q leg; the 43.44%-T-saving `√x` circuit is the wrong
  function). No row was re-opened.
- `arxiv.check_alerts({})` → 0 topics / 0 alerts. Two fresh `arxiv.search_papers`
  (date_from 2026-11-01, invsqrt phase-oracle / verifiable-compilation queries) → **0 results**
  each. `mcp_paper_cache.md` lists 0 cached papers.
- `langsearch.web_search` (invsqrt cost and `"60127"` queries) returned only generic
  Google Quantum Echoes / VOQC / compiler news — **no numeric invsqrt cost claim** below
  60,127.7864, and nothing that would contradict 1a.
- Kaggle MCP discovery was run: `search_notebooks` (competition + "invsqrt quantum circuit"),
  `search_datasets` ("verifiable quantum circuit compilation"), `get_dataset_info` and
  file listings for picks/atlas/frontier components. No circuit outside the two indexed
  manifests appeared.

### 1f. Verdict (mandate 1)

**NEGATIVE with numbers.** Best accessible official cost **60,127.72656482887**
(`1e3077c34b08`, locally re-verified), gap **0.05982 = 9.95e-7 = 0.0000995%**, which is
**~100× below the required 0.01%**. Combined with the ledger's 626 probes + cfg-overlay
(36q is the relabelling optimum; generator cannot emit below 39q), there is no invsqrt lane
here. Adopting `1e3077c34b08` would be a +1e-5 GM class adoption, not a build lane.

---

## 2. DQI repetition factor: CONFIRMED PINNED at R = 1.1912604648115832 for any 0-error circuit

**Earlier reading: CONFIRMED, with one precise caveat** — R is pinned only because the
competition fixes `num_shots` and `log2_delta`. `num_shots` *does* mathematically enter
the bound, but it is a verifier-side parameter, not a submission-level choice.

### 2a. Exact formula (verbatim from `work/toolchain/verifiers/dqi/verify_submission_dqi.py`)

- L56 `DEFAULT_NUM_SHOTS = 400 * 256` = **102,400**.
- L57 `DEFAULT_BATCH_SIZE = 256`; L58 `DEFAULT_LOG2_DELTA = -128.0`.
- L130–136 `repetition_overhead(eps)`:
  ```
  if eps == 0.0: return 1.0
  return math.log(2.0) / -math.log(0.5 + 2.0 * math.sqrt(eps))
  ```
  i.e. **R(ε) = ln 2 / −ln(½ + 2√ε)** for 0 ≤ ε < 1/16.
- L139–171 `clopper_pearson_upper_bound(k, n, log2_delta)`; **L151–152** is the exact
  zero-error branch:
  ```
  if k == 0: return -math.expm1(log_delta / n)   # log_delta = log2_delta * ln 2
  ```
- L406–415: `k = total_errors = value_errors + phase_errors`;
  `eps_plus = clopper_pearson_upper_bound(k, num_shots, log2_delta)`;
  guard `eps_plus >= 1/16` raises; `rep_factor = repetition_overhead(eps_plus)`.
- L420: `score = rep_factor * (num_qubits ** 2) * toffolis`.

### 2b. Exact numbers (computed with the campaign venv, importing the official functions)

```
k=0: eps_plus = -expm1((-128*ln2)/102400) = 0.0008660587301657926
     R = ln2 / -ln(0.5 + 2*sqrt(eps_plus)) = 1.1912604648115832
R(0) = 1.0   (unreachable: finite shots + finite delta always give eps_plus > 0)
```
Error monotonicity (same n, log2_delta):
```
k=1  eps_plus=0.0009104197583220583  R=1.1967314991687559
k=2  eps_plus=0.0009488155716079551  R=1.2013880602795501
k=3  eps_plus=0.0009839091026179450  R=1.2055843238398525
k=5  eps_plus=0.0010479495500463395  R=1.2131052140444296
k=10 eps_plus=0.0011880300543224117  R=1.2290105323528842
```
So for a fixed (n, log2_delta), **k = 0 is the unique R-minimiser**; any error strictly
increases R (k=1 costs +0.45% on the DQI leg ≈ +0.15 GM). "Without adding errors" therefore
means k is fixed at its minimum 0 and R cannot be moved at all.

### 2c. Lever-by-lever verdict

| candidate lever | enters `eps_plus`/`R`? | verdict |
|---|---|---|
| **seed / salt** | No. L300–304 `_initial_seed(circuit_hash, salt)` and L394–397 `SeedSequence(base_seed,...)` only choose which shots are drawn and the simulator seeds (`run_batch`, L361–373). Neither `seed` nor `salt` appears in L407–415. | For a truly 0-error circuit every draw gives k=0 ⇒ R identical. **No lever.** The competition scorer additionally *fixes* the salt: `campaign_wake.log` L7202–7208 calls `verify(..., salt=SALT)` with `SALT = 'notebook-verification'` (L26648/87573, or `MANIFEST['salt']` L10902). A nonzero-error circuit can change k by re-salting, but that is the killed 48-salt lottery (best byte gain 0.00004 GM vs 0.051 GM per failure — `dqi_lane_closed_48salts_2026-12-02.md`). |
| **batch_size** | No. L394–397 only partitions shots; must divide `num_shots` (L283). Not referenced in `eps_plus` or `repetition_overhead`. | **No lever** (and it is L57-fixed at 256 by the scorer in any case). |
| **circuit bytes / hash** | Only via which shots are sampled (seed = SHA-256 of `.kmb`, L300–304). For k=0 that is immaterial. | **No lever** on R; bytes only move mean Toffoli count `T` (L416), which is the other factor of the score and is already at its measured floor. |
| **num_shots n** | **Yes** — L151–152: `eps_plus(k=0) = -expm1(log2_delta·ln2 / n)`. Larger n ⇒ smaller eps_plus ⇒ smaller R. | **Not a submission-level choice.** The scorer calls `ProblemSpecDQI.benchmark_instance()` (L7205) whose `num_shots` defaults to `DEFAULT_NUM_SHOTS = 102,400` (L56/L92). The `.kmb`/`.kmx` file has no shot-count field; `--num-shots` (L459) is a local CLI flag only. Mathematically: n=200,000 ⇒ R=1.1320966; n=400,000 ⇒ 1.0910815; n=1,000,000 ⇒ 1.0563638; n=10,240,000 ⇒ 1.0171773. Unreachable at submission time. |
| **log2_delta** | Yes — eps_plus scales linearly with `|log2_delta|` for small values. | Scorer-fixed at **−128.0** (L58/L464, L430). More negative would lower R, but it is not in the submission bytes. (Also `L143` rejects any non-finite or >0 value.) |
| **drive eps to exactly 0** | `repetition_overhead(0)=1.0`, but `eps_plus(k=0,n,log2_delta) > 0` strictly for finite n and log2_delta<0. R=1 would need n=∞ or delta=0. | **Unreachable.** |

### 2d. Verdict (mandate 2)

**Earlier reading CONFIRMED.** For any submission with 0 value/phase errors under the
competition's fixed `(num_shots = 102,400, log2_delta = −128, salt = 'notebook-verification')`,
```
eps_plus = -expm1(-128·ln2 / 102400) = 0.0008660587301657926
R        = ln2 / -ln(0.5 + 2·sqrt(eps_plus)) = 1.1912604648115832
```
is an **exact invariant**: seed, salt, batch size, circuit bytes and shot sampling cannot
change it. Any nonzero error count only raises it. The only mathematical R levers
(`num_shots`, `log2_delta`) are competition-side verifier parameters and are not
submission-selectable. Combined with the GOALS.md 2026-12-12 sensitivity (1% off a leg
≈ +0.11 GM), this closes all "salt/sample-count/repetition-factor" DQI routes.

---

## 3. MCP touch record (satisfies "every wake touches the MCPs")

- `arxiv.check_alerts({})` → `{checked_topics: 0, alerts: []}`.
- `arxiv.search_papers` ×2 (fresh, date_from 2026-11-01) → 0 results each.
- `kaggle.search_notebooks` (competition + generic invsqrt), `kaggle.search_datasets`,
  `kaggle.get_dataset_info`, `kaggle.list_dataset_files`,
  `kaggle.list_dataset_tree_files`, `kaggle.download_dataset` (manifest.csv,
  atlas circuits.csv, invsqrt.kmb signed URLs).
- `langsearch.web_search` ×4 (invsqrt cost, GitHub source, salt, `"60127"`).

No paper was read this wake, so `work/LIT_CACHE.md` needs no new row.
A read that yields no number is not a result: all four sections above yield exact numbers.
