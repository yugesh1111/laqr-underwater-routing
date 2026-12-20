#!/usr/bin/env bash
# Larger and harder networks (journal plan, step 11), held-out seeds 0-9, frozen configurations, no retuning.
#   scale:  1,000 nodes in a 750 m cube with 11 surface sinks (the same node density and sinks per surface area
#           as 300 nodes, 500 m, 5 sinks; a deeper network, so the +12 dB notice no longer reaches the floor)
#   sinks:  300 nodes, 500 m, with 1, 3 or 10 surface sinks (5 sinks is the stored held-out load row)
# Both at K = 9 (sea-measured fading) and without fading, 5 sources, 3 m/s.
# Rows have the columns of run_eval_st.sh; the scenario column names the network. RESUME=1 skips finished rows.
# Writes results/ns3_eval_scale.csv. Usage: [SET=fair] [RESUME=1] ./run_eval_scale.sh [ns3_dir] [jobs]
set -euo pipefail
NS3=${1:-/home/user/ns-3}
JOBS=${2:-4}
R=$(cd "$(dirname "$0")" && pwd)/results
export LD_LIBRARY_PATH=$NS3/build/lib DYLD_LIBRARY_PATH=$NS3/build/lib
BIN=${LAQR_BIN:-$NS3/build/scratch/laqr-sim/ns3.44-laqr-sim}
COMMON="--rounds=50 --rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=114 --k=0.15 --roundS=20 --cutHolds=0 --retxJitter=1"
E="--protocol=laqr --ackMode=3 --ackWait=0.5 --ageModel=1 --helloEvery=2 --freshRounds=2 --rho=0.95"
PM="--retxSuppress=1 --progressMemory=1"
NOTICE="--notice=1 --noticeDb=126 --noticeCensor=1"
QB="--protocol=qlfr --pdrTh=0.90"
VARIANTS=("laqr_e $E --retx=1" "laqr_e_n $E --retx=1 $NOTICE" "laqr_pm2_n $E --retx=2 $PM $NOTICE"
  "qlfr $QB" "qlfr_r $QB --retx=1 --ackWait=0.5" "qlfr_h2r $QB --retx=1 --ackWait=0.5 --helloEvery=2 --freshRounds=2")
# experiment scenario nodes network-arguments
NETS=("scale n1000_a750 1000 --area=750 --nSinks=11" "sinks sinks1 300 --nSinks=1" "sinks sinks3 300 --nSinks=3"
  "sinks sinks10 300 --nSinks=10")
OUT=$R/ns3_eval_scale.csv
if [ "${SET:-}" = fair ]; then
  # the fair comparison (docs/34): LAQR-E full, the same with longer lists, and QLFR with every add-on and no delivery cap
  VARIANTS=("laqr_pm2_n $E --retx=2 $PM $NOTICE" "laqr_full_long $E --rho=0.9999 --retx=2 $PM $NOTICE"
    "qlfr_all_max --protocol=qlfr --pdrTh=1.01 --ackWait=0.5 --retx=2 $PM $NOTICE --helloEvery=2 --freshRounds=2")
  OUT=$R/ns3_eval_fair_scale.csv
fi

run() {
  local set=$1 k=$2 x=$3 sc=$4 v=$5 n=$6 src=$7 sp=$8 s=$9 j=${10}
  shift 10
  local o line diag
  o=$("$BIN" $COMMON --fadingK="$k" --nodes="$n" --sources="$src" --speed="$sp" --seed="$s" \
    --dataJitter="$j" "$@" 2>&1)
  line=$(echo "$o" | head -1)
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
{
  # the 1,000-node runs first: they are the longest
  for net in "${NETS[@]}"; do
    read -r x sc n nargs <<<"$net"
    for cfg in "kmeas9_eval 9" "eval -1"; do
      read -r set_ k <<<"$cfg"
      for s in $(seq 0 9); do
        for vv in "${VARIANTS[@]}"; do
          echo "$set_ $k $x $sc ${vv%% *} $n 5 3 $s 3.5 ${vv#* } $nargs"
        done
      done
    done
  done
} | skip_done | xargs -r -P "$JOBS" -L 1 bash -c 'run "$@"' _ >>"$OUT"
echo "wrote $OUT"
