#!/usr/bin/env bash
# Spurious-retry suppression screen (development seeds 101-110 only; see docs/16).
# LAQR-E exactly as in the final evaluation (run_eval_v2.sh), with --retxSuppress off / 1 / 2 (0.5 s, 1.0 s).
# The 16 final-evaluation scenarios: load (1/2/5/10 sources), speed (1/5 m/s), density (100-500 nodes,
# spread-out and simultaneous traffic). No fading.
# Writes results/ns3_suppress_dev.csv. Usage: ./run_suppress_dev.sh [ns3_dir] [jobs]
set -euo pipefail
NS3=${1:-/home/user/ns-3}; JOBS=${2:-4}
R=$(cd "$(dirname "$0")" && pwd)/results
export LD_LIBRARY_PATH=$NS3/build/lib DYLD_LIBRARY_PATH=$NS3/build/lib
BIN=${LAQR_BIN:-$NS3/build/scratch/laqr-sim/ns3.44-laqr-sim}
COMMON="--rounds=50 --rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=114 --k=0.15 --roundS=20 --cutHolds=0 --retxJitter=1"
ER="--protocol=laqr --ackMode=3 --ackWait=0.5 --ageModel=1 --helloEvery=2 --freshRounds=2 --retx=1 --rho=0.95"
run() { local x=$1 sc=$2 v=$3 n=$4 src=$5 sp=$6 s=$7 j=$8; shift 8
  local out; out=$($BIN $COMMON $ER --nodes=$n --sources=$src --speed=$sp --seed=$s --dataJitter=$j "$@" 2>&1)
  local d; d=$(for k in retxTx retrySent retrySentSpurious retrySuppressed suppressedSpurious; do echo "$out" | grep -o " $k=[^ ]*" | head -1 | cut -d= -f2; done | paste -sd, -)
  echo "$x,$sc,$v,$src,$(echo "$out" | head -1),$d"; }
export -f run; export BIN COMMON ER
echo "experiment,scenario,variant,sources,protocol,nodes,seed,speed,pdr,delay,energy_used,lifetime,tx_per_pkt,helloTx,sendFails,retxTx,retrySent,retrySentSpurious,retrySuppressed,suppressedSpurious" > "$R/ns3_suppress_dev.csv"
{
for s in $(seq 101 110); do
  for vv in "off --retxSuppress=0" "s1 --retxSuppress=1" "s2_05 --retxSuppress=2 --suppressWait=0.5" "s2_10 --retxSuppress=2 --suppressWait=1.0"; do
    v=${vv%% *}; a=${vv#* }
    for src in 1 2 5 10; do echo "load desync $v 300 $src 3 $s 3.5 $a"; done
    for sp in 1 5; do echo "speed desync $v 300 5 $sp $s 3.5 $a"; done
    for n in 100 200 300 400 500; do echo "density desync $v $n 5 3 $s 3.5 $a"; echo "density sync $v $n 5 3 $s 0.5 $a"; done
  done
done
} | xargs -P "$JOBS" -L 1 bash -c 'run "$@"' _ >> "$R/ns3_suppress_dev.csv"
echo "wrote $R/ns3_suppress_dev.csv"
