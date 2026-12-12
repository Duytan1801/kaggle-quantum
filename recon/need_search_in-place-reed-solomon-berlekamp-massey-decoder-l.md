# Model-driven search: in-place Reed-Solomon Berlekamp-Massey decoder low workspace ancilla reversible quantum circuit

run 2026-12-12 04:03:46 (UTC) — `harness/need_search.py`

## Source repos (github) — generator + evaluator leads

* [dorpetrovic/Reed-Solomon](https://github.com/dorpetrovic/Reed-Solomon) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  A complete Reed-Solomon encoder and decoder implemented from scratch in C++, including Galois Field arithmetic, polynomial operations, Berlekamp-Massey algorithm, and Good-Thomas Fast Fourier Transform. ... ├── generatorPolynomial()     computes the code generator polynomial g(z)
├── encoder()      

* [andigu/uncompute](https://github.com/andigu/uncompute) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  The instance is the optimal polynomial intersection (OPI) instance of Khattar et al. (2025), arXiv:2510.10967. The circuit acts on the 840-qubit syndrome register: 70 field symbols of 12 bits each. On a superposition of syndromes, the basis-state signs become the relative phases that drive the

* [IgorBZ427/Reed-Solomon](https://github.com/IgorBZ427/Reed-Solomon) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  assign syndrome_reversed [r] = syndrome [SYMB_WIDTH* (2*T-r)-1:SYMB_WIDTH* (2*T-r-1)];
genvar i, j;
for (i = 0; i < 2*T; i = i + 1) begin: init_syndrome
assign delta [0] [i] = syndrome_reversed [i];
for (i = 2*T; i < 3*T; i = i + 1) begin: init_zeros
gf_div div_sigma1 (
.a (delta [2*T] [3]),
.b (div

* [xenocaliver/BMDecoder](https://github.com/xenocaliver/BMDecoder) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  A transmitter sends c ( x )
$c(x)$ and a receiver receives y ( x )
$y(x)$ . One can check whether y ( x )
$y(x)$ has errors or not by means of dividing y ( x )
$y(x)$ by g ( x )
$g(x)$ . If remainder r ( x )
$r(x)$ equals to 0
$0$ , y ( x ) = c ( x )
$y(x)=c(x)$ in other words, y ( x )
$y(x)$ has no

* [LamprosM-prog/reed-solomon-c](https://github.com/LamprosM-prog/reed-solomon-c) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  A complete Reed-Solomon encoder and decoder implemented from scratch in C, with no external libraries. Built as part of a larger RS + ElGamal protocol project.

RS Encoder — generator polynomial construction, systematic encoding via polynomial remainder
RS Decoder — full pipeline:
Syndrome computati

* [xizhuwang/Reed-Solomon-decoder](https://github.com/xizhuwang/Reed-Solomon-decoder) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  - Code: RS (15,11)
- Symbol width: 4 bits
- Correction capability: up to 2 symbol errors per codeword
- Field: GF (16), primitive polynomial p (x) = x^4 + x + 1
- Primitive element: alpha = 0x2
- Generator polynomial: G (x) = x^4 + 15x^3 + 3x^2 + x + 12
- HBMPIM vector granularity: 256 bits = 64 GF 

* [ITman1/reed-solomon-encoder-decoder](https://github.com/ITman1/reed-solomon-encoder-decoder) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
   * Berlekamp-Peterson and Berlekamp-Massey Algorithms for error-location
 * This finds the coefficients of the error locator polynomial.
 * The roots are then found by looking for the values of a^n
 * where evaluating the polynomial yields zero.
/* given Psi (called Lambda in Modified_Berlekamp_Mass

* [fujiyama-kota-comm/fec-rs-codec](https://github.com/fujiyama-kota-comm/fec-rs-codec) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  GitHub - fujiyama-kota-comm/fec-rs-codec: C implementation of Reed–Solomon (RS) error-correcting codes, featuring GF (2^m) arithmetic, systematic encoding, Berlekamp–Massey decoding, Chien search, Forney error correction, and AWGN BER/BLER simulation (BPSK).  ... A clean and modular Reed–Solomon Cod

*dropped 1 stale/dead repo hit(s) (verified against the live GitHub API): `qarena-ai/rslocator` — do NOT enqueue these.*

