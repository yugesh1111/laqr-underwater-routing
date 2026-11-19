#!/usr/bin/env bash
# Randomised implicit-ACK timeout (--retxJitter): development seeds 101-103 only. Does desynchronising the
# retries of senders that collided help LAQR-E and QLFR+R as it helps QLAR? Writes results/ns3_jitter_dev.csv.
set -euo pipefail
NS3=${1:-/home/user/ns-3}; JOBS=${2:-2}
R=$(cd "$(dirname "$0")" && pwd)/results
export LD_LIBRARY_PATH=$NS3/build/lib
BIN=${LAQR_BIN:-$NS3/build/scratch/laqr-sim/ns3.44-laqr-sim}
COMMON="--rounds=50 --rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=114 --k=0.15 --roundS=20 --cutHolds=0 --nodes=300 --speed=3"
ER="--protocol=laqr --ackMode=3 --ackWait=0.5 --rho=0.95 --ageModel=1 --helloEvery=2 --freshRounds=2 --retx=1"
run() { local sc=$1 v=$2 src=$3 j=$4 s=$5; shift 5; echo "$sc,$v,$src,$($BIN $COMMON --sources=$src --dataJitter=$j --seed=$s "$@" 2>/dev/null | head -1)"; }
export -f run; export BIN COMMON
OUT=$R/ns3_jitter_dev.csv
echo "scenario,variant,sources,protocol,nodes,seed,speed,pdr,delay,energy_used,lifetime,tx_per_pkt,helloTx,sendFails" > "$OUT"
{
for s in 101 102 103; do
  for sc in "desync 5 3.5" "desync 10 3.5" "sync 5 0.5"; do set -- $sc
    for vv in "laqr_e_j0 $ER" "laqr_e_j05 $ER --retxJitter=0.5" "laqr_e_j1 $ER --retxJitter=1" \
              "qlfr_r_j0 --protocol=qlfr --pdrTh=0.90 --retx=1 --ackWait=0.5" "qlfr_r_j1 --protocol=qlfr --pdrTh=0.90 --retx=1 --ackWait=0.5 --retxJitter=1"; do
      echo "$1 ${vv%% *} $2 $3 $s ${vv#* }"
    done
  done
done
} | xargs -P "$JOBS" -L 1 bash -c 'run "$@"' _ >> "$OUT"
echo "wrote $OUT"
