#!/usr/bin/env bash
# Sparse networks, routing holes and heavy failures (reviewer item 6). 5 sources, 3 m/s, ALOHA, Rician K = 9,
# 50 rounds of 20 s. The "event" column:
#   d<N>_h0 / d<N>_h200   N = 60, 100, 150 nodes, without / with a node-free sphere of radius 200 m at the centre
#                         of the 500 m cube (27% of the volume; wider than the 150 m range), seeds 0-9
#   s_none, s_kill30, s_kill50, s_sinks3   100 nodes; at round 25 nothing / 30% / 50% of the non-source sensors /
#                         3 of the 5 surface sinks fail (separate random stream), seeds 0-19 (for the per-round curves)
# Protocols as in run_learning.sh. Writes results/ns3_sparse.csv. Usage: ./run_sparse.sh [ns3_dir] [jobs]
set -euo pipefail
NS3=${1:-/home/user/ns-3}; JOBS=${2:-4}
R=$(cd "$(dirname "$0")" && pwd)/results
export LD_LIBRARY_PATH=$NS3/build/lib DYLD_LIBRARY_PATH=$NS3/build/lib
BIN=${LAQR_BIN:-$NS3/build/scratch/laqr-sim/ns3.44-laqr-sim}
COMMON="--rounds=50 --rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=114 --k=0.15 --roundS=20 --cutHolds=0 --fadingK=9 --sources=5 --speed=3 --dataJitter=3.5"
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
declare -a EV=()
for n in 60 100 150; do for h in 0 200; do EV+=("d${n}_h${h} --nodes=$n --holeR=$h --killRound=0"); done; done
declare -a ES=("s_none --nodes=100 --killRound=0" "s_kill30 --nodes=100 --killRound=25 --killFrac=0.3"
               "s_kill50 --nodes=100 --killRound=25 --killFrac=0.5" "s_sinks3 --nodes=100 --killRound=25 --killSink=3")
run() { local ev=$1 v=$2 s=$3; shift 3
  local out m c; out=$($BIN $COMMON --seed=$s "$@" 2>&1)
  m=$(echo "$out" | grep -m1 '^metrics' | sed 's/^metrics //; s/[a-zA-Z0-9]*=//g; s/ /,/g')
  c=$(echo "$out" | grep -m1 '^curve' | sed 's/.*killed=\([0-9]*\) pdr=/\1,/')
  echo "$ev,$v,$(echo "$out" | head -1),${m:-,,,,,},${c:-,}"; }
export -f run; export BIN COMMON
echo "event,variant,protocol,nodes,seed,speed,pdr,delay,energy_used,lifetime,tx_per_pkt,helloTx,sendFails,delayP50,delayP90,delayP99,lifeP10,lifeP50,energyJain,killed,curve" > "$R/ns3_sparse.csv"
{
for s in $(seq 0 19); do
  for ee in "${EV[@]}" "${ES[@]}"; do e=${ee%% *}; ea=${ee#* }
    case $e in d*) [ "$s" -le 9 ] || continue;; esac
    for vv in "${V[@]}"; do v=${vv%% *}; a=$(echo "${vv#* }" | sed 's/^ *//')
      echo "$e $v $s $ea $a"
    done
  done
done
} | xargs -P "$JOBS" -L 1 bash -c 'run "$@"' _ >> "$R/ns3_sparse.csv"
echo "wrote $R/ns3_sparse.csv"
