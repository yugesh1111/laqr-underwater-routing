#!/usr/bin/env bash
# Held-out evaluations of the duplicate filters for holding-time anypath. Designs were frozen on
# development seeds 101-103 (run_gate_dev.sh) before any of these runs.
#   SET=st (default): audibility-gated forwarding with retry release (--gate=3 --gateRelease=1),
#     with retry suppression, and its controls -> results/ns3_eval_st.csv
#       LAQR:  laqr_st (gating, 3 retries), laqr_st2 (gating, 2 retries), laqr_r3s (3 retries, no gating)
#       QLFR:  q97_sr (target 0.97, sparse beacons, 1 retry), q97_r3s (+3 retries, suppression),
#              q97_st (+gating with release)
#   SET=pm: progress memory (--progressMemory=1: a candidate ignores a copy of a packet it has already
#     heard from a node shallower than the copy's sender) -> results/ns3_eval_pm.csv
#       laqr_pm3, q97_pm3 (3 retries, suppression, progress memory; controls laqr_r3s, q97_r3s in SET=st)
#       and laqr_pm2 (2 retries).
#   SET=y2026: the two 2026 baselines, LQ-T2OR (IEEE TGCN) and LQARP (IEEE IoTJ), with and without one
#     retransmission -> results/ns3_eval_2026_heldout.csv
#   SET=notice: delivery notices from the receiving surface sink at +12 dB (126 dB), with notice censoring,
#     frozen on development seeds 101-103 (docs/29_dead_copies_and_delivery_notices.md) -> ns3_eval_notice.csv
#       laqr_e_n (LAQR-E + notice; control laqr_e) and laqr_pm2_n (+ memory, 2 retries; control laqr_pm2)
# Both protocol families get the same mechanisms. Earlier rows reused by the reports: laqr_e,
# qlfr_sr, qlfr, qlar (ns3_eval_v2.csv, ns3_eval_er.csv, ns3_eval_measured.csv), same seeds and scenarios.
# Seed sets: kmeas9_eval (Rician K = 9, the lowest fading measured at sea, seeds 0-9) and eval (no
# fading, seeds 0-9); SEEDSETS="kmeas9_eval 9 0" runs one. RESUME=1 runs only the missing jobs.
# Writes the 16 standard columns, then diagnostic counters.
#   SET=notice_db: the notice at +0 and +6 dB (step 7 of the journal plan) -> ns3_eval_notice_db.csv
#   SET=ext: seeds 10-19 for the headline comparisons (notice variants, controls, QLFR baselines) -> ns3_eval_ext.csv
#   SET=delay: candidates wait 0.3 instead of 1 slot per better-ranked sensor they cannot hear -> ns3_eval_delay.csv
#   SET=fair: QLFR with every add-on of LAQR-E full (2 retries, memory, notices, sparse beacons) -> ns3_eval_fair.csv
# Usage: [SET=st|pm|y2026|notice|notice_db|ext|delay|fair|fair_max|fair_paper|longlist|fair_cw] [RESUME=1] [SEEDSETS=...] [ONLY="experiment scenario"] ./run_eval_st.sh [ns3_dir] [jobs]
set -euo pipefail
NS3=${1:-/home/user/ns-3}
JOBS=${2:-4}
R=$(cd "$(dirname "$0")" && pwd)/results
export LD_LIBRARY_PATH=$NS3/build/lib DYLD_LIBRARY_PATH=$NS3/build/lib
BIN=${LAQR_BIN:-$NS3/build/scratch/laqr-sim/ns3.44-laqr-sim}
COMMON="--rounds=50 --rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=114 --k=0.15 --roundS=20 --cutHolds=0 --retxJitter=1"
E="--protocol=laqr --ackMode=3 --ackWait=0.5 --ageModel=1 --helloEvery=2 --freshRounds=2 --rho=0.95"
Q97="--protocol=qlfr --pdrTh=0.97 --ackWait=0.5 --helloEvery=2 --freshRounds=2"
ST="--gate=3 --gateRelease=1 --retxSuppress=1"
PM="--retxSuppress=1 --progressMemory=1"
SET=${SET:-st}
case $SET in
st)
  OUT=$R/ns3_eval_st.csv
  VARIANTS=("laqr_st $E --retx=3 $ST" "laqr_st2 $E --retx=2 $ST" "laqr_r3s $E --retx=3 --retxSuppress=1"
    "q97_sr $Q97 --retx=1" "q97_r3s $Q97 --retx=3 --retxSuppress=1" "q97_st $Q97 --retx=3 $ST")
  ;;
pm)
  OUT=$R/ns3_eval_pm.csv
  # frozen on development seeds 101-103 (results/ns3_pm_dev.csv): 3 retries for both families, whose
  # controls without progress memory (laqr_r3s, q97_r3s) are in SET=st; 2 retries as the balanced point
  VARIANTS=("laqr_pm3 $E --retx=3 $PM" "q97_pm3 $Q97 --retx=3 $PM" "laqr_pm2 $E --retx=2 $PM")
  ;;
y2026)
  OUT=$R/ns3_eval_2026_heldout.csv
  # the two 2026 baselines, as in run_eval_2026.sh (first 3-seed run), now on the full held-out grid;
  # "_r" adds one retransmission (LQARP: implicit-ACK timeout; LQ-T2OR: its own FIB observation window)
  VARIANTS=("lqt2or --protocol=lqt2or" "lqt2or_r --protocol=lqt2or --retx=1"
    "lqarp --protocol=lqarp" "lqarp_r --protocol=lqarp --retx=1 --ackWait=0.5")
  ;;
notice)
  OUT=$R/ns3_eval_notice.csv
  NOTICE="--notice=1 --noticeDb=126 --noticeCensor=1"
  VARIANTS=("laqr_e_n $E --retx=1 $NOTICE" "laqr_pm2_n $E --retx=2 $PM $NOTICE")
  ;;
notice_db)
  # how much of the notice gain needs the buoy's +12 dB margin: the frozen configuration at +0 dB (114 dB, the
  # sensors' own level) and +6 dB (120 dB); the +12 dB rows are SET=notice -> ns3_eval_notice_db.csv
  OUT=$R/ns3_eval_notice_db.csv
  N0="--notice=1 --noticeDb=114 --noticeCensor=1"
  N6="--notice=1 --noticeDb=120 --noticeCensor=1"
  VARIANTS=("laqr_e_n0 $E --retx=1 $N0" "laqr_e_n6 $E --retx=1 $N6"
    "laqr_pm2_n0 $E --retx=2 $PM $N0" "laqr_pm2_n6 $E --retx=2 $PM $N6")
  ;;
ext)
  # ten more held-out seeds (10-19, never used for tuning) for the headline comparisons, so they rest on
  # 20 seeds: the notice variants, their controls and the QLFR baselines, same settings as the files above
  OUT=$R/ns3_eval_ext.csv
  NOTICE="--notice=1 --noticeDb=126 --noticeCensor=1"
  QB="--protocol=qlfr --pdrTh=0.90"
  VARIANTS=("laqr_e $E --retx=1" "laqr_pm2 $E --retx=2 $PM" "laqr_e_n $E --retx=1 $NOTICE"
    "laqr_pm2_n $E --retx=2 $PM $NOTICE" "qlfr $QB" "qlfr_r $QB --retx=1 --ackWait=0.5"
    "qlfr_h2r $QB --retx=1 --ackWait=0.5 --helloEvery=2 --freshRounds=2")
  SEEDSETS=${SEEDSETS:-"kmeas9_ext 9 10;eval_ext -1 10"}
  ;;
ext2026)
  # the other baselines of the main table on the same ten extra held-out seeds (10-19): LQ-T2OR and LQARP with
  # one retry (as in SET=y2026) and QLAR as frozen on development seeds (run_eval_v2.sh, run_eval_measured.sh)
  OUT=$R/ns3_eval_ext2026.csv
  QLAR="--protocol=qlar --ackWait=0.5 --retx=3 --qlarReselect=1 --qlarRange=150 --qlarHmin=20 --qlarHmax=160"
  VARIANTS=("lqt2or_r --protocol=lqt2or --retx=1" "lqarp_r --protocol=lqarp --retx=1 --ackWait=0.5" "qlar $QLAR")
  SEEDSETS=${SEEDSETS:-"kmeas9_ext 9 10;eval_ext -1 10"}
  ;;
cw)
  # delivery notices under carrier sensing (UanMacCw, single-packet MAC buffer): the notice keeps its +12 dB
  # level while it waits in the buffer (laqr-sim.cc TxStarted). Same frozen configurations, no retuning.
  OUT=$R/ns3_eval_notice_cw.csv  # ns3_eval_cw.csv is the older LAQR-vs-QLFR CW check (regression_test.sh)
  NOTICE="--notice=1 --noticeDb=126 --noticeCensor=1"
  CW="--mac=cw --maxAttempts=400"
  QB="--protocol=qlfr --pdrTh=0.90"
  VARIANTS=("laqr_e $E --retx=1 $CW" "laqr_e_n $E --retx=1 $NOTICE $CW" "laqr_pm2 $E --retx=2 $PM $CW"
    "laqr_pm2_n $E --retx=2 $PM $NOTICE $CW" "qlfr $QB $CW" "qlfr_r $QB --retx=1 --ackWait=0.5 $CW"
    "qlfr_h2r $QB --retx=1 --ackWait=0.5 --helloEvery=2 --freshRounds=2 $CW")
  ;;
delay)
  # audible-slot holding time (--holdHidden=0.3), frozen on development seeds 101-110 (results/ns3_delay_dev.csv);
  # control and QLFR rerun on the same platform so that every pair shares its starting positions -> ns3_eval_delay.csv
  OUT=$R/ns3_eval_delay.csv
  NOTICE="--notice=1 --noticeDb=126 --noticeCensor=1"
  VARIANTS=("laqr_pm2_n $E --retx=2 $PM $NOTICE" "laqr_pm2_n_h3 $E --retx=2 $PM $NOTICE --holdHidden=0.3"
    "qlfr --protocol=qlfr --pdrTh=0.90")
  ;;
fair)
  # QLFR given every add-on of LAQR-E full, so the comparison isolates the learned links and per-hop lists; run once on
  # the platform of SET=delay, whose laqr_pm2_n rows are the other side of each pair -> ns3_eval_fair.csv
  #   qlfr_pm2: 2 retries, retry suppression, progress memory; qlfr_all: also delivery notices and sparse beacons
  OUT=$R/ns3_eval_fair.csv
  NOTICE="--notice=1 --noticeDb=126 --noticeCensor=1"
  QB="--protocol=qlfr --pdrTh=0.90 --ackWait=0.5 --retx=2 $PM"
  VARIANTS=("qlfr_pm2 $QB" "qlfr_all $QB $NOTICE --helloEvery=2 --freshRounds=2")
  ;;
fair_max)
  # as qlfr_all in SET=fair, but without QLFR's 0.90 delivery cap: target 1.01 (the list grows to L_max = 8), the best of
  # five targets on development seeds 101-105 (run_fair_dev.sh, results/ns3_fair_dev.csv) -> ns3_eval_fair_max.csv
  OUT=$R/ns3_eval_fair_max.csv
  NOTICE="--notice=1 --noticeDb=126 --noticeCensor=1"
  VARIANTS=("qlfr_all_max --protocol=qlfr --pdrTh=1.01 --ackWait=0.5 --retx=2 $PM $NOTICE --helloEvery=2 --freshRounds=2")
  ;;
fair_paper)
  # the paper's main protocol, LAQR-E + notice, against QLFR with the same add-ons (1 retry, notice, sparse beacons),
  # with its 0.90 delivery cap and without it (target 1.01, as in SET=fair_max) -> ns3_eval_fair_paper.csv
  OUT=$R/ns3_eval_fair_paper.csv
  NOTICE="--notice=1 --noticeDb=126 --noticeCensor=1"
  QN="--protocol=qlfr --ackWait=0.5 --retx=1 $NOTICE --helloEvery=2 --freshRounds=2"
  VARIANTS=("laqr_e_n $E --retx=1 $NOTICE" "qlfr_sr_n $QN --pdrTh=0.90" "qlfr_sr_n_max $QN --pdrTh=1.01")
  ;;
longlist)
  # LAQR-E full with a longer list (rho 0.9999 instead of 0.95), the only change kept from the development screens
  # (run_longlist_dev.sh, run_linkrank_dev.sh), on seeds 300-309, never used before -> ns3_eval_longlist.csv
  OUT=$R/ns3_eval_longlist.csv
  NOTICE="--notice=1 --noticeDb=126 --noticeCensor=1"
  VARIANTS=("laqr_full_long $E --rho=0.9999 --retx=2 $PM $NOTICE" "laqr_pm2_n $E --retx=2 $PM $NOTICE"
    "qlfr_all_max --protocol=qlfr --pdrTh=1.01 --ackWait=0.5 --retx=2 $PM $NOTICE --helloEvery=2 --freshRounds=2"
    "qlfr --protocol=qlfr --pdrTh=0.90")
  SEEDSETS=${SEEDSETS:-"kmeas9_fresh300 9 300;fresh300 -1 300"}
  ;;
fair_cw)
  # the fair comparison under carrier sensing (UanMacCw): LAQR-E full, the same with longer lists, and QLFR with every
  # add-on and no delivery cap, unchanged from SET=longlist -> ns3_eval_fair_cw.csv
  OUT=$R/ns3_eval_fair_cw.csv
  NOTICE="--notice=1 --noticeDb=126 --noticeCensor=1"
  CW="--mac=cw --maxAttempts=400"
  VARIANTS=("laqr_pm2_n $E --retx=2 $PM $NOTICE $CW" "laqr_full_long $E --rho=0.9999 --retx=2 $PM $NOTICE $CW"
    "qlfr_all_max --protocol=qlfr --pdrTh=1.01 --ackWait=0.5 --retx=2 $PM $NOTICE --helloEvery=2 --freshRounds=2 $CW")
  ;;
*)
  echo "unknown SET=$SET" >&2
  exit 2
  ;;
esac
SEEDSETS=${SEEDSETS:-"kmeas9_eval 9 0;eval -1 0"}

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
    DONE="$DONE" awk 'BEGIN {n = split(ENVIRON["DONE"], a, "\n"); for (i = 1; i <= n; i++) d[a[i]] = 1}
      {if (!(($1","$3","$4","$5","$7","$6","$9","$8) in d)) print}'
  fi
}
# ONLY="density desync" runs just that experiment and scenario first (same file; RESUME fills the rest)
only() {
  if [ -z "${ONLY:-}" ]; then
    cat
  else
    awk -v only="$ONLY" '$3 " " $4 == only'
  fi
}
IFS=';' read -ra CFGS <<<"$SEEDSETS"
{
  for cfg in "${CFGS[@]}"; do
    read -r set_ k base <<<"$cfg"
    for s in $(seq "$base" $((base + 9))); do
      for vv in "${VARIANTS[@]}"; do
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
} | skip_done | only | xargs -r -P "$JOBS" -L 1 bash -c 'run "$@"' _ >>"$OUT"
echo "wrote $OUT"
