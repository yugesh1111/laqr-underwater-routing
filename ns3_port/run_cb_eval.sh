#!/usr/bin/env bash
# Evaluation of the bias-corrected estimator (LAQR-CB, --ackMode=4) on evaluation seeds 0-9, ALOHA MAC.
# Configurations were fixed on development seeds 101-103 (docs/08b): LAQR-CB rho=0.999, LAQR-CB-HR rho=0.9999.
# Writes results/ns3_eval_cb.csv (density x traffic) and results/ns3_load_cb.csv (offered load), each with the
# estimator ground-truth columns. Usage: ./run_cb_eval.sh [ns3_dir] [jobs]     (LAQR_BIN overrides the binary)
set -euo pipefail
NS3=${1:-/home/user/ns-3}; JOBS=${2:-4}
R=$(cd "$(dirname "$0")" && pwd)/results
export LD_LIBRARY_PATH=$NS3/build/lib
BIN=${LAQR_BIN:-$NS3/build/scratch/laqr-sim/ns3.44-laqr-sim}
COMMON="--rounds=50 --rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=114 --helloEvery=1 --freshRounds=1 --k=0.15 --roundS=20 --cutHolds=0 --protocol=laqr --ackMode=4 --ackWait=0.5"
run() { # tag name jitter nodes sources seed rho
  local out res gt
  out=$($BIN $COMMON --dataJitter=$3 --nodes=$4 --sources=$5 --seed=$6 --rho=$7 2>&1)
  res=$(echo "$out" | head -1)
  gt=$(echo "$out" | grep -o "gtN=[^ ]* estMean=[^ ]* estCorr=[^ ]* trueMean=[^ ]*" | sed 's/[a-zA-Z]*=//g; s/ /,/g')
  echo "$1,$2,${res#*,},$5,${gt:-,,,}"
}
export -f run; export BIN COMMON
HDR="scenario,protocol,nodes,seed,speed,pdr,delay,energy_used,lifetime,tx_per_pkt,helloTx,sendFails,sources,gtN,estMean,estCorr,trueMean"
echo "$HDR" > "$R/ns3_eval_cb.csv"
for sc in "desync 3.5" "sync 0.5"; do set -- $sc; for n in 100 200 300 400 500; do for s in $(seq 0 9); do
  echo "$1 laqr_cb $2 $n 5 $s 0.999"; echo "$1 laqr_cb_hr $2 $n 5 $s 0.9999"; done; done; done |
  xargs -P "$JOBS" -L 1 bash -c 'run "$@"' _ >> "$R/ns3_eval_cb.csv"
echo "$HDR" > "$R/ns3_load_cb.csv"
for src in 1 2 5 10; do for s in $(seq 0 9); do
  echo "desync laqr_cb 3.5 300 $src $s 0.999"; echo "desync laqr_cb_hr 3.5 300 $src $s 0.9999"; done; done |
  xargs -P "$JOBS" -L 1 bash -c 'run "$@"' _ >> "$R/ns3_load_cb.csv"
echo done
