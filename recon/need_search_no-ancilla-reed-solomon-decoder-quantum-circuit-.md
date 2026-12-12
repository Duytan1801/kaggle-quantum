# Model-driven search: no ancilla Reed Solomon decoder quantum circuit 865 qubits Toffoli

run 2026-12-12 04:07:55 (UTC) — `harness/need_search.py`

## Source repos (github) — generator + evaluator leads

* [andigu/uncompute](https://github.com/andigu/uncompute) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  This task applies the phase that a Reed–Solomon decoder supplies inside decoded quantum interferometry (DQI). The instance is the optimal polynomial intersection (OPI) instance of Khattar et al. (2025), arXiv:2510.10967. The circuit acts on the 840-qubit syndrome register: 70 field symbols

* [fnazmul/Decoder_Reed_Solomon](https://github.com/fnazmul/Decoder_Reed_Solomon) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  <tr><td colspan="2">RSdecoder.m</td><td>RSdecoder.m</td></tr>
<td></td><td></td><tr><td colspan="2">RSencoder.m</td><td>RSencoder.m</td></tr>
<td></td><td></td><tr><td colspan="2">evaluatePerformance.m</td><td>evaluatePerformance.m</td></tr>

* [xizhuwang/Reed-Solomon-decoder](https://github.com/xizhuwang/Reed-Solomon-decoder) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  This repository contains a de-identified public RTL and software model for a Reed-Solomon protected HBMPIM data path. The public tree intentionally excludes all foundry collateral, memory compiler models, physical-design scripts, signoff decks, generated layout databases, and personal report files.


* [IgorBZ427/Reed-Solomon](https://github.com/IgorBZ427/Reed-Solomon) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  Reed-Solomon
/ decoder
/
rs_dec_bm.v
Blame
assign syndrome_reversed [r] = syndrome [SYMB_WIDTH* (2*T-r)-1:SYMB_WIDTH* (2*T-r-1)];
assign delta [0] [i] = syndrome_reversed [i];
for (j = 0; j <= 3*T; j = j + 1) begin: update_delta
.result (sigma_terms [0])
);
gf_div div_sigma1 (
.a (delta [2*T] [3]),


* [freecores/reedsolomon](https://github.com/freecores/reedsolomon) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  GitHub - freecores/reedsolomon: Reed-Solomon Decoder · GitHub ... reedsolomon

Public
1 1
Star3 3
master
Code
abhiag
Added source code for Bluespec and C++
16 years ago
43effc4 · 16 years ago
2 Commits

<table>
<tr><th colspan="2">Name</th><th>Name</th><th>Last commit message</th><th>Last commit dat

* [freecores/rs_decoder_31_19_6](https://github.com/freecores/rs_decoder_31_19_6) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  The files are: - RSDecoder.v : contains description of top module of the decoder. It combines  5 modules of typical RS Decoder building blocks. - scblock.v : contains description of the SC (Syndrome Computation) block and its  submodules. - kesblock.v : KES (Key Equation Solver) block and its submod

* [SamriddhoBiswas/reed-solomon-code](https://github.com/SamriddhoBiswas/reed-solomon-code) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  rs_encoder.py is a self-contained single-file encoder that mirrors the rs_codec package but adds a verbose flag. When verbose=True, it prints each intermediate step of the encoding process — generator polynomial, message polynomial, division quotient and remainder, and final codeword — making it use

* [freecores/reed_solomon_codec_generator](https://github.com/freecores/reed_solomon_codec_generator) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  GitHub - freecores/reed_solomon_codec_generator: Reed-Solomon Codec Generator · GitHub

freecores
reed_solomon_codec_generator ... About
Reed-Solomon Codec Generator
Activity
Custom properties
9
0
3 forks
master

<tr><th colspan="2">Name</th><th>Name</th><th>Last commit

* [hqm/rscode](https://github.com/hqm/rscode) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
   * Computes the syndrome of a codeword. Puts the results
 * into the synBytes[] array.
/* Create a generator polynomial for an n byte RS code. 
 * The coefficients are returned in the genPoly arg.
 * Make sure that the genPoly array which is passed in is 
 * at least n+1 bytes long.
 */
 ... * Sourc

*dropped 1 stale/dead repo hit(s) (verified against the live GitHub API): `qarena-ai/rslocator` — do NOT enqueue these.*

