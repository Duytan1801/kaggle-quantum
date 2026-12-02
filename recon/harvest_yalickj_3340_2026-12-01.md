# Harvest — `yalickj/qcc-frontier-3340-dsw-replay` (2026-12-01) — the "407 unconditional calls" lever

**Release:** Kaggle dataset `yalickj/qcc-frontier-3340-dsw-replay` (2026-12-01 06:45 UTC),
118 MB (`DSW_replay.zip.bin`, itself a zip).  Contents: `submission.zip` (the exact
18-file competition tree), `acceptance.json`, `manifest.json`, `verify_package.py`,
`README.md`, `LICENSE.txt`, `NOTICE.txt`, `public_invsqrt.kmb`.

**Adopted as v160** (submitted, ref **59196109**, board score **33.40535**):

| leg | member | official local verifier | replaces |
|---|---|---|---|
| invsqrt | `480efcfb1db63f8a` | **PASS 60,145.74372813685**, 36 q, 1433.7493 Toff-like/shot run | v159's `c04bf1d0` (60,159.25084103902) → **−13.507** |
| chemistry | `a066c07f026a1915` | **PASS 249,036,084.0084954**, T 13,108, Q 405, λ_eff 46.91058217364108 | v159's `ebad3710` (249,036,178.10538203) → **−94.097** |
| DQI | `3fb3bafb43fe78f5` | NOT used — we keep our own `6f292c66` (see below) | — |

## Why we keep OUR DQI, not theirs

yalickj's DQI is `3fb3bafb`; ours is `6f292c66`.  Their zero-failure cost is
305.022264877 B vs our 305.024406163 B — theirs is 1.21e6 cheaper, i.e. **+0.0000013 GM**,
which is below the leaderboard's 5-decimal display.  But the *board draw* is what counts:
yalickj's own `official_default` shows **1 value error** at the default salt
(306,423,123,329.59) while prvsiyan's independent harness measured `3fb3bafb` at
**305,023,195,110 on the board salt** (clean).  Our `6f292c66` also drew clean
(305,024,406,163.35 = the exact k=0 value, back-solved from our own v157/v158 board rows).
Both are clean at the board salt; ours is 1,211,053 cost *worse* ⇒ **immaterial**.  We keep
ours because it is the bytes already behind two board rows.

## THE VALUABLE PART — the DQI "unconditional call" route (their README §"冲击 33.50")

Verbatim (Chinese, with our translation):

> 在种子 111466 的较低投影上，固定另外两题、宽度、DQI 重复因子，单靠 DQI 需每发净省约
> **2,668 个 Toffoli**。同一 DQI 哈希已定位 **407 个无条件调用**。各省一门估分
> **33.41985**，各省六门估分 **33.49197**，各省七门估分 **33.50647**。**98 门是工程验证点，
> 92 门是这一路线单独越线的第一个整数门数**。相应核尚待构建和验收。

*"Holding the other two tasks, the width and the DQI repetition factor fixed, DQI alone must
save about 2,668 Toffolis per shot.  In the same DQI hash, **407 unconditional calls have
been located**.  One / six / seven gates per province project 33.41985 / 33.49197 /
33.50647.  **98 gates is the engineering verification point; 92 gates is the first integer
gate count that crosses the line alone.**  The corresponding kernel is not yet built and
accepted."*

### Decoding their `acceptance.json`

```json
"dqi_if_98": 33.419854799999094,
"dqi_if_93": 33.49197154736385,
"dqi_if_92": 33.50646977789751,
"remaining_dqi_t": 2667.464915611266,
"target": 33.5
```

The key `dqi_if_N` counts the calls that **REMAIN** of a 190-call pool; the GM falls
monotonically as N rises, so the mapping is:

| calls removed | ΔT (Toffolis/shot) | implied GM | their key |
|---:|---:|---:|---|
| 14 (1 per province) | −407.4 | **33.41985** | `dqi_if_98` ✓ |
| 84 (6 per province) | −2,455.3 | **33.49197** | `dqi_if_93` ✓ |
| 98 (7 per province) | −2,866.1 | **33.50647** | `dqi_if_92` ✓ |

⇒ **each "unconditional call" is worth 29.25 Toffolis/shot = +0.01446 GM.**
Self-check: 92 calls × 29.25 = 2,691 Toffolis ⇒ **33.50026**, which is exactly their
statement that "92 is the first integer count that crosses the line alone"; and
2,668 Toffolis ⇒ 33.50 exactly, which is their `remaining_dqi_t`.

### Priced on OUR bytes (board GM 33.40535, d = 305,024,406,163.35)

| calls removed | ΔT | new DQI cost | GM | Δ GM |
|---:|---:|---:|---:|---:|
| 98 (their engineering point) | −2,870 | 302.155e9 | **33.5065** | **+0.1011** |
| 407 (all they located) | −11,904 | 293.121e9 | **33.9122** | **+0.5069** |

**33.9122 is above the top-4 line (33.85905)** ⇒ the full lever is a #4 slot.  It is the
only mechanism in this wake priced above +0.05 GM.

### Why it is still blocked

The **artifact does not exist**: their dataset carries the README and `acceptance.json`
but **no call list, no kernel, and no `dqi.kmb` with the calls removed** ("相应核尚待构建和
验收" — the kernel is not yet built and accepted).  Their Kaggle profile at 2026-12-01
08:2x holds only two old kernels (`qcc-v35-assemble-33-29024`, 28 Nov;
`qcc-shorter-chemistry-loaders-lb-33-28959`, 27 Nov).  The *definition* of an "unconditional
call" is also not stated: 29.25 Toffolis per call does not match the known public
rewrites (goodpjw2008's ten zero-test cuts save 9.0008 Toffolis/shot, i.e. 0.9 per cut),
nor our own measured census of the DQI (4,918 conditional regions with ≥1 Toffoli, 49,124
Toffolis inside them, observed mean saving 2,839.04/shot).

**⇒ H59 is a WATCH on yalickj's release stream, not a build lane yet.**  The moment a
kernel or a call list appears, the build lane is: rebuild `dqi.kmb` with the calls
removed from the Tony-Li generator (we rebuild it byte-for-byte locally —
`work/recon/tonylica_dqi_generator_harvest_2026-11-30.md`), official verifier, gate,
submit.

## Incidental: their invsqrt/chemistry acceptance method is worth reusing

* the invsqrt merge is checked on **all 3,133,452 legal inputs** once each, plus **128
  extra shots for inputs 1…256**, comparing the 36 output wires **and the exact phase**,
  shot by shot — 0 mismatches, 0 phase mismatches;
* the chemistry merge touches only two arrays of the NPZ (`W` and `H2_I`); the angle table
  and the other four arrays are element-wise identical to the parent package;
* their `verify_package.py` re-checks the archive hash, the member hashes and the two
  paired parent/child runs, and writes the three default-salt receipts to `replay/`.
