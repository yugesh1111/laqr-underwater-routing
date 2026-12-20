#!/usr/bin/env bash
# Evaluation under fading AND collisions (ns-3, ALOHA). Same 8 scenarios as run_eval_er.sh.
#   Rician K = 5: evaluation seeds 0-9 (seedset k5_eval) and fresh seeds 200-209 (k5_fresh)
#   Rayleigh (K = 0): evaluation seeds 0-9 (k0_eval)
# Protocols: QLFR as published; QLFR + retransmission; QLFR + sparse beacons + retransmission;
#   LAQR-E as evaluated without fading (rho 0.95, frozen); LAQR-E with rho 0.99 (chosen for fading on
#   development seeds 101-103: results/ns3_fading_dev*.csv). Writes results/ns3_eval_fading.csv.
set -euo pipefail
NS3=${1:-/home/user/ns-3}; JOBS=${2:-4}
R=$(cd "$(dirname "$0")" && pwd)/results
export LD_LIBRARY_PATH=$NS3/build/lib
BIN=${LAQR_BIN:-$NS3/build/scratch/laqr-sim/ns3.44-laqr-sim}
COMMON="--rounds=50 --rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=114 --k=0.15 --roundS=20 --cutHolds=0"
ER="--protocol=laqr --ackMode=3 --ackWait=0.5 --ageModel=1 --helloEvery=2 --freshRounds=2 --retx=1"
run() { local set=$1 k=$2 x=$3 sc=$4 v=$5 n=$6 src=$7 sp=$8 s=$9 j=${10}; shift 10
  echo "$set,$x,$sc,$v,$src,$($BIN $COMMON --fadingK=$k --nodes=$n --sources=$src --speed=$sp --seed=$s --dataJitter=$j "$@" 2>/dev/null | head -1)"; }
export -f run; export BIN COMMON
OUT=$R/ns3_eval_fading.csv
# RESUME=1 keeps the rows already in $OUT and runs only the missing jobs (key: seedset, experiment,
# scenario, variant, sources, nodes, seed, speed).
if [ "${RESUME:-0}" = 1 ] && [ -s "$OUT" ]; then
  DONE=$(awk -F, 'NR>1{print $1","$2","$3","$4","$5","$7","$8","$9}' "$OUT")
else
  DONE=""
  echo "seedset,experiment,scenario,variant,sources,protocol,nodes,seed,speed,pdr,delay,energy_used,lifetime,tx_per_pkt,helloTx,sendFails" > "$OUT"
fi
skip_done() { if [ -z "$DONE" ]; then cat; else
  DONE="$DONE" awk 'BEGIN{n=split(ENVIRON["DONE"],a,"\n"); for(i=1;i<=n;i++) d[a[i]]=1}
    { if (!(($1","$3","$4","$5","$7","$6","$9","$8) in d)) print }'; fi; }
{
for cfg in "k5_eval 5 0" "k5_fresh 5 200" "k0_eval 0 0"; do
  set -- $cfg; set_=$1; k=$2; base=$3
  for s in $(seq $base $((base + 9))); do
    for vv in "qlfr --protocol=qlfr --pdrTh=0.90" "qlfr_r --protocol=qlfr --pdrTh=0.90 --retx=1 --ackWait=0.5" \
              "qlfr_h2r --protocol=qlfr --pdrTh=0.90 --retx=1 --ackWait=0.5 --helloEvery=2 --freshRounds=2" \
              "laqr_e $ER --rho=0.95" "laqr_e99 $ER --rho=0.99"; do
      v=${vv%% *}; a=${vv#* }
      for src in 1 2 5 10; do echo "$set_ $k load desync $v 300 $src 3 $s 3.5 $a"; done
      for sp in 1 5; do echo "$set_ $k speed desync $v 300 5 $sp $s 3.5 $a"; done
      for n in 100 200 300 400 500; do echo "$set_ $k density desync $v $n 5 3 $s 3.5 $a"; echo "$set_ $k density sync $v $n 5 3 $s 0.5 $a"; done
    done
  done
done
} | skip_done | xargs -P "$JOBS" -L 1 bash -c 'run "$@"' _ >> "$OUT"
echo "wrote $OUT"
