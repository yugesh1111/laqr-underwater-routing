#!/usr/bin/env bash
# Common-mode mixture test (diagnostic, ns-3 ground truth, development seeds 101-110). See docs/16.
# Hypothesis: with perfect overhearing the rank-attributed records estimate P(c_r receives | every
# better-ranked candidate failed), not the marginal reception rate. Under correlated (collision)
# losses the conditional rate is lower, so the chain-rule product of the per-link conditional rates
# should predict hop failure where the product of marginals does not, and dividing the raw records
# by the marginal overhearing rate (LAQR-CB) would remove real correlation information.
# Same setting as run_correlation.sh (300 nodes, spread-out traffic, ALOHA), for LAQR-CA (ackMode 3)
# and LAQR-CB (ackMode 4) at rho = 0.999.
# Writes results/ns3_mixture_dev.csv. Usage: ./run_mixture.sh [ns3_dir] [jobs]
set -euo pipefail
NS3=${1:-/home/user/ns-3}; JOBS=${2:-2}
R=$(cd "$(dirname "$0")" && pwd)/results
export LD_LIBRARY_PATH=$NS3/build/lib DYLD_LIBRARY_PATH=$NS3/build/lib
BIN=${LAQR_BIN:-$NS3/build/scratch/laqr-sim/ns3.44-laqr-sim}
COMMON="--rounds=50 --rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=114 --helloEvery=1 --freshRounds=1 --k=0.15 --roundS=20 --cutHolds=0 --protocol=laqr --ackWait=0.5 --dataJitter=3.5 --nodes=300 --rho=0.999"
KEYS="hopN hopMiss hopPredTrue hopPredCond hopPredRaw hopPredCB cN cTrue cMarg recN1 recY1 recYc1 recT1 estMean estCorr trueMean fnMissed fnNotFwd fpOther gtN meanList hopPredMix meanPi byL"
run() { # ackMode sources seed
  local out res d k
  out=$($BIN $COMMON --ackMode=$1 --sources=$2 --seed=$3 2>&1)
  res=$(echo "$out" | head -1)
  d=""
  for k in $KEYS; do d="$d,$(echo "$out" | grep -o " $k=[^ ]*" | head -1 | cut -d= -f2)"; done
  echo "$1,$2,${res#*,}$d"
}
export -f run; export BIN COMMON KEYS
echo "ackMode,sources,nodes,seed,speed,pdr,delay,energy_used,lifetime,tx_per_pkt,helloTx,sendFails,$(echo $KEYS | tr ' ' ',')" > "$R/ns3_mixture_dev.csv"
for a in 3 4; do for src in 1 2 5 10; do for s in $(seq 101 110); do echo "$a $src $s"; done; done; done |
  xargs -P "$JOBS" -L 1 bash -c 'run "$@"' _ >> "$R/ns3_mixture_dev.csv"
echo "wrote $R/ns3_mixture_dev.csv"
