#!/usr/bin/env bash
# invsqrt_salt_probe.sh — measure the SALT SENSITIVITY of the invsqrt leg.
#
# The official invsqrt verifier derives its RNG seed from
#     sha256(circuit_sha256 + salt)
# so the board's private salt redraws the measurement-based-uncomputation
# outcomes.  The verifier then sets
#     eps = pi * min_margin / 2^64 / n_rot
# (the LARGEST rotation-synthesis error that still fits the leftover
# tolerance) and charges
#     score = Q * (toffoli_count + t_base/4 + n_rot*(0.56 log2(1/eps)+5.3)/4).
#
# Two things can therefore move with the salt:
#   (a) the mean executed Toffoli count (measurement-dependent branches), and
#   (b) min_margin -> eps -> the rotation T count.
# And one thing can go catastrophically wrong: a shot whose phase error
# EXCEEDS the tolerance makes the verifier FAIL the submission.
#
# This script runs the OFFICIAL verifier at the default salt and at N probe
# salts and prints the score, eps, worst_error_over_tolerance and worst_x for
# each.  Usage:  bash harness/invsqrt_salt_probe.sh <circuit.kmb> [salts...]
set -u
ROOT=/home/bandoc/Downloads/opencode
CIRCUIT=${1:?usage: invsqrt_salt_probe.sh <circuit.kmb> [salt ...]}
shift || true
SALTS=("$@")
if [ ${#SALTS[@]} -eq 0 ]; then
  SALTS=("" "qcc-probe-a" "qcc-probe-b" "qcc-probe-c" "qcc-probe-d")
fi
OUT="$ROOT/work/recon/invsqrt_salt_probe"
mkdir -p "$OUT"
export PYTHONPATH="$ROOT/work/toolchain/kickmix:$ROOT/work/toolchain/verifiers"
for s in "${SALTS[@]}"; do
  tag=${s:-default}
  f="$OUT/${tag}.json"
  echo "=== salt '$tag' ===" | tee -a "$OUT/summary.txt"
  start=$(date +%s)
  if [ -z "$s" ]; then
    work/toolchain/venv/bin/python "$ROOT/work/toolchain/verifiers/invsqrt/verify_submission_invsqrt.py" \
      "$CIRCUIT" >"$f" 2>"$OUT/${tag}.err"
  else
    work/toolchain/venv/bin/python "$ROOT/work/toolchain/verifiers/invsqrt/verify_submission_invsqrt.py" \
      "$CIRCUIT" --salt "$s" >"$f" 2>"$OUT/${tag}.err"
  fi
  rc=$?
  end=$(date +%s)
  echo "rc=$rc elapsed=$((end-start))s" | tee -a "$OUT/summary.txt"
  work/toolchain/venv/bin/python - "$f" "$rc" "$tag" <<'PY' | tee -a "$OUT/summary.txt"
import json, sys
f, rc, tag = sys.argv[1], sys.argv[2], sys.argv[3]
try:
    d = json.load(open(f))
except Exception as e:
    print(f'  salt={tag}: NO JSON ({e}); rc={rc}')
    print(open(f).read()[:400] if __import__('os').path.exists(f) else '')
    raise SystemExit
if d.get('status') != 'PASS':
    print(f'  salt={tag}: status={d.get("status")} rc={rc} error={d.get("error")[:300]}')
else:
    print(f'  salt={tag}: score={d["score"]:.6f} Q={d["num_qubits"]} '
          f'tof={d["toffoli_count"]:.6f} toff_eq={d["toffoli_equivalent"]:.6f} '
          f'rot={d["rotation_count"]:.1f} eps={d["rotation_eps"]:.6e} '
          f'worst_ratio={d["worst_error_over_tolerance"]:.9f} worst_x={d["worst_x"]}')
    # min_margin (units of 2^-64 turns) recovered from eps
    mm = d['rotation_eps'] * (2**64) * d['rotation_count'] / 3.141592653589793
    print(f'          min_margin={mm:.4e} units of 2^-64 turns')
PY
done
echo "--- summary written to $OUT/summary.txt ---"
