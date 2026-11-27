#!/usr/bin/env bash
# Development screens for space-time anypath: audibility gating (--gate), retry release
# (--gateRelease), retry budget (--retx) and retry suppression (--retxSuppress).
# SCREEN=1 (default): gate levels with one retry -> results/ns3_gate_dev.csv
# SCREEN=2: gating + release with 2-3 retries, and the controls that isolate gating -> results/ns3_st_dev.csv
# Development seeds 101-103 only; Rician K = 9 (the lowest fading measured at sea), 300 nodes,
# 3 m/s, ALOHA, randomised retry timeout for every retransmitting protocol.
# Writes results/ns3_gate_dev.csv: the simulator's CSV line plus the diagnostic counters needed to
# see where transmissions go (distinct forwarders per packet, retries, gated candidates).
# Usage: ./run_gate_dev.sh [ns3_dir] [jobs]
set -euo pipefail
NS3=${1:-/home/user/ns-3}
JOBS=${2:-4}
R=$(cd "$(dirname "$0")" && pwd)/results
export LD_LIBRARY_PATH=$NS3/build/lib
BIN=${LAQR_BIN:-$NS3/build/scratch/laqr-sim/ns3.44-laqr-sim}
COMMON="--rounds=50 --rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=114 --k=0.15 --roundS=20 --cutHolds=0 --retxJitter=1 --fadingK=9 --nodes=300 --speed=3"
E="--protocol=laqr --ackMode=3 --ackWait=0.5 --ageModel=1 --helloEvery=2 --freshRounds=2 --retx=1 --rho=0.95"
SR="--protocol=qlfr --pdrTh=0.90 --retx=1 --ackWait=0.5 --helloEvery=2 --freshRounds=2"
SCREEN=${SCREEN:-1}
OUT=$R/ns3_gate_dev.csv
[ "$SCREEN" = 2 ] && OUT=$R/ns3_st_dev.csv

run() {
  local v=$1 sc=$2 src=$3 jit=$4 seed=$5
  shift 5
  local o
  o=$("$BIN" $COMMON --sources="$src" --dataJitter="$jit" --seed="$seed" "$@" 2>&1)
  local line diag
  line=$(echo "$o" | head -1)
  # diagnostic counters are space-separated key=value pairs; pick them by name, in header order
  diag=$(echo "$o" | tr ' ' '\n' | awk -F= '{v[$1] = $2}
    END {printf "%s,%s,%s,%s,%s,%s", v["gen"], v["fwdNodes"], v["retxTx"], v["gatedOut"],
      v["floorStops"], v["retrySuppressed"]}')
  echo "$v,$sc,$src,$seed,$line,$diag"
}
export -f run
export BIN COMMON

echo "variant,scenario,sources,seed,protocol,nodes,seed2,speed,pdr,delay,energy_used,lifetime,tx_per_pkt,helloTx,sendFails,gen,fwdNodes,retxTx,gatedOut,floorStops,retrySuppressed" >"$OUT"
{
  for seed in 101 102 103; do
    if [ "$SCREEN" = 2 ]; then
      G="--gateRelease=1 --retxSuppress=1"
      VV=("laqr_e $E" "laqr_e_s $E --retxSuppress=1"
        "r2s ${E/--retx=1/--retx=2} --retxSuppress=1" "r3s ${E/--retx=1/--retx=3} --retxSuppress=1"
        "g3r2 ${E/--retx=1/--retx=2} --gate=3 $G" "g3r3 ${E/--retx=1/--retx=3} --gate=3 $G"
        "g2r3 ${E/--retx=1/--retx=3} --gate=2 $G" "g1r3 ${E/--retx=1/--retx=3} --gate=1 $G"
        "qlfr_sr $SR" "qlfr_sr_r3s ${SR/--retx=1/--retx=3} --retxSuppress=1")
    else
      VV=("laqr_e $E" "laqr_e_g1 $E --gate=1" "laqr_e_g2 $E --gate=2" "laqr_e_g3 $E --gate=3"
        "laqr_e_s $E --retxSuppress=1" "laqr_e_g2s $E --gate=2 --retxSuppress=1"
        "laqr_e_g3s $E --gate=3 --retxSuppress=1" "qlfr_sr $SR")
    fi
    for vv in "${VV[@]}"; do
      v=${vv%% *}
      a=${vv#* }
      for src in 2 5 10; do echo "$v load$src $src 3.5 $seed $a"; done
      echo "$v simult 5 0.5 $seed $a"
    done
  done
} | xargs -P "$JOBS" -L 1 bash -c 'run "$@"' _ >>"$OUT"
echo "wrote $OUT"
