#!/usr/bin/env bash
# Held-out equal-energy test (seeds 0-9): the QLFR hull of run_notice_frontier_dev.sh and
# run_notice_frontier_h2_dev.sh (L = 1, 2, 3, 4, 6, 8; without and with one retry; beacons every round and every
# second round), 300 nodes, 2/5/10 sources, no fading (seed set eval) and K = 9 (kmeas9_eval), ALOHA. The LAQR rows
# it is compared with are the load scenario of the held-out evaluation (same settings): laqr_e, laqr_pm2 and the
# notice variants of run_eval_st.sh SET=notice. QLFR L = 2, 4, 8 with notices (receiving sink, +12 dB) is run too.
# Writes results/ns3_notice_frontier_eval.csv. RESUME=1 skips rows already written.
# Seeds 10-19 for the 20-seed headline test: OUT=results/ns3_notice_frontier_ext.csv SEEDS="10 19" QLFR_NOTICE=0.
# Usage: [RESUME=1] [OUT=...] [SEEDS="first last"] [QLFR_NOTICE=0|1] ./run_notice_frontier_eval.sh [ns3_dir] [jobs]
set -euo pipefail
NS3=${1:-/home/user/ns-3}; JOBS=${2:-4}
R=$(cd "$(dirname "$0")" && pwd)/results
export LD_LIBRARY_PATH=$NS3/build/lib
BIN=${LAQR_BIN:-$NS3/build/scratch/laqr-sim/ns3.44-laqr-sim}
COMMON="--rounds=50 --rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=114 --k=0.15 --roundS=20 --cutHolds=0 --retxJitter=1"
run() { local v=$1 k=$2 src=$3 s=$4; shift 4
  local out; out=$($BIN $COMMON --fadingK=$k --nodes=300 --sources=$src --speed=3 --seed=$s --dataJitter=3.5 "$@" 2>&1)
  local res; res=$(echo "$out" | grep "^qlfr" | head -1)
  local n; n=$(echo "$out" | grep -o "noticeTx=[0-9]* noticeRx=[0-9]* goneDrops=[0-9]*" | sed 's/[a-zA-Z]*=//g; s/ /,/g')
  echo "$v,$k,$src,${res#*,},${n:-0,0,0}"; }
export -f run; export BIN COMMON
OUT=${OUT:-$R/ns3_notice_frontier_eval.csv}
SEEDS=${SEEDS:-"0 9"}  # first and last seed
QLFR_NOTICE=${QLFR_NOTICE:-1}
if [ "${RESUME:-0}" = 1 ] && [ -s "$OUT" ]; then
  DONE=$(awk -F, 'NR > 1 && $7 != "" {print $1" "$2" "$3" "$5}' "$OUT")
else
  DONE=""
  echo "variant,fadingK,sources,nodes,seed,speed,pdr,delay,energy_used,lifetime,tx_per_pkt,helloTx,sendFails,noticeTx,noticeRx,goneDrops" > "$OUT"
fi
H="--helloEvery=2 --freshRounds=2"
{ for s in $(seq $SEEDS); do for k in -1 9; do for src in 2 5 10; do
  for L in 1 2 3 4 6 8; do
    echo "qlfr_L$L $k $src $s --protocol=qlfr --fixedL=$L"
    echo "qlfr_r_L$L $k $src $s --protocol=qlfr --fixedL=$L --retx=1 --ackWait=0.5"
    echo "qlfr_h2_L$L $k $src $s --protocol=qlfr --fixedL=$L $H"
    echo "qlfr_h2r_L$L $k $src $s --protocol=qlfr --fixedL=$L --retx=1 --ackWait=0.5 $H"
  done
  # QLFR with delivery notices (the development test of docs/29 section 4.2, repeated held out)
  if [ "$QLFR_NOTICE" = 1 ]; then
    for L in 2 4 8; do echo "qlfr_L${L}_n1_126 $k $src $s --protocol=qlfr --fixedL=$L --notice=1 --noticeDb=126"; done
  fi
done; done; done; } | DONE="$DONE" awk 'BEGIN {n = split(ENVIRON["DONE"], a, "\n"); for (i = 1; i <= n; i++) d[a[i]] = 1}
  {if (!(($1" "$2" "$3" "$4) in d)) print}' | xargs -r -P "$JOBS" -L 1 bash -c 'run "$@"' _ >> "$OUT"
echo "wrote $OUT"
