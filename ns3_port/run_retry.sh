#!/usr/bin/env bash
# Retry test (diagnostic, ns-3 ground truth, development seeds 101-110). See docs/16.
# Question: does one implicit-ACK retransmission escape the common-mode loss floor pi, i.e. does a
# retry of a truly failed first attempt fail at about the unconditional rate (time diversity works),
# or nearly always (the interference persists over the retry delay)?
# Two configurations, both with one retransmission:
#   cb  : the correlation setting (LAQR-CB, rho = 0.999, beacons every round) plus --retx=1
#   e   : LAQR-E as evaluated (rho = 0.95, sparse beacons, age model, randomised ACK timeout)
# 300 nodes, spread-out traffic, ALOHA, 1/2/5/10 sources.
# Writes results/ns3_retry_dev.csv. Usage: ./run_retry.sh [ns3_dir] [jobs]
set -euo pipefail
NS3=${1:-/home/user/ns-3}; JOBS=${2:-2}
R=$(cd "$(dirname "$0")" && pwd)/results
export LD_LIBRARY_PATH=$NS3/build/lib DYLD_LIBRARY_PATH=$NS3/build/lib
BIN=${LAQR_BIN:-$NS3/build/scratch/laqr-sim/ns3.44-laqr-sim}
BASE="--rounds=50 --rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=114 --k=0.15 --roundS=20 --cutHolds=0 --protocol=laqr --ackWait=0.5 --dataJitter=3.5 --nodes=300"
CB="--helloEvery=1 --freshRounds=1 --ackMode=4 --rho=0.999 --retx=1"
E="--ackMode=3 --rho=0.95 --ageModel=1 --helloEvery=2 --freshRounds=2 --retx=1 --retxJitter=1"
run() { # config sources seed
  local args out res
  if [ "$1" = cb ]; then args=$CB; else args=$E; fi
  out=$($BIN $BASE $args --sources=$2 --seed=$3 2>&1)
  res=$(echo "$out" | head -1)
  echo "$1,$2,${res#*,},$(echo "$out" | grep -o ' hopMiss=[^ ]*' | cut -d= -f2),$(echo "$out" | grep -o ' meanList=[^ ]*' | cut -d= -f2),$(echo "$out" | grep -o ' retxTx=[^ ]*' | cut -d= -f2),$(echo "$out" | grep -o ' spurious=[^ ]*' | cut -d= -f2),$(echo "$out" | grep -o ' retry=[^ ]*' | cut -d= -f2)"
}
export -f run; export BIN BASE CB E
echo "config,sources,nodes,seed,speed,pdr,delay,energy_used,lifetime,tx_per_pkt,helloTx,sendFails,hopMiss,meanList,retxTx,spurious,retry" > "$R/ns3_retry_dev.csv"
for c in cb e; do for src in 1 2 5 10; do for s in $(seq 101 110); do echo "$c $src $s"; done; done; done |
  xargs -P "$JOBS" -L 1 bash -c 'run "$@"' _ >> "$R/ns3_retry_dev.csv"
echo "wrote $R/ns3_retry_dev.csv"
