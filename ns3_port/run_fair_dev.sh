#!/usr/bin/env bash
# QLFR with every add-on of LAQR-E full (SET=fair, qlfr_all): which delivery target suits it best? Development seeds
# 101-105 only, three settings. Rule fixed before the runs: highest mean delivery over the three settings.
# Usage: bash ns3_port/run_fair_dev.sh /path/to/ns-3 [jobs]   -> results/ns3_fair_dev.csv
set -euo pipefail
NS3=${1:?give the ns-3 directory}
export BIN=$NS3/build/scratch/laqr-sim/ns3.44-laqr-sim LD_LIBRARY_PATH=$NS3/build/lib DYLD_LIBRARY_PATH=$NS3/build/lib
export C="--rounds=50 --rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=114 --k=0.15 --roundS=20 --cutHolds=0 --retxJitter=1 --fadingK=9 --speed=3 --dataJitter=3.5 --ackWait=0.5 --retx=2 --retxSuppress=1 --progressMemory=1 --notice=1 --noticeDb=126 --noticeCensor=1 --helloEvery=2 --freshRounds=2"
OUT=$(cd "$(dirname "$0")" && pwd)/results/ns3_fair_dev.csv
one() { read -r tag n src s fl <<<"$1"; echo "$tag,$src,$($BIN $C --nodes=$n --sources=$src --seed=$s $fl 2>/dev/null | head -1)"; }
export -f one
echo "variant,sources,protocol,nodes,seed,speed,pdr,delay,energy_used,lifetime,tx_per_pkt,helloTx,sendFails" >"$OUT"
for s in 101 102 103 104 105; do for c in "100 10" "300 10" "300 2"; do
  for t in 0.90 0.95 0.97 0.99 1.01; do echo "qlfr_all_$t $c $s --protocol=qlfr --pdrTh=$t"; done
  echo "laqr_pm2_n $c $s --protocol=laqr --ackMode=3 --ageModel=1 --rho=0.95"
done; done | tr '\n' '\0' | xargs -0 -P "${2:-7}" -n 1 bash -c 'one "$0"' >>"$OUT"
echo "wrote $OUT"
