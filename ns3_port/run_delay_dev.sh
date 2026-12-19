#!/usr/bin/env bash
# Development screen for shorter delay in LAQR-E full (seeds 101-110 only; rb*, hh0 and hp1_rb2 were stopped after seeds 101-105).
# Rule fixed before the runs: lowest delay among variants at most 1 point of delivery below the base in each of three
# settings (100 nodes/10 sources, 300/2, 300/10). Chosen and frozen: hh3 (--holdHidden=0.3). Held-out: run_eval_st.sh SET=delay.
#   rb*  --retryBusy   retry backoff scaled by the packets overheard lately     hh*  --holdHidden  fewer slots for inaudible
#   hp1  --holdProgress=1  only a copy from further ahead cancels a hold             better-ranked sensors;  k*  --k  shorter slots
# Usage: bash ns3_port/run_delay_dev.sh /path/to/ns-3 [jobs]   -> results/ns3_delay_dev.csv
set -euo pipefail
NS3=${1:?give the ns-3 directory}
export BIN=$NS3/build/scratch/laqr-sim/ns3.44-laqr-sim LD_LIBRARY_PATH=$NS3/build/lib DYLD_LIBRARY_PATH=$NS3/build/lib
export C="--rounds=50 --rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=114 --k=0.15 --roundS=20 --cutHolds=0 --fadingK=9 --speed=3 --dataJitter=3.5 --protocol=laqr --ackMode=3 --ageModel=1 --helloEvery=2 --freshRounds=2 --rho=0.95 --ackWait=0.5 --retxJitter=1 --retx=2 --retxSuppress=1 --progressMemory=1 --notice=1 --noticeDb=126 --noticeCensor=1"
OUT=$(cd "$(dirname "$0")" && pwd)/results/ns3_delay_dev.csv
one() { IFS='|' read -r tag fl n src s <<<"$1"; echo "$tag,$src,$($BIN $C --nodes=$n --sources=$src --seed=$s $fl 2>/dev/null | head -1)"; }
export -f one
screen() { local seeds=$1; shift
  for v in "$@"; do for c in "100|10" "300|10" "300|2"; do for s in $seeds; do echo "$v|$c|$s"; done; done; done |
    tr '\n' '\0' | xargs -0 -P "${JOBS:-6}" -n 1 bash -c 'one "$0"'; }
JOBS=${2:-6}
echo "variant,sources,protocol,nodes,seed,speed,pdr,delay,energy_used,lifetime,tx_per_pkt,helloTx,sendFails" >"$OUT"
screen "101 102 103 104 105" "rb1|--retryBusy=1" "rb2|--retryBusy=2" "rb4|--retryBusy=4" \
  "rb2_hh0|--retryBusy=2 --holdHidden=0" "rb2_hh5|--retryBusy=2 --holdHidden=0.5" "hh0|--holdHidden=0" \
  "hp1_rb2|--holdProgress=1 --retryBusy=2" >>"$OUT"
screen "101 102 103 104 105 106 107 108 109 110" "base|" "hh7|--holdHidden=0.7" "hh5|--holdHidden=0.5" \
  "hh3|--holdHidden=0.3" "k12|--k=0.12" "k10|--k=0.10" "k08|--k=0.08" "k12_hh5|--k=0.12 --holdHidden=0.5" \
  "k10_hh5|--k=0.10 --holdHidden=0.5" "hp1|--holdProgress=1" "hp1_hh5|--holdProgress=1 --holdHidden=0.5" \
  "hp1_hh3|--holdProgress=1 --holdHidden=0.3" "hp1_k12|--holdProgress=1 --k=0.12" \
  "hp1_k12_hh5|--holdProgress=1 --k=0.12 --holdHidden=0.5" >>"$OUT"
echo "wrote $OUT"
