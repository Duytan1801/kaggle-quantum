# Model-driven search: the private mechanism behind competition scores above 34.16 on google-verifiable-quantum-circuit-compilation

run 2026-12-15 08:08:21 (UTC) — `harness/need_search.py`

## arXiv (fresh only)

*nothing new — every hit is already in `work/LIT_CACHE.md` or the seen-state.*

## Source repos (github) — generator + evaluator leads

* [zikuanqi/google-verifiable-quantum-circuit-compilation](https://github.com/zikuanqi/google-verifiable-quantum-circuit-compilation) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  Google Quantum AI 举办的比赛,总奖金 $150,000。目标:优化 容错量子算法中占主导成本的子程序电路,降低 空间-时间成本 (qubits × Toffoli)。核心工具是 kickmix —— 一个 C++20/Python 的电路构建与经典模拟库 (Qualtran 的一部分)。 ... - 每个 x 模拟 64 shots (共 200,540,928 shots),必须 **0 失败**,容差 tol (x) = 2⁻²⁴·β/√x turns (64-bit 定点相位)。
- 评分: S = Q × C,Q = 总 qubit 数,C = 每 shot 平均 T

* [any-context/kaggle-google-quantum-ai](https://github.com/any-context/kaggle-google-quantum-ai) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  The competition scores three independent circuit-compilation benchmarks. The overall score is the geometric mean of the three cost ratios against a reference implementation: ... We showed s can be carried as a compact binary register and re-expanded on demand inside the two control paths that actual

* [manas-vamsi/quantum-circuit-compilation](https://github.com/manas-vamsi/quantum-circuit-compilation) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  Working repository for the Kaggle competition Google Quantum AI - Verifiable Quantum Circuit Compilation. Goal: make three fault-tolerant quantum subroutines cheaper (fewer qubits and Toffoli gates) while a classical verifier still accepts them. Final submission deadline: 2027-01-20, 23:59 UTC. ... 

* [allu0786ansari/Google-Quantum-AI---Verifiable-Quantum-Circuit-Compilation](https://github.com/allu0786ansari/Google-Quantum-AI---Verifiable-Quantum-Circuit-Compilation) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  Working repo for the Kaggle competition. The goal is to beat three reference quantum circuits (scored by geometric mean of baseline cost / our cost) while passing Google's verifiers. ... | invsqrt | Q × (Toffolis + T/4) | Q 260, 7,735 Toffolis, 1 T, 37 rotations | 2,076,774 |
| dqi | R (ε₊) × Q² × T

* [Inzainos/quantum-circuit-compilation](https://github.com/Inzainos/quantum-circuit-compilation) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  Esta es una competición de compilación verificable de circuitos cuánticos organizada por Google Quantum AI (Kaggle, 2026). El objetivo es encontrar compilaciones más pequeñas y rápidas de subrutinas críticas (kickmix circuits) usando agentes de programación AI, optimización clásica y conocimientos a

## Kaggle

### datasets (20)

* `openlandscape/obesity-and-lung-cancer-drug-pipeline-lists` (, 34608 B, 2026-12-12T18:32:07.013000)
  Drug pipeline lists and FDA calendar
* `compbond/us-surety-insurance-switching-rdd-panel` (, 2135796 B, 2026-12-11T05:47:44.513000)
  Insurance Churn & Switching: 149K Natural Exp RDD
* `atoosabiglari/sibuild-hvac-preliminary-research-report` (, 204822 B, 2026-11-13T20:37:34.703000)
  SIBuild HVAC - Preliminary Research Report
* `yaroslavgarashchenko/marching-cubes-reconstruction-of-machine-parts` (, 1388850 B, 2026-11-09T11:44:22.270000)
  Marching Cubes reconstruction of machine parts
* `dmitriigluzdov/gemma-4-serving-and-lora-verification-kit` (, 765667337 B, 2026-11-07T11:53:31.997000)
  Gemma 4 Serving and LoRA Verification Kit
* `tensorust/setaside-capacity-by-psc-family` (, 2973 B, 2026-11-06T16:06:16.327000)
  Set-Aside Work per Enrolled Worker by PSC
* `gastondana/2026-global-aviation-accidents-crashes-jannov` (, 15895 B, 2026-11-03T05:25:57.143000)
  2026 Global Aviation Accidents Crashes (Jan–Nov)
* `bartwoz/groundhound-ast-gate-synthetic-mechanism-demo` (, 77725 B, 2026-10-24T17:18:15.860000)
  GroundHound AST Gate — Synthetic Mechanism Demo
* `luthfimuthathohirin/ai-agent-vulnerability-red-teaming-2026` (, 1030422 B, 2026-10-23T14:46:43.350000)
  AI Agent Vulnerability & Red-Teaming Telemetry
* `chrissyserb/authored-memory-provenance-receipt-standing` (, 258777 B, 2026-10-20T13:37:21.203000)
  Authored-Memory Provenance Receipt Standing™
* `sahilmi07/indian-agricultural-market-prices-and-msp-data` (, 5108 B, 2026-09-05T14:33:35.977000)
  Indian Agricultural Market Prices & MSP Data
* `prathmeshadsod/bondshift-organic-chemistry` (, 44472883 B, 2026-08-12T06:52:26.790000)
  bondshift-organic-chemistry
* `ireddragonicy/news-uad` (, 6713759 B, 2026-06-10T17:44:52.750000)
  News UAD
* `yukikatherina/indonesian-subculture-social-media-visibility` (, 600 B, 2026-06-04T09:54:02.500000)
  Indonesian Subculture Social Media Visibility
* `ryanxatlasai/arc-agi3-traces-v3` (, 19876 B, 2026-05-01T06:22:47.317000)
  arc-agi3-traces-v3
* `reaper0ai/nhamcs-2018-22` (, 2523431 B, 2026-04-21T04:20:41.990000)
  NHAMCS 2018-22
* `andrewhanynady/differential-privacy-optimizer-benchmark` (, 3875097855 B, 2025-07-29T23:00:17.627000)
  Differential-Privacy-Optimizer-Benchmark
* `edmorrellgsk/semantic-kg` (, 1170003 B, 2025-05-14T11:51:31.670000)
  Semantic-KG
* `mlippo/freedom-economic-index` (, 12723 B, 2024-06-01T17:34:34.653000)
  Freedom Economic Index
* `thedevastator/usaid-feed-the-future-activities-data` (, 634253 B, 2023-12-20T10:23:41.280000)
  USAID Feed the Future Activities Data
### kernels (7)

* `manwithacat/the-real-150k-was-the-friends-we-made` (manwithacat,  B, 2026-12-15T06:18:09.413000)
  The Real $150K Was the Friends We Made
* `manwithacat/dqi-salt-check-public-frontier` (manwithacat,  B, 2026-10-31T13:40:08.343000)
  DQI Salt Check: Public Frontier
* `cosmorin/why-1-is-1-gap-analysis-across-6-competitions` (cosmorin,  B, 2026-10-25T14:02:13.750000)
  Why #1 Is #1: Gap Analysis Across 6 Competitions
* `xiatian223/qcc-plateau-toolkit` (xiatian223,  B, 2026-10-27T08:53:16.440000)
  QCC Plateau Toolkit
* `pablodiegoo/google-quantum-compilation-starter-notebook` (Pablo Diego Pereira,  B, 2026-12-03T15:47:32.680000)
  Google Quantum Compilation Starter Notebook
* `pablodiegoo/google-quantum-salt-survival-toffoli-audit` (Pablo Diego Pereira,  B, 2026-12-14T06:27:44.587000)
  Google Quantum Salt Survival Toffoli Audit
* `letusassume/verifiable-quantum-circuit-compilation-three-smal` (Syed Shahed,  B, 2026-11-27T06:40:00.760000)
  Verifiable Quantum Circuit Compilation: three smal

