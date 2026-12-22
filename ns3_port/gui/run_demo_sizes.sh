#!/usr/bin/env bash
# Demo runs for the Review / viva video: QLFR (base paper) and our protocol at 100, 200, 300, 400 and 500 sensor nodes.
# --sharedWorld=1: both get the same starting positions, the same drift and the same packets at the same times.
# Each run writes a viewer trace (traces/sizes/n<N>_<protocol>.csv), a NetAnim XML (netanim/n<N>_<protocol>.xml)
# and its one-line result (traces/sizes/n<N>_<protocol>.out).
#
# Usage: [PAR=8] bash ns3_port/gui/run_demo_sizes.sh /path/to/ns-3 [seed]
# Setting: the paper's main one: 10 sources on the sea floor, 5 surface sinks (buoys), sea-measured fading K = 9,
# nodes drifting at 3 m/s (60 m per 20 s round, random direction), 50 rounds of 20 s, ALOHA MAC with real collisions.
set -euo pipefail
NS3=${1:?give the ns-3 directory}
SEED=${2:-0}
HERE=$(cd "$(dirname "$0")" && pwd)
BIN=$NS3/build/scratch/laqr-sim/ns3.44-laqr-sim
export LD_LIBRARY_PATH=$NS3/build/lib DYLD_LIBRARY_PATH=$NS3/build/lib
T=$HERE/traces/sizes
A=$HERE/netanim
mkdir -p "$T" "$A"
C="--rounds=50 --rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=114 --k=0.15 --roundS=20 --cutHolds=0 --retxJitter=1 --fadingK=9 --sources=10 --speed=3 --dataJitter=3.5 --sharedWorld=1"
L="--ackWait=0.5 --helloEvery=2 --freshRounds=2"
N="--notice=1 --noticeDb=126 --noticeCensor=1"
M="--retx=2 --retxSuppress=1 --progressMemory=1"
args() {
  case $1 in
  qlfr) echo "--protocol=qlfr --pdrTh=0.95" ;;   # the paper's P_th (Sec. IV-D)
  laqr_e_n) echo "--protocol=laqr --ackMode=3 --ageModel=1 --rho=0.95 --retx=1 $L $N" ;;
  laqr_pm2_n) echo "--protocol=laqr --ackMode=3 --ageModel=1 --rho=0.95 $M $L $N" ;;
  laqr_full_long) echo "--protocol=laqr --ackMode=3 --ageModel=1 --rho=0.9999 $M $L $N" ;;
  qlfr_all_max) echo "--protocol=qlfr --pdrTh=1.01 $M $L $N" ;;
  *) return 1 ;;
  esac
}
C="$C --seed=$SEED"
one() { # nodes protocol
  # The trace and the NetAnim file do not change the simulation; output goes to a file, not a pipe.
  "$BIN" $C --nodes="$1" $(args "$2") --trace="$T/n$1_$2.csv" --anim="$A/n$1_$2.xml" >"$T/n$1_$2.out" 2>&1
  echo "n=$1 $2: $(head -1 "$T/n$1_$2.out")"
}
export -f args one
export BIN C L N M T A
for n in 100 200 300 400 500; do
  for v in qlfr laqr_e_n laqr_pm2_n; do echo "$n $v"; done
done | xargs -P "${PAR:-8}" -L 1 bash -c 'one "$@"' _
echo "Columns: protocol,nodes,seed,speed,delivery,meanDelay_s,sensorEnergy_J,... (see laqr-sim.cc)"
