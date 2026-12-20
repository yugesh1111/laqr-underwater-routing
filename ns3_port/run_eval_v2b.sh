#!/usr/bin/env bash
# Part B of the re-evaluation (run after run_eval_v2.sh): LAQR-E fading profile (rho 0.995, chosen on development
# seeds: ns3_fade_dev.csv, ns3_rho_dev.csv) on every seed set, and Rayleigh fading (K=0, seeds 0-9) for every protocol.
# Writes results/ns3_eval_v2b.csv. Part A header follows.
# Re-evaluation after the randomised implicit-ACK timeout (--retxJitter=1) was adopted for EVERY retransmitting
# protocol (chosen on development seeds 101-103: results/ns3_jitter_dev.csv), plus the QLAR baseline (JMSE 2025,
# open parameters tuned on development seeds: results/ns3_qlar_dev2.csv).
# Seed sets: eval (seeds 0-9) and fresh (200-209) without fading; k5_eval (Rician K=5, seeds 0-9).
# QLFR as published has no retransmission and is unchanged: its rows come from ns3_eval_er.csv / ns3_eval_fading.csv.
# RESUME=1 runs only the missing jobs. Writes results/ns3_eval_v2.csv (same columns as ns3_eval_er.csv).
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
OUT=$R/ns3_eval_v2b.csv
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
for cfg in "eval -1 0" "fresh -1 200" "k5_eval 5 0" "k0_eval 0 0"; do
  set -- $cfg; set_=$1; k=$2; base=$3
  for s in $(seq $base $((base + 9))); do
    VV=("laqr_e995 ${ER/--rho=0.95/--rho=0.995}")
    [ "$set_" = k0_eval ] && VV+=("qlfr_r --protocol=qlfr --pdrTh=0.90 --retx=1 --ackWait=0.5" \
              "qlfr_h2r --protocol=qlfr --pdrTh=0.90 --retx=1 --ackWait=0.5 --helloEvery=2 --freshRounds=2" \
              "laqr_e $ER" "qlar $QLAR")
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
