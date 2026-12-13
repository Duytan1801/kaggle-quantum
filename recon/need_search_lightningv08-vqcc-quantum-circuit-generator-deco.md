# Model-driven search: lightningv08 vqcc quantum circuit generator decoder

run 2026-12-13 07:57:41 (UTC) — `harness/need_search.py`

## Source repos (github) — generator + evaluator leads

* [notsnaykey/vqcc](https://github.com/notsnaykey/vqcc) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  The task: hand in three kickmix circuits (reversible logic + diagonal phases + X-basis measurement) that pass a classical fuzz verifier while using fewer qubits and Toffoli/T gates than Google's reference.  ... Write a generator in tasks/\<name>/ using km.CircuitBuilder, save as .kmb.
Fuzz it locall

* [manwithacat/vqcc-tools](https://github.com/manwithacat/vqcc-tools) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  Circuit-analysis and chemistry tooling for the Kaggle competition Google Quantum AI – Verifiable Quantum Circuit Compilation (VQCC). The competition scores three fixed tasks compiled to kickmix circuits: invsqrt, dqi and dfthcsos (FeMoCo chemistry). 

- **QHDL** (scripts/qhdl.py + scripts/qhdl\_\*.p

* [nasir26/vqcc-kaggle](https://github.com/nasir26/vqcc-kaggle) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  The repository holds a scoring harness that reproduces the Kaggle metric exactly, the scripts that rebuild every submission from public sources, and the studies of each task (cost anatomy, a flip graph search for GF (2^n) multipliers, chemistry shape and copy studies).  ... - dqi c300b06e: the SomeJ

* [UST-QuAntiL/quantum-circuit-generator](https://github.com/UST-QuAntiL/quantum-circuit-generator) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  The quantum circuit generator enables service-based generation of quantum circuit fragments via a REST API. ... - Encodings are used to encode classical data for a quantum computer. The following encodings are currently supported by the quantum circuit generator:
  - Basis encoding
  - Amplitude enc

* [kunalsanga/qmlhep-vqc-architecture-search](https://github.com/kunalsanga/qmlhep-vqc-architecture-search) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  ├── evaluator.py           # Hardware-aware scoring (depth + CNOT penalties)


| MAX\_QUBITS | 3 | Number of qubits per circuit |
| MAX\_LAYERS | 4 | Maximum variational layers |
| ALLOWED\_ROTATIONS | RX, RY, RZ | Single-qubit rotation gate set |
| ENTANGLEMENT\_PATTERNS | none, linear, full | CNOT

*dropped 3 stale/dead repo hit(s) (verified against the live GitHub API): `github.com/LightningV08`, `Norman-Swai/quantum`, `summer_AI_2025/releases` — do NOT enqueue these.*

