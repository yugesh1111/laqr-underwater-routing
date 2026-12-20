#!/usr/bin/env bash
# The fair comparison of docs/34 in the second simulator: our protocols against QLFR given the same add-ons.
# 9 protocols x {2,5,10} sources x {K=9, no fading} x seeds 0-9 = 540 runs -> results/sim2_<TAG>.csv. Resumable.
# Usage: [TAG=fair] [JOBS=4] ./run_fair.sh [extra uwsim2 options, e.g. --per=min]
set -euo pipefail
cd "$(dirname "$0")"
EXTRA="${*:-}"
OUT=results/sim2_${TAG:-fair}.csv
g++ -O2 -std=c++17 -o uwsim2 uwsim2.cc
[ -f "$OUT" ] || echo "protocol,sources,fading,seed,pdr,delay,energy_used,lifetime,data_tx_per_packet,beacons,notices" >"$OUT"
one() { ./uwsim2 "$@"; }
export -f one
for seed in $(seq 0 9); do
  for src in 2 5 10; do
    for fad in K9 none; do
      for p in qlfr qlfr_r laqr_e laqr_e_n qlfr_sr_n qlfr_sr_n_max laqr_full laqr_full_long qlfr_all_max; do
        grep -q "^$p,$src,$fad,$seed," "$OUT" && continue
        [ "$fad" = K9 ] && F="--fadingK=9" || F=""
        echo --protocol=$p --seed=$seed --sources=$src $F $EXTRA # unquoted: no trailing blank, which xargs -L 1 reads as "continue"
      done
    done
  done
done | xargs -P "${JOBS:-4}" -L 1 bash -c 'one "$@"' _ >>"$OUT"
n=$(($(wc -l <"$OUT") - 1))
echo "$n runs of 540 in $OUT"
[ "$n" = 540 ]
