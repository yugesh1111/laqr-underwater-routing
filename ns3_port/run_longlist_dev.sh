#!/usr/bin/env bash
# Longer lists in LAQR-E full: which per-hop target rho and link weight wLq? Development seeds 101-105 only, the three
# settings of run_fair_dev.sh, with QLFR + every add-on, no cap (qlfr_all_max) as the mark to beat. Finished rows are
# kept, so the script can be stopped and started again.
# Usage: bash ns3_port/run_longlist_dev.sh /path/to/ns-3 [jobs]   -> results/ns3_longlist_dev.csv
set -euo pipefail
NS3=${1:?give the ns-3 directory}
export BIN=$NS3/build/scratch/laqr-sim/ns3.44-laqr-sim LD_LIBRARY_PATH=$NS3/build/lib DYLD_LIBRARY_PATH=$NS3/build/lib
export C="--rounds=50 --rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=114 --k=0.15 --roundS=20 --cutHolds=0 --retxJitter=1 --fadingK=9 --speed=3 --dataJitter=3.5 --ackWait=0.5 --retx=2 --retxSuppress=1 --progressMemory=1 --notice=1 --noticeDb=126 --noticeCensor=1 --helloEvery=2 --freshRounds=2"
OUT=$(cd "$(dirname "$0")" && pwd)/results/ns3_longlist_dev.csv
one() { read -r tag n src s fl <<<"$1"; l=$($BIN $C --nodes=$n --sources=$src --seed=$s $fl 2>/dev/null | head -1); [ -n "$l" ] && echo "$tag,$src,$l"; }
export -f one
[ -s "$OUT" ] || echo "variant,sources,protocol,nodes,seed,speed,pdr,delay,energy_used,lifetime,tx_per_pkt,helloTx,sendFails" >"$OUT"
for s in 101 102 103 104 105; do for c in "100 10" "300 10" "300 2"; do
  echo "qlfr_all_max $c $s --protocol=qlfr --pdrTh=1.01"
  for r in 0.95 0.99 0.999 0.9999; do for w in 0.25 0; do
    echo "laqr_r${r}_w$w $c $s --protocol=laqr --ackMode=3 --ageModel=1 --rho=$r --wLq=$w"
  done; done
done; done | while read -r tag n src s fl; do
  grep -q "^$tag,$src,[a-z]*,$n,$s," "$OUT" || echo "$tag $n $src $s $fl"
done | tr '\n' '\0' | xargs -0 -P "${2:-7}" -n 1 bash -c 'one "$0"' >>"$OUT"
echo "wrote $OUT"
