#!/usr/bin/env bash
# Ablation of LAQR-E: LAQR-CA with the same sparse beaconing but without the learned survival model
# (variant laqr_ca_h2), same seeds 0-9 and scenarios as run_eval_e.sh except density. Appends to results/ns3_eval_e.csv.
set -euo pipefail
NS3=${1:-/home/user/ns-3}; JOBS=${2:-4}
R=$(cd "$(dirname "$0")" && pwd)/results
export LD_LIBRARY_PATH=$NS3/build/lib
BIN=${LAQR_BIN:-$NS3/build/scratch/laqr-sim/ns3.44-laqr-sim}
COMMON="--rounds=50 --rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=114 --k=0.15 --roundS=20 --cutHolds=0"
A="--protocol=laqr --ackMode=3 --ackWait=0.5 --rho=0.9999 --helloEvery=2 --freshRounds=2"
run() { local x=$1 sc=$2 v=$3 n=$4 src=$5 sp=$6 s=$7 j=$8; shift 8
  echo "$x,$sc,$v,$src,$($BIN $COMMON --nodes=$n --sources=$src --speed=$sp --seed=$s --dataJitter=$j "$@" 2>/dev/null | head -1)"; }
export -f run; export BIN COMMON
grep -v ",laqr_ca_h2," "$R/ns3_eval_e.csv" > "$R/.tmp" && mv "$R/.tmp" "$R/ns3_eval_e.csv"
for s in $(seq 0 9); do
  for src in 1 2 5 10; do echo "load desync laqr_ca_h2 300 $src 3 $s 3.5 $A"; done
  for sp in 1 5; do echo "speed desync laqr_ca_h2 300 5 $sp $s 3.5 $A"; done
done | xargs -P "$JOBS" -L 1 bash -c 'run "$@"' _ >> "$R/ns3_eval_e.csv"
echo "wrote ablation rows"
