# The zero-amplitude word freedom does NOT survive contact with our table

2026-12-02 06:5x. `areebbb/qai-trim-the-loader-tune-the-circuit-33-40543` publishes a
mechanism our H48/H72 search never used:

> *"A Givens angle is encoded as a 7-bit word… Changing a word where a rotation has zero
> input amplitude can simplify a loader while leaving the state unchanged."*
> V19 changed **2,261 of 2,400** zero-amplitude words and the network went 3,315 → 3,310.

That is a **free degree of freedom**: a word whose rotation is an identity is
unconstrained by the physics, so it can be set to any value that makes the loader's
XOR-transition cheaper. This note measures whether our own table has it.

## The mechanism, precisely

Loader `k` XORs the packed difference `d_k(a) = w_k(a) XOR w_{k-1}(a)` into the word
registers, where `w_k` is loader `k`'s 5-word block. If a transition `d_k(a)` could be
made **all zero**, the loader would not have to write anything for that address.

A word whose angle is 0 is an identity rotation, so its value is physics-free and may
be set to `w_{k-1}(a)` to make that component of `d_k(a)` vanish.

## Measurement on our shipped table

`work/trees/v160_yalickj_inv/dfthcsos/submission.npz`, `angle_words` (1,219 x 75):

| loader k | transitions d_k(a) = 0 | mean popcount d_k (of 35 bits) | min | max | words == 0 in its block |
|---|---|---|---|---|---|
| 1 | **0** | 17.43 | 6 | 28 | 95 |
| 2 | **0** | 17.65 | 7 | 27 | 100 |
| 3 | **0** | 17.43 | 6 | 31 | 232 |
| 4 | **0** | 17.53 | 6 | 27 | 108 |
| 5 | **0** | 17.52 | 6 | 28 | 115 |
| 6 | **0** | 17.52 | 8 | 27 | 148 |
| 7 | **0** | 17.51 | 7 | 29 | 222 |
| 8 | **0** | 17.34 | 6 | 27 | 352 |
| 9 | **0** | 17.50 | 8 | 27 | 251 |
| 10 | **0** | 17.44 | 7 | 28 | 242 |
| 11 | **0** | 17.47 | 6 | 27 | 356 |
| 12 | **0** | 17.50 | 7 | 28 | 367 |
| 13 | **0** | 17.53 | 8 | 30 | 497 |
| 14 | **0** | 17.51 | 6 | 28 | 505 |

**Not one of the 17,066 transitions is already zero**, and the decisive count:

> addresses whose *whole* transition could be made to vanish by editing **only**
> zero-valued words: **0 of 17,066 (0.000%)**

## Why it fails here

* **3,609 of 91,425 words (3.95%) are 0** — the freedom exists in kind.
* But our transitions are **dense**: 17.5 differing bits of 35 on average, and the
  minimum over all 17,066 is **6**. A transition can only be made to vanish if every
  differing word is one we may edit, and the zero-valued words cover at most a handful
  of the 35 bits.
* areebbb's table plainly has sparser transitions — their gain came from making
  individual transitions *cheaper*, not from vanishing them, and from re-fanning the
  shared products, which is a different (and construction-level) change.

## Verdict: **KILLED, with the number**

The zero-amplitude word freedom is **not available to our table as a vanishing
transition**. Two sub-forms are open and are *not* claimed to be closed by this note:

1. editing zero words to change *which* bits differ (weaker: it re-shapes the products
   rather than removing gates) — untested, and unpriced;
2. the **group product-sharing** route areebbb actually measured at **13 Toffolis/pass
   across ten batches**, which does not depend on this freedom at all and is the
   constructible one.

Recorded so the next wake does not re-open the vanishing-transition form of the idea.

## Reproduction

```bash
cd /home/bandoc/Downloads/opencode
work/toolchain/venv/bin/python - <<'PY'
import numpy as np
z=np.load('work/trees/v160_yalickj_inv/dfthcsos/submission.npz')
W=z['angle_words'].astype(np.int64); A,Nw=W.shape; NL=Nw//5
for k in range(1,NL):
    d=W[:,5*k:5*k+5]^W[:,5*(k-1):5*(k-1)+5]
    print(k,(d==0).all(axis=1).sum(), (W[:,5*k:5*k+5]==0).sum())
PY
```