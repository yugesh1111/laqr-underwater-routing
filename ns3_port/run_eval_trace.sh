#!/usr/bin/env bash
# Measured-channel replay (docs/32_measured_channel_replay.md). Instead of drawing fading independently for every
# packet, each link replays the gain recorded at sea (Underwater Acoustic Channel Library, Zenodo
# 10.5281/zenodo.21287414, CC BY 4.0; data/uwa_channels_sample/<site>_wideband_gain.csv) from its own hydrophone and
# time offset, so fades last as long as they did at sea and retries meet the same fade. Seven sites, no tuning:
# the configurations are the frozen held-out ones (run_eval_st.sh, run_eval_measured.sh).
#   qlfr (QLFR), qlfr_r (+1 retry), laqr_e (LAQR-E), laqr_e_n (+ delivery notices), laqr_pm2_n (+ memory, 2 retries)
# Load scenario: 300 nodes, 2/5/10 sources, 3 m/s, seeds 0-9. Writes results/ns3_eval_trace.csv (seedset = site).
# Usage: [SET=fair] [RESUME=1] [SITES="red_1 green"] ./run_eval_trace.sh [ns3_dir] [jobs]
set -euo pipefail
NS3=${1:-/home/user/ns-3}
JOBS=${2:-4}
HERE=$(cd "$(dirname "$0")" && pwd)
R=$HERE/results
DATA=$HERE/../data/uwa_channels_sample
export LD_LIBRARY_PATH=$NS3/build/lib DYLD_LIBRARY_PATH=$NS3/build/lib
BIN=${LAQR_BIN:-$NS3/build/scratch/laqr-sim/ns3.44-laqr-sim}
COMMON="--rounds=50 --rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=114 --k=0.15 --roundS=20 --cutHolds=0 --retxJitter=1"
E="--protocol=laqr --ackMode=3 --ackWait=0.5 --ageModel=1 --helloEvery=2 --freshRounds=2 --rho=0.95"
PM="--retxSuppress=1 --progressMemory=1"
NOTICE="--notice=1 --noticeDb=126 --noticeCensor=1"
VARIANTS=("qlfr --protocol=qlfr --pdrTh=0.90" "qlfr_r --protocol=qlfr --pdrTh=0.90 --retx=1 --ackWait=0.5"
  "laqr_e $E --retx=1" "laqr_e_n $E --retx=1 $NOTICE" "laqr_pm2_n $E --retx=2 $PM $NOTICE")
SITES=${SITES:-"red_1 green purple_5 blue_1 yellow_4 black pink_3"}
OUT=$R/ns3_eval_trace.csv
if [ "${SET:-}" = fair ]; then
  # the fair comparison (docs/34): LAQR-E full, the same with longer lists, and QLFR with every add-on and no delivery cap
  VARIANTS=("laqr_pm2_n $E --retx=2 $PM $NOTICE" "laqr_full_long $E --rho=0.9999 --retx=2 $PM $NOTICE"
    "qlfr_all_max --protocol=qlfr --pdrTh=1.01 --ackWait=0.5 --retx=2 $PM $NOTICE --helloEvery=2 --freshRounds=2")
  OUT=$R/ns3_eval_fair_trace.csv
fi

run() {
  local site=$1 x=$2 sc=$3 v=$4 n=$5 src=$6 sp=$7 s=$8 j=$9
  shift 9
  local o line diag
  o=$("$BIN" $COMMON --fadeTrace="$DATA/${site}_wideband_gain.csv" --nodes="$n" --sources="$src" --speed="$sp" \
    --seed="$s" --dataJitter="$j" "$@" 2>&1)
  line=$(echo "$o" | head -1)
  diag=$(echo "$o" | tr ' ' '\n' | awk -F= '{v[$1] = $2}
    END {printf "%s,%s,%s,%s,%s,%s,%s,%s", v["gen"], v["fwdNodes"], v["retxTx"], v["retrySuppressed"],
      v["noticeTx"], v["goneDrops"], v["noticeCensored"], v["delayP90"]}')
  echo "$site,$x,$sc,$v,$src,$line,$diag"
}
export -f run
export BIN COMMON DATA

if [ "${RESUME:-0}" = 1 ] && [ -s "$OUT" ]; then
  DONE=$(awk -F, 'NR > 1 && NF == 24 && $10 != "" {print $1","$4","$5","$8}' "$OUT")
else
  DONE=""
  echo "site,experiment,scenario,variant,sources,protocol,nodes,seed,speed,pdr,delay,energy_used,lifetime,tx_per_pkt,helloTx,sendFails,gen,fwdNodes,retxTx,retrySuppressed,noticeTx,goneDrops,noticeCensored,delayP90" >"$OUT"
fi
{
  for src in 5 10 2; do
    for site in $SITES; do
      for s in $(seq 0 9); do
        for vv in "${VARIANTS[@]}"; do
          echo "$site load desync ${vv%% *} 300 $src 3 $s 3.5 ${vv#* }"
        done
      done
    done
  done
} | if [ -z "$DONE" ]; then cat; else
  DONE="$DONE" awk 'BEGIN {n = split(ENVIRON["DONE"], a, "\n"); for (i = 1; i <= n; i++) d[a[i]] = 1}
    {if (!(($1","$4","$6","$8) in d)) print}'; fi |
  xargs -P "$JOBS" -L 1 bash -c 'run "$@"' _ >>"$OUT"
echo "wrote $OUT"
