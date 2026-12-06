#!/usr/bin/env bash
# Delivery notices from the surface sinks (--notice): development screen on seeds 101-103 only.
# 300 nodes, spread-out traffic, 1-10 sources, no fading and the measured fading level (K = 9), ALOHA.
# LAQR-E and LAQR-E + progress memory + 2 retries, each without notices and with notices from the receiving sink
# (1) or from every sink (2), at the sensors' source level (114 dB) and louder (120, 126 dB; sinks are powered).
# Writes results/ns3_notice_dev.csv. Usage: ./run_notice_dev.sh [ns3_dir] [jobs]
set -euo pipefail
NS3=${1:-/home/user/ns-3}; JOBS=${2:-3}
R=$(cd "$(dirname "$0")" && pwd)/results
export LD_LIBRARY_PATH=$NS3/build/lib
BIN=${LAQR_BIN:-$NS3/build/scratch/laqr-sim/ns3.44-laqr-sim}
COMMON="--rounds=50 --rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=114 --k=0.15 --roundS=20 --cutHolds=0 --retxJitter=1"
E="--protocol=laqr --ackMode=3 --ackWait=0.5 --ageModel=1 --helloEvery=2 --freshRounds=2 --rho=0.95"
PM="--retx=2 --retxSuppress=1 --progressMemory=1"
run() { local v=$1 k=$2 src=$3 s=$4; shift 4
  local out; out=$($BIN $COMMON --fadingK=$k --nodes=300 --sources=$src --speed=3 --seed=$s --dataJitter=3.5 "$@" 2>&1)
  local res; res=$(echo "$out" | grep "^laqr" | head -1)
  local n; n=$(echo "$out" | grep -o "noticeTx=[0-9]* noticeRx=[0-9]* goneDrops=[0-9]*" | sed 's/[a-zA-Z]*=//g; s/ /,/g')
  echo "$v,$k,$src,${res#*,},${n:-0,0,0}"; }
export -f run; export BIN COMMON
OUT=$R/ns3_notice_dev.csv
echo "variant,fadingK,sources,nodes,seed,speed,pdr,delay,energy_used,lifetime,tx_per_pkt,helloTx,sendFails,noticeTx,noticeRx,goneDrops" > "$OUT"
{
for s in 101 102 103; do for k in -1 9; do for src in 1 2 5 10; do
  for vv in "e $E --retx=1" "e_n1_114 $E --retx=1 --notice=1" "e_n1_126 $E --retx=1 --notice=1 --noticeDb=126" \
            "e_n2_120 $E --retx=1 --notice=2 --noticeDb=120" "e_n2_126 $E --retx=1 --notice=2 --noticeDb=126" \
            "pm2 $E $PM" "pm2_n1_126 $E $PM --notice=1 --noticeDb=126" "pm2_n2_126 $E $PM --notice=2 --noticeDb=126"; do
    v=${vv%% *}; a=${vv#* }; echo "$v $k $src $s $a"
  done; done; done; done
} | xargs -P "$JOBS" -L 1 bash -c 'run "$@"' _ >> "$OUT"
echo "wrote $OUT"
