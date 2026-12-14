# Model-driven search: Reed Solomon decoder circuit fewer Toffoli gates 900 qubits syndrome Berlekamp Massey in-place

run 2026-12-14 09:16:40 (UTC) — `harness/need_search.py`

## Source repos (github) — generator + evaluator leads

* [dorpetrovic/Reed-Solomon](https://github.com/dorpetrovic/Reed-Solomon) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  A complete Reed-Solomon encoder and decoder implemented from scratch in C++, including Galois Field arithmetic, polynomial operations, Berlekamp-Massey algorithm, and Good-Thomas Fast Fourier Transform. ... └── decoder()
        ├── Syndrome computation    S_k = y(α^k), direct evaluation
        ├──

* [LamprosM-prog/reed-solomon-c](https://github.com/LamprosM-prog/reed-solomon-c) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  A complete Reed-Solomon encoder and decoder implemented from scratch in C, with no external libraries. Built as part of a larger RS + ElGamal protocol project.

- ### RS Decoder — full pipeline:
  - Syndrome computation
  - Berlekamp-Massey (error locator polynomial)
  - Chien Search (error position

* [andigu/uncompute](https://github.com/andigu/uncompute) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  The circuit acts on the 840-qubit syndrome register: 70 field symbols of 12 bits each.  ... The discovered circuit uses 12× fewer Toffolis and 5.2% fewer qubits than the baseline, a 12× lower TQ-cost. The accompanying paper reports 7 wrong signs in 100,000 tests for the discovered circuit, within

* [IgorBZ427/Reed-Solomon](https://github.com/IgorBZ427/Reed-Solomon) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  main
Reed-Solomon
/ decoder
/
rs_dec_bm.v
Code
Blame
);
genvar r;
assign syndrome_reversed [r] = syndrome [SYMB_WIDTH* (2*T-r)-1:SYMB_WIDTH* (2*T-r-1)];
genvar i, j;
for (i = 0; i < 2*T; i = i + 1) begin: init_syndrome
assign delta [0] [i] = syndrome_reversed [i];
for (i = 2*T; i < 3*T; i = i + 1) b

* [poena/Reed_Solomon_Algorithm](https://github.com/poena/Reed_Solomon_Algorithm) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  % Implementation of a Reed-Solomon decoder using RiBM, Chien search, 
% and modified Forney's algorithm.
% RiBM algorithm: (Reformulated inversionless Berlekamp-Massey)
% see "High-Speed Architectures for Reed Solomon Decoders" by Dilip V.
% RiBM algorithm (Reformulated inversionless Berlekamp-Masse

* [xizhuwang/Reed-Solomon-decoder](https://github.com/xizhuwang/Reed-Solomon-decoder) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  This repository contains a de-identified public RTL and software model for a Reed-Solomon protected HBMPIM data path. 

- Code: RS (15,11)
- Symbol width: 4 bits
- Correction capability: up to 2 symbol errors per codeword
- Field: GF (16), primitive polynomial p (x) = x^4 + x + 1
- Primitive element

*dropped 1 stale/dead repo hit(s) (verified against the live GitHub API): `qarena-ai/rslocator` — do NOT enqueue these.*

