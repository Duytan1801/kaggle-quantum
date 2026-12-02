# H2 Q45: exact cap-18 second loader and downstream progression

Date: 2026-11-18 UTC

## Discriminating test

The pinned second-framed table loader has work cap 19, so its native peak is
`27 outside owners + 19 work wires = 46`.  The pre-registered Q45 test was to
construct an exact second-framed loader at work cap 18 (native peak 45), then
run it inside the Q45 generator.

## Exact loader certificate

The published `adaptive_loader_v2.py` constructor was copied to a disposable
`/tmp/opencode/h2_joint_loader` tree and run in `second_framed` mode with work
cap 18.  Eight independent seeds all completed the 16-output loader in about
19 seconds.  Seed 3 was selected because it had the lowest Toffoli count of
that batch (92).

Durable artifacts:

- `work/invsqrt/h2/second_cap18_h2.json`
  - SHA-256: `7e473ad62db4c3b90cb52431a17c5a012977a7c054421d48933775f1d473411b`
  - status: `COMPLETE_MATHEMATICAL_LOADER_NOT_NATIVE`
  - mode: `second_framed`
  - work cap / peak: 18 / 18
  - complete peak: 45
  - Toffolis: 92
- `work/invsqrt/h2/second_cap18_h2.replay.json`
  - SHA-256: `cbe21bd6397a263f7795433f32f119f041700a40b76f00ec82e936b6359a6950`
  - status: `INDEPENDENT_EXACT_LOADER_V2_REPLAY_PASS`
  - exact 128-row model replay; 66 HMR debts
- `work/invsqrt/h2/patch_q45_second_loader_c18.py`
  - replaces only the `second` variant of `tables.load_joint16`
  - checks the certificate and independent-replay hashes before loading

## Native Q45 integration

With the exact cap-18 certificate installed, the native Q45 build passed the
second table loader at peak 45 and continued into the second coefficient
forward.  This is materially stronger than the paper certificate: it shows that
the published loader steps emit at Q45 with the live owner map.

The next allocation blocker is now:

```text
patch_coef2_q46.py: forward_add_disposable
  -> arithmetic._compute_carry
  -> builder.alloc_qubits(1)
ValueError: allocated 45, requested 1 (46 > 45)
```

The disposable carry is erased after the first outgoing carry has already been
allocated, so the first coefficient row needs one temporary wire while all 45
Q45 wires are live.  No full-domain exact proof has passed; this remains an
INCONCLUSIVE Q45 prototype, not a submission candidate.
