#!/usr/bin/env bash
# Held-out comparison in the second simulator: 4 protocols x {2,5,10} sources x {K=9, no fading} x seeds 0-9.
# Resumable: runs already in the CSV are skipped. Usage: ./run.sh [extra uwsim2 options, e.g. --per=min] 
set -euo pipefail
cd "$(dirname "$0")"
EXTRA="${*:-}"
TAG=${TAG:-eval}
OUT=results/sim2_${TAG}.csv
g++ -O2 -std=c++17 -o uwsim2 uwsim2.cc
[ -f "$OUT" ] || echo "protocol,sources,fading,seed,pdr,delay,energy_used,lifetime,data_tx_per_packet,beacons,notices" > "$OUT"
for seed in $(seq 0 9); do
  for src in 2 5 10; do
    for fad in K9 none; do
      for p in qlfr qlfr_r laqr_e laqr_e_n; do
        grep -q "^$p,$src,$fad,$seed," "$OUT" && continue
        F=""; [ "$fad" = K9 ] && F="--fadingK=9"
        ./uwsim2 --protocol=$p --seed=$seed --sources=$src $F $EXTRA >> "$OUT"
      done
    done
  done
done
echo done "$(($(wc -l < "$OUT") - 1)) runs"
