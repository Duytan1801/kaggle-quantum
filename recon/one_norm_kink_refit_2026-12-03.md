# Past the one-norm kink — and the frontier pricing the loader lever themselves

2026-12-03 05:3x. `goodpjw2008/qcc-past-the-one-norm-kink-lb-33-62335` (13 cells) is the newest
public improvement, LB **33.62335**. All 18 circuit files are the same as the rest of the leading
cohort; the only change is a chemistry weight refit that smooths the **one-norm inside lambda_eff**,
moving past the kink where gradient refits stop.

| chemistry weights (same table and 15 loaders: Q 405, T 12,872) | lambda_eff | chemistry cost | LB |
|---|---:|---:|---:|
| jinusun slack-tightened (best public before) | 46.862628693 | 244,302,381.40 | 33.62317 |
| this notebook | **46.861869656** | **244,298,424.42** | **33.62335** |
| **our v161 (adopted)** | 46.865644404544625 | **244,318,102.78** | 33.62172 |

The whole gain is 3,957 points of chemistry cost, i.e. **+0.0003 GM** against our v161. The
public ceiling is now 33.62335, only **+0.00163 GM** above us — still negligible against the
**+0.45669 GM** gap to #4.

## The line that matters

The notebook prices every lever of the score with the official cost formulas and states:

> **one Toffoli less per chemistry loader pass is worth 10 times this whole notebook's gain.**

That is the frontier independently confirming what this campaign measured from its own receipt:
1 loader CCX on the v161 table = **+0.001742 GM**, while the entirety of this new public move is
+0.0003 GM. Five hundred loader Toffolis would be worth more than every weight refit published
in the last three days combined.

## Verdict

**Adopted as knowledge, not as bytes.** The one-norm smoothing refit is a real mechanism, but at
+0.0003 GM it cannot justify a submission slot while the loader lane (H72, +0.3439 GM) and the
Q899 DQI rebuild (H79, +0.1300 GM) are both open and together clear the gap by +0.017 GM. If a
later tree is being assembled for either lane, taking the best available weights costs nothing
extra at that point — but it is not a lane on its own.
