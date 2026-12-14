# Model-driven search: automated DQI window-rewrite tool that trims Toffolis and re-verifies at multiple salts

run 2026-12-14 07:13:36 (UTC) — `harness/need_search.py`

## arXiv (fresh only)

* **doi:10.64898/2026.08.28.747856** — Automated wildlife re-identification by merging information from multiple body parts: A case study in sea turtles
  *Abstract Wildlife re-identification (re-ID) is a widely used and powerful tool with diverse applications in animal ecology and conservation. Current automated methods typically operate on single images of a single body part of the animal. However, a single encounter may contain multiple images capturing different body regions, each providing complementary individual-specific information. In contrast to automated appr*

## Source repos (github) — generator + evaluator leads

* [andigu/uncompute](https://github.com/andigu/uncompute) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  This task applies the phase that a Reed–Solomon decoder supplies inside decoded quantum interferometry (DQI). The circuit acts on the 840-qubit syndrome register: 70 field symbols of 12 bits each. On a superposition of syndromes, the basis-state signs become the relative phases that drive the

* [corcondor/gvqcc](https://github.com/corcondor/gvqcc) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  | 平均Toffoli数 | 382115.5671582031 |
| ローカルDQIコスト | 359753461767.22644 |
| 信頼度設定 / salt / seed | log2\_delta=-128 / 空文字 / 既定値 | ... 元回路の平均Toffoli数382599.9932617188に対し、v2は382115.5671582031で、平均 484.426103515625 Toffoli削減、DQIコスト0.1266142478%改善 です。内訳は無条件のCCX削減480と、gauge変更による平均4.426103515625です。比較にはv2の通常の回路

* [BankNatchapol/DQI-Circuit](https://github.com/BankNatchapol/DQI-Circuit) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  This repository provides an implementation of the Decoded Quantum Interferometry (DQI) algorithm originally introduced in arXiv:2408.08292. Detailed implementation choices, performance benchmarks, and extensions are described in our paper "Quantum Circuit Design for Decoded Quantum Interferometry" (

* [manwithacat/vqcc-tools](https://github.com/manwithacat/vqcc-tools) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  The competition scores three fixed tasks compiled to kickmix circuits: invsqrt, dqi and dfthcsos (FeMoCo chemistry). 

- **QHDL** (scripts/qhdl.py + scripts/qhdl\_\*.py): one agent-facing command line that answers questions about a .kmb /.kmx circuit (width peak, executed Toffolis, what a block of o

* [tatra-labs/kickmix-arena](https://github.com/tatra-labs/kickmix-arena) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  Write a Python program that builds a reversible circuit; the arena proves it correct on thousands of random inputs and scores it by Toffolis × qubits. No quantum computer, no dependencies.

In seven of eight tasks the discovered circuits beat the state of the art in both Toffoli count and qubit coun

## Kaggle

### datasets (20)

* `pablodiegoo/google-quantum-compilation-verified-circuits-atlas` (, 31503 B, 2026-12-14T06:27:16.477000)
  Google Quantum Verified Circuits Atlas
* `ghazarosbarseghyan91/vqcc-33-29009-portfolio-and-ablation` (, 2553855294 B, 2026-12-14T06:07:52.327000)
  VQCC 33.29009 portfolio and ablation parts
* `manwithacat/vqcc-apache-public-circuits` (, 13344800567 B, 2026-12-14T05:14:37.073000)
  VQCC public circuits (Apache-2.0)
* `manwithacat/vqcc-apache-public-picks` (, 173913593 B, 2026-12-14T04:19:01.300000)
  VQCC Apache Public Circuits: Current Picks
* `prvsiyan/vqcc-frontier-components` (, 159322180 B, 2026-12-14T03:59:53.910000)
  VQCC verified components, V60 and tables
* `ozertuu/quantum-sim-linalg-cache` (, 159318191 B, 2026-12-14T02:24:59.203000)
  Quantum Sim Linalg Cache
* `manwithacat/vqcc-chemistry-negative-results` (, 489219 B, 2026-12-13T17:12:47.337000)
  VQCC Negative Results
* `rdaccel/qcc-33-63239-bundle-areebbb` (, 159349897 B, 2026-12-13T13:51:13.260000)
  QCC 33.63239 bundle (areebbb)
* `evgendvorkin/proba-2` (, 159421543 B, 2026-12-13T09:32:40.483000)
  SOL | Quantum Circuit Atlas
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
* `adisak/vqcc-dqi-failed-shot-audit-48-salts` (, 4517 B, 2026-12-02T06:38:42.870000)
  VQCC DQI Failed-Shot Audit (48 Salts)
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

