#!/usr/bin/env bash
# The base paper's setting in the second simulator with buoy notices 12 dB louder than the sensors and heard beyond 150 m (docs/41).
# QLFR, v4, v6 and QLFR with the recovery parts of v6; 100-500 nodes, k = 0.05 s, 3 m/s, seeds 510-519: 200 runs. Resumable.
set -euo pipefail
cd "$(dirname "$0")"
OUT=results/sim2_v6_loud.csv
g++ -O2 -std=c++17 -o uwsim2 uwsim2.cc
[ -f "$OUT" ] || echo "case,protocol,sources,fading,seed,pdr,delay,energy_used,lifetime,data_tx_per_packet,beacons,notices" >"$OUT"
one() { local c=$1; shift; r=$(./uwsim2 "$@") && echo "$c,$r"; }
export -f one
for seed in $(seq 510 519); do
  for n in 100 200 300 400 500; do
    for p in qlfr laqr_v4 laqr_v6 qlfr_v6; do
      grep -q "^paper_$n,$p,[0-9]*,[^,]*,$seed," "$OUT" && continue
      q=""; [ $p = qlfr ] && q="--pdrTh=0.95"
      echo paper_$n --protocol=$p --seed=$seed --nodes=$n --sources=5 --fadingK=0 --k=0.05 --txDb=123 --rangeCut=150 --noticeDb=135 --noticeFar=1 $q
    done
  done
done | xargs -P "${JOBS:-9}" -L 1 bash -c 'one "$@"' _ >>"$OUT"
n=$(($(wc -l <"$OUT") - 1))
echo "$n runs of 200 in $OUT"
[ "$n" = 200 ]
