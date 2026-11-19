#!/usr/bin/env bash
# Development screen (seeds 101-103) of LAQR-E variants under fading: bias-corrected estimator (ackMode 4) and rho.
# Settings of all protocols are frozen (no re-tuning for fading). 300 nodes, 5 sources, 3 m/s, spread-out traffic.
# Fading: Rician K = 5 (moderate) and Rayleigh (K = 0, harsh). Writes results/ns3_fading_dev2.csv.
set -euo pipefail
NS3=${1:-/home/user/ns-3}; JOBS=${2:-4}
R=$(cd "$(dirname "$0")" && pwd)/results
export LD_LIBRARY_PATH=$NS3/build/lib
BIN=${LAQR_BIN:-$NS3/build/scratch/laqr-sim/ns3.44-laqr-sim}
COMMON="--rounds=50 --rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=114 --k=0.15 --roundS=20 --cutHolds=0 --nodes=300 --sources=5 --speed=3 --dataJitter=3.5"
ER="--protocol=laqr --ackMode=3 --ackWait=0.5 --rho=0.95 --ageModel=1 --helloEvery=2 --freshRounds=2 --retx=1"
run() { local k=$1 v=$2 s=$3; shift 3
  echo "$k,$v,$($BIN $COMMON --fadingK=$k --seed=$s "$@" 2>/dev/null | head -1)"; }
export -f run; export BIN COMMON
OUT=$R/ns3_fading_dev2.csv
echo "fadingK,variant,protocol,nodes,seed,speed,pdr,delay,energy_used,lifetime,tx_per_pkt,helloTx,sendFails" > "$OUT"
for k in 5 0; do for s in 101 102 103; do
  echo "$k laqr_e_cb $s ${ER/--ackMode=3/--ackMode=4}"
  echo "$k laqr_e_r99 $s ${ER/--rho=0.95/--rho=0.99}"
  echo "$k laqr_e_cb_r99 $s $(echo $ER | sed 's/--ackMode=3/--ackMode=4/; s/--rho=0.95/--rho=0.99/')"
done; done | xargs -P "$JOBS" -L 1 bash -c 'run "$@"' _ >> "$OUT"
echo "wrote $OUT"
