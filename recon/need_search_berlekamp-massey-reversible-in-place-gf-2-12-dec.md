# Model-driven search: Berlekamp Massey reversible in-place GF(2^12) decoder

run 2026-12-13 07:57:44 (UTC) — `harness/need_search.py`

## Source repos (github) — generator + evaluator leads

* [xenocaliver/BMDecoder](https://github.com/xenocaliver/BMDecoder) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  This program is a Berlekamp-Massey algorithm demo program. ... A transmitter sends $c(x)$ $c (x)$ and a receiver receives $y(x)$ $y (x)$. One can check whether $y(x)$ $y (x)$ has errors or not by means of dividing $y(x)$ $y (x)$ by $g(x)$ $g (x)$. If remainder $r(x)$ $r (x)$ equals to $0$ $0$, $y(x)

* [LamprosM-prog/reed-solomon-c](https://github.com/LamprosM-prog/reed-solomon-c) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  A complete Reed-Solomon encoder and decoder implemented from scratch in C, with no external libraries. Built as part of a larger RS + ElGamal protocol project.

- ### RS Decoder — full pipeline:
  - Syndrome computation
  - Berlekamp-Massey (error locator polynomial)
  - Chien Search (error position

* [fujiyama-kota-comm/fec-rs-codec](https://github.com/fujiyama-kota-comm/fec-rs-codec) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  GitHub - fujiyama-kota-comm/fec-rs-codec: C implementation of Reed–Solomon (RS) error-correcting codes, featuring GF (2^m) arithmetic, systematic encoding, Berlekamp–Massey decoding, Chien search, Forney error correction, and AWGN BER/BLER simulation (BPSK).  ... A clean and modular Reed–Solomon Cod

* [bcain150/RS_Decoder](https://github.com/bcain150/RS_Decoder) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  The main MATLab script for testing Berlekamp-Massey Algorithm functions
used for decoding Reed-Solomon codeword in GF(2^m)
GF2m = GenerateGF2(m, prim_poly);
fprintf("  Constructing the generator polynomial G(x)...\n");


The main MATLab script for testing Berlekamp-Massey Algorithm functions
used fo

* [RomaVis/rs_matlab](https://github.com/RomaVis/rs_matlab) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
          %We must try to correct received codeword
        %Use Berlekamp-Massey algorithm to obtain error locator polynomial
        %coefficients L1...Lv (s is error count, which is smaller than r/2)


function [ data, correct, err_present, S, cw ] = rs_decode ( cw, prime, rs_poly, rs_n, powtable, 

* [RobertBoettcherSF/Ada-Reed-Solomon-Error-Correction](https://github.com/RobertBoettcherSF/Ada-Reed-Solomon-Error-Correction) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  A full Ada 2012 implementation of Reed-Solomon error correction over GF (2⁸). Supports both Original View (non-systematic) and BCH View (systematic) encoding, with a complete decoding chain: Berlekamp-Massey, Chien Search, and Forney algorithm.

**Full Decoding Chain**:
Berlekamp-Massey: Finds error

