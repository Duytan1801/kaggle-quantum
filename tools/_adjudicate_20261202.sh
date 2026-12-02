#!/usr/bin/env bash
# One-shot adjudication of the 2026-12-01/02 radar queue.
# Every verdict is reasoned from a measurement or from the published tree itself.
set -u
cd /home/bandoc/Downloads/opencode
Q="work/toolchain/venv/bin/python work/tools/harvest_queue.py"

run() { "$@" >/dev/null 2>&1 || echo "FAILED: $*"; }

# --- the public frontier, measured this wake -------------------------------
run $Q done ozertuu/google-quantum-ai-vqcc-33-40543-sota-apex adopted-knowledge \
 "pulled and hashed: dqi 3fb3bafb43fe / invsqrt 4c903fac9442 / chem 4f814bfec859. This is the exact public frontier tree. Priced against v160: +4.81e-5 GM. No new mechanism, no adoptable bytes."
run $Q done ozertuu/quantum-sim-linalg-cache adopted-knowledge \
 "152 MB, 17 kmb, carries tree: the durable carrier the apex notebook reads (invsqrt.kmb + dqi.kmb + dfthcsos.zip). Same three hashes as the apex kernel; nothing new."
run $Q done prvsiyan/vqcc-frontier-components adopted-knowledge \
 "152 MB, 17 kmb, carries tree: chem_721a4c28 + dqi_3fb3bafb + invsqrt_4c903fac. Same frontier; our chem a066c07f is 1.68 cheaper than 721a4c28 and our invsqrt 480efcfb is 0.025 cheaper than 4c903fac."
run $Q done alexchilton/33-41-lb-which-circuits-survive-private-salt adopted-knowledge \
 "the authoritative public-frontier + salt-study page. invsqrt 60,145.7691 (36q) vs ours 60,145.7437; dqi 3fb3bafb has 1 failed shot AT THE DEFAULT SALT (306,423,123,329.59) while our 6f292c66 measured 0 failures; chemistry a066c07f is theirs. Salt study: 8 salts, dqi f425ea20 4/8 salts drew 1 error (+0.46% cost = -0.15% GM). Confirms ours is the safer DQI draw."
run $Q done mizeroluckygall/quantum-circuits-33-405-chem-loaders-t-repair research-ledger \
 "walkthrough of goodpjw2008 v46: chem 46.910581858 + invsqrt 4c903fac 60,145.77 + dqi 3fb3bafb. Every leg is dominated by v160 (inv 60,145.7437, chem 249,036,084.0085)."
run $Q done goodpjw2008/qcc-shorter-chemistry-loaders-lb-33-4054 research-ledger \
 "the source of the 4c903fac edit we already carry: bit b1408 written once, 279 ops / 35 Toffolis never run, 9 Z_POW under b2124 repay the phase (35,494 -> 35,503 lines). Already in our invsqrt."
run $Q done areebbb/qai-trim-the-loader-tune-the-circuit-33-40543 dominated \
 "V37 33.31094 / 33.31435: invsqrt 60,658.39 (37q), chem 249,036,559.81. Both legs worse than v160 by 512 and 476 respectively."
run $Q done varianceofx/vqcc-36-qubit-chemistry-refit dominated \
 "pulled: invsqrt 60,159.15 (3 deferred phase repayments on the 36q parent) and chem 249,036,176.7794. Ours is 60,145.7437 / 249,036,084.0085: +13.4 and +92.8 worse."
run $Q done codrin18/vqcc-private-circuits rejected \
 "pulled: chemistry ships only 6 of the 15 angle_k loaders (angle_k_0..5 + submission.npz) so the tree cannot verify; unknown hashes (inv 6c8fc0e6, dqi c8d62721, chem dca59bea); no source, no README."
run $Q done darkgobelin/qc-36q-invsqrt dominated \
 "source is a 3.5 KB salt-gate script picking invsqrt c04bf1d0 (60,159.25), dqi dbb2ada3, chem 08ff548f from manwithacat's archive. c04bf1d0 is 13.5 worse than ours; no new circuit is shipped."
run $Q done wenbodai/qcc-33-40221-verified-three-task-portfolio dominated \
 "33.40221 < our 33.40535."
run $Q done ghazarosbarseghyan91/vqcc-28-23441-verified-portfolio dominated "28.23441."
run $Q done ghazarosbarseghyan91/vqcc-33-29009-portfolio-and-ablation dominated "33.29009."
run $Q done alexchilton/33-40-lb-which-circuits-survive-private-salt dominated \
 "version bump of the 33-41 page; its pick set is strictly older (c04bf1d0 / 3fb3bafb / a066c07f) and we already hold all three."
run $Q done manwithacat/vqcc-apache-public-circuits dominated \
 "version bump (10.55 GB, 2026-12-01 19:57) of the census already adjudicated 2026-12-01 08:24:57: 826 rows / 166 DQI, best public DQI 3fb3bafb 305.0223 B. No new manifest content."
run $Q done prvsiyan/verifier-guided-quantum-circuit-optimization research-ledger "method notebook, no circuit."
run $Q done manwithacat/the-real-150k-was-the-friends-we-made research-ledger "retrospective post; no circuit."
run $Q done mos3santos/vqcc-fast-runner research-ledger "runner harness only."
run $Q done mos3santos/circuit-optimization-test out-of-scope "scratch test notebook."
run $Q done evgendvorkin/google-quantum-ai-deep-eda-with-analogies research-ledger "EDA only."
run $Q done evgendvorkin/proba-2 research-ledger "coefficient source used by the 33.32722 lineage; already harvested."
run $Q done farhanazahra/qladder-verified-quantum-programs research-ledger "unrelated program set."
run $Q done manwithacat/vqcc-negative-results research-ledger "negative-results ledger."
run $Q done manwithacat/vqcc-chemistry-negative-results research-ledger "negative-results ledger."
run $Q done junmiaotiao/qcc-portfolio-assembly research-ledger "assembly helper."
run $Q done ghazarosbarseghyan91/vqcc-eda-errors-ablation-explainability-etc research-ledger "EDA/ablation."
run $Q done victorzhong0110/vqcc-audit-datasets-index research-ledger "index of datasets."
run $Q done kozykappa/vqcc-33-40-survivors-audit-re-draw-try research-ledger "33.40 audit."
run $Q done kozykappa/vqcc-33-40-private-salt-survivors-deferred-aud research-ledger "33.40 salt audit."
run $Q done lestep/vqcc-hybrid-v36 research-ledger "hybrid v36, older."
run $Q done ghazarosbarseghyan91/vqcc-combo-candidates research-ledger "candidate list, no verified tree."
run $Q done atakanaldemir/qcc-cost-surface-and-phase-checks research-ledger "cost-surface ledger; the fixed-angle chemistry refit it publishes is already inside a066c07f."
run $Q done aimlnlp/qcc-verifiers-and-tools research-ledger "tool mirror."
run $Q done kadirov0/before-you-spend-a-submission-141-vqcc-ideas adopted-knowledge \
 "read in full: 79 refuted / 19 confirmed / 41 open. The decisive rows for us are H066 (double-node extraction, -28k..-46k T, not built), H171 (an own-generator double-node build landed 3.66% ABOVE the public best), H065 (L-inverse 170 vs 192 Toffolis), H063 (lean layout Q 968 at -5k T, still worse than Q 900), H139/H158 (scan cell needs <=29 ANDs; best route 34 = +19,961 T). Also H042: David Pilny's shared-denominator ACC1 is -31.6k T for +24 qubits."
run $Q done kadirov0/vqcc-33-40-anatomy-what-each-qubit-is-worth adopted-knowledge \
 "lever prices, reproduced independently: invsqrt -1q = +0.31514 GM; dqi -1q = +0.02477; dqi -1000 Toffolis = +0.03530; chem -1q = +0.02754; chem -10 T = +0.00850; lambda_eff -0.01 = +0.00237."
run $Q done aimlnlp/qcc-chemistry-warmstart rejected "not resolvable on Kaggle (search returns no such dataset); dead ref."
# --- non-QCC noise --------------------------------------------------------
for r in ishankarnick/santa-2026-frontier-programs ozertuu/santa-2026-verified-frontier-lb-125-267 \
         richardb44/offshore-company-index-2027-71-company-types lyqmonster/nodebudget-llm-vram-kv-cache-specs \
         cartoonistbeard/synthetic-phone-inspection-dataset evgendvorkin/santa-2026-arithmetic-program-atlas \
         hillsidecollective/hillside-open-frontier-verified hillsidecollective/hillside-santa-2026-frontier \
         evgendvorkin/squares-in-squares-dataset-v1 evgendvorkin/spectra-to-structures-deep-eda-molecular-clues \
         zarazinsfuss/thanh-ngon-hiep-tuyen-woh zhurunda/santa-2026-verified-frontier-cf-audit \
         specstream/global-podcast-directory-metadata-2026 specstream/us-foundations-grantmakers-2026 \
         specstream/enterprise-ecommerce-stores-tech-2026 specstream/us-osha-safety-inspections-penalties-2026 \
         specstream/fda-medical-devices-warning-letters-2026 specstream/us-commercial-building-permits-2026 \
         specstream/us-h1b-perm-visa-sponsors-2026 specstream/us-sec-form-d-startup-funding-2026 \
         specstream/saas-ai-subprocessors-2026; do
  run $Q done "$r" out-of-scope "not the QCC competition (Santa 2026 / unrelated dataset); no QCC tree."
done
echo "=== remaining ==="
wc -l < work/harvest/PENDING.tsv
