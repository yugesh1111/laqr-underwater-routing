#!/usr/bin/env bash
# Two checks in the setting of gui/run_demo_scale.sh (seeds 0-9, same start, drift and packet times for every protocol):
#   SET=speed   do moving nodes matter? QLFR and LAQR-E full at 0 (nodes stand still), 1 and 5 m/s, 100 and 300 nodes: 120 runs.
#               3 m/s is in gui/traces/demo_scale.csv.            -> results/ns3_speed_demo.csv
#   SET=strict  --strictRetx=1 (a packet's retry count survives the end of a round) for every variant with retries,
#               100 to 500 nodes: 200 runs; compare with demo_scale.csv.  -> results/ns3_strict_retx.csv
# Finished rows stay in <output>.part, so a stopped run continues. BIN=/path/to/laqr-sim uses another build.
# Usage: SET=speed|strict [PAR=4] bash ns3_port/run_speed_strict.sh /path/to/ns-3
set -euo pipefail
NS3=${1:?give the ns-3 directory}
HERE=$(cd "$(dirname "$0")" && pwd)
BIN=${BIN:-$NS3/build/scratch/laqr-sim/ns3.44-laqr-sim}
export LD_LIBRARY_PATH=$NS3/build/lib DYLD_LIBRARY_PATH=$NS3/build/lib
C="--rounds=50 --rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=114 --k=0.15 --roundS=20 --cutHolds=0 --retxJitter=1 --fadingK=9 --sources=10 --dataJitter=3.5 --sharedWorld=1"
L="--ackWait=0.5 --helloEvery=2 --freshRounds=2"
N="--notice=1 --noticeDb=126 --noticeCensor=1"
M="--retx=2 --retxSuppress=1 --progressMemory=1"
case ${SET:?speed or strict} in
speed) OUT=$HERE/results/ns3_speed_demo.csv WANT=120 NODES="100 300" SPEEDS="0 1 5" VARS="qlfr laqr_pm2_n" ;;
strict) OUT=$HERE/results/ns3_strict_retx.csv WANT=200 NODES="100 200 300 400 500" SPEEDS=3 VARS="laqr_pm2_n laqr_e_n qlfr_all_max laqr_full_long" C="$C --strictRetx=1" ;;
*) echo "SET=speed or strict" >&2; exit 1 ;;
esac
PART=$OUT.part
args() {
  case $1 in
  qlfr) echo "--protocol=qlfr --pdrTh=0.90" ;;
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
  r=$("$BIN" $C --nodes="$2" --seed="$3" --speed="$4" $(args "$1") 2>/dev/null | head -1)
  echo "$1,$r" >>"$PART"
}
export -f args one
export BIN C L N M PART
for s in 0 1 2 3 4 5 6 7 8 9; do
  for n in $NODES; do
    for sp in $SPEEDS; do
      for v in $VARS; do
        grep -q "^$v,[a-z0-9]*,$n,$s,$sp," "$PART" || echo "$v $n $s $sp"
      done
    done
  done
done | xargs -P "${PAR:-4}" -L 1 bash -c 'one "$@"' _
n=$(awk -F, 'NF == 12 && $6 != ""' "$PART" | wc -l | tr -d ' ')
[ "$n" = "$WANT" ] && [ "$(wc -l <"$PART" | tr -d ' ')" = "$WANT" ] || { echo "incomplete: $n good rows of $WANT" >&2; exit 1; }
{
  echo "variant,protocol,nodes,seed,speed,delivery,meanDelay_s,sensorEnergy_J,lifetime_s,txPerPkt,beaconsSent,sendFails"
  sort -t, -k5,5n -k3,3n -k1,1 -k4,4n "$PART"
} >"$OUT"
rm "${PART:?}"
echo "wrote $OUT ($WANT runs)"
