# Forum 769867: exact chemistry cost decomposition (host verifier output)

Verbatim numbers from a passing submission (score 244,110,077):
- score = λ_eff × T_total × Q_total; λ_eff = 46.862, Q_total = 405, T_total = 12,862.
- T: angle loaders 6,440 (3,220/pass, two passes) + outer state prep 335 + inner
  state prep 4,137 + Givens 1,950.
- Q: persistent 118 (outer 40, inner 43, angle words 35) + shared temp pool
  max(outer 90, inner 287, angles 82) = 287 → 405.
- Loaders = half of T, XOR oracles over 11 select qubits and 5 words of 7 bits,
  capped at 128 qubits per circuit; public loaders sit ON the cap. Shrinking
  loader ancillas saves nothing. State-prep Toffolis and the 287-qubit pool are
  set by the host's factorization model, not by submitted circuits.
- Sensitivity: 1 Toffoli/loader ≈ 0.008% of chem score ≈ 3e-5 GM; per qubit would
  be 0.25% but Q is out of reach (inner state prep).
- Toffoli count is mean executed per shot (measurement-conditioned gates counted
  only on shots where the bit is set).

Mapping: corroborates our closed lanes — loader resynthesis negative (BLTC kit),
normal-basis/free-squaring already exploited, sub-900-Q impossible (here Q_fixed=405
for chemistry). Our remaining chem gains (139c43aa, 8c1b3464) are λ_eff/table fits,
which this decomposition prices correctly. No new build lane; LIT_CACHE row 149.
