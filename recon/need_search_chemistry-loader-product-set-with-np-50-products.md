# Model-driven search: chemistry loader product set with nP<=50 products (GM~36.0) on 1219-address/35-bit loader; proven achievable privately (board #1=36.4) but no public construction

run 2026-12-16 05:01:39 (UTC) — `harness/need_search.py`

## arXiv (fresh only)

* **2610.06076** — Quantum data loading from the learned shared structure of real signals
  *Preparing quantum states from classical data can cost more than the computation they serve; most loaders tailor a circuit to each input. Here we show that the signals of a real dataset share structure that can be learned once and reused. Our quantum-native loader learns a low-dim… [truncated]*

* **2602.02165** — AQER: a scalable and efficient data loader for digital quantum computers
  *Digital quantum computing promises to offer computational capabilities beyond the reach of classical systems, yet its capabilities are often challenged by scarce quantum resources. A critical bottleneck in this context is how to load classical or quantum data into quantum circuit… [truncated]*

* **2305.05993** — Private Product Computation using Quantum Entanglement
  *In this work, we show that a pair of entangled qubits can be used to compute a product privately. More precisely, two participants with a private input from a finite field can perform local operations on a shared, Bell-like quantum state, and when these qubits are later sent to a… [truncated]*

* **2003.08291** — Novel methods to construct nonlocal sets of orthogonal product states in arbitrary bipartite high-dimensional system
  *Nonlocal sets of orthogonal product states (OPSs) are widely used in quantum protocols owing to their good property. Thus a lot of attention are paid to how to construct a nonlocal set of orthogonal product states though it is a difficult problem. In this paper, we propose a nove… [truncated]*

* **0903.3920** — Public and private communication with a quantum channel and a secret key
  *We consider using a secret key and a noisy quantum channel to generate noiseless public communication and noiseless private communication. The optimal protocol for this setting is the publicly-enhanced private father protocol. This protocol exploits random coding techniques and "… [truncated]*

## Source repos (github) — generator + evaluator leads

* [automatedchemistry/chemunited-core](https://github.com/automatedchemistry/chemunited-core) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  chemunited-core is the shared schema and runtime-model layer for the ChemUnited stack. It gives downstream packages a consistent way to describe equipment, inter-component connections, internal topology, and unit-aware physical quantities. ... | ComponentMode / ComponentData | Base component contrac

* [12zys/NoP-Generator](https://github.com/12zys/NoP-Generator) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  NoP Generator uses functional blocks, traffic requirements and a technology library to synthesize chiplet partitions, process assignments, routed topologies and package floorplans. It supports 2.5D interconnects and 3D stacking.

| Build the CLI | Bash, CMake 3.18+, Make or Ninja, a C++17 compiler, 

* [Laboratoire-de-Chemoinformatique/ChemographyKit](https://github.com/Laboratoire-de-Chemoinformatique/ChemographyKit) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  ChemographyKit is a comprehensive Python library for exploring chemical space and high-dimensional data using Generative Topographic Mapping (GTM). GTM is a probabilistic dimensionality reduction technique that creates non-linear mappings from high-dimensional data spaces to interpretable low-dimens

* [tsudalab/CRYSIM](https://github.com/tsudalab/CRYSIM) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  The package comprises four parts: encoder and decoder for integer encoding, regressor, solver and evaluator.

Encoder and decoder, located at the src/onehot directory, implement the method of encoding crystal information (lattice parameters, symmetry information, fractional coordinates) using binary

* [mbzuai-nlp/ChemLab-Assets](https://github.com/mbzuai-nlp/ChemLab-Assets) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  Each asset is one specific commercial instrument, chosen from a survey of 200 instruments and modules used in university chemistry teaching and research, and built from published brochures, manuals and papers. The models reproduce documented behaviour; they are not manufacturer CAD and have not been

## Kaggle

### datasets (22)

* `asteriospanoras/qcc-circuit-atlas` (, 1198676136 B, 2026-12-04T22:31:18.880000)
  QCC Circuit Atlas + Verified Refit Toolkit
* `busyaprime/33-qcc-v8-members` (, 42295487 B, 2026-11-11T10:42:58.523000)
  33 QCC V8 members
* `michaelrustad/vqcc-dfthc-r10-merged-groups` (, 6039510 B, 2026-10-28T08:28:05.167000)
  VQCC DF-THC R10 merged-group factorization
* `manwithacat/vqcc-apache-public-circuits` (,  B, 2026-12-16T03:43:54.677000)
  VQCC public circuits (Apache-2.0)
* `rdaccel/qcc-33-63341-bundle-ozertuu` (, 159287209 B, 2026-12-14T07:02:50.987000)
  QCC 33.63341 bundle (ozertuu)
* `ghazarosbarseghyan91/vqcc-33-29009-portfolio-and-ablation` (, 2553855294 B, 2026-12-14T06:07:52.327000)
  VQCC 33.29009 portfolio and ablation parts
* `rdaccel/qcc-33-63239-bundle-areebbb` (, 159349897 B, 2026-12-13T13:51:13.260000)
  QCC 33.63239 bundle (areebbb)
* `manwithacat/bltc-kit` (, 186120 B, 2026-12-13T12:28:11.493000)
  BLTC kit: open toolset for chemistry loaders
* `c0nn1e/casmi26-spectrum-scorer-np4ens` (, 151352928 B, 2026-12-10T16:48:58.333000)
  CASMI26 natural-product-weighted spectrum scorer
* `rdaccel/qcc-33-40543-bundle-areebbb` (, 159300423 B, 2026-12-02T12:17:39.620000)
  QCC 33.40543 bundle (areebbb)
* `adisak/vqcc-local-edit-audit-of-public-circuits` (, 159139 B, 2026-12-02T06:15:27.033000)
  VQCC Local-Edit Audit of Public Circuits
* `rdaccel/qcc-33-32790-bundle-areebbb` (, 159302120 B, 2026-12-02T02:02:23.430000)
  QCC 33.32790 bundle (areebbb)
* `manwithacat/vqcc-private-dqi-candidates` (, 62713041 B, 2026-12-01T05:05:47.200000)
  VQCC Quantum Voodoo
* `rdaccel/qcc-33-31439-bundle-goodpjw2008` (, 115758389 B, 2026-11-30T08:08:02.757000)
  QCC 33.31439 bundle (goodpjw2008)
* `rdaccel/qcc-33-29012-bundle-goodpjw2008` (, 82967542 B, 2026-11-28T09:16:14.147000)
  QCC 33.29012 bundle (goodpjw2008)
* `rdaccel/qcc-33-25906-bundle-goodpjw2008` (, 83002663 B, 2026-11-27T07:07:05.127000)
  QCC 33.25906 bundle (goodpjw2008)
* `arsen123/qcc-hash-pinned-verification-harness` (, 101101 B, 2026-11-24T19:38:30.713000)
  QCC Decoder Ablation: 409600 Paired Shots
* `rdaccel/qcc-33-13877-bundle-leotang09` (, 82920108 B, 2026-11-22T13:08:51.003000)
  QCC 33.13877 bundle (leotang09)
* `aurlienplissier/protein-ligand-dms` (, 167262602 B, 2026-11-21T21:17:55.027000)
  Protein-Ligand DMS, BindingDB & BioLiP Benchmark
* `syed3000/vqcc-own-circuit-portfolio` (, 182835223 B, 2026-11-20T22:31:21.850000)
  VQCC Own-Circuit Portfolio
* `dziyanavalenta/q2026-v154-chemistry-generator` (, 68188501 B, 2026-11-20T20:59:53.197000)
  Q2026 v154 chemistry generator
* `yatinintelligence/vqcc-31-68189-gauge-rotated-chemistry-table` (, 1207789 B, 2026-11-20T19:35:27.703000)
  VQCC 31.68189 gauge-rotated chemistry table
### kernels (5)

* `alexchilton/24-94-lb-verified-three-task-portfolio` (alex chilton,  B, 2026-11-15T05:03:20.680000)
  24.94 LB: Verified Three-Task Portfolio
* `alexchilton/33-64-lb-which-circuits-survive-private-salt` (alex chilton,  B, 2026-12-16T02:47:05.673000)
  33.64 LB | Which Circuits Survive Private Salt?
* `prvsiyan/verifier-guided-quantum-circuit-optimization` (prvsiyan,  B, 2026-12-10T14:31:17.053000)
  Verifier-Guided Quantum Circuit Optimization
* `evgendvorkin/google-quantum-ai-deep-eda-with-analogies` (Дворкин Евгений Владимирович,  B, 2026-12-15T16:05:01.247000)
  🧠 Google Quantum AI | Deep EDA with Analogies
* `manwithacat/the-real-150k-was-the-friends-we-made` (manwithacat,  B, 2026-12-16T03:52:06.287000)
  The Real $150K Was the Friends We Made

