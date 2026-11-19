#!/usr/bin/env bash
# QLAR baseline (round 2, randomised implicit-ACK timeout for every retransmitting protocol): tune the parameters its paper leaves open, on development seeds 101-103 only, in its favour.
# Open: effective range R in LET, hello-interval bounds, retransmission limit. Fixed by the paper: alpha 0.9,
# gamma 0.3, tau 0.3. Scenario: 300 nodes, 5 sources, 3 m/s (random walk and Gauss-Markov 0.85).
# Writes results/ns3_qlar_dev2.csv.
set -euo pipefail
NS3=${1:-/home/user/ns-3}; JOBS=${2:-2}
R=$(cd "$(dirname "$0")" && pwd)/results
export LD_LIBRARY_PATH=$NS3/build/lib
BIN=${LAQR_BIN:-$NS3/build/scratch/laqr-sim/ns3.44-laqr-sim}
COMMON="--rounds=50 --rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=114 --k=0.15 --roundS=20 --cutHolds=0 --nodes=300 --sources=5 --speed=3 --dataJitter=3.5"
run() { local mob=$1 v=$2 s=$3; shift 3; echo "$mob,$v,$($BIN $COMMON --seed=$s "$@" 2>/dev/null | head -1)"; }
export -f run; export BIN COMMON
OUT=$R/ns3_qlar_dev2.csv
echo "mobility,variant,protocol,nodes,seed,speed,pdr,delay,energy_used,lifetime,tx_per_pkt,helloTx,sendFails" > "$OUT"
{
for s in 101 102 103; do
  for mob in rw gm; do
    g=0; [ $mob = gm ] && g=0.85
    echo "$mob qlfr $s --gmAlpha=$g --protocol=qlfr --pdrTh=0.90"
    echo "$mob laqr_e $s --gmAlpha=$g --protocol=laqr --ackMode=3 --ackWait=0.5 --rho=0.95 --ageModel=1 --helloEvery=2 --freshRounds=2 --retx=1 --retxJitter=1"
    for rng in 150 120; do for rt in 1 3; do for hm in 10 20; do for rs in 0 1; do
      echo "$mob qlar_R${rng}_x${rt}_h${hm}_s${rs} $s --gmAlpha=$g --protocol=qlar --ackWait=0.5 --retxJitter=1 --qlarReselect=$rs --qlarRange=$rng --retx=$rt --qlarHmin=$hm --qlarHmax=$((hm*8))"
    done; done; done; done
  done
done
} | xargs -P "$JOBS" -L 1 bash -c 'run "$@"' _ >> "$OUT"
echo "wrote $OUT"
