#!/usr/bin/env bash
# Development screening (seeds 101-103) of lifetime-oriented LAQR-E settings against QLFR as published.
# The busiest node spends 70-75% of its energy receiving neighbours' transmissions, so lifetime is set by local
# traffic. Candidates: beacons every 3rd round (h3), lower reliability target (rho 0.9), and both.
# Scenarios as run_drain_dev.sh. Writes results/ns3_life_dev.csv.
set -euo pipefail
NS3=${1:-/home/user/ns-3}; JOBS=${2:-2}
R=$(cd "$(dirname "$0")" && pwd)/results
export LD_LIBRARY_PATH=$NS3/build/lib
BIN=${LAQR_BIN:-$NS3/build/scratch/laqr-sim/ns3.44-laqr-sim}
COMMON="--rounds=50 --rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=114 --k=0.15 --roundS=20 --cutHolds=0 --nodes=300"
B="--protocol=laqr --ackMode=3 --ackWait=0.5 --ageModel=1 --retx=1"
run() { local sc=$1 v=$2 src=$3 sp=$4 j=$5 s=$6; shift 6
  echo "$sc,$v,$src,$($BIN $COMMON --sources=$src --speed=$sp --dataJitter=$j --seed=$s "$@" 2>/dev/null | head -1)"; }
export -f run; export BIN COMMON
OUT=$R/ns3_life_dev.csv
echo "scenario,variant,sources,protocol,nodes,seed,speed,pdr,delay,energy_used,lifetime,tx_per_pkt,helloTx,sendFails" > "$OUT"
{
for s in 101 102 103; do
  for sc in "src1 1 3 3.5" "src5 5 3 3.5" "src10 10 3 3.5" "sync5 5 3 0.5" "v5 5 5 3.5"; do
    set -- $sc
    echo "$1 h3 $2 $3 $4 $s $B --rho=0.95 --helloEvery=3 --freshRounds=3"
    echo "$1 rho90 $2 $3 $4 $s $B --rho=0.9 --helloEvery=2 --freshRounds=2"
    echo "$1 h3rho90 $2 $3 $4 $s $B --rho=0.9 --helloEvery=3 --freshRounds=3"
  done
done
} | xargs -P "$JOBS" -L 1 bash -c 'run "$@"' _ >> "$OUT"
echo "wrote $OUT"
