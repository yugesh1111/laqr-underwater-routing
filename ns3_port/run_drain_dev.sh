#!/usr/bin/env bash
# Development screening (seeds 101-103) of drain-aware ranking for LAQR-E (--drainW), against QLFR as published.
# Scenarios: 300 nodes; 1, 5, 10 sources (spread-out); 5 sources simultaneous; 5 m/s. Writes results/ns3_drain_dev.csv.
set -euo pipefail
NS3=${1:-/home/user/ns-3}; JOBS=${2:-2}
R=$(cd "$(dirname "$0")" && pwd)/results
export LD_LIBRARY_PATH=$NS3/build/lib
BIN=${LAQR_BIN:-$NS3/build/scratch/laqr-sim/ns3.44-laqr-sim}
COMMON="--rounds=50 --rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=114 --k=0.15 --roundS=20 --cutHolds=0 --nodes=300"
ER="--protocol=laqr --ackMode=3 --ackWait=0.5 --rho=0.95 --ageModel=1 --helloEvery=2 --freshRounds=2 --retx=1"
run() { local sc=$1 v=$2 w=$3 src=$4 sp=$5 j=$6 s=$7; shift 7
  echo "$sc,$v,$w,$src,$($BIN $COMMON --sources=$src --speed=$sp --dataJitter=$j --seed=$s "$@" 2>/dev/null | head -1)"; }
export -f run; export BIN COMMON
OUT=$R/ns3_drain_dev.csv
echo "scenario,variant,drainW,sources,protocol,nodes,seed,speed,pdr,delay,energy_used,lifetime,tx_per_pkt,helloTx,sendFails" > "$OUT"
{
for s in 101 102 103; do
  for sc in "src1 1 3 3.5" "src5 5 3 3.5" "src10 10 3 3.5" "sync5 5 3 0.5" "v5 5 5 3.5"; do
    set -- $sc
    echo "$1 qlfr 0 $2 $3 $4 $s --protocol=qlfr --pdrTh=0.90"
    for w in 0 0.1 0.3 1; do echo "$1 laqr_e $w $2 $3 $4 $s $ER --drainW=$w"; done
  done
done
} | xargs -P "$JOBS" -L 1 bash -c 'run "$@"' _ >> "$OUT"
echo "wrote $OUT"
