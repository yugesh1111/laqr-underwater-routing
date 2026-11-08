#!/usr/bin/env bash
# Offered-load sweep: number of sea-floor sources 1, 2, 5, 10 at 300 nodes (evaluation seeds 0-9, ALOHA,
# spread-out traffic). Tests whether LAQR/LAQR-CA adapt list length to the collision regime.
# Usage: ./run_load_sweep.sh [ns3_dir] [jobs]      (LAQR_BIN overrides the simulator binary)
set -euo pipefail
NS3=${1:-/home/user/ns-3}; JOBS=${2:-2}
OUT=$(cd "$(dirname "$0")" && pwd)/results/ns3_load_sweep.csv
export LD_LIBRARY_PATH=$NS3/build/lib
BIN=${LAQR_BIN:-$NS3/build/scratch/laqr-sim/ns3.44-laqr-sim}
COMMON="--rounds=50 --rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=114 --helloEvery=1 --freshRounds=1 --k=0.15 --roundS=20 --cutHolds=0 --dataJitter=3.5 --nodes=300"
echo "sources,protocol,nodes,seed,speed,pdr,delay,energy_used,lifetime,tx_per_pkt,helloTx,sendFails" > "$OUT"
for src in 1 2 5 10; do for s in $(seq 0 9); do
  echo "$src qlfr --protocol=qlfr --seed=$s --sources=$src"
  echo "$src laqr --protocol=laqr --seed=$s --sources=$src"
  echo "$src laqr_ca --protocol=laqr --ackMode=3 --ackWait=0.5 --rho=0.9999 --seed=$s --sources=$src"
done; done | xargs -P "$JOBS" -L 1 bash -c 'src=$0; name=$1; shift; r=$('"$BIN"' '"$COMMON"' "$@" 2>/dev/null); echo "$src,$name,${r#*,}"' >> "$OUT"
echo "wrote $OUT"
