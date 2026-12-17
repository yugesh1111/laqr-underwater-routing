#!/usr/bin/env bash
# Delivery and energy against network size for the demo's closing chart: QLFR and LAQR-E + delivery notices,
# 100 to 500 sensor nodes, seeds 0-9 (the same setting as run_demo_sizes.sh, without traces).
# Usage: bash ns3_port/gui/run_demo_scale.sh /path/to/ns-3   ->  ns3_port/gui/traces/demo_scale.csv
set -euo pipefail
NS3=${1:?give the ns-3 directory}
HERE=$(cd "$(dirname "$0")" && pwd)
BIN=$NS3/build/scratch/laqr-sim/ns3.44-laqr-sim
export LD_LIBRARY_PATH=$NS3/build/lib DYLD_LIBRARY_PATH=$NS3/build/lib
OUT=$HERE/traces/demo_scale.csv
TMP=$(mktemp -d)
C="--rounds=50 --rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=114 --k=0.15 --roundS=20 --cutHolds=0 --retxJitter=1 --fadingK=9 --sources=10 --speed=3 --dataJitter=3.5"
QLFR="--protocol=qlfr --pdrTh=0.90"
OURS="--protocol=laqr --ackMode=3 --ackWait=0.5 --ageModel=1 --helloEvery=2 --freshRounds=2 --rho=0.95 --retx=1 --notice=1 --noticeDb=126 --noticeCensor=1"
STRONG="--protocol=laqr --ackMode=3 --ackWait=0.5 --ageModel=1 --helloEvery=2 --freshRounds=2 --rho=0.95 --retx=2 --retxSuppress=1 --progressMemory=1 --notice=1 --noticeDb=126 --noticeCensor=1"
jobs=()
for n in 100 200 300 400 500; do
  for s in 0 1 2 3 4 5 6 7 8 9; do
    jobs+=("$n $s qlfr" "$n $s laqr_e_n" "$n $s laqr_pm2_n")
  done
done
printf '%s\n' "${jobs[@]}" | xargs -P "${PAR:-8}" -L 1 bash -c '
  n=$0 s=$1 name=$2
  if [ "$name" = qlfr ]; then a="'"$QLFR"'"; elif [ "$name" = laqr_pm2_n ]; then a="'"$STRONG"'"; else a="'"$OURS"'"; fi
  r=$("'"$BIN"'" '"$C"' --nodes=$n --seed=$s $a 2>/dev/null | head -1)
  echo "$name,$r" > "'"$TMP"'/$n.$s.$name"'
echo "variant,protocol,nodes,seed,speed,delivery,meanDelay_s,sensorEnergy_J,lifetime_s,txPerPkt,generated,extra" > "$OUT"
cat "$TMP"/* | sort -t, -k3,3n -k1,1 -k4,4n >> "$OUT"
rm -r "${TMP:?}"
echo "wrote $OUT ($(($(wc -l < "$OUT") - 1)) runs)"
