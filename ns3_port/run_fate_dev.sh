#!/usr/bin/env bash
# Where do gated packets die? Packet-fate diagnostic on development seeds 101-103 only.
# For every lost packet the simulator reports (lostFate=a/b/c/o):
#   a: its holder ran out of retries while a gated candidate still held a declined copy;
#   b: its holder ran out of retries, nobody holding a declined copy;
#   c: its holder cancelled a retry (a shallower node was heard) while a candidate held a copy;
#   o: none of these (void, routing loop, or a copy that died after a cancelled retry).
# gatedOnLast counts copies declined on the sender's last attempt, which no retry can release.
# Rician K = 9, 300 nodes, ALOHA, randomised retry timeout. Writes results/ns3_fate_dev.csv.
# Usage: VARIANTS="name flags;name flags" ./run_fate_dev.sh [ns3_dir] [jobs]
set -euo pipefail
NS3=${1:-/home/user/ns-3}
JOBS=${2:-2}
R=$(cd "$(dirname "$0")" && pwd)/results
export LD_LIBRARY_PATH=$NS3/build/lib
BIN=${LAQR_BIN:-$NS3/build/scratch/laqr-sim/ns3.44-laqr-sim}
COMMON="--rounds=50 --rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=114 --k=0.15 --roundS=20 --cutHolds=0 --retxJitter=1 --fadingK=9 --nodes=300"
E="--protocol=laqr --ackMode=3 --ackWait=0.5 --ageModel=1 --helloEvery=2 --freshRounds=2 --rho=0.95"
Q97="--protocol=qlfr --pdrTh=0.97 --ackWait=0.5 --helloEvery=2 --freshRounds=2"
ST="--gate=3 --gateRelease=1 --retxSuppress=1"
OUT=${OUT:-$R/ns3_fate_dev.csv}
DEFAULT="laqr_st $E --retx=3 $ST;laqr_r3s $E --retx=3 --retxSuppress=1;q97_st $Q97 --retx=3 $ST"
IFS=';' read -ra VV <<<"${VARIANTS:-$DEFAULT}"

run() {
  local v=$1 sc=$2 src=$3 sp=$4 seed=$5
  shift 5
  local o line diag
  o=$("$BIN" $COMMON --sources="$src" --speed="$sp" --dataJitter=3.5 --seed="$seed" "$@" 2>&1)
  line=$(echo "$o" | head -1)
  diag=$(echo "$o" | tr ' ' '\n' | awk -F= '{v[$1] = $2}
    END {split(v["lostFate"], f, "/");
      printf "%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s", v["gen"], v["fwdNodes"], v["retxTx"],
        v["gatedOut"], v["gateReleased"], v["gateCleared"], v["gatedOnLast"], v["exhausted"],
        f[1], f[2], f[3], f[4]}')
  echo "$v,$sc,$src,$sp,$seed,$line,$diag"
}
export -f run
export BIN COMMON

[ -s "$OUT" ] || echo "variant,scenario,sources,speed,seed,protocol,nodes,seed2,speed2,pdr,delay,energy_used,lifetime,tx_per_pkt,helloTx,sendFails,gen,fwdNodes,retxTx,gatedOut,gateReleased,gateCleared,gatedOnLast,exhausted,lostGateHeld,lostExhausted,lostSuppHeld,lostOther" >"$OUT"
{
  for seed in 101 102 103; do
    for vv in "${VV[@]}"; do
      v=${vv%% *}
      a=${vv#* }
      echo "$v load5 5 3 $seed $a"
      echo "$v load10 10 3 $seed $a"
      echo "$v speed5 5 5 $seed $a"
    done
  done
} | xargs -P "$JOBS" -L 1 bash -c 'run "$@"' _ >>"$OUT"
echo "wrote $OUT"
