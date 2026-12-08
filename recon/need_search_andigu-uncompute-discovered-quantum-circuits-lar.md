# Model-driven search: andigu uncompute discovered quantum circuits large language models generator evaluator op stream

run 2026-12-08 05:25:54 (UTC) — `harness/need_search.py`

## Source repos (github) — generator + evaluator leads

* [andigu/uncompute](https://github.com/andigu/uncompute) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  This repository holds the circuits, task definitions, and evaluator for the paper Discovering state-of-the-art quantum circuits with large language models (Gu, Kemeny, Yelin, and Lukin, 2026, arXiv:2610.22367).

Each task fixes one subroutine of a fault-tolerant quantum algorithm. For

* [andigu/uncompute](https://github.com/andigu/uncompute) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  This repository holds the circuits, task definitions, and evaluator for the paper Discovering state-of-the-art quantum circuits with large language models (Gu, Kemeny, Yelin, and Lukin, 2026, arXiv:2610.22367).

Each task fixes one subroutine of a fault-tolerant quantum algorithm. For each task, the

* [andigu/uncompute](https://github.com/andigu/uncompute) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  The uncompute package builds a reversible circuit in Python and serializes it as an op stream. The Builder writes the stream to the path in UNCOMPUTE_OPS_PATH when that variable is set, else to ./ops.bin. The evaluator (tools/eval.py) reads the stream, runs the randomized test, and reports the

* [andigu/uncompute](https://github.com/andigu/uncompute) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  <tr><td colspan="2">__init__.py</td><td>__init__.py</td></tr>
<td></td><td></td><tr><td colspan="2">_kernel.c</td><td>_kernel.c</td></tr>
<td></td><td></td><tr><td colspan="2">compact_reader.py</td><td>compact_reader.py</td></tr>
<td></td><td></td><tr><td

* [andigu/uncompute](https://github.com/andigu/uncompute) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  and the guard against a second, different stream on one FIFO. ... billing, so the billed counts of a valid stream are constants of the
byte i/8, bit i mod 8)
operands: each u32 base + d x i64 stride,
in order qa, qb, qt, ot, oc, ct (required slots only), ... class OpKind (IntEnum):

"""Op kinds. The

* [andigu/uncompute](https://github.com/andigu/uncompute) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  This task computes $e^{-x^2}$ $e^ {-x^2}$ in fixed point and adds the encoded value to an accumulator. The operation supports on-the-fly molecular-orbital evaluation and Gaussian state preparation. The accompanying paper (arXiv:2610.22367) describes the discovered circuit in its

* [andigu/uncompute](https://github.com/andigu/uncompute) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  This folder holds the discovered circuit for the hhl-angle task. Its certified cost is 1,348 Toffolis and 115 peak qubits, a TQ-cost of 155,020.  ... The circuit recodes overlapping pairs of multiplier bits as signed radix-4 digits. Each digit selects zero, one, or two shifted copies of the multipli

* [andigu/uncompute](https://github.com/andigu/uncompute) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  Clifford gates are free. The evaluator measures both numbers from the op stream. results.jsonl holds the certified values.

| discovered | discovered circuit | 442,397 | 1,837 | 8.13×10⁸ |


The discovered circuit uses 12× fewer Toffolis and 5.2% fewer qubits than the baseline, a 12× lower TQ-cost.

