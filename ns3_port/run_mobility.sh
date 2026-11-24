#!/usr/bin/env bash
# Ocean-current mobility (reviewer item 5). Seeds 0-9, 5 sources, ALOHA, Rician K = 9, 50 rounds of 20 s.
# Mobility (the "event" column): rw = 3-D random walk (the paper's model); gm = Gauss-Markov, memory 0.85
# (QLAR's own evaluation); mcm = meandering current (Caruso et al., INFOCOM 2008; --speed is the jet's peak speed,
# depth drifts at 0.1 m/s). Each at 100 and 300 nodes and at 1 and 3 m/s.
# Protocols as in run_learning.sh. Writes results/ns3_mobility.csv. Usage: ./run_mobility.sh [ns3_dir] [jobs]
set -euo pipefail
NS3=${1:-/home/user/ns-3}; JOBS=${2:-4}
R=$(cd "$(dirname "$0")" && pwd)/results
export LD_LIBRARY_PATH=$NS3/build/lib DYLD_LIBRARY_PATH=$NS3/build/lib
BIN=${LAQR_BIN:-$NS3/build/scratch/laqr-sim/ns3.44-laqr-sim}
COMMON="--rounds=50 --rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=114 --k=0.15 --roundS=20 --cutHolds=0 --fadingK=9 --sources=5 --dataJitter=3.5"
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
for m in "rw " "gm --gmAlpha=0.85" "mcm --mcm=1"; do for n in 100 300; do for sp in 1 3; do
  EV+=("${m%% *}_n${n}_v${sp} --nodes=$n --speed=$sp ${m#* }"); done; done; done
run() { local ev=$1 v=$2 s=$3; shift 3
  local out m c; out=$($BIN $COMMON --seed=$s "$@" 2>&1)
  m=$(echo "$out" | grep -m1 '^metrics' | sed 's/^metrics //; s/[a-zA-Z0-9]*=//g; s/ /,/g')
  c=$(echo "$out" | grep -m1 '^curve' | sed 's/.*killed=\([0-9]*\) pdr=/\1,/')
  echo "$ev,$v,$(echo "$out" | head -1),${m:-,,,,,},${c:-,}"; }
export -f run; export BIN COMMON
echo "event,variant,protocol,nodes,seed,speed,pdr,delay,energy_used,lifetime,tx_per_pkt,helloTx,sendFails,delayP50,delayP90,delayP99,lifeP10,lifeP50,energyJain,killed,curve" > "$R/ns3_mobility.csv"
{
for s in $(seq 0 9); do
  for ee in "${EV[@]}"; do e=${ee%% *}; ea=${ee#* }
    for vv in "${V[@]}"; do v=${vv%% *}; a=$(echo "${vv#* }" | sed 's/^ *//')
      echo "$e $v $s $ea $a"
    done
  done
done
} | xargs -P "$JOBS" -L 1 bash -c 'run "$@"' _ >> "$R/ns3_mobility.csv"
echo "wrote $R/ns3_mobility.csv"
