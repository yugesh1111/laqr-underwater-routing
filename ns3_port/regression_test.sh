#!/usr/bin/env bash
# Regression test: re-run one configuration per protocol / MAC / traffic pattern and require the output to match
# the committed result CSVs exactly. Usage: ./regression_test.sh [ns3_dir]
set -uo pipefail
NS3=${1:-/home/user/ns-3}
R=$(cd "$(dirname "$0")" && pwd)/results
export LD_LIBRARY_PATH=$NS3/build/lib
BIN=${LAQR_BIN:-$NS3/build/scratch/laqr-sim/ns3.44-laqr-sim}
COMMON="--rounds=50 --rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=114 --helloEvery=1 --freshRounds=1 --k=0.15 --roundS=20 --cutHolds=0"
CA="--protocol=laqr --ackMode=3 --ackWait=0.5"
pass=0; fail=0
check() { # csv scenario name nodes seed jitter args...
  local csv=$1 sc=$2 name=$3 n=$4 s=$5 j=$6; shift 6
  local want got
  want=$(grep "^$sc,$name,$n,$s," "$R/$csv" | head -1 | cut -d, -f3-12)
  got=$($BIN $COMMON "$@" --nodes=$n --seed=$s --dataJitter=$j 2>/dev/null | cut -d, -f2-11)
  if [ -n "$want" ] && [ "$want" = "$got" ]; then pass=$((pass+1)); echo "PASS $csv $sc $name n=$n seed=$s";
  else fail=$((fail+1)); echo "FAIL $csv $sc $name n=$n seed=$s"; echo "  want $want"; echo "  got  $got"; fi
}
check ns3_eval.csv       desync qlfr       100 0 3.5 --protocol=qlfr --pdrTh=0.90
check ns3_eval.csv       sync   laqr       200 3 0.5 --protocol=laqr
check ns3_eval_cw.csv    desync laqr       100 1 3.5 --protocol=laqr --mac=cw --maxAttempts=400
check ns3_eval_ca.csv    desync laqr_ca    100 0 3.5 $CA --rho=0.9999
check ns3_eval_ca.csv    sync   laqr_ca_r  100 2 0.5 $CA --rho=0.95 --retx=1
check ns3_eval_ca.csv    desync qlfr_retx1 100 0 3.5 --protocol=qlfr --retx=1 --ackWait=0.5
check ns3_eval_ca_cw.csv desync laqr_ca    100 0 3.5 $CA --rho=0.9999 --mac=cw --maxAttempts=400
check ns3_eval_dbr.csv   desync dbr        100 0 3.5 --protocol=dbr
check ns3_eval_dbr.csv   sync   dbr        200 4 0.5 --protocol=dbr
echo "passed $pass, failed $fail"
[ $fail -eq 0 ]
