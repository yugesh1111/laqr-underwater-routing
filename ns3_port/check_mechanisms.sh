#!/usr/bin/env bash
# Mechanism checks for LAQR-E: each new part does what it is designed to do. Small runs (100 nodes, 10 rounds).
# Usage: ./check_mechanisms.sh [ns3_dir]
set -uo pipefail
NS3=${1:-/home/user/ns-3}
export LD_LIBRARY_PATH=$NS3/build/lib
BIN=${LAQR_BIN:-$NS3/build/scratch/laqr-sim/ns3.44-laqr-sim}
C="--rounds=10 --rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=114 --k=0.15 --roundS=20 --cutHolds=0 --nodes=100 --sources=5 --seed=11"
ER="--protocol=laqr --ackMode=3 --ackWait=0.5 --rho=0.95 --ageModel=1 --helloEvery=2 --freshRounds=2 --retx=1"
pass=0; fail=0
ok() { if eval "$2"; then pass=$((pass+1)); echo "PASS $1"; else fail=$((fail+1)); echo "FAIL $1"; fi; }
val() { echo "$1" | grep -o "$2=[^ ]*" | head -1 | cut -d= -f2; }
A=$($BIN $C $ER 2>&1); B=$($BIN $C $ER 2>&1)
ok "deterministic: same seed gives identical output" '[ "$A" = "$B" ]'
H1=$($BIN $C --protocol=qlfr 2>/dev/null | cut -d, -f10); H2=$(echo "$A" | head -1 | cut -d, -f10)
ok "sparse beacons: helloEvery=2 sends half the beacons of every-round beaconing ($H2 vs $H1)" '[ $((H1 / 2)) -eq "$H2" ] || [ $(((H1 + 1) / 2)) -eq "$H2" ]'
ok "retransmission is used when enabled (retxTx=$(val "$A" retxTx))" '[ "$(val "$A" retxTx)" -gt 0 ]'
R0=$($BIN $C ${ER/--retx=1/--retx=0} 2>&1)
ok "no retransmission when disabled (retxTx=$(val "$R0" retxTx))" '[ "$(val "$R0" retxTx)" = 0 ]'
G=$(val "$A" g1)
ok "survival g(1) is a probability ratio in (0, 1] (g1=$G)" 'python3 -c "import sys; g=float(\"$G\"); sys.exit(0 if 0 < g <= 1 else 1)"'
ok "fast mode stays off unless enabled (fastFrac=$(val "$A" fastFrac))" '[ "$(val "$A" fastFrac)" = 0 ]'
F=$($BIN $C $ER --adaptBeacon=1.01 2>&1)
ok "fast mode engages when its threshold is above every g (fastFrac=$(val "$F" fastFrac))" 'python3 -c "import sys; sys.exit(0 if float(\"$(val "$F" fastFrac)\") > 0.5 else 1)"'
NA=$($BIN $C ${ER/--ageModel=1/--ageModel=0} 2>&1)
ok "survival model off: g is not learned (g1=$(val "$NA" g1))" '[ "$(val "$NA" g1)" = 0 ]'
ok "survival model changes decisions when on (outputs differ)" '[ "$(echo "$A" | head -1)" != "$(echo "$NA" | head -1)" ]'
P=$(echo "$A" | head -1 | cut -d, -f5)
ok "delivery ratio is a probability (pdr=$P)" 'python3 -c "import sys; sys.exit(0 if 0 <= float(\"$P\") <= 1 else 1)"'
echo "passed $pass, failed $fail"
[ $fail -eq 0 ]
