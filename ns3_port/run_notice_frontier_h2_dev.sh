#!/usr/bin/env bash
# Companion to run_notice_frontier_dev.sh: QLFR with every fixed global list length, with LAQR-E's sparse beacons
# (--helloEvery=2 --freshRounds=2, as QLFR-SR), without and with one retry. With these the QLFR hull no longer pays
# for beacons that LAQR-E does not send, so a gain over the hull cannot come from the beacon schedule.
# Development seeds 101-103, 300 nodes, 2/5/10 sources, no fading and K = 9, ALOHA.
# Writes results/ns3_notice_frontier_h2_dev.csv. Usage: ./run_notice_frontier_h2_dev.sh [ns3_dir] [jobs]
set -euo pipefail
NS3=${1:-/home/user/ns-3}; JOBS=${2:-4}
R=$(cd "$(dirname "$0")" && pwd)/results
export LD_LIBRARY_PATH=$NS3/build/lib
BIN=${LAQR_BIN:-$NS3/build/scratch/laqr-sim/ns3.44-laqr-sim}
COMMON="--rounds=50 --rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=114 --k=0.15 --roundS=20 --cutHolds=0 --retxJitter=1"
run() { local v=$1 k=$2 src=$3 s=$4; shift 4
  local res; res=$($BIN $COMMON --fadingK=$k --nodes=300 --sources=$src --speed=3 --seed=$s --dataJitter=3.5 "$@" 2>/dev/null | grep "^qlfr" | head -1)
  echo "$v,$k,$src,${res#*,},0,0,0"; }
export -f run; export BIN COMMON
OUT=$R/ns3_notice_frontier_h2_dev.csv
echo "variant,fadingK,sources,nodes,seed,speed,pdr,delay,energy_used,lifetime,tx_per_pkt,helloTx,sendFails,noticeTx,noticeRx,goneDrops" > "$OUT"
H="--helloEvery=2 --freshRounds=2"
{ for s in 101 102 103; do for k in -1 9; do for src in 2 5 10; do
  for L in 1 2 3 4 6 8; do
    echo "qlfr_h2_L$L $k $src $s --protocol=qlfr --fixedL=$L $H"
    echo "qlfr_h2r_L$L $k $src $s --protocol=qlfr --fixedL=$L --retx=1 --ackWait=0.5 $H"
  done
done; done; done } | xargs -P "$JOBS" -L 1 bash -c 'run "$@"' _ >> "$OUT"
echo "wrote $OUT"
