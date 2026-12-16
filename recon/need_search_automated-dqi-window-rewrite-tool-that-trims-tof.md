# Model-driven search: automated DQI window-rewrite tool that trims Toffolis and re-verifies at multiple salts

run 2026-12-16 04:27:22 (UTC) — `harness/need_search.py`

## arXiv (fresh only)

*nothing new — every hit is already in `work/LIT_CACHE.md` or the seen-state.*

## Source repos (github) — generator + evaluator leads

* [andigu/uncompute](https://github.com/andigu/uncompute) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  The circuit acts on the 840-qubit syndrome register: 70 field symbols of 12 bits each. On a superposition of syndromes, the basis-state signs become the relative phases that drive the DQI interference.  ... The generator truncates the stream to 6143 bytes and packs it little-endian into 49140

* [corcondor/gvqcc](https://github.com/corcondor/gvqcc) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  | 平均Toffoli数 | 382115.5671582031 |
| ローカルDQIコスト | 359753461767.22644 |
| 信頼度設定 / salt / seed | log2\_delta=-128 / 空文字 / 既定値 | ... 元回路の平均Toffoli数382599.9932617188に対し、v2は382115.5671582031で、平均 484.426103515625 Toffoli削減、DQIコスト0.1266142478%改善 です。内訳は無条件のCCX削減480と、gauge変更による平均4.426103515625です。比較にはv2の通常の回路

* [BankNatchapol/DQI-Circuit](https://github.com/BankNatchapol/DQI-Circuit) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  This repository provides an implementation of the Decoded Quantum Interferometry (DQI) algorithm originally introduced in arXiv:2408.08292. Detailed implementation choices, performance benchmarks, and extensions are described in our paper "Quantum Circuit Design for Decoded Quantum Interferometry" (

* [tatra-labs/kickmix-arena](https://github.com/tatra-labs/kickmix-arena) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  Write a Python program that builds a reversible circuit; the arena proves it correct on thousands of random inputs and scores it by Toffolis × qubits. No quantum computer, no dependencies.

In seven of eight tasks the discovered circuits beat the state of the art in both Toffoli count and qubit coun

* [MaricelPS/verifiable-quantum-compilation](https://github.com/MaricelPS/verifiable-quantum-compilation) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  Own circuits for the Google Quantum AI verifiable compilation challenge: FeMoCo Hamiltonian compression, 1/√x phasing and a tower-field Reed–Solomon decoder for DQI.  ... The reference computes 1/√x with Newton–Raphson. The replacement normalizes x bit by bit, reads a 256-entry table of piecewise-qu

## Kaggle

### datasets (20)

* `manwithacat/vqcc-apache-public-picks` (, 173945485 B, 2026-12-16T03:50:56.133000)
  VQCC Apache Public Circuits: Current Picks
* `manwithacat/vqcc-apache-public-circuits` (, 14007296201 B, 2026-12-15T18:01:52.197000)
  VQCC public circuits (Apache-2.0)
* `prvsiyan/vqcc-frontier-components` (, 159305218 B, 2026-12-15T17:55:43.110000)
  VQCC verified components, V60 and tables
* `hendrichscullen/google-qcc-verifier-atlas-salt-ledger` (, 438721 B, 2026-12-15T17:49:01.440000)
  Google QCC — Verifier Atlas & Salt Ledger
* `evgendvorkin/proba-2` (, 159368768 B, 2026-12-15T15:59:52.057000)
  SOL | Quantum Circuit Atlas
* `ozertuu/quantum-sim-linalg-cache` (, 159348195 B, 2026-12-15T05:49:33.183000)
  Quantum Sim Linalg Cache
* `manwithacat/kickmix-engine-wheels` (, 1283183 B, 2026-12-14T08:02:08.137000)
  kickmix-engine wheels (offline install)
* `ghazarosbarseghyan91/vqcc-33-29009-portfolio-and-ablation` (, 2553855294 B, 2026-12-14T06:07:52.327000)
  VQCC 33.29009 portfolio and ablation parts
* `manwithacat/vqcc-chemistry-negative-results` (, 489219 B, 2026-12-13T17:12:47.337000)
  VQCC Negative Results
* `rdaccel/qcc-33-63239-bundle-areebbb` (, 159349897 B, 2026-12-13T13:51:13.260000)
  QCC 33.63239 bundle (areebbb)
* `kutomiy/vqcc-parent-dqi-apex-chemistry-archive` (, 159352387 B, 2026-12-13T00:45:09.993000)
  VQCC parent DQI + Apex V5 chemistry archive
* `franciscoangulo/fran-quantum-lab-blender-and-slides` (, 6273287 B, 2026-12-11T12:51:58.860000)
  Fran Quantum Lab - Blender and Slides
* `rdaccel/qcc-33-62699-bundle-areebbb` (, 159330365 B, 2026-12-10T05:54:13.197000)
  QCC 33.62699 bundle (areebbb)
* `manwithacat/vqcc-own-circuit-generators` (, 178448188 B, 2026-12-09T03:17:39.270000)
  VQCC public circuit generators
* `manvenderraparia/vqcc-33-62344-submission-and-negative-results` (, 123669792 B, 2026-12-06T19:59:19.877000)
  VQCC 33.62344 submission + negative results
* `rdaccel/qcc-33-62343-bundle-ozertuu` (, 159246735 B, 2026-12-05T02:39:46.187000)
  QCC 33.62343 bundle (ozertuu)
* `asteriospanoras/qcc-circuit-atlas` (, 1198676136 B, 2026-12-04T22:31:18.880000)
  QCC Circuit Atlas + Verified Refit Toolkit
* `manwithacat/vqcc-hedge-wizardry` (, 542182245 B, 2026-12-03T01:07:02.540000)
  VQCC Hedge Wizardry
* `konradbhopenottaken/qcc-light-mu-selector-dqi` (, 85887684 B, 2026-12-02T15:03:01.270000)
  QCC light MU selector DQI
* `rdaccel/qcc-33-40543-bundle-areebbb` (, 159300423 B, 2026-12-02T12:17:39.620000)
  QCC 33.40543 bundle (areebbb)
### kernels (5)

* `ozertuu/25-295-i-m-better-verified-sota-portfolio` (Ertuğrul Özer,  B, 2026-11-10T23:39:53.150000)
  25.295+ I'M BETTER! | Verified SOTA Portfolio
* `syed3000/vqcc-24-43-portfolio` (Syed Asad Ali,  B, 2026-11-03T17:34:47.623000)
  VQCC 24.43 Portfolio
* `anglolodorf/qcc-agentic-qwen-sota-portfolio` (ANGOUAH,  B, 2026-11-03T12:45:11.470000)
  QCC Agentic Qwen SOTA Portfolio
* `jeffemerson/28-071-44-qubit-stack-our-and-merge-cut` (jeff emerson,  B, 2026-11-15T19:34:03.920000)
  28.071: 44-Qubit Stack + Our AND-Merge Cut
* `avikdas567/fiat-shamir-quantum-subroutine-spacetime-co-design` (Avik Das,  B, 2026-11-15T18:46:02.507000)
  Fiat-Shamir Quantum Subroutine Spacetime Co-Design

