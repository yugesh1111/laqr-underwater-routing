#!/usr/bin/env bash
# Time-correlated fading (docs/32_measured_channel_replay.md, Sec. 4). Rician K=9 as in run_eval_measured.sh (the
# lowest K measured at sea), but the scattered part of each link now evolves as a Gauss-Markov process with
# correlation exp(-dt/Tc) instead of being drawn afresh for every packet (--fadeCorrS=Tc). The marginal law is the
# same Rician K=9, so any change against the iid K=9 runs comes from fades that last. Tc = 1 s and 5 s bracket the
# 1/e decorrelation times measured at sea (0.65-11.6 s, median 4.3 s; ns3_port/report_trace.py).
# Frozen held-out configurations as in run_eval_trace.sh. Load scenario: 300 nodes, 2/5/10 sources, 3 m/s, seeds 0-9.
# Writes results/ns3_eval_corr.csv (first column = channel, e.g. k9_tc5).
# Usage: [RESUME=1] [TCS="1 5"] ./run_eval_corr.sh [ns3_dir] [jobs]
set -euo pipefail
NS3=${1:-/home/user/ns-3}
JOBS=${2:-4}
HERE=$(cd "$(dirname "$0")" && pwd)
R=$HERE/results
export LD_LIBRARY_PATH=$NS3/build/lib
BIN=${LAQR_BIN:-$NS3/build/scratch/laqr-sim/ns3.44-laqr-sim}
COMMON="--rounds=50 --rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=114 --k=0.15 --roundS=20 --cutHolds=0 --retxJitter=1 --fadingK=9"
E="--protocol=laqr --ackMode=3 --ackWait=0.5 --ageModel=1 --helloEvery=2 --freshRounds=2 --rho=0.95"
PM="--retxSuppress=1 --progressMemory=1"
NOTICE="--notice=1 --noticeDb=126 --noticeCensor=1"
VARIANTS=("qlfr --protocol=qlfr --pdrTh=0.90" "qlfr_r --protocol=qlfr --pdrTh=0.90 --retx=1 --ackWait=0.5"
  "laqr_e $E --retx=1" "laqr_e_n $E --retx=1 $NOTICE" "laqr_pm2_n $E --retx=2 $PM $NOTICE")
TCS=${TCS:-"5 1"}
OUT=$R/ns3_eval_corr.csv

run() {
  local tc=$1 x=$2 sc=$3 v=$4 n=$5 src=$6 sp=$7 s=$8 j=$9
  shift 9
  local o line diag
  o=$("$BIN" $COMMON --fadeCorrS="$tc" --nodes="$n" --sources="$src" --speed="$sp" --seed="$s" --dataJitter="$j" "$@" 2>&1)
  line=$(echo "$o" | head -1)
  diag=$(echo "$o" | tr ' ' '\n' | awk -F= '{v[$1] = $2}
    END {printf "%s,%s,%s,%s,%s,%s,%s,%s", v["gen"], v["fwdNodes"], v["retxTx"], v["retrySuppressed"],
      v["noticeTx"], v["goneDrops"], v["noticeCensored"], v["delayP90"]}')
  echo "k9_tc$tc,$x,$sc,$v,$src,$line,$diag"
}
export -f run
export BIN COMMON

if [ "${RESUME:-0}" = 1 ] && [ -s "$OUT" ]; then
  DONE=$(awk -F, 'NR > 1 && NF == 24 && $10 != "" {print $1","$4","$5","$8}' "$OUT")
else
  DONE=""
  echo "channel,experiment,scenario,variant,sources,protocol,nodes,seed,speed,pdr,delay,energy_used,lifetime,tx_per_pkt,helloTx,sendFails,gen,fwdNodes,retxTx,retrySuppressed,noticeTx,goneDrops,noticeCensored,delayP90" >"$OUT"
fi
{
  for tc in $TCS; do
    for src in 5 10 2; do
      for s in $(seq 0 9); do
        for vv in "${VARIANTS[@]}"; do
          echo "$tc load desync ${vv%% *} 300 $src 3 $s 3.5 ${vv#* }"
        done
      done
    done
  done
} | if [ -z "$DONE" ]; then cat; else
  DONE="$DONE" awk 'BEGIN {n = split(ENVIRON["DONE"], a, "\n"); for (i = 1; i <= n; i++) d[a[i]] = 1}
    {if (!(("k9_tc"$1","$4","$6","$8) in d)) print}'; fi |
  xargs -P "$JOBS" -L 1 bash -c 'run "$@"' _ >>"$OUT"
echo "wrote $OUT"
