#!/usr/bin/env bash
# test_wake_retry.sh — verify the wake supervisor's model-chain behaviour with a
# STUB opencode (no model calls, no cost).
#   1. A serves                       → served by A, 1 attempt
#   2. A quota → B serves             → switch to B, served
#   3. A 429 ×N → falls through to B   → served by B
#   4. A quota, B 429 forever         → must keep retrying B (never exit, never
#                                       switch to itself, never busy-loop)
#   5. dead session → regenerate       → still served
set -u
T=/tmp/opencode/waketest
rm -rf $T; mkdir -p $T/bin $T/proj/harness
cp /home/bandoc/Downloads/opencode/harness/campaign_wake.sh $T/proj/harness/
printf 'PROMPT\n' > $T/proj/harness/CONTINUE_PROMPT.md

cat > $T/bin/opencode <<'STUB'
#!/usr/bin/env bash
# records which model was asked and what happened
S=$T_STATE; N=$(cat $S 2>/dev/null || echo 0); N=$((N+1)); echo $N > $S
if echo "$@" | grep -q "minimax-m3.1-flash"; then echo "$MODEL_B" >> $S.b; else echo "$MODEL_A" >> $S.a; fi
case "${T_MODE:-ok}" in
  ok) echo "wake ok"; exit 0 ;;
  a_quota) if echo "$@" | grep -q "minimax-m3.1-flash"; then echo "wake ok via B"; exit 0; fi
          echo "Error: Free usage limit reached" >&2; exit 1 ;;
  a_429) if echo "$@" | grep -q "minimax-m3.1-flash"; then echo "wake ok via B"; exit 0; fi
         echo "Error: Provider request failed with HTTP 429: Too Many Requests" >&2; exit 1 ;;
  b_429) if echo "$@" | grep -q "minimax-m3.1-flash"; then
          echo "Error: Provider request failed with HTTP 429: Too Many Requests" >&2; exit 1
        else echo "Error: Free usage limit reached" >&2; exit 1; fi ;;
  deadsession) if [ "$N" -ge 2 ]; then echo "wake ok"; exit 0; fi
          echo "Error: session not found" >&2; exit 1 ;;
esac
STUB
chmod +x $T/bin/opencode

run_case() {
  local name="$1" mode="$2" tmo="$3"
  export T_MODE="$mode" T_STATE=$T/state.$name
  rm -f $T_STATE $T_STATE.a $T_STATE.b; touch $T_STATE.a $T_STATE.b
  local t0=$(date +%s)
  ( export PROJ=$T/proj LOCK=$T/lock.$name OC=$T/bin/opencode LOG=$T/log.$name
    export MODEL_A="opencode/deepseek-v4.1-flash-free" MODEL_B="nvidia/minimaxai/minimax-m3.1-flash#thinking"
    export WAKE_TIMEOUT=10 RETRY_BASE=1 RETRY_CAP=2 A_429_TRIES=2
    timeout "$tmo" bash $T/proj/harness/campaign_wake.sh >/dev/null 2>&1 )
  local rc=$?; local dt=$(( $(date +%s) - t0 ))
  echo "$name: rc=$rc attempts_A=$(wc -l < $T_STATE.a 2>/dev/null || echo 0) attempts_B=$(wc -l < $T_STATE.b 2>/dev/null || echo 0) seconds=$dt"
  tail -2 $T/log.$name 2>/dev/null | sed 's/^/    log: /'
}

echo "--- 1. A serves ---";              run_case a_ok        ok         60
echo "--- 2. A quota -> B serves ---";   run_case a_quota_b   a_quota    60
echo "--- 3. A 429 x2 -> B serves ---";  run_case a429_b      a_429      60
echo "--- 4. A quota + B 429 forever (must NOT exit; rc=124 expected) ---"
run_case b429_forever b_429 12
echo "--- 5. dead session -> regenerate ---"; run_case dead     deadsession 60
