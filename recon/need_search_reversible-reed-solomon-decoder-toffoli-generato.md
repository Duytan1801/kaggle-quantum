# Model-driven search: reversible Reed-Solomon decoder Toffoli generator in-place Berlekamp Massey

run 2026-12-14 08:15:41 (UTC) — `harness/need_search.py`

## Source repos (github) — generator + evaluator leads

* [LamprosM-prog/reed-solomon-c](https://github.com/LamprosM-prog/reed-solomon-c) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  A complete Reed-Solomon encoder and decoder implemented from scratch in C, with no external libraries. Built as part of a larger RS + ElGamal protocol project.

- ### RS Decoder — full pipeline:
  - Syndrome computation
  - Berlekamp-Massey (error locator polynomial)
  - Chien Search (error position

* [dorpetrovic/Reed-Solomon](https://github.com/dorpetrovic/Reed-Solomon) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  A complete Reed-Solomon encoder and decoder implemented from scratch in C++, including Galois Field arithmetic, polynomial operations, Berlekamp-Massey algorithm, and Good-Thomas Fast Fourier Transform. ... └── decoder()
        ├── Syndrome computation    S_k = y(α^k), direct evaluation
        ├──

* [RomaVis/rs_matlab](https://github.com/RomaVis/rs_matlab) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  %RS_DECODE Reed-Solomon decoder procedure
        %We must try to correct received codeword
        %Use Berlekamp-Massey algorithm to obtain error locator polynomial
Lv (s is error count, which is smaller than r/2)


function [ data, correct, err_present, S, cw ] = rs_decode ( cw, prime, rs_poly, r

* [andigu/uncompute](https://github.com/andigu/uncompute) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  The measurement outcomes leave the phase $(-1)^{\langle c,e\rangle}$ $ (-1)^ {\langle c,e\rangle}$, and a reversible decoder removes it using only the syndrome. The decoder never exposes the reconstructed error.  ... The generator truncates the stream to 6143 bytes and packs it little-endian

* [ITman1/reed-solomon-encoder-decoder](https://github.com/ITman1/reed-solomon-encoder-decoder) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
   * Berlekamp-Peterson and Berlekamp-Massey Algorithms for error-location
 * This finds the coefficients of the error locator polynomial.
 * The roots are then found by looking for the values of a^n
 * where evaluating the polynomial yields zero.
/* given Psi (called Lambda in Modified_Berlekamp_Mass

* [ICerZhangHe/rs_decoder_release](https://github.com/ICerZhangHe/rs_decoder_release) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  GitHub - ICerZhangHe/rs_decoder_release: SystemVerilog implementation of an RS (255,239) decoder over GF (2^8), featuring Berlekamp–Massey, parallel Chien search, Forney error calculation, and VCS/Verdi regression tests.  ... 一个基于 SystemVerilog 的字节级 Reed–Solomon 译码器，实现于 GF (2^8)，最多纠正 8 个符号错误。 ... 使用

* [bcain150/RS_Decoder](https://github.com/bcain150/RS_Decoder) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  The main MATLab script for testing Berlekamp-Massey Algorithm functions
used for decoding Reed-Solomon codeword in GF(2^m)


The main MATLab script for testing Berlekamp-Massey Algorithm functions
used for decoding Reed-Solomon codeword in GF (2^m)
 ... GF2m = GenerateGF2 (m, prim_poly);
fprintf (" 

* [freecores/rs_decoder_31_19_6](https://github.com/freecores/rs_decoder_31_19_6) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  // inverse-free Berlekamp-Massey algorithm. The inverse-free         //
// Berlekamp-Massey is described by Irving S. Reed, M.T. Smith       //
// and T.K. Truong in their paper entitled "VLSI design of           //
// inverse-free Berlekamp-Massey (BM) algorithm" in Proc. IEEE,      //
// Sept 1991

*dropped 1 stale/dead repo hit(s) (verified against the live GitHub API): `qarena-ai/rslocator` — do NOT enqueue these.*

