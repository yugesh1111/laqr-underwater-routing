#!/usr/bin/env bash
# Held-out evaluation of space-time anypath (audibility-gated forwarding with retry release,
# --gate=3 --gateRelease=1, plus three retries with retry suppression). The design was frozen on
# development seeds 101-103 (results/ns3_gate_dev.csv, results/ns3_st_dev.csv) before any of
# these runs. Both protocol families get the same mechanisms, so the comparison is a
# delivery-energy frontier, not single operating points:
#   LAQR:  laqr_st (gating, 3 retries), laqr_st2 (gating, 2 retries), laqr_r3s (3 retries, no gating)
#   QLFR:  q97_sr (target 0.97, sparse beacons, 1 retry), q97_r3s (+3 retries, suppression),
#          q97_st (+gating with release)
# Earlier rows reused by the report: laqr_e, qlfr_sr, qlfr, qlar (ns3_eval_v2.csv,
# ns3_eval_er.csv, ns3_eval_measured.csv), same seeds and scenarios.
# Seed sets: kmeas9_eval (Rician K = 9, the lowest fading measured at sea, seeds 0-9) and
# eval (no fading, seeds 0-9). RESUME=1 runs only the missing jobs.
# Writes results/ns3_eval_st.csv: the 16 standard columns, then diagnostic counters.
set -euo pipefail
NS3=${1:-/home/user/ns-3}
JOBS=${2:-4}
R=$(cd "$(dirname "$0")" && pwd)/results
export LD_LIBRARY_PATH=$NS3/build/lib
BIN=${LAQR_BIN:-$NS3/build/scratch/laqr-sim/ns3.44-laqr-sim}
COMMON="--rounds=50 --rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=114 --k=0.15 --roundS=20 --cutHolds=0 --retxJitter=1"
E="--protocol=laqr --ackMode=3 --ackWait=0.5 --ageModel=1 --helloEvery=2 --freshRounds=2 --rho=0.95"
Q97="--protocol=qlfr --pdrTh=0.97 --ackWait=0.5 --helloEvery=2 --freshRounds=2"
ST="--gate=3 --gateRelease=1 --retxSuppress=1"
OUT=$R/ns3_eval_st.csv

run() {
  local set=$1 k=$2 x=$3 sc=$4 v=$5 n=$6 src=$7 sp=$8 s=$9 j=${10}
  shift 10
  local o line diag
  o=$("$BIN" $COMMON --fadingK="$k" --nodes="$n" --sources="$src" --speed="$sp" --seed="$s" \
    --dataJitter="$j" "$@" 2>&1)
  line=$(echo "$o" | head -1)
  # diagnostic counters are space-separated key=value pairs; pick them by name, in header order
  diag=$(echo "$o" | tr ' ' '\n' | awk -F= '{v[$1] = $2}
    END {printf "%s,%s,%s,%s,%s,%s,%s,%s", v["gen"], v["fwdNodes"], v["retxTx"], v["retrySuppressed"],
      v["gatedOut"], v["gateReleased"], v["gateCleared"], v["delayP90"]}')
  echo "$set,$x,$sc,$v,$src,$line,$diag"
}
export -f run
export BIN COMMON

if [ "${RESUME:-0}" = 1 ] && [ -s "$OUT" ]; then
  DONE=$(awk -F, 'NR > 1 && NF == 24 && $10 != "" {print $1","$2","$3","$4","$5","$7","$8","$9}' "$OUT")
else
  DONE=""
  echo "seedset,experiment,scenario,variant,sources,protocol,nodes,seed,speed,pdr,delay,energy_used,lifetime,tx_per_pkt,helloTx,sendFails,gen,fwdNodes,retxTx,retrySuppressed,gatedOut,gateReleased,gateCleared,delayP90" >"$OUT"
fi
skip_done() {
  if [ -z "$DONE" ]; then
    cat
  else
    awk -v done="$DONE" 'BEGIN {n = split(done, a, "\n"); for (i = 1; i <= n; i++) d[a[i]] = 1}
      {if (!(($1","$3","$4","$5","$7","$6","$9","$8) in d)) print}'
  fi
}
{
  for cfg in "kmeas9_eval 9 0" "eval -1 0"; do
    set -- $cfg
    set_=$1
    k=$2
    base=$3
    for s in $(seq "$base" $((base + 9))); do
      for vv in "laqr_st $E --retx=3 $ST" "laqr_st2 $E --retx=2 $ST" \
        "laqr_r3s $E --retx=3 --retxSuppress=1" "q97_sr $Q97 --retx=1" \
        "q97_r3s $Q97 --retx=3 --retxSuppress=1" "q97_st $Q97 --retx=3 $ST"; do
        v=${vv%% *}
        a=${vv#* }
        for src in 1 2 5 10; do echo "$set_ $k load desync $v 300 $src 3 $s 3.5 $a"; done
        for sp in 1 5; do echo "$set_ $k speed desync $v 300 5 $sp $s 3.5 $a"; done
        for n in 100 200 300 400 500; do
          echo "$set_ $k density desync $v $n 5 3 $s 3.5 $a"
          echo "$set_ $k density sync $v $n 5 3 $s 0.5 $a"
        done
      done
    done
  done
} | skip_done | xargs -P "$JOBS" -L 1 bash -c 'run "$@"' _ >>"$OUT"
echo "wrote $OUT"
