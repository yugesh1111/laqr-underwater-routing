#!/usr/bin/env bash
# LAQR-E full with longer lists, ranked by the learned links (--rankLink), against QLFR + every add-on, no cap.
# Development seeds only, four settings (nodes sources K). Finished rows are kept, so it can be stopped and restarted.
#   STAGE=1 (seeds 101-105): rankLink weights and list length 12
#   STAGE=2 (seeds 101-105): duplicate-aware lists, overhearing correction, Thompson sampling, floor-aware and self-tuned lists
# Usage: [STAGE=1|2] bash ns3_port/run_linkrank_dev.sh /path/to/ns-3 [jobs]   -> results/ns3_linkrank_dev.csv
set -euo pipefail
NS3=${1:?give the ns-3 directory}
export BIN=$NS3/build/scratch/laqr-sim/ns3.44-laqr-sim LD_LIBRARY_PATH=$NS3/build/lib DYLD_LIBRARY_PATH=$NS3/build/lib
export C="--rounds=50 --rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=114 --k=0.15 --roundS=20 --cutHolds=0 --retxJitter=1 --speed=3 --dataJitter=3.5 --ackWait=0.5 --retx=2 --retxSuppress=1 --progressMemory=1 --notice=1 --noticeDb=126 --noticeCensor=1 --helloEvery=2 --freshRounds=2"
OUT=$(cd "$(dirname "$0")" && pwd)/results/ns3_linkrank_dev.csv
Q="--protocol=qlfr --pdrTh=1.01"
L="--protocol=laqr --ackMode=3 --ageModel=1 --rho=0.9999"
case ${STAGE:-1} in
1)
  SEEDS="101 102 103 104 105"
  V=("qlfr_max $Q" "qlfr_max_l12 $Q --listMax=12" "laqr_l8 $L" "laqr_l12 $L --listMax=12"
    "laqr_rank0.1 $L --rankLink=0.1" "laqr_rank0.25 $L --rankLink=0.25" "laqr_rank0.5 $L --rankLink=0.5"
    "laqr_rank1 $L --rankLink=1" "laqr_rank2 $L --rankLink=2")
  ;;
2)
  # the other mechanisms that need LAQR-E's learned data, with the long list. Rule fixed before these runs: a variant goes
  # on to seeds 106-110 only if it delivers at least 1 point more than qlfr_max on average and by more than 2.5 standard errors
  SEEDS="101 102 103 104 105"
  V=("laqr_coord0.2 $L --coord=0.2" "laqr_coord0.5 $L --coord=0.5" "laqr_q $L --ackMode=4"
    "laqr_ts $L --thompson=1 --tsW=0.1" "laqr_floor $L --floorEta=1" "laqr_selfrho $L --adaptRho=0.05")
  ;;
*) echo "unknown STAGE" >&2; exit 2 ;;
esac
one() { read -r tag n src k s fl <<<"$1"; l=$($BIN $C --nodes=$n --sources=$src --fadingK=$k --seed=$s $fl 2>/dev/null | head -1); [ -n "$l" ] && echo "$tag,$src,$k,$l"; }
export -f one
[ -s "$OUT" ] || echo "variant,sources,fadingK,protocol,nodes,seed,speed,pdr,delay,energy_used,lifetime,tx_per_pkt,helloTx,sendFails" >"$OUT"
for s in $SEEDS; do for c in "100 10 9" "300 10 9" "300 2 9" "300 10 -1"; do
  for v in "${V[@]}"; do echo "${v%% *} $c $s ${v#* }"; done
done; done | while read -r tag n src k s fl; do
  grep -q "^$tag,$src,$k,[a-z]*,$n,$s," "$OUT" || echo "$tag $n $src $k $s $fl"
done | tr '\n' '\0' | xargs -0 -P "${2:-7}" -n 1 bash -c 'one "$0"' >>"$OUT"
echo "wrote $OUT"
