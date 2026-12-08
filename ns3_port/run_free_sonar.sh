#!/usr/bin/env bash
# Free sonar (docs/31_free_sonar.md): ranges from the echoes that holding-time anypath already produces.
# LAQR-E with delivery notices (the frozen held-out configuration of run_eval_st.sh SET=notice),
# 300 nodes, 5 sources, Rician K = 9, seeds 0-9 (held out; the estimator and the localization settings were
# fixed on development seeds 101-103). Speed 0 (moored sensors: ranges add up over the run, localization)
# and 3 m/s (ranging only). Traces go to $TR (large, not kept); results/free_sonar_eval.csv holds the metrics.
# Usage: ./run_free_sonar.sh [ns3_dir] [jobs] [seeds]
set -euo pipefail
NS3=${1:-/home/user/ns-3}; JOBS=${2:-3}; SEEDS=${3:-"0 1 2 3 4 5 6 7 8 9"}
HERE=$(cd "$(dirname "$0")" && pwd)
TR=${TR:-$(mktemp -d)}
export LD_LIBRARY_PATH=$NS3/build/lib
BIN=${LAQR_BIN:-$NS3/build/scratch/laqr-sim/ns3.44-laqr-sim}
COMMON="--rounds=50 --rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=114 --k=0.15 --roundS=20 --cutHolds=0 --retxJitter=1"
E="--protocol=laqr --ackMode=3 --ackWait=0.5 --ageModel=1 --helloEvery=2 --freshRounds=2 --rho=0.95"
NOTICE="--notice=1 --noticeDb=126 --noticeCensor=1"
for s in $SEEDS; do for sp in 0 3; do
  echo "$BIN $COMMON $E --retx=1 $NOTICE --fadingK=9 --nodes=300 --sources=5 --speed=$sp --seed=$s --dataJitter=3.5 --trace=$TR/sp${sp}_s$s.csv"
done; done | xargs -P "$JOBS" -I{} sh -c '{} > /dev/null'
python3 "$HERE/../scripts/free_sonar.py" --out "$HERE/results/free_sonar_eval.csv" "$TR"/sp*_s*.csv
