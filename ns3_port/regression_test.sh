#!/usr/bin/env bash
# Regression test: re-run one configuration per protocol / MAC / traffic pattern and require the output to match
# the committed result CSVs exactly. Usage: ./regression_test.sh [ns3_dir]
# Linux only: on a Mac all 13 cases differ because the C++ library draws random numbers differently (docs/16);
# there, use scripts/check_reported_results.py, which compares with results made on a Mac.
set -uo pipefail
NS3=${1:-/home/user/ns-3}
R=$(cd "$(dirname "$0")" && pwd)/results
export LD_LIBRARY_PATH=$NS3/build/lib DYLD_LIBRARY_PATH=$NS3/build/lib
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
# Final LAQR-E evaluation (ns3_eval_er.csv): rows are seedset,experiment,scenario,variant,sources,<binary output>
ER="--protocol=laqr --ackMode=3 --ackWait=0.5 --rho=0.95 --ageModel=1 --helloEvery=2 --freshRounds=2 --retx=1"
COMMON_ER="--rounds=50 --rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=114 --k=0.15 --roundS=20 --cutHolds=0"
check_er() { # seedset experiment scenario variant nodes sources speed seed jitter args...
  local set=$1 x=$2 sc=$3 v=$4 n=$5 src=$6 sp=$7 s=$8 j=$9; shift 9
  local want got
  want=$(grep "^$set,$x,$sc,$v,$src,[a-z]*,$n,$s,$sp," "$R/ns3_eval_er.csv" | head -1 | cut -d, -f6-)
  got=$($BIN $COMMON_ER --nodes=$n --sources=$src --speed=$sp --seed=$s --dataJitter=$j "$@" 2>/dev/null | head -1)
  if [ -n "$want" ] && [ "$want" = "$got" ]; then pass=$((pass+1)); echo "PASS ns3_eval_er.csv $set $x $sc $v n=$n src=$src v=$sp seed=$s";
  else fail=$((fail+1)); echo "FAIL ns3_eval_er.csv $set $x $sc $v n=$n src=$src v=$sp seed=$s"; echo "  want $want"; echo "  got  $got"; fi
}
check_er eval  load    desync laqr_e 300 2 3 3   3.5 $ER
check_er eval  speed   desync laqr_e 300 5 5 1   3.5 $ER
check_er fresh density sync   laqr_e 100 5 3 204 0.5 $ER
check_er fresh speed   desync qlfr_r 300 5 5 200 3.5 --protocol=qlfr --pdrTh=0.90 --retx=1 --ackWait=0.5
echo "passed $pass, failed $fail"
[ $fail -eq 0 ]
