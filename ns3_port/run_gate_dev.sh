#!/usr/bin/env bash
# Development screens for space-time anypath: audibility gating (--gate), retry release
# (--gateRelease), retry budget (--retx) and retry suppression (--retxSuppress).
# SCREEN=1 (default): gate levels with one retry -> results/ns3_gate_dev.csv
# SCREEN=2: gating + release with 2-3 retries, and the controls that isolate gating -> results/ns3_st_dev.csv
# SCREEN=3: which attempts are gated (--gateAttempts), with packet-fate counters -> results/ns3_ga_dev.csv
# SCREEN=4: progress memory (--progressMemory) with and without gating -> results/ns3_pm_dev.csv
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
Q97="--protocol=qlfr --pdrTh=0.97 --ackWait=0.5 --helloEvery=2 --freshRounds=2"
SCREEN=${SCREEN:-1}
OUT=$R/ns3_gate_dev.csv
[ "$SCREEN" = 2 ] && OUT=$R/ns3_st_dev.csv
[ "$SCREEN" = 3 ] && OUT=$R/ns3_ga_dev.csv
[ "$SCREEN" = 4 ] && OUT=$R/ns3_pm_dev.csv
# diagnostic counters appended to the simulator's CSV line (lostFate is split into its four parts)
DIAG="gen fwdNodes retxTx gatedOut floorStops retrySuppressed"
[ "$SCREEN" -ge 3 ] && DIAG="gen fwdNodes retxTx gatedOut gateReleased gateCleared gatedOnLast gateOpened retrySuppressed lostFate"
[ "$SCREEN" = 4 ] && DIAG="$DIAG candBehind dataTx"

run() {
  local v=$1 sc=$2 src=$3 jit=$4 seed=$5
  shift 5
  local o
  o=$("$BIN" $COMMON --sources="$src" --dataJitter="$jit" --seed="$seed" "$@" 2>&1)
  local line diag
  line=$(echo "$o" | head -1)
  # diagnostic counters are space-separated key=value pairs; pick them by name, in header order
  diag=$(echo "$o" | tr ' ' '\n' | awk -F= -v keys="$DIAG" '{v[$1] = $2}
    END {n = split(keys, k, " "); out = ""
      for (i = 1; i <= n; i++) {x = v[k[i]]; if (k[i] == "lostFate") gsub("/", ",", x); out = out (i > 1 ? "," : "") x}
      print out}')
  echo "$v,$sc,$src,$seed,$line,$diag"
}
export -f run
export BIN COMMON DIAG

HEAD="variant,scenario,sources,seed,protocol,nodes,seed2,speed,pdr,delay,energy_used,lifetime,tx_per_pkt,helloTx,sendFails"
H2=${DIAG/lostFate/lostGateHeld lostExhausted lostSuppHeld lostOther}
echo "$HEAD,${H2// /,}" >"$OUT"
{
  for seed in 101 102 103; do
    if [ "$SCREEN" = 4 ]; then
      G="--gate=3 --gateRelease=1 --retxSuppress=1"
      PM="--progressMemory=1"
      R3=${E/--retx=1/--retx=3}
      VV=("laqr_e_pm $E $PM" "r2s_pm ${E/--retx=1/--retx=2} --retxSuppress=1 $PM"
        "r3s_pm $R3 --retxSuppress=1 $PM" "g3r3_pm $R3 $G $PM" "g3r3_ga1_pm $R3 $G --gateAttempts=1 $PM"
        "q97r3s_pm $Q97 --retx=3 --retxSuppress=1 $PM" "q97g3r3_pm $Q97 --retx=3 $G $PM")
    elif [ "$SCREEN" = 3 ]; then
      G="--gate=3 --gateRelease=1 --retxSuppress=1"
      R3=${E/--retx=1/--retx=3}
      VV=("g3r3 $R3 $G" "g3r3_ga3 $R3 $G --gateAttempts=3" "g3r3_ga2 $R3 $G --gateAttempts=2"
        "g3r3_ga1 $R3 $G --gateAttempts=1" "g3r2_ga2 ${E/--retx=1/--retx=2} $G --gateAttempts=2"
        "q97g3r3_ga3 $Q97 --retx=3 $G --gateAttempts=3")
    elif [ "$SCREEN" = 2 ]; then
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
