#!/usr/bin/env bash
# Development screen for LAQR-E full (docs/34_full_variant_and_delay.md). Development seeds 101-105 only.
# 100 and 300 sensor nodes, 10 sources, sea-measured fading K = 9, 3 m/s, ALOHA, 50 rounds of 20 s.
#  (1) QLFR, QLFR + 1 retry, LAQR-E + notices and LAQR-E full, each with an event trace
#      (for report_delay_anatomy.py)          -> results/ns3_full_dev_screen.csv, $TR/tr_<variant>_<nodes>_<seed>.csv
#  (2) the retry timer of LAQR-E full: listen time (--ackWait) and random extra (--retxJitter)
#                                              -> results/ns3_full_dev_timer.csv
# Usage: bash ns3_port/run_full_dev.sh /path/to/ns-3 [trace_dir]
set -euo pipefail
NS3=${1:?give the ns-3 directory}
TR=${2:-/tmp/laqr_full_dev}
R=$(cd "$(dirname "$0")" && pwd)/results
mkdir -p "$TR"
export BIN=$NS3/build/scratch/laqr-sim/ns3.44-laqr-sim TR
export LD_LIBRARY_PATH=$NS3/build/lib DYLD_LIBRARY_PATH=$NS3/build/lib
export C="--rounds=50 --rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=114 --k=0.15 --roundS=20 --cutHolds=0 --fadingK=9 --sources=10 --speed=3 --dataJitter=3.5"
export E="--protocol=laqr --ackMode=3 --ageModel=1 --helloEvery=2 --freshRounds=2 --rho=0.95"
export N="--notice=1 --noticeDb=126 --noticeCensor=1"
export Q="--protocol=qlfr --pdrTh=0.90"

screen() { v=$1 n=$2 s=$3
  case $v in
    qlfr) a="$Q --retxJitter=1";;
    qlfr_r) a="$Q --retx=1 --ackWait=0.5 --retxJitter=1";;
    laqr_e_n) a="$E --ackWait=0.5 --retxJitter=1 --retx=1 $N";;
    laqr_pm2_n) a="$E --ackWait=0.5 --retxJitter=1 --retx=2 --retxSuppress=1 --progressMemory=1 $N";;
  esac
  echo "$v,$($BIN $C --nodes=$n --seed=$s $a --trace="$TR/tr_${v}_${n}_${s}.csv" 2>/dev/null | head -1)"; }
timer() { tag=$1 n=$2 s=$3 aw=$4 j=$5
  echo "$tag,$($BIN $C --nodes=$n --seed=$s $E --retx=2 --retxSuppress=1 --progressMemory=1 $N --ackWait=$aw --retxJitter=$j 2>/dev/null | head -1)"; }
export -f screen timer

echo "variant,protocol,nodes,seed,speed,pdr,delay,energy_used,lifetime,tx_per_pkt,helloTx,sendFails" > "$R/ns3_full_dev_screen.csv"
for n in 100 300; do for s in 101 102 103 104 105; do for v in qlfr qlfr_r laqr_e_n laqr_pm2_n; do echo "$v $n $s"; done; done; done |
  xargs -P "${PAR:-6}" -L 1 bash -c 'screen "$@"' _ | sort -t, -k3,3n -k1,1 -k4,4n >> "$R/ns3_full_dev_screen.csv"

echo "timer,protocol,nodes,seed,speed,pdr,delay,energy_used,lifetime,tx_per_pkt,helloTx,sendFails" > "$R/ns3_full_dev_timer.csv"
for n in 100 300; do for s in 101 102 103 104 105; do
  for c in "aw50_j100 0.5 1" "aw50_j25 0.5 0.25" "aw25_j50 0.25 0.5" "aw25_j25 0.25 0.25" "aw15_j25 0.15 0.25"; do
    set -- $c; echo "$1 $n $s $2 $3"; done; done; done |
  xargs -P "${PAR:-6}" -L 1 bash -c 'timer "$@"' _ | sort -t, -k3,3n -k1,1 -k4,4n >> "$R/ns3_full_dev_timer.csv"
echo "wrote $R/ns3_full_dev_screen.csv and $R/ns3_full_dev_timer.csv; traces in $TR"
