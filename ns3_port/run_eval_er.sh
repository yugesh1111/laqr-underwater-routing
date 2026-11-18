#!/usr/bin/env bash
# Final LAQR-E (sparse beacons + state in data headers + learned survival + one implicit-ACK retransmission,
# rho = 0.95; chosen on development seeds 101-103, results/ns3_retx_dev.csv) against QLFR as published and QLFR
# with the same retransmission, on evaluation seeds 0-9 and on fresh confirmation seeds 200-209 (never used before).
# All three protocols are run here on both seed sets. Writes results/ns3_eval_er.csv.
# Usage: ./run_eval_er.sh [ns3_dir] [jobs]     (LAQR_BIN overrides the binary)
set -euo pipefail
NS3=${1:-/home/user/ns-3}; JOBS=${2:-4}
R=$(cd "$(dirname "$0")" && pwd)/results
export LD_LIBRARY_PATH=$NS3/build/lib
BIN=${LAQR_BIN:-$NS3/build/scratch/laqr-sim/ns3.44-laqr-sim}
COMMON="--rounds=50 --rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=114 --k=0.15 --roundS=20 --cutHolds=0"
ER="--protocol=laqr --ackMode=3 --ackWait=0.5 --rho=0.95 --ageModel=1 --helloEvery=2 --freshRounds=2 --retx=1"
Q="--protocol=qlfr --pdrTh=0.90"
QR="--protocol=qlfr --pdrTh=0.90 --retx=1 --ackWait=0.5"
run() { local set=$1 x=$2 sc=$3 v=$4 n=$5 src=$6 sp=$7 s=$8 j=$9; shift 9
  echo "$set,$x,$sc,$v,$src,$($BIN $COMMON --nodes=$n --sources=$src --speed=$sp --seed=$s --dataJitter=$j "$@" 2>/dev/null | head -1)"; }
export -f run; export BIN COMMON
OUT=$R/ns3_eval_er.csv
echo "seedset,experiment,scenario,variant,sources,protocol,nodes,seed,speed,pdr,delay,energy_used,lifetime,tx_per_pkt,helloTx,sendFails" > "$OUT"
{
for set in eval fresh; do
  seeds=$([ $set = eval ] && seq 0 9 || seq 200 209)
  for s in $seeds; do for vv in "laqr_e $ER" "qlfr $Q" "qlfr_r $QR"; do v=${vv%% *}; a=${vv#* }
    for src in 1 2 5 10; do echo "$set load desync $v 300 $src 3 $s 3.5 $a"; done
    for sp in 1 5; do echo "$set speed desync $v 300 5 $sp $s 3.5 $a"; done
    for n in 100 200 300 400 500; do echo "$set density desync $v $n 5 3 $s 3.5 $a"; echo "$set density sync $v $n 5 3 $s 0.5 $a"; done
  done; done
done
} | xargs -P "$JOBS" -L 1 bash -c 'run "$@"' _ >> "$OUT"
echo "wrote $OUT"
