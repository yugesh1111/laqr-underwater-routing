#!/usr/bin/env bash
# Delivery-energy trade-off curves: QLFR with every fixed global list length vs LAQR-CB across its reliability
# target rho. 300 nodes, spread-out traffic, 2 and 5 sources, evaluation seeds 0-9, ALOHA.
# Usage: ./run_frontier.sh [ns3_dir] [jobs]     (LAQR_BIN overrides the simulator binary)
set -euo pipefail
NS3=${1:-/home/user/ns-3}; JOBS=${2:-4}
OUT=$(cd "$(dirname "$0")" && pwd)/results/ns3_frontier.csv
export LD_LIBRARY_PATH=$NS3/build/lib
BIN=${LAQR_BIN:-$NS3/build/scratch/laqr-sim/ns3.44-laqr-sim}
COMMON="--rounds=50 --rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=114 --helloEvery=1 --freshRounds=1 --k=0.15 --roundS=20 --cutHolds=0 --dataJitter=3.5 --nodes=300"
echo "sources,variant,knob,protocol,nodes,seed,speed,pdr,delay,energy_used,lifetime,tx_per_pkt,helloTx,sendFails" > "$OUT"
for src in 2 5; do for s in $(seq 0 9); do
  for L in 1 2 3 4 6 8; do echo "$src qlfr_fixedL $L --protocol=qlfr --fixedL=$L --sources=$src --seed=$s"; done
  for r in 0.9 0.99 0.999 0.9999; do echo "$src laqr_cb $r --protocol=laqr --ackMode=4 --ackWait=0.5 --rho=$r --sources=$src --seed=$s"; done
done; done | xargs -P "$JOBS" -L 1 bash -c 'src=$0; v=$1; knob=$2; shift 2; r=$('"$BIN"' '"$COMMON"' "$@" 2>/dev/null); echo "$src,$v,$knob,$r"' >> "$OUT"
echo "wrote $OUT"
