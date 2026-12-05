#!/usr/bin/env bash
# First comparison with the two 2026 baselines, LQARP (IEEE IoTJ 2026) and LQ-T2OR (IEEE TGCN 2026),
# against QLFR, QLAR and LAQR-E on the density sweep (desync, 5 sources, 3 m/s). "_r" variants get the
# same one implicit-ACK retransmission our protocol uses (the papers themselves have none).
# Notes on both baselines: docs/baselines/lqarp_lqt2or_notes.md.
# Usage: ./run_eval_2026.sh [ns3_dir] [jobs] [seeds]. Writes results/ns3_eval_2026.csv.
# Platform note (Dec 2026): the committed results/ns3_eval_2026.csv was produced on another platform
# (every protocol's numbers, LAQR-E and QLFR included, differ from the Linux build that reproduces the
# regression set), so it must not be mixed with the Linux tables. The held-out Linux evaluation of
# the 2026 baselines is SET=y2026 ./run_eval_st.sh -> results/ns3_eval_2026_heldout.csv.
set -euo pipefail
NS3=${1:-/home/user/ns-3}; JOBS=${2:-4}; SEEDS=${3:-3}
R=$(cd "$(dirname "$0")" && pwd)/results
export LD_LIBRARY_PATH=$NS3/build/lib
BIN=${LAQR_BIN:-$NS3/build/scratch/laqr-sim/ns3.44-laqr-sim}
COMMON="--rounds=50 --rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=114 --k=0.15 --roundS=20 --cutHolds=0 --retxJitter=1"
ER="--protocol=laqr --ackMode=3 --ackWait=0.5 --ageModel=1 --helloEvery=2 --freshRounds=2 --retx=1 --rho=0.95"
QLAR="--protocol=qlar --ackWait=0.5 --retx=3 --qlarReselect=1 --qlarRange=150 --qlarHmin=20 --qlarHmax=160"
run() { local v=$1 n=$2 s=$3; shift 3
  echo "$v,$($BIN $COMMON --nodes=$n --sources=5 --speed=3 --seed=$s --dataJitter=3.5 "$@" 2>/dev/null | head -1)"; }
export -f run; export BIN COMMON
OUT=$R/ns3_eval_2026.csv
echo "variant,protocol,nodes,seed,speed,pdr,delay,energy_used,lifetime,tx_per_pkt,helloTx,sendFails" > "$OUT"
{
for s in $(seq 0 $((SEEDS - 1))); do
  VV=("qlfr --protocol=qlfr --pdrTh=0.90" \
      "qlfr_r --protocol=qlfr --pdrTh=0.90 --retx=1 --ackWait=0.5" \
      "laqr_e $ER" "qlar $QLAR" \
      "lqarp --protocol=lqarp" "lqarp_r --protocol=lqarp --retx=1 --ackWait=0.5" \
      "lqt2or --protocol=lqt2or" "lqt2or_r --protocol=lqt2or --retx=1")
  for vv in "${VV[@]}"; do
    v=${vv%% *}; a=${vv#* }
    for n in 100 200 300 400 500; do echo "$v $n $s $a"; done
  done
done
} | xargs -P "$JOBS" -L 1 bash -c 'run "$@"' _ >> "$OUT"
echo "wrote $OUT"
