# Model-driven search: in-place Reed Solomon decoder ancilla quantum circuit generator evaluator

run 2026-12-13 07:57:36 (UTC) — `harness/need_search.py`

## Source repos (github) — generator + evaluator leads

* [xizhuwang/Reed-Solomon-decoder](https://github.com/xizhuwang/Reed-Solomon-decoder) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  - Code: RS (15,11)
- Symbol width: 4 bits
- Correction capability: up to 2 symbol errors per codeword
- Field: GF (16), primitive polynomial p (x) = x^4 + x + 1
- Primitive element: alpha = 0x2
- Generator polynomial: G (x) = x^4 + 15x^3 + 3x^2 + x + 12
- HBMPIM vector granularity: 256 bits = 64 GF 

* [andigu/uncompute](https://github.com/andigu/uncompute) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  This task applies the phase that a Reed–Solomon decoder supplies inside decoded quantum interferometry (DQI). The instance is the optimal polynomial intersection (OPI) instance of Khattar et al. (2025), arXiv:2510.10967. The circuit acts on the 840-qubit syndrome register: 70 field symbols

* [quiet/libcorrect](https://github.com/quiet/libcorrect) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  // calculate all syndromes of the received polynomial at the roots of the generator
// because we're evaluating at the roots of the generator, and because the transmitted
//   polynomial was made to be a product of the generator, we know that the transmitted
//   polynomial is 0 at these roots
// an

* [fnazmul/Decoder_Reed_Solomon](https://github.com/fnazmul/Decoder_Reed_Solomon) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  <tr><td colspan="2">RSdecoder.m</td><td>RSdecoder.m</td></tr>
<td></td><td></td><tr><td colspan="2">RSencoder.m</td><td>RSencoder.m</td></tr>
<td></td><td></td><tr><td colspan="2">evaluatePerformance.m</td><td>evaluatePerformance.m</td></tr>

* [dchokola/reed-solomon](https://github.com/dchokola/reed-solomon) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  /* Decode a message.
 * msg will be modified in-place if there are recoverable errors.
 * Returns the number of errors in the message or -1 if it was unrecoverable.
/* Calculate the error locator polynomial for the BCH/RS code.
 * Uses the Berlekamp-Massey Algorithm.
 * Returns the degree of the err

* [IgorBZ427/Reed-Solomon](https://github.com/IgorBZ427/Reed-Solomon) (langsearch:github, 0 stars, ) — **BUILDER-CANDIDATE**
  // new_delta = term1 - term2 (XOR in GF)
.b (term2 [i]),
);
for (j = 0; j <= 3*T; j = j + 1) begin: update_delta
.b (div_term),
);
.b (div_term),
.result (omega_terms [1])
.b (div_term),
.result (sigma_terms [0])
gf_div div_sigma1 (
.a (delta [2*T] [3]),
.b (div_term),
.result (sigma_terms [1])
);
g

* [tobias-weiss-ai-xr/quantum-computing-research](https://github.com/tobias-weiss-ai-xr/quantum-computing-research) (github-api, 0 stars, 2026-12-08T02:02:45Z) — lead
  Data-driven, auto-validated literature review for quantum computing: algorithms, error correction, hardware, simulation, ML, and cryptography

*dropped 1 stale/dead repo hit(s) (verified against the live GitHub API): `qarena-ai/rslocator` — do NOT enqueue these.*

