# Model-driven search: automated DQI window-rewrite tool that trims Toffolis and re-verifies at multiple salts

run 2026-12-17 08:32:44 (UTC) — `harness/need_search.py`

## arXiv (fresh only)

*nothing new — every hit is already in `work/LIT_CACHE.md` or the seen-state.*

## Source repos (github) — generator + evaluator leads

* [andigu/uncompute](https://github.com/andigu/uncompute) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  This task applies the phase that a Reed–Solomon decoder supplies inside decoded quantum interferometry (DQI). The instance is the optimal polynomial intersection (OPI) instance of Khattar et al. (2025), arXiv:2510.10967. The circuit acts on the 840-qubit syndrome register: 70 field symbols

* [corcondor/gvqcc](https://github.com/corcondor/gvqcc) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  | 平均Toffoli数 | 382115.5671582031 |
| ローカルDQIコスト | 359753461767.22644 |
| 信頼度設定 / salt / seed | log2\_delta=-128 / 空文字 / 既定値 | ... 元回路の平均Toffoli数382599.9932617188に対し、v2は382115.5671582031で、平均 484.426103515625 Toffoli削減、DQIコスト0.1266142478%改善 です。内訳は無条件のCCX削減480と、gauge変更による平均4.426103515625です。比較にはv2の通常の回路

* [manwithacat/vqcc-tools](https://github.com/manwithacat/vqcc-tools) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  The competition scores three fixed tasks compiled to kickmix circuits: invsqrt, dqi and dfthcsos (FeMoCo chemistry). 

- **QHDL** (scripts/qhdl.py + scripts/qhdl\_\*.py): one agent-facing command line that answers questions about a .kmb /.kmx circuit (width peak, executed Toffolis, what a block of o

* [MaricelPS/verifiable-quantum-compilation](https://github.com/MaricelPS/verifiable-quantum-compilation) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  Own circuits for the Google Quantum AI verifiable compilation challenge: FeMoCo Hamiltonian compression, 1/√x phasing and a tower-field Reed–Solomon decoder for DQI.  ... The reference computes 1/√x with Newton–Raphson. The replacement normalizes x bit by bit, reads a 256-entry table of piecewise-qu

* [tatra-labs/kickmix-arena](https://github.com/tatra-labs/kickmix-arena) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  Write a Python program that builds a reversible circuit; the arena proves it correct on thousands of random inputs and scores it by Toffolis × qubits. No quantum computer, no dependencies.

In seven of eight tasks the discovered circuits beat the state of the art in both Toffoli count and qubit coun

## Kaggle

### datasets (0)

### kernels (0)


