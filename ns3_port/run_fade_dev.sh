#!/usr/bin/env bash
# Fade-aware list rule, step 1 (development seeds 101-103 only): under Rayleigh fading (K=0), does a stricter
# reliability target (longer lists) recover LAQR-E's delivery loss against the retransmitting QLFR baselines?
# All retransmitting protocols use --retxJitter=1. Writes results/ns3_fade_dev.csv.
set -euo pipefail
NS3=${1:-/home/user/ns-3}; JOBS=${2:-2}
R=$(cd "$(dirname "$0")" && pwd)/results
export LD_LIBRARY_PATH=$NS3/build/lib
BIN=${LAQR_BIN:-$NS3/build/scratch/laqr-sim/ns3.44-laqr-sim}
COMMON="--rounds=50 --rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=114 --k=0.15 --roundS=20 --cutHolds=0 --nodes=300 --speed=3 --retxJitter=1"
ER="--protocol=laqr --ackMode=3 --ackWait=0.5 --ageModel=1 --helloEvery=2 --freshRounds=2 --retx=1"
run() { local k=$1 v=$2 src=$3 j=$4 s=$5; shift 5; echo "$k,$v,$src,$($BIN $COMMON --fadingK=$k --sources=$src --dataJitter=$j --seed=$s "$@" 2>/dev/null | head -1)"; }
export -f run; export BIN COMMON
OUT=$R/ns3_fade_dev.csv
echo "fadingK,variant,sources,protocol,nodes,seed,speed,pdr,delay,energy_used,lifetime,tx_per_pkt,helloTx,sendFails" > "$OUT"
{
for s in 101 102 103; do for k in 0 5; do for src in 5 10; do
  for vv in "laqr_e95 $ER --rho=0.95" "laqr_e99 $ER --rho=0.99" "laqr_e995 $ER --rho=0.995" "laqr_e999 $ER --rho=0.999" \
            "qlfr_r --protocol=qlfr --pdrTh=0.90 --retx=1 --ackWait=0.5" \
            "qlfr_h2r --protocol=qlfr --pdrTh=0.90 --retx=1 --ackWait=0.5 --helloEvery=2 --freshRounds=2"; do
    echo "$k ${vv%% *} $src 3.5 $s ${vv#* }"
  done
done; done; done
} | xargs -P "$JOBS" -L 1 bash -c 'run "$@"' _ >> "$OUT"
echo "wrote $OUT"
