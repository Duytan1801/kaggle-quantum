# Model-driven search: width-preserving in-place Reed-Solomon decoder reversible circuit under 865 qubits generator source code

run 2026-12-08 06:01:37 (UTC) — `harness/need_search.py`

## Open web (langsearch) — leads, never evidence

* [US5325373A - Apparatus for encoding and decoding reed-solomon code - Google Patents](https://patents.google.com/patent/US5325373A/en)
  A Reed-Solomon code decoder comprising:

an erasure position polynomial generator which has a plurality of arithmetic circuits each of which includes: a selector having a plurality of inputs and at least one output, a multiplier over a Galois field which has a plurality of outputs and has the at lea

* [Optimized circuits lower qubit count for a quantum decoding algorithm](https://quantumzeitgeist.com/google-quantum-optimized-circuits-lower-qubit)
  Optimized circuits lower qubit count for a quantum decoding algorithm

Google Quantum AI researchers have demonstrated a quantum approach to the Optimal Polynomial Intersection (OPI) problem requiring approximately 5.72 million Toffoli gates to solve instances intractable for classical computers, in

* [Noureldin](https://research.google/people/noureldin)
  Noureldin

Research Areas

Authored Publications

Sort By

Verifiable Quantum Advantage via Optimized DQI Circuits

Dmitri Maslov

Stephen Jordan arXiv:2510.10967 (2025)

Preview abstract Decoded Quantum Interferometry (DQI) provides a framework for superpolynomial quantum speedups by reducing certa

* [EP0840461A2 - Galois field multiplier for Reed-Solomon decoder - Google Patents](https://patents.google.com/patent/EP0840461A2/en)
  The invention provides a method of performing Reed-Solomon decoding, wherein α is a primitive element in a Reed-Solomon code. It is performed by providing a VLSI circuit which has a Reed-Solomon decoder therein, and performing Galois Field multiplication in the circuit to obtain a product xiαj by th

* [Reed-Solomon decoder IP core](https://tomscii.sig7.se/prod/reed-solomon)
  The Reed-Solomon decoder IP core is a highly versatile core generator for creating hardware Reed-Solomon decoder circuits suitable for high speed decoding of the ubiquitous Reed-Solomon Forward Error Correction (FEC) code. This code is used in a wide variety of data storage and transmission applicat

* [A Reed-Solomon Coder/Decoder for the Blackfin Processor](https://www.sensicomm.com/main/bf_rs.html)
  This project used the Blackfin C compiler and assembler from Analog Devices to develop a Reed-Solomon encoder and decoder. The Reed-Solomon error correcting codes are a family of codes with symbol size n and total code length 2n-1. In practice, most people use n=8 so that the symbol size is one byte

* [Reed Solomon (RS) Coding Overview](https://vocal.com/error_coding/reed_solomon.html)
  The Reed-Solomon encoder reads in k data symbols, computes the n – k parity symbols, and appends the parity symbols to the k data symbols for a total of n symbols. The encoder is essentially a 2t tap shift register where each register is m bits wide. The multiplier coefficients are the coefficients 

* [Reed-Solomon Library Programming Interface — The Linux Kernel documentation](https://www.kernel.org/doc/html/v4.16/core-api/librs.html)
  /* the Reed Solomon control structure */ static struct rs_control *rs_decoder; /* Symbolsize is 10 (bits) * Primitive polynomial is x^10+x^3+1 * first consecutive root is 0 * primitive element to generate roots = 1 * generator polynomial degree (number of roots) = 6 */ rs_decoder = init_rs (10, 0x40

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

* [qarena-ai/rslocator](https://github.com/qarena-ai/rslocator) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**

