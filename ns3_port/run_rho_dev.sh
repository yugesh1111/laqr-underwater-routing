#!/usr/bin/env bash
# Fade-aware list rule, step 2 (dev seeds 101-103): does the stricter target that helps under fading (rho 0.995) cost anything WITHOUT fading?
# reliability target (longer lists) recover LAQR-E's delivery loss against the retransmitting QLFR baselines?
# All retransmitting protocols use --retxJitter=1. Writes results/ns3_rho_dev.csv.
set -euo pipefail
NS3=${1:-/home/user/ns-3}; JOBS=${2:-2}
R=$(cd "$(dirname "$0")" && pwd)/results
export LD_LIBRARY_PATH=$NS3/build/lib
BIN=${LAQR_BIN:-$NS3/build/scratch/laqr-sim/ns3.44-laqr-sim}
COMMON="--rounds=50 --rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=114 --k=0.15 --roundS=20 --cutHolds=0 --nodes=300 --speed=3 --retxJitter=1"
ER="--protocol=laqr --ackMode=3 --ackWait=0.5 --ageModel=1 --helloEvery=2 --freshRounds=2 --retx=1"
run() { local k=$1 v=$2 src=$3 j=$4 s=$5; shift 5; echo "$k,$v,$src,$($BIN $COMMON --fadingK=$k --sources=$src --dataJitter=$j --seed=$s "$@" 2>/dev/null | head -1)"; }
export -f run; export BIN COMMON
OUT=$R/ns3_rho_dev.csv
echo "fadingK,variant,sources,protocol,nodes,seed,speed,pdr,delay,energy_used,lifetime,tx_per_pkt,helloTx,sendFails" > "$OUT"
{
for s in 101 102 103; do for k in -1; do for src in 5 10 5s; do tag=""; j=3.5; [ $src = 5s ] && { src=5; j=0.5; tag=_sync; }
  # rho 0.95 and QLFR+R with the same settings are already in ns3_jitter_dev.csv (laqr_e_j1, qlfr_r_j1)
  for vv in "laqr_e99 $ER --rho=0.99" "laqr_e995 $ER --rho=0.995" \
            "qlfr_h2r --protocol=qlfr --pdrTh=0.90 --retx=1 --ackWait=0.5 --helloEvery=2 --freshRounds=2"; do
    echo "$k ${vv%% *}$tag $src $j $s ${vv#* }"
  done
done; done; done
} | xargs -P "$JOBS" -L 1 bash -c 'run "$@"' _ >> "$OUT"
echo "wrote $OUT"
