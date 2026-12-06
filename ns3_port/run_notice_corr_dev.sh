#!/usr/bin/env bash
# Is the common-mode loss floor partly self-inflicted? Hop-level loss correlation (the diagnostic of
# run_correlation.sh: LAQR-CB, lists without a sink, observed hop failure vs the independent-loss prediction from the
# true per-link reception rates), without and with delivery notices from the receiving sink (+12 dB).
# Development seeds 101-103, 300 nodes, 2/5/10 sources, no fading, ALOHA.
# Writes results/ns3_notice_corr_dev.csv. Usage: ./run_notice_corr_dev.sh [ns3_dir] [jobs]
set -euo pipefail
NS3=${1:-/home/user/ns-3}; JOBS=${2:-4}
R=$(cd "$(dirname "$0")" && pwd)/results
export LD_LIBRARY_PATH=$NS3/build/lib
BIN=${LAQR_BIN:-$NS3/build/scratch/laqr-sim/ns3.44-laqr-sim}
COMMON="--rounds=50 --rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=114 --helloEvery=1 --freshRounds=1 --k=0.15 --roundS=20 --cutHolds=0 --protocol=laqr --ackMode=4 --ackWait=0.5 --dataJitter=3.5 --nodes=300 --rho=0.999"
run() { # variant sources seed [extra]
  local v=$1 src=$2 s=$3; shift 3
  local out res d
  out=$($BIN $COMMON --sources=$src --seed=$s "$@" 2>&1)
  res=$(echo "$out" | head -1)
  d=$(echo "$out" | grep -o "hopN=[^ ]* hopMiss=[^ ]* hopPredRule=[^ ]* hopPredTrue=[^ ]*" | sed 's/[a-zA-Z]*=//g; s/ /,/g')
  echo "$v,$src,${res#*,},${d:-,,,}"
}
export -f run; export BIN COMMON
echo "variant,sources,nodes,seed,speed,pdr,delay,energy_used,lifetime,tx_per_pkt,helloTx,sendFails,hopN,hopMiss,hopPredRule,hopPredTrue" > "$R/ns3_notice_corr_dev.csv"
for src in 2 5 10; do for s in 101 102 103; do echo "base $src $s"; echo "n1_126 $src $s --notice=1 --noticeDb=126"; done; done |
  xargs -P "$JOBS" -L 1 bash -c 'run "$@"' _ >> "$R/ns3_notice_corr_dev.csv"
echo "wrote $R/ns3_notice_corr_dev.csv"
