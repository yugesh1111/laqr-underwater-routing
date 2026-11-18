#!/usr/bin/env bash
# Missing baseline: QLFR given BOTH of LAQR-E's beacon and repair changes - beacons every 2nd round (entries live 2
# rounds) and one implicit-ACK retransmission. Same scenarios and seeds as run_eval_er.sh (eval 0-9, fresh 200-209)
# plus UanMacCw density (seeds 0-9). Writes results/ns3_eval_h2r.csv (same columns as ns3_eval_er.csv).
# Usage: ./run_eval_h2r.sh [ns3_dir] [jobs]
set -euo pipefail
NS3=${1:-/home/user/ns-3}; JOBS=${2:-4}
R=$(cd "$(dirname "$0")" && pwd)/results
export LD_LIBRARY_PATH=$NS3/build/lib
BIN=${LAQR_BIN:-$NS3/build/scratch/laqr-sim/ns3.44-laqr-sim}
COMMON="--rounds=50 --rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=114 --k=0.15 --roundS=20 --cutHolds=0"
H2R="--protocol=qlfr --pdrTh=0.90 --retx=1 --ackWait=0.5 --helloEvery=2 --freshRounds=2"
CW="--mac=cw --maxAttempts=400"
run() { local set=$1 x=$2 sc=$3 v=$4 n=$5 src=$6 sp=$7 s=$8 j=$9; shift 9
  echo "$set,$x,$sc,$v,$src,$($BIN $COMMON --nodes=$n --sources=$src --speed=$sp --seed=$s --dataJitter=$j "$@" 2>/dev/null | head -1)"; }
export -f run; export BIN COMMON
OUT=$R/ns3_eval_h2r.csv
echo "seedset,experiment,scenario,variant,sources,protocol,nodes,seed,speed,pdr,delay,energy_used,lifetime,tx_per_pkt,helloTx,sendFails" > "$OUT"
{
for set in eval fresh; do
  seeds=$([ $set = eval ] && seq 0 9 || seq 200 209)
  for s in $seeds; do
    for src in 1 2 5 10; do echo "$set load desync qlfr_h2r 300 $src 3 $s 3.5 $H2R"; done
    for sp in 1 5; do echo "$set speed desync qlfr_h2r 300 5 $sp $s 3.5 $H2R"; done
    for n in 100 200 300 400 500; do echo "$set density desync qlfr_h2r $n 5 3 $s 3.5 $H2R"; echo "$set density sync qlfr_h2r $n 5 3 $s 0.5 $H2R"; done
  done
done
for s in $(seq 0 9); do for n in 100 200 300 400 500; do
  echo "cw density desync qlfr_h2r $n 5 3 $s 3.5 $H2R $CW"; echo "cw density sync qlfr_h2r $n 5 3 $s 0.5 $H2R $CW"
done; done
} | xargs -P "$JOBS" -L 1 bash -c 'run "$@"' _ >> "$OUT"
echo "wrote $OUT"
