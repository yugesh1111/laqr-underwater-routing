#!/usr/bin/env bash
# Evaluation of LAQR-E (rank-attributed lists + learned link survival + state piggybacked on data, beacon every
# 2 rounds) on evaluation seeds 0-9, ALOHA. Settings fixed on development seeds 101-103 (docs/08d).
# Baselines: QLFR as published (beacon every round: rows in ns3_eval.csv / ns3_load_sweep.csv / ns3_speed_sweep.csv)
# and QLFR given the same sparse beaconing (qlfr_h2, run here). Writes results/ns3_eval_e.csv.
# Usage: ./run_eval_e.sh [ns3_dir] [jobs]     (LAQR_BIN overrides the binary)
set -euo pipefail
NS3=${1:-/home/user/ns-3}; JOBS=${2:-4}
R=$(cd "$(dirname "$0")" && pwd)/results
export LD_LIBRARY_PATH=$NS3/build/lib
BIN=${LAQR_BIN:-$NS3/build/scratch/laqr-sim/ns3.44-laqr-sim}
COMMON="--rounds=50 --rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=114 --k=0.15 --roundS=20 --cutHolds=0"
E="--protocol=laqr --ackMode=3 --ackWait=0.5 --rho=0.9999 --ageModel=1 --helloEvery=2 --freshRounds=2"
Q2="--protocol=qlfr --helloEvery=2 --freshRounds=2"
run() { # experiment scenario variant nodes sources speed seed jitter args...
  local x=$1 sc=$2 v=$3 n=$4 src=$5 sp=$6 s=$7 j=$8; shift 8
  local o; o=$($BIN $COMMON --nodes=$n --sources=$src --speed=$sp --seed=$s --dataJitter=$j "$@" 2>/dev/null | head -1)
  echo "$x,$sc,$v,$src,$o"
}
export -f run; export BIN COMMON
OUT=$R/ns3_eval_e.csv
echo "experiment,scenario,variant,sources,protocol,nodes,seed,speed,pdr,delay,energy_used,lifetime,tx_per_pkt,helloTx,sendFails" > "$OUT"
{
for s in $(seq 0 9); do
  for src in 1 2 5 10; do echo "load desync laqr_e 300 $src 3 $s 3.5 $E"; echo "load desync qlfr_h2 300 $src 3 $s 3.5 $Q2"; done
  for sp in 1 5; do echo "speed desync laqr_e 300 5 $sp $s 3.5 $E"; echo "speed desync qlfr_h2 300 5 $sp $s 3.5 $Q2"; done
  for sc in "desync 3.5" "sync 0.5"; do set -- $sc; for n in 100 200 300 400 500; do
    echo "density $1 laqr_e $n 5 3 $s $2 $E"; echo "density $1 qlfr_h2 $n 5 3 $s $2 $Q2"; done; done
done
} | xargs -P "$JOBS" -L 1 bash -c 'run "$@"' _ >> "$OUT"
echo "wrote $OUT"
