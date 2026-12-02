# `jinusun/vqcc-lb-33-40543-frontier-headroom-audit` — the five-way closure map (2026-12-02)

**Ref:** `jinusun/vqcc-lb-33-40543-frontier-headroom-audit` (kernel, run 2026-12-02T00:04Z).
**Verdict:** `adopted-knowledge`. **Zero circuits, zero bytes, six measured closures.**
**Why it matters:** it is the first *independent* team to attack the exact frontier bytes we ship,
with the same three unmodified verifiers, and to publish where the cheap headroom is **not**.
Every number below is theirs except §7, which is ours.

The notebook ships no saved outputs (22 cells, 0 outputs) — the numbers are in its markdown
summary table. Its own score equals the public best (33.40543); the contribution is the map.

## 0. What it audits

The archive is goodpjw2008's v46 portfolio, byte for byte: invsqrt `4c903fac` (36 q),
DQI `3fb3bafb` (900 q), chemistry `a066c07f` (405 q, 13,108 T, λ_eff 46.9106).

Two of those three are *ours*: our v160 ships `480efcfb` invsqrt (0.0254 cheaper than
`4c903fac`) and `a066c07f` chemistry (identical). Only the DQI differs (`6f292c66`, +0.0007 %
gate cost, 0 salt errors vs their 1). **So all five audits transfer to our tree, not just theirs.**

## 1. Audit 1 — the chemistry weights are a KKT point

Closed-form error_2 / error_1 / E_gap / Λ₁ / Λ₂ model (1,143 × 1,143 Gram matrices, no 76⁴ tensor),
exact gradients checked against central differences, then an augmented Lagrangian on
λ_eff² under the three gates, with **the 91,425 angle words fixed**.

Result: **no feasible descent below 0.1 ppm of λ_eff.** The public weights are already the
optimum of that problem.

*Lane closed:* "refit the chemistry weights at fixed words". Priced headroom ≈ **0 GM**
(0.1 ppm of λ_eff = 4.7e-6 absolute ⇒ +1.1e-6 GM).

## 2. Audit 2 — the rank budget `C` is at its floor

`C` (copies X^(ρc), the last axis of `W`) is **not** in any of the 15 angle circuits, so it can
change for free. Each copy removed saves ≈ 78 state-preparation Toffolis.

| C | T_total | Q_total | T·Q relative to C=46 |
|---:|---:|---:|---:|
| 43 | — | — | (printed in cell 9) |
| 44 | — | — | (printed in cell 9) |
| 45 | — | — | **0.6 % cheaper** |
| **46** | 13,108 | 405 | **1.0000** |

Feasibility is a rank-constrained PSD fit on M_ρ = Σ_c w_ρc w_ρcᵀ, started from the
eigen-truncation (the most favourable case) and minimising error_2 alone.

Result: **the best rank-45 fit has error_2 ≈ 0.02035 > 0.020 ⇒ infeasible.**
The gate slack on the shipped table is 4e-11, i.e. it sits *on* the boundary.

*Lane closed:* "C 46 → 45". It was worth **+0.066 GM** — the single largest item in the whole map —
and it is not reachable with these words.

## 3. Audit 3 — every invsqrt Toffoli, on every input (the exhaustive census)

Bit-packed simulator, 64 shots per machine word, all **3,133,452** inputs, 35,480 ops, a few
seconds. Each Toffoli-like gate is classified on its active shots:

* **dead** — the control product is never 1;
* **implied** — one control implies the other (→ CX);
* **linear** — the product is another wire, its negation, or the XOR of two wires (→ CNOTs);
* **rare** — fires on every shot but acts on a handful of inputs; those were tried as
  delete-alone, delete-with-partner, and CX-on-either-control, re-checked with the kickmix
  simulator **phases included**.

Result: **0 removable Toffolis. All 67 rare-input deletion / CX-swap trials fail.**

*Lane closed:* "find dead branches in the invsqrt". Priced: one Toffoli-equivalent is
`33.40535 / (3 × 1,670.715) = 0.006664 GM`, so the gap would need **66.9 Toffolis**; the
exhaustive census found **0**. This also retires the b1408-style edit line: that edit is already
inside our `480efcfb`.

## 4. Audit 4 — the invsqrt phase margin is already minimax-balanced

`eps = π · min_margin / 33`, each rotation costs `0.56·log2(1/eps) + 5.3` T.

Result: **28 inputs tie within 1 ppm at the minimum margin.** A minimax fit has as many active
inputs as free angles, so the 33 angles are already balanced: retuning them gains nothing.

*Lane closed:* "re-tune the 33 invsqrt rotation angles". Priced headroom **0 GM**.
(What is *not* closed by this audit is the *number* of rotations, but see §7 — that is a
synthesis question, not an angle question, and it costs Toffolis to buy.)

## 5. Audit 5 — no free qubit in the DQI

Cost is `R(ε)·Q²·T`, so one qubit is `2/900 = 0.222 %` of the DQI cost = **+0.02477 GM**,
ten times the best recent DQI gate rewrite. 840 of the 900 qubits are syndrome registers.

A static scan is useless here (it must assume every touched qubit stays dirty until reset), so
the author wrote a C simulator (64 shots per word, phases ignored) and ran all **132 M**
operations on **256 test shots drawn by the verifier's own sampler**, recording when each qubit
first becomes nonzero in some shot and when it returns to zero in all shots.

Result: **the peak stays 900 for 4.3 M of the 132 M operations.** There is no window in which a
qubit is provably free.

*Lane closed:* "squeeze a qubit out of the DQI by relabelling".

## 6. The aggregate: the cheap-headroom map is 7× smaller than the gap

| lane | priced | verdict |
|---|---:|---|
| chemistry weight refit | ≈ 0 | KKT point |
| chemistry `C` 46→45 | **+0.066** | infeasible (error_2 0.02035 > 0.020) |
| invsqrt dead/implied/linear/rare Toffolis | 0 (needs 66.9) | 0 found, exhaustively |
| invsqrt angle retune | 0 | 28 inputs tie at the min margin |
| DQI qubit squeeze | +0.02477 / q | peak 900 for 4.3 M ops |
| **total reachable** | **0** | |

**The gap to #4 is +0.45787. The entire cheap-headroom map of the frontier is worth at most
+0.066 GM and is infeasible.** The gap is 7× larger than everything these five audits found,
and the frontier is a verified local optimum in all five directions.

## 7. Our sixth closure — the invsqrt's 2-qubit prize is real, and the floor is exactly 36

The audit did liveness for the **DQI only**. The invsqrt is the other leg where width is priced,
and there the price is much better: `invsqrt score = Q × (Toffolis + T/4)`, **linear in Q**, so
`−1 q = +0.31514 GM`. **Two qubits would be +0.63 GM ⇒ a #4 slot** (33.40535 + 0.63 = 34.03).

We ran our interval-liveness tool on our own `480efcfb` this wake:

```
work/toolchain/venv/bin/python work/tools/kmb_qubit_pressure.py \
    work/trees/v160_yalickj_inv/invsqrt.kmb --profile invsqrt
→ 34,979 ops, 1q=8,173 2q=21,392 3q=1,729
→ num_qubits Q = 36 ; scratch max-overlap = 36 ; => minimum Q = 36 (now 36)
```

**Every one of the 36 qubits is simultaneously live.** Interval graphs are perfect, so
max-overlap *is* the optimal relabelling bound: **no relabelling of the scratch wires saves a
single qubit.** The 22-qubit input register plus 14 scratch qubits overlap completely.

So the 2-qubit prize (+0.63 GM, the largest single lever left anywhere in this campaign) requires
a **new circuit**, not a relabelling: the 14 scratch qubits must be reduced by construction. That
is the same missing object class as H066 — a generator at frontier quality — and it is now priced
exactly: **2 qubits, or 66.8 Toffolis, or 267 T.**

### 7a. What the exchange rate buys — and where the 2 qubits must come from

Because `score = Q·(Toffolis + T/4)`, **1 qubit = 46.4 Toffolis = 185.6 T** at the current
operating point. Any restructure that saves a qubit for ≤ 46 Toffolis is free money, and the
two-qubit prize has a hard budget: **34 qubits with ≤ +27.5 extra Toffolis closes the gap**
(`34·(1,433.75 + 27.5 + 236.97) = 57,738 = 60,145.74 / 1.0417`).

Where could they come from? All 36 qubits are live at op 263 and every one is touched
**165–4,432 times spread over the whole circuit** (median inter-touch gap 2 ops), so there is no
spare wire and no "held flag" that is trivially reusable.

The **only** idle structure in the 34,979-op circuit is three qubits:

| qubit | touches | live in | idle window | ends with |
|---|---:|---|---:|---|
| q28 | 211 | 118–3,000, 8,745–11,660 | **22,564 ops** | `Z if` → `CZ(28,35)` → `HMR(28)` |
| q32 | 192 | 234–3,000, 8,745–11,660 | **22,579 ops** | `CX` chain → `CZ(32,35)` |
| q33 | 165 | 251–3,000, 8,745–11,660 | **22,563 ops** | `CZ(33,35)` → `HMR(33)` |

They are genuine quantum working bits (written by `CCX`, read as `CX` controls), **not** classical
flags, and their live windows are *identical*, so they cannot share a wire with each other. They
are the deferred-phase-repair carriers: three distinct arithmetic values held across the gap and
repaid at the end. Freeing them requires recomputation or a different deferral strategy, and the
whole budget for that is **27.5 Toffolis**.

**This is the concrete spec for H70, and it is the sharpest target the campaign has had:**
build an invsqrt at **Q ≤ 34** with `Toffolis ≤ 1,461` (i.e. ≤ +27 on today's 1,433.75) and the
leaderboard position is **#4**.

## 8. Consequence for the queue

Six lanes closed on measurement, all six of which were open rows in our own queue:
chemistry weight refit, chemistry `C`, invsqrt dead branches, invsqrt angle retune,
DQI qubit squeeze, invsqrt qubit relabelling. Every remaining lane needs a **new circuit family**,
and the campaign's own capability check (H65, this wake) measured our generator line at
+18.5 % (DQI) / +15.6 % (invsqrt) / +23 % (chem) versus the frontier — the same conclusion the
public ledger reached independently at H171 (+3.66 % vs the public best).

**Recorded as: the frontier is a local optimum; the gap is a capability gap.**
