#!/usr/bin/env bash
# Do delivery notices beat QLFR's best fixed list length at equal energy? Development seeds 101-103 only.
# QLFR with every fixed global list length (L = 1, 2, 3, 4, 6, 8), without and with one retry, traces the
# delivery-energy curve that list sizing alone can reach. The notice variants (receiving sink, 126 dB) are LAQR-E,
# LAQR-E + memory + 2 retries (both already in ns3_notice_dev.csv) and QLFR fixed L = 2, 4, 8 with notices, to see
# whether notices move the whole curve, and the two LAQR variants with --noticeCensor=1 (a hop whose packet was
# reported delivered before its deadline gives the link estimator no samples). 300 nodes, 2/5/10 sources, no fading
# and K = 9, ALOHA.
# Writes results/ns3_notice_frontier_dev.csv. Usage: ./run_notice_frontier_dev.sh [ns3_dir] [jobs]
set -euo pipefail
NS3=${1:-/home/user/ns-3}; JOBS=${2:-4}
R=$(cd "$(dirname "$0")" && pwd)/results
export LD_LIBRARY_PATH=$NS3/build/lib
BIN=${LAQR_BIN:-$NS3/build/scratch/laqr-sim/ns3.44-laqr-sim}
COMMON="--rounds=50 --rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=114 --k=0.15 --roundS=20 --cutHolds=0 --retxJitter=1"
run() { local v=$1 k=$2 src=$3 s=$4; shift 4
  local out; out=$($BIN $COMMON --fadingK=$k --nodes=300 --sources=$src --speed=3 --seed=$s --dataJitter=3.5 "$@" 2>&1)
  local res; res=$(echo "$out" | grep -v "^diag\|^ *$" | grep "^qlfr\|^laqr" | head -1)
  local n; n=$(echo "$out" | grep -o "noticeTx=[0-9]* noticeRx=[0-9]* goneDrops=[0-9]*" | sed 's/[a-zA-Z]*=//g; s/ /,/g')
  echo "$v,$k,$src,${res#*,},${n:-0,0,0}"; }
export -f run; export BIN COMMON
OUT=$R/ns3_notice_frontier_dev.csv
echo "variant,fadingK,sources,nodes,seed,speed,pdr,delay,energy_used,lifetime,tx_per_pkt,helloTx,sendFails,noticeTx,noticeRx,goneDrops" > "$OUT"
N="--notice=1 --noticeDb=126"
E="--protocol=laqr --ackMode=3 --ackWait=0.5 --ageModel=1 --helloEvery=2 --freshRounds=2 --rho=0.95"
PM="--retx=2 --retxSuppress=1 --progressMemory=1"
{ for s in 101 102 103; do for k in -1 9; do for src in 2 5 10; do
  for L in 1 2 3 4 6 8; do
    echo "qlfr_L$L $k $src $s --protocol=qlfr --fixedL=$L"
    echo "qlfr_r_L$L $k $src $s --protocol=qlfr --fixedL=$L --retx=1 --ackWait=0.5"
  done
  for L in 2 4 8; do echo "qlfr_L${L}_n1_126 $k $src $s --protocol=qlfr --fixedL=$L $N"; done
  echo "e_n1c_126 $k $src $s $E --retx=1 $N --noticeCensor=1"
  echo "pm2_n1c_126 $k $src $s $E $PM $N --noticeCensor=1"
done; done; done } | xargs -P "$JOBS" -L 1 bash -c 'run "$@"' _ >> "$OUT"
echo "wrote $OUT"
