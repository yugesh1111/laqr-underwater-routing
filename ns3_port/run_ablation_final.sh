#!/usr/bin/env bash
# Ablation of LAQR-E's parts under the final settings, at the lowest fading measured at sea (Rician K = 9).
# Every received packet (hello or data) refreshes the sender's neighbour entry for every protocol, so "state in
# data headers" is not a separate switch: what LAQR-E adds is beaconing every second round on top of it.
#
# Cumulative path (one part added at a time):
#   c0_qlfr      QLFR as published (global list length from P_th, beacons every round, no retry)
#   c1_lists     + per-hop lists sized to rho = 0.95 from beacon estimates (LAQR v1 rule)
#   c2_est       + rank-attributed implicit-ACK estimator (LAQR-CA)
#   c3_sparse    + beacons every second round, entries live two rounds
#   c4_age       + link-survival model g(age)
#   c5_retry     + one implicit-ACK retransmission, fixed timeout
#   c6_jitter    + random extra timeout U(0, 1) s                       (= LAQR-E as evaluated)
#   c7_suppress  + spurious-retry suppression (--retxSuppress=2, 0.5 s)
# Leave one part out of LAQR-E (c6):
#   l_est        beacon estimates instead of the rank-attributed estimator
#   l_lists      QLFR's global list length instead of per-hop lists (= QLFR-SR)
#   l_beacons    beacons every round
#   l_retry      no retransmission
#   l_age        no survival model
# Other route:   qlfr_r       QLFR + the same retry and random timeout (QLFR+R)
# Seeds 0-9 (nothing is tuned here), the 16 scenario rows of the final evaluation, ALOHA, K = 9.
# Each row also carries the richer metrics (stderr "metrics" line): delay p50/p90/p99, projected sensor lifetime
# p10/p50 (p0 = first-node lifetime) and Jain's fairness index of energy use.
# Writes results/ns3_ablation_final.csv; RESUME=1 skips finished jobs. Usage: ./run_ablation_final.sh [ns3_dir] [jobs]
set -euo pipefail
NS3=${1:-/home/user/ns-3}; JOBS=${2:-4}
R=$(cd "$(dirname "$0")" && pwd)/results
export LD_LIBRARY_PATH=$NS3/build/lib DYLD_LIBRARY_PATH=$NS3/build/lib
BIN=${LAQR_BIN:-$NS3/build/scratch/laqr-sim/ns3.44-laqr-sim}
COMMON="--rounds=50 --rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=114 --k=0.15 --roundS=20 --cutHolds=0 --fadingK=9"
Q="--protocol=qlfr --pdrTh=0.90"
L="--protocol=laqr --rho=0.95 --ackWait=0.5"
E="$L --ackMode=3 --helloEvery=2 --freshRounds=2 --ageModel=1 --retx=1 --retxJitter=1"
declare -a V=(
  "c0_qlfr     $Q --helloEvery=1 --freshRounds=1"
  "c1_lists    $L --ackMode=0 --helloEvery=1 --freshRounds=1"
  "c2_est      $L --ackMode=3 --helloEvery=1 --freshRounds=1"
  "c3_sparse   $L --ackMode=3 --helloEvery=2 --freshRounds=2"
  "c4_age      $L --ackMode=3 --helloEvery=2 --freshRounds=2 --ageModel=1"
  "c5_retry    $L --ackMode=3 --helloEvery=2 --freshRounds=2 --ageModel=1 --retx=1"
  "c6_jitter   $E"
  "c7_suppress $E --retxSuppress=2 --suppressWait=0.5"
  "l_est       $L --ackMode=0 --helloEvery=2 --freshRounds=2 --ageModel=1 --retx=1 --retxJitter=1"
  "l_lists     $Q --ackWait=0.5 --helloEvery=2 --freshRounds=2 --retx=1 --retxJitter=1"
  "l_beacons   $L --ackMode=3 --helloEvery=1 --freshRounds=1 --ageModel=1 --retx=1 --retxJitter=1"
  "l_retry     $L --ackMode=3 --helloEvery=2 --freshRounds=2 --ageModel=1"
  "l_age       $L --ackMode=3 --helloEvery=2 --freshRounds=2 --retx=1 --retxJitter=1"
  "qlfr_r      $Q --ackWait=0.5 --helloEvery=1 --freshRounds=1 --retx=1 --retxJitter=1"
)
run() { local x=$1 sc=$2 v=$3 n=$4 src=$5 sp=$6 s=$7 j=$8; shift 8
  local out m; out=$($BIN $COMMON --nodes=$n --sources=$src --speed=$sp --seed=$s --dataJitter=$j "$@" 2>&1)
  m=$(echo "$out" | grep -m1 '^metrics' | sed 's/^metrics //; s/[a-zA-Z0-9]*=//g; s/ /,/g')
  echo "$x,$sc,$v,$src,$(echo "$out" | head -1),${m:-,,,,,}"; }
export -f run; export BIN COMMON
OUT=$R/ns3_ablation_final.csv
if [ "${RESUME:-0}" = 1 ] && [ -s "$OUT" ]; then
  DONE=$(awk -F, 'NR>1 && NF==21 && $9!="" {print $1","$2","$3","$4","$6","$7","$8}' "$OUT")
else
  DONE=""; echo "experiment,scenario,variant,sources,protocol,nodes,seed,speed,pdr,delay,energy_used,lifetime,tx_per_pkt,helloTx,sendFails,delayP50,delayP90,delayP99,lifeP10,lifeP50,energyJain" > "$OUT"
fi
skip_done() { if [ -z "$DONE" ]; then cat; else
  DONE="$DONE" awk 'BEGIN{n=split(ENVIRON["DONE"],a,"\n"); for(i=1;i<=n;i++) d[a[i]]=1}
    { if (!(($1","$2","$3","$5","$4","$7","$6) in d)) print }'; fi; }
{
for s in $(seq 0 9); do
  for vv in "${V[@]}"; do
    v=${vv%% *}; a=$(echo "${vv#* }" | sed 's/^ *//')
    for src in 1 2 5 10; do echo "load desync $v 300 $src 3 $s 3.5 $a"; done
    for sp in 1 5; do echo "speed desync $v 300 5 $sp $s 3.5 $a"; done
    for n in 100 200 300 400 500; do echo "density desync $v $n 5 3 $s 3.5 $a"; echo "density sync $v $n 5 3 $s 0.5 $a"; done
  done
done
} | skip_done | xargs -r -P "$JOBS" -L 1 bash -c 'run "$@"' _ >> "$OUT"
echo "wrote $OUT"
