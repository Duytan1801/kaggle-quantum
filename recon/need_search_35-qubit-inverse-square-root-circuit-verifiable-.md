# Model-driven search: 35 qubit inverse square root circuit verifiable quantum compilation 36 qubit width 22 scratch

run 2026-12-07 09:02:49 (UTC) — `harness/need_search.py`

## arXiv (fresh only)

* **2603.08762** — Formally Verifying Quantum Phase Estimation Circuits with 1,000+ Qubits
  *We present a scalable formal verification methodology for Quantum Phase Estimation (QPE) circuits. Our approach uses a symbolic qubit abstraction based on quantifier-free bit-vector logic, capturing key quantum phenomena, including superposition, rotation, and measurement. The pr… [truncated]*

* **2501.17246** — Efficient compilation of quantum circuits using multi-qubit gates
  *As quantum processors grow in scale and reliability, the need for efficient quantum gate decomposition of circuits to a set of specific available gates, becomes ever more critical. The decomposition of a particular algorithm into a sequence of these available gates is not unique.… [truncated]*

* **2402.02403** — Full Characterization of the Depth Overhead for Quantum Circuit Compilation with Arbitrary Qubit Connectivity Constraint
  *In some physical implementations of quantum computers, 2-qubit operations can be applied only on certain pairs of qubits. Compilation of a quantum circuit into one compliant to such qubit connectivity constraint results in an increase of circuit depth. Various compilation algorit… [truncated]*

* **2310.11021** — Dynamic quantum circuit compilation
  *Quantum computing has shown tremendous promise in addressing complex computational problems, yet its practical realization is hindered by the limited availability of qubits for computation. Recent advancements in quantum hardware have introduced mid-circuit measurements and reset… [truncated]*

* **2210.08039** — Qubit-reuse compilation with mid-circuit measurement and reset
  *A number of commercially available quantum computers, such as those based on trapped-ion or superconducting qubits, can now perform mid-circuit measurements and resets. In addition to being crucial for quantum error correction, this capability can help reduce the number of qubits… [truncated]*

* **2205.00724** — Dynamic Qubit Routing with CNOT Circuit Synthesis for Quantum Compilation
  *Many quantum computers have constraints regarding which two-qubit operations are locally allowed. To run a quantum circuit under those constraints, qubits need to be mapped to different quantum registers, and multi-qubit gates need to be routed accordingly. Recent developments ha… [truncated]*

* **1811.08985** — On the Influence of Initial Qubit Placement During NISQ Circuit Compilation
  *Noisy Intermediate-Scale Quantum (NISQ) machines are not fault-tolerant, operate few qubits (currently, less than hundred), but are capable of executing interesting computations. Above the quantum supremacy threshold (approx. 60 qubits), NISQ machines are expected to be more powe… [truncated]*

* **1712.08254** — T-count and Qubit Optimized Quantum Circuit Design of the Non-Restoring Square Root Algorithm
  *Quantum circuits for basic mathematical functions such as the square root are required to implement scientific computing algorithms on quantum computers. Quantum circuits that are based on Clifford+T gates can easily be made fault tolerant but the T gate is very costly to impleme… [truncated]*

## Open web (langsearch) — leads, never evidence

* [IonQ | How We Achieved Our 2024 Performance Target of #AQ 35](https://ionq.com/blog/how-we-achieved-our-2024-performance-target-of-aq-35)
  But hardware enhancements are only one part of the story: we also boosted the performance of our compiler. In our #AQ 29 results, we were depth-limited by two circuit families in the #AQ repository: Monte Carlo (MC) and Amplitude Estimation (AE) circuits. To pass #AQ 35, we need to pass the MC and A

* [ReQWIRE: Reasoning about Reversible Quantum Circuits](https://quics.netlify.app/publications/reqwire-reasoning-about-reversible-quantum-circuits)
  ReQWIRE: Reasoning about Reversible Quantum Circuits

Abstract

Common quantum algorithms make heavy use of ancillae: scratch qubits that are initialized at some state and later returned to that state and discarded. Existing quantum circuit languages let programmers assert that a qubit has been retu

* [Quantum Computer Patents](https://byczeklaw.com/quantum-patents.html)
  Microsoft Evaluating Quantum Computing Circuits in View of the Resource Costs of a Quantum Algorithm 9/12/2023 (

US 11,755,682) [20 Claims, 12 Drawing Sheets]

Figure Description: shows a circuit for the n-th Newton iteration of computing of the inverse square root of a variable in accordance with 

* [On the Complexity of the Circuit Width Problem](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.TQC.2026.7)
  On the Complexity of the Circuit Width Problem

Abstract

Montanaro associated to every quantum circuit over the gate set {H,Z,CZ,CCZ} a degree-three polynomial over F2, and showed that the strong simulation cost of the circuit is governed by the minimum number of qubit wires needed to realize that 

* [Overhaul top-level README and convert to Markdown (#6988) · quantumlib/Cirq@d936ee3 · GitHub](https://github.com/quantumlib/Cirq/commit/d936ee32954dc9ee8d2719151d75774b521a3ec0)
  25 +[Community](#community) –

26 +[Citing Cirq](#citing-cirq) –

27 +[Contact](#contact)

28 +

29 +</div>

30 +

31 +## Features

32 +

33 +Cirq provides useful abstractions for dealing with today’s [noisy

34 +intermediate-scale quantum](https://arxiv.org/abs/1801.00862) (NISQ) computers,

35 +wh

* [](https://eejournal.ktu.lt/index.php/elt/citationstylelanguage/get/acs-nano?issueId=642&publicationId=16221&submissionId=18717)
  (1)

Luo, J.; Huang, Q.; Luo, H.; Zhi, Y.; Wang, X. Hardware Implementation of Single Iterated Multiplicative Inverse Square Root.

ELEKTRON ELEKTROTECH

2017

,

23

(4), 18-23.

https://doi.org/10.5755/j01.eie.23.4.18717

.

* [Circuit Architecture](https://deepwiki.com/lzq192921/T-typeAES/2.1-circuit-architecture)
  The multi_inverse_1() and multi_inverse_2() functions implement the multiplicative inverse operation in the finite field GF(28), which is the core of the S-box operation. These circuits compose several of the basic components in a specific order.

Sources: W-type S-box.ipynb228-333

The repository p

* [(PDF) Efficient design of a quantum absolute-value circuit using Clifford+T gates](https://www.academia.edu/90790974/Efficient_design_of_a_quantum_absolute_value_circuit_using_Clifford_T_gates)
  Quantum circuits for basic mathematical functions such as the square root are required to implement scientific computing algorithms on quantum computers. Quantum circuits that are based on Clifford+T gates can easily be made fault tolerant, but the T gate is very costly to implement. As a result, re

## Kaggle

### datasets (10)

* `markbarney/vqcc-decoder-private-salt-odds` (, 44645 B, 2026-12-06T10:31:35.790000)
  VQCC decoder private-salt odds (results only)
* `adisak/vqcc-local-edit-audit-of-public-circuits` (, 159139 B, 2026-12-02T06:15:27.033000)
  VQCC Local-Edit Audit of Public Circuits
* `aakashhowlader/no-bodies-mix17-vqcc-33-17035` (, 69612440 B, 2026-11-23T05:24:57.197000)
  No Bodies Mix17 · VQCC 33.17035
* `varianceofx/vqcc-nov20-upgrade` (, 20428324 B, 2026-11-20T07:46:07.377000)
  VQCC 28.24295 upgrade members (SHA-256 pinned)
* `srinath2495/vqcc-portfolio-v26-artifacts` (, 22345271 B, 2026-11-18T08:35:28.053000)
  VQCC portfolio v26 artifacts
* `srinath2495/vqcc-portfolio-v23-artifacts` (, 1533069 B, 2026-11-17T15:43:38.030000)
  VQCC portfolio v23 artifacts
* `matousakura/best-of-public-portfolio` (, 1569454 B, 2026-11-12T02:25:05.057000)
  24.67x portfolio + Apache-2.0 source & receipts
* `malachiwmoody/vqcc-lb-24-7928-public-circuits` (, 25139950 B, 2026-11-11T07:36:42.490000)
  VQCC LB 24.7928 public circuits
* `dmitriigluzdov/vqcc-femoco-public-factorization` (, 388653853 B, 2026-11-07T12:26:12.307000)
  VQCC FeMoCo Angle Words
* `ahoirg/qcc-reproducible-circuit-assets` (, 27164756 B, 2026-11-03T22:02:58.173000)
  QCC Reproducible Circuit Assets
### kernels (8)

* `evgendvorkin/google-quantum-ai-deep-eda-with-analogies` (Дворкин Евгений Владимирович,  B, 2026-12-06T13:12:32.410000)
  🧠 Google Quantum AI | Deep EDA with Analogies
* `ozertuu/google-quantum-ai-vqcc-33-62521-sota-apex` (Ertuğrul Özer,  B, 2026-12-06T15:35:44.917000)
  Google Quantum AI VQCC 33.62521 SOTA Apex
* `alexchilton/24-94-lb-verified-three-task-portfolio` (alex chilton,  B, 2026-11-15T05:03:20.680000)
  24.94 LB: Verified Three-Task Portfolio
* `dmitriigluzdov/quantum-circuit-compilation-from-source` (Dmitrii Gluzdov,  B, 2026-11-07T12:30:28.467000)
  Quantum Circuit Compilation from Source
* `prvsiyan/verifier-guided-quantum-circuit-optimization` (prvsiyan,  B, 2026-12-07T01:31:45.423000)
  Verifier-Guided Quantum Circuit Optimization
* `ahmedberatozer/quantum-ai-df-thc-group-compression` (Ahmed Berat Özer,  B, 2026-11-06T20:13:34.513000)
  Quantum AI - DF-THC Group Compression
* `somejoint/quantum-circuits-24-65-local-gm-chem-refit` (Agniv Banerjee,  B, 2026-11-04T21:35:06.110000)
  Quantum Circuits | 24.65 Local GM: Chem Refit
* `mizeroluckygall/qcc-chemistry-37q-invsqrt` (Mizero Lucky Gall,  B, 2026-11-29T05:19:51.800000)
  QCC | Chemistry & 37Q InvSqrt

