#!/usr/bin/env bash
# Frozen evaluation of spurious-retry suppression (docs/16). Setting frozen on development seeds 101-110
# (results/ns3_suppress_dev.csv): --retxSuppress=2 --suppressWait=0.5. Nothing below was tuned on these seeds.
# Same protocol settings, scenarios and seed sets as run_eval_v2.sh:
#   eval (seeds 0-9, no fading), fresh (200-209, no fading), k5_eval (Rician K = 5, seeds 0-9).
# Every retransmitting protocol is run with and without suppression (the rule is protocol-agnostic):
#   laqr_e / laqr_e_s, qlfr_r / qlfr_r_s (QLFR+R), qlfr_h2r / qlfr_h2r_s (QLFR-SR).
# All rows are produced by this binary on this platform, so comparisons never mix libstdc++ and libc++ runs.
# RESUME=1 runs only missing jobs. Writes results/ns3_eval_suppress.csv.
# Usage: ./run_eval_suppress.sh [ns3_dir] [jobs]
set -euo pipefail
NS3=${1:-/home/user/ns-3}; JOBS=${2:-4}
R=$(cd "$(dirname "$0")" && pwd)/results
export LD_LIBRARY_PATH=$NS3/build/lib DYLD_LIBRARY_PATH=$NS3/build/lib
BIN=${LAQR_BIN:-$NS3/build/scratch/laqr-sim/ns3.44-laqr-sim}
COMMON="--rounds=50 --rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=114 --k=0.15 --roundS=20 --cutHolds=0 --retxJitter=1"
ER="--protocol=laqr --ackMode=3 --ackWait=0.5 --ageModel=1 --helloEvery=2 --freshRounds=2 --retx=1 --rho=0.95"
QR="--protocol=qlfr --pdrTh=0.90 --retx=1 --ackWait=0.5"
QSR="--protocol=qlfr --pdrTh=0.90 --retx=1 --ackWait=0.5 --helloEvery=2 --freshRounds=2"
SUP="--retxSuppress=2 --suppressWait=0.5"
run() { local set=$1 k=$2 x=$3 sc=$4 v=$5 n=$6 src=$7 sp=$8 s=$9 j=${10}; shift 10
  local out; out=$($BIN $COMMON --fadingK=$k --nodes=$n --sources=$src --speed=$sp --seed=$s --dataJitter=$j "$@" 2>&1)
  local d; d=$(for key in retrySent retrySuppressed; do echo "$out" | grep -o " $key=[^ ]*" | head -1 | cut -d= -f2; done | paste -sd, -)
  echo "$set,$x,$sc,$v,$src,$(echo "$out" | head -1),$d"; }
export -f run; export BIN COMMON
OUT=$R/ns3_eval_suppress.csv
HDR="seedset,experiment,scenario,variant,sources,protocol,nodes,seed,speed,pdr,delay,energy_used,lifetime,tx_per_pkt,helloTx,sendFails,retrySent,retrySuppressed"
if [ "${RESUME:-0}" = 1 ] && [ -s "$OUT" ]; then
  DONE=$(awk -F, 'NR>1 && NF==18 && $10!="" {print $1","$2","$3","$4","$5","$7","$8","$9}' "$OUT")
else
  DONE=""; echo "$HDR" > "$OUT"
fi
skip_done() { if [ -z "$DONE" ]; then cat; else
  DONE="$DONE" awk 'BEGIN{n=split(ENVIRON["DONE"],a,"\n"); for(i=1;i<=n;i++) d[a[i]]=1}
    { if (!(($1","$3","$4","$5","$7","$6","$9","$8) in d)) print }'; fi; }
{
for cfg in "eval -1 0" "fresh -1 200" "k5_eval 5 0"; do
  set -- $cfg; set_=$1; k=$2; base=$3
  for s in $(seq $base $((base + 9))); do
    for vv in "laqr_e $ER" "laqr_e_s $ER $SUP" "qlfr_r $QR" "qlfr_r_s $QR $SUP" "qlfr_h2r $QSR" "qlfr_h2r_s $QSR $SUP"; do
      v=${vv%% *}; a=${vv#* }
      for src in 1 2 5 10; do echo "$set_ $k load desync $v 300 $src 3 $s 3.5 $a"; done
      for sp in 1 5; do echo "$set_ $k speed desync $v 300 5 $sp $s 3.5 $a"; done
      for n in 100 200 300 400 500; do echo "$set_ $k density desync $v $n 5 3 $s 3.5 $a"; echo "$set_ $k density sync $v $n 5 3 $s 0.5 $a"; done
    done
  done
done
} | skip_done | xargs -r -P "$JOBS" -L 1 bash -c 'run "$@"' _ >> "$OUT"
echo "wrote $OUT"
