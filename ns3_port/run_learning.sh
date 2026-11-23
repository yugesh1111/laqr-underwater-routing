#!/usr/bin/env bash
# Learning curves and reaction to change (reviewer item 3). Seeds 0-19 (5 packets per round per seed, so 20 seeds give 100 per round), 300 nodes, 5 sources, 3 m/s,
# spread-out traffic, ALOHA, Rician K = 9 (lowest measured at sea), 50 rounds of 20 s.
# Events (from round 25 on, chosen with a separate random stream so rounds 0-24 are identical to the no-event run):
#   none       no event: the cold-start learning curve
#   kill10     10% of the non-source sensors fail
#   killsink   one surface sink fails
# Protocols: QLFR as published, QLFR+R, QLFR-SR, QLAR (frozen settings), LAQR-E, LAQR-E + retry suppression.
# Each row carries delivery per round of generation ("curve") plus the usual result and richer metrics.
# Writes results/ns3_learning.csv. Usage: ./run_learning.sh [ns3_dir] [jobs]
set -euo pipefail
NS3=${1:-/home/user/ns-3}; JOBS=${2:-4}
R=$(cd "$(dirname "$0")" && pwd)/results
export LD_LIBRARY_PATH=$NS3/build/lib DYLD_LIBRARY_PATH=$NS3/build/lib
BIN=${LAQR_BIN:-$NS3/build/scratch/laqr-sim/ns3.44-laqr-sim}
COMMON="--rounds=50 --rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=114 --k=0.15 --roundS=20 --cutHolds=0 --fadingK=9 --nodes=300 --sources=5 --speed=3 --dataJitter=3.5"
Q="--protocol=qlfr --pdrTh=0.90"
E="--protocol=laqr --rho=0.95 --ackWait=0.5 --ackMode=3 --helloEvery=2 --freshRounds=2 --ageModel=1 --retx=1 --retxJitter=1"
declare -a V=(
  "qlfr      $Q --helloEvery=1 --freshRounds=1"
  "qlfr_r    $Q --ackWait=0.5 --helloEvery=1 --freshRounds=1 --retx=1 --retxJitter=1"
  "qlfr_h2r  $Q --ackWait=0.5 --helloEvery=2 --freshRounds=2 --retx=1 --retxJitter=1"
  "qlar      --protocol=qlar --ackWait=0.5 --retx=3 --qlarReselect=1 --qlarRange=150 --qlarHmin=20 --qlarHmax=160 --retxJitter=1"
  "laqr_e    $E"
  "laqr_e_s  $E --retxSuppress=2 --suppressWait=0.5"
)
declare -a EV=("none --killRound=0" "kill10 --killRound=25 --killFrac=0.1" "killsink --killRound=25 --killSink=1")
run() { local ev=$1 v=$2 s=$3; shift 3
  local out m c; out=$($BIN $COMMON --seed=$s "$@" 2>&1)
  m=$(echo "$out" | grep -m1 '^metrics' | sed 's/^metrics //; s/[a-zA-Z0-9]*=//g; s/ /,/g')
  c=$(echo "$out" | grep -m1 '^curve' | sed 's/.*killed=\([0-9]*\) pdr=/\1,/')
  echo "$ev,$v,$(echo "$out" | head -1),${m:-,,,,,},${c:-,}"; }
export -f run; export BIN COMMON
echo "event,variant,protocol,nodes,seed,speed,pdr,delay,energy_used,lifetime,tx_per_pkt,helloTx,sendFails,delayP50,delayP90,delayP99,lifeP10,lifeP50,energyJain,killed,curve" > "$R/ns3_learning.csv"
{
for s in $(seq 0 19); do
  for ee in "${EV[@]}"; do e=${ee%% *}; ea=${ee#* }
    for vv in "${V[@]}"; do v=${vv%% *}; a=$(echo "${vv#* }" | sed 's/^ *//')
      echo "$e $v $s $ea $a"
    done
  done
done
} | xargs -P "$JOBS" -L 1 bash -c 'run "$@"' _ >> "$R/ns3_learning.csv"
echo "wrote $R/ns3_learning.csv"
