#!/usr/bin/env bash
# Measured-fading evaluation. Rician K taken from MEASURED channels of the Underwater Acoustic Channel Library
# (Zenodo 10.5281/zenodo.21287414; scripts/uwa_channel_stats.py -> results/uwa_channel_stats.json):
# wideband K of 9-75 per hydrophone across black (Mariana Trench), red_1 (Singapore), blue_1 (North Atlantic).
# kmeas9 uses K=9, the lowest measured value (worst case); seeds 0-9; every protocol.
# RESUME=1 runs only the missing jobs. Writes results/ns3_eval_measured.csv.
set -euo pipefail
NS3=${1:-/home/user/ns-3}; JOBS=${2:-4}
R=$(cd "$(dirname "$0")" && pwd)/results
export LD_LIBRARY_PATH=$NS3/build/lib
BIN=${LAQR_BIN:-$NS3/build/scratch/laqr-sim/ns3.44-laqr-sim}
COMMON="--rounds=50 --rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=114 --k=0.15 --roundS=20 --cutHolds=0 --retxJitter=1"
ER="--protocol=laqr --ackMode=3 --ackWait=0.5 --ageModel=1 --helloEvery=2 --freshRounds=2 --retx=1 --rho=0.95"
# QLAR as frozen on development seeds (ns3_qlar_dev2.csv, ns3_qlar_dev3.csv)
QLAR=${QLAR_ARGS:-"--protocol=qlar --ackWait=0.5 --retx=3 --qlarReselect=1 --qlarRange=150 --qlarHmin=20 --qlarHmax=160"}
run() { local set=$1 k=$2 x=$3 sc=$4 v=$5 n=$6 src=$7 sp=$8 s=$9 j=${10}; shift 10
  echo "$set,$x,$sc,$v,$src,$($BIN $COMMON --fadingK=$k --nodes=$n --sources=$src --speed=$sp --seed=$s --dataJitter=$j "$@" 2>/dev/null | head -1)"; }
export -f run; export BIN COMMON
OUT=$R/ns3_eval_measured.csv
if [ "${RESUME:-0}" = 1 ] && [ -s "$OUT" ]; then
  DONE=$(awk -F, 'NR>1 && NF==16 && $10!="" {print $1","$2","$3","$4","$5","$7","$8","$9}' "$OUT")
else
  DONE=""
  echo "seedset,experiment,scenario,variant,sources,protocol,nodes,seed,speed,pdr,delay,energy_used,lifetime,tx_per_pkt,helloTx,sendFails" > "$OUT"
fi
skip_done() { if [ -z "$DONE" ]; then cat; else
  DONE="$DONE" awk 'BEGIN{n=split(ENVIRON["DONE"],a,"\n"); for(i=1;i<=n;i++) d[a[i]]=1}
    { if (!(($1","$3","$4","$5","$7","$6","$9","$8) in d)) print }'; fi; }
{
for cfg in "kmeas9_eval 9 0"; do
  set -- $cfg; set_=$1; k=$2; base=$3
  for s in $(seq $base $((base + 9))); do
    VV=("qlfr --protocol=qlfr --pdrTh=0.90" \
        "qlfr_r --protocol=qlfr --pdrTh=0.90 --retx=1 --ackWait=0.5" \
        "qlfr_h2r --protocol=qlfr --pdrTh=0.90 --retx=1 --ackWait=0.5 --helloEvery=2 --freshRounds=2" \
        "laqr_e $ER" "laqr_e995 ${ER/--rho=0.95/--rho=0.995}" "qlar $QLAR")
    for vv in "${VV[@]}"; do
      v=${vv%% *}; a=${vv#* }
      for src in 1 2 5 10; do echo "$set_ $k load desync $v 300 $src 3 $s 3.5 $a"; done
      for sp in 1 5; do echo "$set_ $k speed desync $v 300 5 $sp $s 3.5 $a"; done
      for n in 100 200 300 400 500; do echo "$set_ $k density desync $v $n 5 3 $s 3.5 $a"; echo "$set_ $k density sync $v $n 5 3 $s 0.5 $a"; done
    done
  done
done
} | skip_done | xargs -P "$JOBS" -L 1 bash -c 'run "$@"' _ >> "$OUT"
echo "wrote $OUT"
