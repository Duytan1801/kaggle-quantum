# Model-driven search: in-place Reed-Solomon decoder reversible circuit generator Toffoli synthesis

run 2026-12-16 04:47:41 (UTC) — `harness/need_search.py`

## Source repos (github) — generator + evaluator leads

* [andigu/uncompute](https://github.com/andigu/uncompute) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  This task applies the phase that a Reed–Solomon decoder supplies inside decoded quantum interferometry (DQI). The instance is the optimal polynomial intersection (OPI) instance of Khattar et al. (2025), arXiv:2510.10967. The circuit acts on the 840-qubit syndrome register: 70 field symbols

* [qarena-ai/rslocator](https://github.com/qarena-ai/rslocator) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  Coherent decoders, such as those of Decoded Quantum Interferometry, run Reed–Solomon decoding inside a quantum circuit. This board isolates its t = 2 and t = 3 kernels: from the four syndromes S1..S4 of at most two errors over GF (16) or GF (32), or the six syndromes S1..S6 of at most three errors o

* [xizhuwang/Reed-Solomon-decoder](https://github.com/xizhuwang/Reed-Solomon-decoder) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  This repository contains a de-identified public RTL and software model for a Reed-Solomon protected HBMPIM data path. The public tree intentionally excludes all foundry collateral, memory compiler models, physical-design scripts, signoff decks, generated layout databases, and personal

* [IgorBZ427/Reed-Solomon](https://github.com/IgorBZ427/Reed-Solomon) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  assign syndrome_reversed [r] = syndrome [SYMB_WIDTH* (2*T-r)-1:SYMB_WIDTH* (2*T-r-1)];
genvar i, j;
for (i = 0; i < 2*T; i = i + 1) begin: init_syndrome
assign delta [0] [i] = syndrome_reversed [i];
for (i = 2*T; i < 3*T; i = i + 1) begin: init_zeros
assign delta [0] [i] = {SYMB_WIDTH {1'b0}};
gf_di

* [fnazmul/Decoder_Reed_Solomon](https://github.com/fnazmul/Decoder_Reed_Solomon) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  <tr><td colspan="2">RSdecoder.m</td><td>RSdecoder.m</td></tr>
<td></td><td></td><tr><td colspan="2">RSencoder.m</td><td>RSencoder.m</td></tr>
<td></td><td></td><tr><td colspan="2">evaluatePerformance.m</td><td>evaluatePerformance.m</td></tr>

* [egorman44/Reed-Solomon](https://github.com/egorman44/Reed-Solomon) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  I chose Ubuntu 22.04 as the OS because all the tools below work perfectly on it. These are the required tools to build the decoder:

- **Chisel tools**: JDK, Scala, SBT
- **Python3**
- **Cocotb**
- **Reedsolo package**
- **Verilator** (if you want to check the waveforms)
- **Docker** (if you prefer 

* [bvsrvaibhav/Reed-Solmon-Decoding](https://github.com/bvsrvaibhav/Reed-Solmon-Decoding) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  This repository contains a Verilog implementation of a GF (16) polynomial evaluator, designed with a pipelined architecture for efficient processing. It utilizes Block RAMs (BRAMs) for GF (16) multiplication and addition (XOR) operations, optimized for systems with a 2-clock cycle read latency.

The

* [quiet/libcorrect](https://github.com/quiet/libcorrect) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  // calculate all syndromes of the received polynomial at the roots of the generator
// because we're evaluating at the roots of the generator, and because the transmitted
//   polynomial was made to be a product of the generator, we know that the transmitted
//   polynomial is 0 at these roots
// an

