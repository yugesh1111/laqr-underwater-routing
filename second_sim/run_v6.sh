#!/usr/bin/env bash
# LAQR-E v6 in the second simulator (docs/39): QLFR, v4, v6 and QLFR with every recovery part of v6; v5 only with 20 sources. Seeds 440-449.
# ours:  K = 9, 3 m/s, 5 buoys: 100/300 nodes x 5/10 sources, 300/500 nodes x 20 sources, and 300 nodes, 5 sources with 1 buoy
# paper: k = 0.05 s, Rayleigh fading, 123 dB, 150 m range, 100-500 nodes, 5 sources (the base paper's setting)
# 4 protocols x 10 seeds x 12 cases + v5 x 10 x 2 = 500 runs -> results/sim2_v6.csv (columns: case, then uwsim2's). Resumable.
set -euo pipefail
cd "$(dirname "$0")"
OUT=results/sim2_v6.csv
g++ -O2 -std=c++17 -o uwsim2 uwsim2.cc
[ -f "$OUT" ] || echo "case,protocol,sources,fading,seed,pdr,delay,energy_used,lifetime,data_tx_per_packet,beacons,notices" >"$OUT"
one() { local c=$1; shift; r=$(./uwsim2 "$@") && echo "$c,$r"; }
export -f one
for seed in $(seq 440 449); do
  while read -r c a; do
    for p in qlfr laqr_v4 laqr_v5 laqr_v6 qlfr_v6; do
      [ $p = laqr_v5 ] && [[ $c != *_20 ]] && continue
      grep -q "^$c,$p,[0-9]*,[^,]*,$seed," "$OUT" && continue
      q=""; [ $p = qlfr ] && q="--pdrTh=0.95"
      echo $c --protocol=$p --seed=$seed $a $q
    done
  done <<'L'
ours_100_5 --nodes=100 --sources=5 --fadingK=9
ours_100_10 --nodes=100 --sources=10 --fadingK=9
ours_300_5 --nodes=300 --sources=5 --fadingK=9
ours_300_10 --nodes=300 --sources=10 --fadingK=9
ours_300_20 --nodes=300 --sources=20 --fadingK=9
ours_500_20 --nodes=500 --sources=20 --fadingK=9
ours_300_1buoy --nodes=300 --sources=5 --sinks=1 --fadingK=9
paper_100 --nodes=100 --sources=5 --fadingK=0 --k=0.05 --txDb=123 --rangeCut=150
paper_200 --nodes=200 --sources=5 --fadingK=0 --k=0.05 --txDb=123 --rangeCut=150
paper_300 --nodes=300 --sources=5 --fadingK=0 --k=0.05 --txDb=123 --rangeCut=150
paper_400 --nodes=400 --sources=5 --fadingK=0 --k=0.05 --txDb=123 --rangeCut=150
paper_500 --nodes=500 --sources=5 --fadingK=0 --k=0.05 --txDb=123 --rangeCut=150
L
done | xargs -P "${JOBS:-9}" -L 1 bash -c 'one "$@"' _ >>"$OUT"
n=$(($(wc -l <"$OUT") - 1))
echo "$n runs of 500 in $OUT"
[ "$n" = 500 ]
