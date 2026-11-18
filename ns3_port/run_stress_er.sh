#!/usr/bin/env bash
# Stress and sensitivity tests of the final LAQR-E, evaluation seeds 0-9, ALOHA, 300 nodes.
#  stress: 7 m/s mobility; 20 sources; 100 rounds (twice as long) - LAQR-E, QLFR, QLFR + same retransmission
#  sensitivity: one LAQR-E setting changed at a time (rho 0.9 / 0.99, beacon every 3 rounds, 2 retransmissions)
# Writes results/ns3_stress_er.csv.
set -euo pipefail
NS3=${1:-/home/user/ns-3}; JOBS=${2:-4}
R=$(cd "$(dirname "$0")" && pwd)/results
export LD_LIBRARY_PATH=$NS3/build/lib
BIN=${LAQR_BIN:-$NS3/build/scratch/laqr-sim/ns3.44-laqr-sim}
COMMON="--rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=114 --k=0.15 --roundS=20 --cutHolds=0 --nodes=300 --dataJitter=3.5"
B="--protocol=laqr --ackMode=3 --ackWait=0.5 --ageModel=1"
ER="$B --rho=0.95 --helloEvery=2 --freshRounds=2 --retx=1"
Q="--protocol=qlfr --pdrTh=0.90"
QR="--protocol=qlfr --pdrTh=0.90 --retx=1 --ackWait=0.5"
run() { local x=$1 sc=$2 v=$3 src=$4 sp=$5 rd=$6 s=$7; shift 7
  echo "$x,$sc,$v,$src,$rd,$($BIN $COMMON --sources=$src --speed=$sp --rounds=$rd --seed=$s "$@" 2>/dev/null | head -1)"; }
export -f run; export BIN COMMON
OUT=$R/ns3_stress_er.csv
echo "experiment,scenario,variant,sources,rounds,protocol,nodes,seed,speed,pdr,delay,energy_used,lifetime,tx_per_pkt,helloTx,sendFails" > "$OUT"
{
for s in $(seq 0 9); do
  for vv in "laqr_e $ER" "qlfr $Q" "qlfr_r $QR"; do v=${vv%% *}; a=${vv#* }
    echo "stress speed7 $v 5 7 50 $s $a"; echo "stress sources20 $v 20 3 50 $s $a"; echo "stress rounds100 $v 5 3 100 $s $a"
  done
  echo "sens rho0.9 laqr_e 5 3 50 $s $B --rho=0.9 --helloEvery=2 --freshRounds=2 --retx=1"
  echo "sens rho0.99 laqr_e 5 3 50 $s $B --rho=0.99 --helloEvery=2 --freshRounds=2 --retx=1"
  echo "sens hello3 laqr_e 5 3 50 $s $B --rho=0.95 --helloEvery=3 --freshRounds=3 --retx=1"
  echo "sens retx2 laqr_e 5 3 50 $s $B --rho=0.95 --helloEvery=2 --freshRounds=2 --retx=2"
done
} | xargs -P "$JOBS" -L 1 bash -c 'run "$@"' _ >> "$OUT"
echo "wrote $OUT"
