#!/usr/bin/env bash
# Hop-level loss correlation (diagnostic, ns-3 ground truth). For every data packet LAQR-CB sends to a
# list without a sink, record whether no listed candidate decoded it (observed hop failure), and the
# failure probability that independent marginals predict, from the list rule's own estimates and from
# the true per-link reception rates. 300 nodes, spread-out traffic, 1-10 sources, seeds 0-4, ALOHA.
# Writes results/ns3_correlation.csv. Usage: ./run_correlation.sh [ns3_dir] [jobs]
set -euo pipefail
NS3=${1:-/home/user/ns-3}; JOBS=${2:-2}
R=$(cd "$(dirname "$0")" && pwd)/results
export LD_LIBRARY_PATH=$NS3/build/lib
BIN=${LAQR_BIN:-$NS3/build/scratch/laqr-sim/ns3.44-laqr-sim}
COMMON="--rounds=50 --rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=114 --helloEvery=1 --freshRounds=1 --k=0.15 --roundS=20 --cutHolds=0 --protocol=laqr --ackMode=4 --ackWait=0.5 --dataJitter=3.5 --nodes=300"
run() { # sources seed rho
  local out res d
  out=$($BIN $COMMON --sources=$1 --seed=$2 --rho=$3 2>&1)
  res=$(echo "$out" | head -1)
  d=$(echo "$out" | grep -o "hopN=[^ ]* hopMiss=[^ ]* hopPredRule=[^ ]* hopPredTrue=[^ ]*" | sed 's/[a-zA-Z]*=//g; s/ /,/g')
  echo "$1,$3,${res#*,},${d:-,,,}"
}
export -f run; export BIN COMMON
echo "sources,rho,nodes,seed,speed,pdr,delay,energy_used,lifetime,tx_per_pkt,helloTx,sendFails,hopN,hopMiss,hopPredRule,hopPredTrue" > "$R/ns3_correlation.csv"
for src in 1 2 5 10; do for s in $(seq 0 4); do echo "$src $s 0.999"; done; done |
  xargs -P "$JOBS" -L 1 bash -c 'run "$@"' _ >> "$R/ns3_correlation.csv"
echo "wrote $R/ns3_correlation.csv"
