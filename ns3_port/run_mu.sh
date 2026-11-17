#!/usr/bin/env bash
# Marginal-utility list rule (LAQR-MU, --lambda) against QLFR at every fixed list length, on the same seeds.
# 300 nodes, spread-out traffic, ALOHA. Usage: ./run_mu.sh <out.csv> "<seeds>" "<lambdas>" "<ackModes>" [ns3_dir] [jobs]
# Development: ./run_mu.sh results/ns3_mu_dev.csv "101 102 103" "0.01 0.03 0.1 0.3" "3 4"
set -euo pipefail
OUT=$1; SEEDS=$2; LAMBDAS=$3; MODES=$4; NS3=${5:-/home/user/ns-3}; JOBS=${6:-4}
export LD_LIBRARY_PATH=$NS3/build/lib
BIN=${LAQR_BIN:-$NS3/build/scratch/laqr-sim/ns3.44-laqr-sim}
COMMON="--rounds=50 --rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=114 --helloEvery=1 --freshRounds=1 --k=0.15 --roundS=20 --cutHolds=0 --nodes=300 --dataJitter=3.5"
run() { # sources variant knob seed args...
  local src=$1 v=$2 k=$3 s=$4; shift 4
  local o; o=$($BIN $COMMON --sources=$src --seed=$s "$@" 2>&1)
  local ml; ml=$(echo "$o" | grep -o "meanList=[^ ]*" | cut -d= -f2)
  echo "$src,$v,$k,$(echo "$o" | head -1),${ml}"
}
export -f run; export BIN COMMON
echo "sources,variant,knob,protocol,nodes,seed,speed,pdr,delay,energy_used,lifetime,tx_per_pkt,helloTx,sendFails,meanList" > "$OUT"
for src in 2 5; do for s in $SEEDS; do
  for L in 1 2 3 4 6 8; do echo "$src qlfr_fixedL $L $s --protocol=qlfr --fixedL=$L"; done
  for m in $MODES; do for l in $LAMBDAS; do
    echo "$src laqr_mu_am$m $l $s --protocol=laqr --ackMode=$m --ackWait=0.5 --lambda=$l"; done; done
done; done | xargs -P "$JOBS" -L 1 bash -c 'run "$@"' _ >> "$OUT"
echo "wrote $OUT"
