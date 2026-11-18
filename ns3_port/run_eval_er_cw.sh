#!/usr/bin/env bash
# Generality: final LAQR-E vs QLFR as published and QLFR + same retransmission under the UanMacCw MAC (carrier
# sense with contention window), density 100-500 nodes, both traffic patterns, 5 sources, evaluation seeds 0-9.
# Same LAQR-E settings as run_eval_er.sh (no re-tuning for this MAC). Writes results/ns3_eval_er_cw.csv.
set -euo pipefail
NS3=${1:-/home/user/ns-3}; JOBS=${2:-4}
R=$(cd "$(dirname "$0")" && pwd)/results
export LD_LIBRARY_PATH=$NS3/build/lib
BIN=${LAQR_BIN:-$NS3/build/scratch/laqr-sim/ns3.44-laqr-sim}
COMMON="--rounds=50 --rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=114 --k=0.15 --roundS=20 --cutHolds=0 --mac=cw --maxAttempts=400"
ER="--protocol=laqr --ackMode=3 --ackWait=0.5 --rho=0.95 --ageModel=1 --helloEvery=2 --freshRounds=2 --retx=1"
Q="--protocol=qlfr --pdrTh=0.90"
QR="--protocol=qlfr --pdrTh=0.90 --retx=1 --ackWait=0.5"
run() { local sc=$1 v=$2 n=$3 s=$4 j=$5; shift 5
  echo "cw,density,$sc,$v,5,$($BIN $COMMON --nodes=$n --sources=5 --seed=$s --dataJitter=$j "$@" 2>/dev/null | head -1)"; }
export -f run; export BIN COMMON
OUT=$R/ns3_eval_er_cw.csv
echo "seedset,experiment,scenario,variant,sources,protocol,nodes,seed,speed,pdr,delay,energy_used,lifetime,tx_per_pkt,helloTx,sendFails" > "$OUT"
for s in $(seq 0 9); do for vv in "laqr_e $ER" "qlfr $Q" "qlfr_r $QR"; do v=${vv%% *}; a=${vv#* }
  for n in 100 200 300 400 500; do echo "desync $v $n $s 3.5 $a"; echo "sync $v $n $s 0.5 $a"; done
done; done | xargs -P "$JOBS" -L 1 bash -c 'run "$@"' _ >> "$OUT"
echo "wrote $OUT"
