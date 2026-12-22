#!/usr/bin/env bash
# Delivery, energy and delay against network size: 100 to 500 sensor nodes, seeds 0-9, 50 rounds of 20 s, same setting as
# run_demo_sizes.sh. --sharedWorld=1: with the same seed every protocol gets the same start, drift and packet times.
#   qlfr (base paper), laqr_e_n (LAQR-E + notices), laqr_pm2_n (LAQR-E full), qlfr_all_max (QLFR given every add-on, no
#   delivery cap: the fair test of docs/34), laqr_full_long (LAQR-E full with longer lists)
# Rows are kept as they finish in demo_scale.csv.part, so a stopped run continues; demo_scale.csv appears only when complete.
# Usage: [PAR=8] bash ns3_port/gui/run_demo_scale.sh /path/to/ns-3   ->  ns3_port/gui/traces/demo_scale.csv
set -euo pipefail
NS3=${1:?give the ns-3 directory}
HERE=$(cd "$(dirname "$0")" && pwd)
BIN=$NS3/build/scratch/laqr-sim/ns3.44-laqr-sim
export LD_LIBRARY_PATH=$NS3/build/lib DYLD_LIBRARY_PATH=$NS3/build/lib
OUT=$HERE/traces/demo_scale.csv
PART=$OUT.part
C="--rounds=50 --rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=114 --k=0.15 --roundS=20 --cutHolds=0 --retxJitter=1 --fadingK=9 --sources=10 --speed=3 --dataJitter=3.5 --sharedWorld=1"
L="--ackWait=0.5 --helloEvery=2 --freshRounds=2"
N="--notice=1 --noticeDb=126 --noticeCensor=1"
M="--retx=2 --retxSuppress=1 --progressMemory=1"
args() {
  case $1 in
  qlfr) echo "--protocol=qlfr --pdrTh=0.95" ;;   # the paper's P_th (Sec. IV-D)
  laqr_e_n) echo "--protocol=laqr --ackMode=3 --ageModel=1 --rho=0.95 --retx=1 $L $N" ;;
  laqr_pm2_n) echo "--protocol=laqr --ackMode=3 --ageModel=1 --rho=0.95 $M $L $N" ;;
  laqr_full_long) echo "--protocol=laqr --ackMode=3 --ageModel=1 --rho=0.9999 $M $L $N" ;;
  qlfr_all_max) echo "--protocol=qlfr --pdrTh=1.01 $M $L $N" ;;
  *) return 1 ;;
  esac
}
touch "$PART"
one() {
  local r
  r=$("$BIN" $C --nodes="$2" --seed="$3" $(args "$1") 2>/dev/null | head -1)
  echo "$1,$r" >>"$PART"
}
export -f args one
export BIN C L N M PART
for group in "qlfr laqr_pm2_n" "qlfr_all_max laqr_full_long laqr_e_n"; do
  for s in 0 1 2 3 4 5 6 7 8 9; do
    for n in 100 200 300 400 500; do
      for v in $group; do
        grep -q "^$v,[a-z0-9]*,$n,$s," "$PART" || echo "$v $n $s"
      done
    done
  done
done | xargs -P "${PAR:-8}" -L 1 bash -c 'one "$@"' _
n=$(awk -F, 'NF == 12 && $6 != ""' "$PART" | wc -l | tr -d ' ')
[ "$n" = 250 ] && [ "$(wc -l <"$PART" | tr -d ' ')" = 250 ] || { echo "incomplete: $n good rows of 250" >&2; exit 1; }
{
  echo "variant,protocol,nodes,seed,speed,delivery,meanDelay_s,sensorEnergy_J,lifetime_s,txPerPkt,beaconsSent,sendFails"
  sort -t, -k3,3n -k1,1 -k4,4n "$PART"
} >"$OUT"
rm "${PART:?}"
echo "wrote $OUT (250 runs)"
