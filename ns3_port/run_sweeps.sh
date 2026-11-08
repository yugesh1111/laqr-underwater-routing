#!/usr/bin/env bash
# Review-3/4 experiments: DBR baseline over density, mobility sweep, and estimator ground-truth check.
# Usage: ./run_sweeps.sh [ns3_dir] [jobs] [stages]   stages: any of "dbr speed truth" (default: all)
# Evaluation seeds 0-9, ALOHA MAC, same settings as run_eval.sh. LAQR_BIN overrides the simulator binary.
set -euo pipefail
NS3=${1:-/home/user/ns-3}; JOBS=${2:-4}; STAGES=${3:-"dbr speed truth"}
HERE=$(cd "$(dirname "$0")" && pwd); R=$HERE/results
export LD_LIBRARY_PATH=$NS3/build/lib
BIN=${LAQR_BIN:-$NS3/build/scratch/laqr-sim/ns3.44-laqr-sim}
COMMON="--rounds=50 --rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=114 --helloEvery=1 --freshRounds=1 --k=0.15 --roundS=20 --cutHolds=0"
CA="--protocol=laqr --ackMode=3 --ackWait=0.5"
run() { # name scenario jitter speed nodes seed args...
  local name=$1 sc=$2 j=$3 v=$4 n=$5 s=$6; shift 6
  local out; out=$($BIN $COMMON "$@" --nodes=$n --seed=$s --dataJitter=$j --speed=$v 2>&1)
  local res; res=$(echo "$out" | head -1)
  local gt; gt=$(echo "$out" | grep -o "gtN=[^ ]* estMean=[^ ]* trueMean=[^ ]* allTrue=[^ ]* fnNotFwd=[^ ]* fnMissed=[^ ]* fpOther=[^ ]*" | sed 's/[a-zA-Z]*=//g; s/ /,/g')
  echo "$sc,$name,${res#*,},${gt:-,,,,,,}"
}
export -f run; export BIN COMMON CA
HDR="scenario,protocol,nodes,seed,speed,pdr,delay,energy_used,lifetime,tx_per_pkt,helloTx,sendFails,gtN,estMean,trueMean,allTrue,fnNotFwd,fnMissed,fpOther"
# 1) DBR over density, both traffic patterns
if [[ $STAGES == *dbr* ]]; then
echo "$HDR" > $R/ns3_eval_dbr.csv
for sc in "desync 3.5" "sync 0.5"; do set -- $sc; for n in 100 200 300 400 500; do for s in $(seq 0 9); do
  echo "dbr $1 $2 3 $n $s --protocol=dbr"; done; done; done | xargs -P $JOBS -L 1 bash -c 'run "$@"' _ >> $R/ns3_eval_dbr.csv
fi
# 2) mobility sweep, 300 nodes, spread-out traffic
if [[ $STAGES == *speed* ]]; then
echo "$HDR" > $R/ns3_speed_sweep.csv
for v in 1 3 5; do for s in $(seq 0 9); do
  echo "qlfr desync 3.5 $v 300 $s --protocol=qlfr"
  echo "qlfr_retx1 desync 3.5 $v 300 $s --protocol=qlfr --retx=1 --ackWait=0.5"
  echo "laqr_ca desync 3.5 $v 300 $s $CA --rho=0.9999"
  echo "laqr_ca_r desync 3.5 $v 300 $s $CA --rho=0.95 --retx=1"
  echo "dbr desync 3.5 $v 300 $s --protocol=dbr"
done; done | xargs -P $JOBS -L 1 bash -c 'run "$@"' _ >> $R/ns3_speed_sweep.csv
fi
# 3) estimator ground truth (LAQR-CA, no retransmission), all densities and both traffic patterns
if [[ $STAGES == *truth* ]]; then
echo "$HDR" > $R/ns3_estimator_truth.csv
for sc in "desync 3.5" "sync 0.5"; do set -- $sc; for n in 100 200 300 400 500; do for s in $(seq 0 9); do
  echo "laqr_ca $1 $2 3 $n $s $CA --rho=0.9999"; done; done; done | xargs -P $JOBS -L 1 bash -c 'run "$@"' _ >> $R/ns3_estimator_truth.csv
fi
echo done
