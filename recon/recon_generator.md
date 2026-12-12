# R8 — generator re-composition (2026-12-12, run in-model; subagent hit free-usage limit)

## Result: existing variants exhausted; the two failing variants require a full native receipt pipeline.

Measured through the lab builder (`work/tools/dqi_gen_build.py`):
| variant | sha | Q | static Toffoli | verdict |
|---|---|---:|---:|---|
| integration_v4 | 73d84b8d | 889 | 384,349 | KILL (Q²T 3.038e11) |
| integration_v6 | e69fd546 | 889 | **383,992** | family best, still 17.3% worse than ours |
| integration_v7 | 7cbe8ecf | 889 | 384,003 | KILL (Q²T 3.035e11) |
| integration_v5 / v5b | — | — | build fails | `prepare_component_gates.py` requires COMPLETED FULL NATIVE RECEIPTS (quotient63-preimage-full, fixtures, EXISTING_PROFILE_SUPPLEMENT) — a multi-stage native pipeline, not a knob |

Expected value of unlocking v5b is negative by construction: `WIDTH_COMPATIBILITY.md` states v5b uses the **63-T quotient phase** (one more Toffoli per round than v6's 62-T), and the source's own text says "No whole-circuit width gain is claimed by this composition."

Only documented knob (`joint_norm_phase_helpers` 22→18) is analytically killed: 841q/384,072T → Q²T 2.717e11 vs our 2.581e11 (5.1% worse), and the pinned manifest chain (verify_frozen_v4 + hardcoded V4_MANIFEST_SHA) refuses edited sources.

**Conclusion:** no re-composition exists inside this generator that reaches the break-even curve; a new scheduler (not a parameter change) is required. DURABLE SOURCE UNTOUCHED (experiments were /tmp copies, deleted).
