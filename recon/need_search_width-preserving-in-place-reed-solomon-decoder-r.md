# Model-driven search: width-preserving in-place Reed-Solomon decoder reversible circuit under 865 qubits generator source code

run 2026-12-08 06:04:58 (UTC) — `harness/need_search.py`

## Source repos (github) — generator + evaluator leads

* [xizhuwang/Reed-Solomon-decoder](https://github.com/xizhuwang/Reed-Solomon-decoder) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  This repository contains a de-identified public RTL and software model for a Reed-Solomon protected HBMPIM data path. The public tree intentionally excludes all foundry collateral, memory compiler models, physical-design scripts, signoff decks, generated layout databases, and personal

* [andigu/uncompute](https://github.com/andigu/uncompute) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  This task applies the phase that a Reed–Solomon decoder supplies inside decoded quantum interferometry (DQI). The circuit acts on the 840-qubit syndrome register: 70 field symbols of 12 bits each. On a superposition of syndromes, the basis-state signs become the relative phases that drive the

* [IgorBZ427/Reed-Solomon](https://github.com/IgorBZ427/Reed-Solomon) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  genvar r;
assign syndrome_reversed [r] = syndrome [SYMB_WIDTH* (2*T-r)-1:SYMB_WIDTH* (2*T-r-1)];
genvar i, j;
for (i = 0; i < 2*T; i = i + 1) begin: init_syndrome
assign delta [0] [i] = syndrome_reversed [i];
for (i = 2*T; i < 3*T; i = i + 1) begin: init_zeros
assign delta [0] [i] = {SYMB_WIDTH {1'b

*dropped 1 stale/dead repo hit(s) (verified against the live GitHub API): `qarena-ai/rslocator` — do NOT enqueue these.*

