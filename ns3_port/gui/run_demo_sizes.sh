#!/usr/bin/env bash
# Demo runs for the Review / viva video: QLFR (base paper) and LAQR-E + delivery notices (ours)
# on the same network at 100, 200, 300, 400 and 500 sensor nodes.
# Each run writes a viewer trace (traces/sizes/n<N>_<protocol>.csv), a NetAnim XML (netanim/n<N>_<protocol>.xml)
# and its one-line result (traces/sizes/n<N>_<protocol>.out).
#
# Usage: bash ns3_port/gui/run_demo_sizes.sh /path/to/ns-3 [seed]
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
C="--rounds=50 --rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=114 --k=0.15 --roundS=20 --cutHolds=0 --retxJitter=1 --fadingK=9 --sources=10 --speed=3 --seed=$SEED --dataJitter=3.5"
QLFR="--protocol=qlfr --pdrTh=0.90"
OURS="--protocol=laqr --ackMode=3 --ackWait=0.5 --ageModel=1 --helloEvery=2 --freshRounds=2 --rho=0.95 --retx=1 --notice=1 --noticeDb=126 --noticeCensor=1"
# strongest held-out configuration: + progress memory, a second retry and retry suppression (docs/25, docs/34)
STRONG="--protocol=laqr --ackMode=3 --ackWait=0.5 --ageModel=1 --helloEvery=2 --freshRounds=2 --rho=0.95 --retx=2 --retxSuppress=1 --progressMemory=1 --notice=1 --noticeDb=126 --noticeCensor=1"

run() { # nodes name args...
  local n=$1 name=$2; shift 2
  # The trace and the NetAnim file do not change the simulation; output goes to a file, not a pipe.
  "$BIN" $C --nodes="$n" "$@" --trace="$T/n${n}_${name}.csv" --anim="$A/n${n}_${name}.xml" > "$T/n${n}_${name}.out" 2>&1
  echo "n=$n $name: $(head -1 "$T/n${n}_${name}.out")"
}

for n in 100 200 300 400 500; do
  run "$n" qlfr $QLFR &
  run "$n" laqr_e_n $OURS &
  run "$n" laqr_pm2_n $STRONG &
done
wait
echo "Columns: protocol,nodes,seed,speed,delivery,meanDelay_s,sensorEnergy_J,... (see laqr-sim.cc)"
