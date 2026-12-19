# Model-driven search: source-code repo with a reversible Reed-Solomon decoder generator and exact evaluator to turn into a DQI circuit candidate

run 2026-12-19 06:29:48 (UTC) — `harness/need_search.py`

## arXiv (fresh only)

*nothing new — every hit is already in `work/LIT_CACHE.md` or the seen-state.*

## Source repos (github) — generator + evaluator leads

* [andigu/uncompute](https://github.com/andigu/uncompute) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  This task applies the phase that a Reed–Solomon decoder supplies inside decoded quantum interferometry (DQI). The instance is the optimal polynomial intersection (OPI) instance of Khattar et al. (2025), arXiv:2510.10967. The circuit acts on the 840-qubit syndrome register: 70 field symbols

* [BankNatchapol/DQI-Circuit](https://github.com/BankNatchapol/DQI-Circuit) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  This repository provides an implementation of the Decoded Quantum Interferometry (DQI) algorithm originally introduced in arXiv:2408.08292. Detailed implementation choices, performance benchmarks, and extensions are described in our paper "Quantum Circuit Design for Decoded Quantum Interferometry" (

* [corcondor/gvqcc](https://github.com/corcondor/gvqcc) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  Google Quantum AI — Verifiable Quantum Circuit Compilation の DQI 課題に向けた、回路解析と有限体演算の検証コードです。

2026-11-14には、実際の公開 821bf8d157c0 回路を改良し、公式DQI検証コードの102,400ショット検証まで実施しました。大きい回路ファイルは再現スクリプトで取得・生成します。 ... 検証結果の原本コピーは v2_candidate_full102400.json にあります。公式検証コードは変更せず、ローカルのKickmix 1.0.0で実行しました。 ... DQIは検証済みe986

* [xizhuwang/Reed-Solomon-decoder](https://github.com/xizhuwang/Reed-Solomon-decoder) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  This repository contains a de-identified public RTL and software model for a Reed-Solomon protected HBMPIM data path. The public tree intentionally excludes all foundry collateral, memory compiler models, physical-design scripts, signoff decks, generated layout databases, and personal

* [dorpetrovic/Reed-Solomon](https://github.com/dorpetrovic/Reed-Solomon) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  A complete Reed-Solomon encoder and decoder implemented from scratch in C++, including Galois Field arithmetic, polynomial operations, Berlekamp-Massey algorithm, and Good-Thomas Fast Fourier Transform. ... ├── MultiplicationTable()     builds GF(1024) multiply/inverse lookup tables
├── buildAlphaPo

## Kaggle

### datasets (20)

* `allenwells/robot-training-job-market-open-roles-and-pay` (, 7024 B, 2026-12-19T05:38:05.920000)
  Robot-Training Job Market: Open Roles and Pay
* `aslanahmedov/self-driving-carbehavioural-cloning` (, 18420532 B, 2026-12-19T03:28:37.447000)
  Self Driving Car
* `lilambd/world-ai-signals` (, 11719956 B, 2026-12-19T00:20:28.410000)
  World AI Signals (daily)
* `kunald06/kubescape-manifest-fixer-dataset-v2` (, 29413871 B, 2026-12-18T22:39:29.523000)
  kubescape-manifest-fixer-dataset-v2
* `keving1309/pawpulse-repo-pack` (, 4176104 B, 2026-12-18T20:06:02.793000)
  PawPulse Synthetic Repo Pack: Data, Models, Code
* `haileycheng/hugging-face-hub-datasets` (, 58468292 B, 2026-12-17T06:07:26.610000)
  Hugging Face Hub Datasets: Downloads and Licenses
* `sonika20000002/agentrule-auditor-bench` (, 428136 B, 2026-12-17T03:52:22.877000)
  AgentRule-Auditor benchmark v1
* `joelprince1/tetrascribe-data` (, 256613004 B, 2026-12-16T21:11:40.790000)
  TetraScribe: intent to Tetragon policy
* `receiptmakercompany/state-tax-data` (, 24464 B, 2026-12-16T19:01:04.147000)
  Phone Bill, Essentials and Alcohol Taxes by State
* `haileycheng/llm-evaluation-results-every-eval-ever` (, 1975960 B, 2026-12-16T01:29:56.413000)
  LLM Evaluation Results: Every Eval Ever
* `albermalikmalber/issue-pilot-dataset` (, 2079837 B, 2026-12-15T21:03:26.713000)
  Issue Pilot GitHub Issues Dataset
* `swiftbotlabs/done-check-adapted` (, 4604102 B, 2026-12-15T17:26:57.430000)
  Done Check adapted dataset
* `artafather/tedx-talks-speaking-pace` (, 300109010 B, 2026-12-15T15:09:09.480000)
  TEDx Talks Speaking Pace (WPM per 10 s)
* `sudheervallandas/policyswapbench` (, 124410 B, 2026-12-15T01:53:10.487000)
  PolicySwapBench: Guardrail Policy-Swap Benchmark
* `plastictime/open-source-ai-github-weekly-tracker` (, 22872992 B, 2026-12-14T17:29:06.183000)
  Open-Source AI on GitHub: Weekly Repo Tracker
* `hostedmcp/mcp-servers-dataset` (, 10521378 B, 2026-12-13T06:37:16.760000)
  MCP Servers, Agent Skills and Claude Plugins
* `arsalankaleem/swe-inject-steps` (, 108299 B, 2026-12-12T19:59:43.677000)
  SWE-Inject-Steps: Coding-Agent Prompt Injection
* `ipinfo/ipinfo-country-asn` (, 41717241 B, 2026-12-12T11:22:22.907000)
  IPinfo - IP to Country and ASN Data
* `devanxhh/claimsense-health-claims` (, 2524736 B, 2026-12-11T20:10:49.687000)
  ClaimSense: Indian Health Claim Docs to JSON
* `rashedrana/germany-energy-transition-2000-2024` (, 282890 B, 2026-12-11T19:34:13.103000)
  Germany Energy Transition, 2000-2024
### kernels (5)

* `alexchilton/24-94-lb-verified-three-task-portfolio` (alex chilton,  B, 2026-11-15T05:03:20.680000)
  24.94 LB: Verified Three-Task Portfolio
* `mliston/vqcc-verified-three-task-set-32-30740` (Matt Liston,  B, 2026-11-20T23:53:39.497000)
  VQCC verified three-task set 32.30740
* `shadab80k/kickmix-quantum-circuit-optimization` (Mohd Shadab,  B, 2026-11-16T11:29:24.633000)
  Kickmix Quantum Circuit Optimization
* `alexchilton/qcc-dqi-port-private` (alex chilton,  B, 2026-10-24T17:13:53.270000)
  QCC dqi port private
* `haoxiangxuexi/exp-206-qc-portfolio24` (suhan,  B, 2026-11-03T03:00:46.477000)
  exp-206-qc-portfolio24

