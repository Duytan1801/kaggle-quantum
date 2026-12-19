#!/bin/bash
cd /home/bandoc/Downloads/opencode
KG=/home/bandoc/Downloads/opencode/qaenv/bin/kaggle
SLUG=badboyhalo1801/qcc-moat-v208-dqi-receipt-480869d9-8-salts
for i in $(seq 1 30); do
  sleep 180
  ST=$(timeout 120 "$KG" kernels status "$SLUG" 2>/dev/null | sed -n 's/.*KernelWorkerStatus\.\([A-Z]*\).*/\1/p')
  echo "$(date -u +%H:%M) poll$i: $ST" >> work/recon/moat_v208_poll.log
  if [ "$ST" = "COMPLETE" ]; then
    timeout 500 "$KG" kernels output "$SLUG" -p work/research/moat_v208_out >> work/recon/moat_v208_poll.log 2>&1
    grep -o "V208-DQI-RECEIPT-\(PASS\|FAIL\)" work/research/moat_v208_out/*.log 2>/dev/null | tail -1 >> work/recon/moat_v208_poll.log
    break
  fi
done
echo "$(date -u +%H:%M) final poller done" >> work/recon/moat_v208_poll.log
