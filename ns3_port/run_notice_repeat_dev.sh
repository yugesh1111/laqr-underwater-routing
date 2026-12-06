#!/usr/bin/env bash
# Delivery notices, second screen (development seeds 101-103): repeating the notice (it is lost in collisions more
# often under load) and notice censoring in the link estimator, on LAQR-E. 300 nodes, 2/5/10 sources, no fading and
# K = 9, ALOHA. Same columns as ns3_notice_dev.csv; report_notice.py reads both.
# Writes results/ns3_notice_repeat_dev.csv. Usage: ./run_notice_repeat_dev.sh [ns3_dir] [jobs]
set -euo pipefail
NS3=${1:-/home/user/ns-3}; JOBS=${2:-4}
R=$(cd "$(dirname "$0")" && pwd)/results
export LD_LIBRARY_PATH=$NS3/build/lib
BIN=${LAQR_BIN:-$NS3/build/scratch/laqr-sim/ns3.44-laqr-sim}
COMMON="--rounds=50 --rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=114 --k=0.15 --roundS=20 --cutHolds=0 --retxJitter=1"
E="--protocol=laqr --ackMode=3 --ackWait=0.5 --ageModel=1 --helloEvery=2 --freshRounds=2 --rho=0.95 --retx=1"
N="--notice=1 --noticeDb=126"
run() { local v=$1 k=$2 src=$3 s=$4; shift 4
  local out; out=$($BIN $COMMON --fadingK=$k --nodes=300 --sources=$src --speed=3 --seed=$s --dataJitter=3.5 "$@" 2>&1)
  local res; res=$(echo "$out" | grep "^laqr" | head -1)
  local n; n=$(echo "$out" | grep -o "noticeTx=[0-9]* noticeRx=[0-9]* goneDrops=[0-9]*" | sed 's/[a-zA-Z]*=//g; s/ /,/g')
  echo "$v,$k,$src,${res#*,},${n:-0,0,0}"; }
export -f run; export BIN COMMON
OUT=$R/ns3_notice_repeat_dev.csv
echo "variant,fadingK,sources,nodes,seed,speed,pdr,delay,energy_used,lifetime,tx_per_pkt,helloTx,sendFails,noticeTx,noticeRx,goneDrops" > "$OUT"
{ for s in 101 102 103; do for k in -1 9; do for src in 2 5 10; do
  echo "e_n1r1_126 $k $src $s $E $N --noticeRepeat=1"
  echo "e_n1r2_126 $k $src $s $E $N --noticeRepeat=2"
  echo "e_n1c_126 $k $src $s $E $N --noticeCensor=1"
  echo "e_n1cr1_126 $k $src $s $E $N --noticeCensor=1 --noticeRepeat=1"
done; done; done } | xargs -P "$JOBS" -L 1 bash -c 'run "$@"' _ >> "$OUT"
echo "wrote $OUT"
