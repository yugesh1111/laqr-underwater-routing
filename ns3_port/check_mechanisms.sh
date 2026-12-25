#!/usr/bin/env bash
# Mechanism checks for LAQR-E and the duplicate filters: each part does what it is designed to do.
# Small runs (100 nodes, 10 rounds).
# Usage: ./check_mechanisms.sh [ns3_dir]
set -uo pipefail
NS3=${1:-/home/user/ns-3}
export LD_LIBRARY_PATH=$NS3/build/lib DYLD_LIBRARY_PATH=$NS3/build/lib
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
# duplicate filters (Sec. VI, space-time anypath): off by default, active when enabled, and effective
R3="${ER/--retx=1/--retx=3} --retxSuppress=1"
U=$($BIN $C $R3 2>&1)
ok "gating and progress memory stay off by default (gatedOut=$(val "$U" gatedOut))" '[ "$(val "$U" gatedOut)" = 0 ] && [ "$(val "$U" gateReleased)" = 0 ]'
ok "hidden share of better-ranked candidates is a probability (hiddenShare=$(val "$U" hiddenShare))" 'python3 -c "import sys; h=float(\"$(val "$U" hiddenShare)\"); sys.exit(0 if 0 < h < 1 else 1)"'
GT=$($BIN $C $R3 --gate=3 --gateRelease=1 2>&1)
ok "gating declines copies and retries release some (gatedOut=$(val "$GT" gatedOut), released=$(val "$GT" gateReleased))" '[ "$(val "$GT" gatedOut)" -gt 0 ] && [ "$(val "$GT" gateReleased)" -gt 0 ]'
ok "gating cuts distinct forwarders ($(val "$GT" fwdNodes) < $(val "$U" fwdNodes))" '[ "$(val "$GT" fwdNodes)" -lt "$(val "$U" fwdNodes)" ]'
ok "the attempt number reaches candidates: copies are declined on the last attempt (gatedOnLast=$(val "$GT" gatedOnLast))" '[ "$(val "$GT" gatedOnLast)" -gt 0 ]'
GA=$($BIN $C $R3 --gate=3 --gateRelease=1 --gateAttempts=1 2>&1)
ok "gateAttempts=1 opens later attempts (gateOpened=$(val "$GA" gateOpened), gatedOnLast=$(val "$GA" gatedOnLast))" '[ "$(val "$GA" gateOpened)" -gt 0 ] && [ "$(val "$GA" gatedOnLast)" = 0 ]'
PM=$($BIN $C $R3 --progressMemory=1 2>&1)
ok "stale copies occur, and progress memory cuts distinct forwarders ($(val "$PM" fwdNodes) < $(val "$U" fwdNodes), candBehind=$(val "$U" candBehind))" '[ "$(val "$U" candBehind)" -gt 0 ] && [ "$(val "$PM" fwdNodes)" -lt "$(val "$U" fwdNodes)" ]'
QG=$($BIN $C --protocol=qlfr --retx=3 --ackWait=0.5 --retxSuppress=1 --gate=3 --gateRelease=1 2>&1)
ok "gating applies to QLFR too (gatedOut=$(val "$QG" gatedOut))" '[ "$(val "$QG" gatedOut)" -gt 0 ]'
# delay options (docs/34): off by default, active when enabled
FU="${ER/--retx=1/--retx=2} --retxSuppress=1 --progressMemory=1 --retxJitter=1 --notice=1 --noticeDb=126 --noticeCensor=1"
L0=$($BIN $C $FU 2>&1); line() { echo "$1" | head -1; }
ok "delay options are off by default (holdsKept=$(val "$L0" holdsKept), retryBack=$(val "$L0" retryBack))" '[ "$(val "$L0" holdsKept)" = 0 ] && [ "$(val "$L0" retryBack)" = 0 ]'
L1=$($BIN $C $FU --holdHidden=1 --holdProgress=0 --retryBusy=0 2>&1)
ok "their default values change nothing" '[ "$L0" = "$L1" ]'
HH=$($BIN $C $FU --holdHidden=0.3 2>&1)
ok "holdHidden=0.3 shortens delay ($(line "$HH" | cut -d, -f6) < $(line "$L0" | cut -d, -f6) s)" 'python3 -c "import sys; sys.exit(0 if float(\"$(line "$HH" | cut -d, -f6)\") < float(\"$(line "$L0" | cut -d, -f6)\") else 1)"'
HP=$($BIN $C $FU --holdProgress=1 2>&1)
ok "holdProgress keeps some holds (holdsKept=$(val "$HP" holdsKept))" '[ "$(val "$HP" holdsKept)" -gt 0 ]'
RB=$($BIN $C $FU --retryBusy=2 2>&1)
ok "retryBusy draws a backoff between 0 and retxJitter (mean $(val "$RB" retryBack) s)" 'python3 -c "import sys; b=float(\"$(val "$RB" retryBack)\"); sys.exit(0 if 0 < b < 1 else 1)"'
# --sharedWorld=1: two protocols with the same seed get the same start (N lines), drift (P) and packets (G); without it
# they share only the start
W=$(mktemp -d)
for w in 0 1; do
  $BIN $C --sharedWorld=$w --protocol=qlfr --trace="$W/q$w" >/dev/null 2>&1
  $BIN $C --sharedWorld=$w $ER --trace="$W/l$w" >/dev/null 2>&1
done
alike() { cmp -s <(grep "^$1," "$W/q$2") <(grep "^$1," "$W/l$2"); }
ok "same seed, two protocols: same starting positions" 'alike N 0 && alike N 1'
ok "sharedWorld=1: same drift ($(grep -c "^P," "$W/q1") positions) and same packets ($(grep -c "^G," "$W/q1"))" 'alike P 1 && alike G 1'
ok "sharedWorld=0: drift and packet times differ" '! alike P 0 && ! alike G 0'
ok "the two protocols still send differently with sharedWorld=1" '! alike T 1'
# --strictRetx: the retry count of a packet that is still on its way when a round ends (docs/34, section 10)
most() { awk -F, '$1 == "T" && $4 == 1 { n[$3 "," $5 "," $6]++ } END { for (k in n) if (n[k] > m) m = n[k]; print m + 0 }' "$1"; }
HL="${C/--nodes=100 --sources=5 --seed=11/--nodes=100 --sources=10 --seed=0} --fadingK=9 --dataJitter=3.5 --sharedWorld=1 $FU --trace=$W/r"
$BIN $HL"0" --rounds=50 >/dev/null 2>&1; $BIN $HL"1" --rounds=50 --strictRetx=1 >/dev/null 2>&1
ok "strictRetx=1: a node sends a packet at most 1 + retx = 3 times (most: $(most "$W/r1"))" '[ "$(most "$W/r1")" = 3 ]'
ok "strictRetx=0 (default, all results so far): more are possible across a round end (most: $(most "$W/r0"))" '[ "$(most "$W/r0")" -gt 3 ]'
# LAQR-E v2 (docs/35): repeated deliveries in notices, last-hop retry, ordering by expected time, learned retry deadline, answers
V0="${C/--nodes=100 --sources=5 --seed=11/--nodes=100 --sources=10 --seed=0} --fadingK=9 --dataJitter=3.5 --sharedWorld=1 --strictRetx=1 $FU --rho=0.9999"
v() { $BIN $V0 "$@" 2>&1; }
v --trace="$W/v0" >"$W/o0" & v --noticeLast=3 >"$W/o1" & v --sinkRetry=1 >"$W/o2" & v --rankTime=250 --trace="$W/v3" >"$W/o3" &
v --earlyRetry=0.6 >"$W/o4" & v --answer=2 >"$W/o5" & v --retx=3 --noticeLast=3 --sinkRetry=1 --rankTime=250 --trace="$W/v6" >"$W/o6" &
v --voidLast=0 --noticeLast=0 --sinkRetry=0 --rankTime=0 --rankInv=0 --earlyRetry=0 --answer=0 --shadowRounds=1 >"$W/o7" & wait
g() { val "$(cat "$W/o$1")" "$2"; }
ok "v2 options are off by default and their default values change nothing" 'cmp -s "$W/o0" "$W/o7" && [ "$(g 0 sinkRetries)$(g 0 earlyRetries)$(g 0 answersGone)" = 000 ]'
ok "notices that repeat deliveries cut retries of delivered packets ($(g 1 retryDead) < $(g 0 retryDead))" '[ "$(g 1 retryDead)" -lt "$(g 0 retryDead)" ]'
ok "sinkRetry=1 retries last hops without a notice (sinkRetries=$(g 2 sinkRetries))" '[ "$(g 2 sinkRetries)" -gt 0 ]'
ok "rankTime changes the order of candidates" '! cmp -s <(grep "^L," "$W/v0" | head -400) <(grep "^L," "$W/v3" | head -400)'
ok "earlyRetry decides before the last slot (earlyRetries=$(g 4 earlyRetries)); answers are sent ($(g 5 answersGone) + $(g 5 answersAhead))" '[ "$(g 4 earlyRetries)" -gt 0 ] && [ "$(g 5 answersGone)" -gt 0 ] && [ "$(g 5 answersAhead)" -gt 0 ]'
# one short run is too noisy for a count of drops: add up four runs of 50 rounds
V3="${V0/--rounds=10/--rounds=50} --retx=3 --rho=1.01 --noticeLast=3 --sinkRetry=1 --rankTime=250"
for q in 1 2 3 4; do for f in 0 1; do $BIN ${V3/--seed=0/--seed=$q} --voidLast=$f >"$W/d$f$q" 2>&1 & done; done; wait
sum() { local t=0 q; for q in 1 2 3 4; do t=$((t + $(val "$(cat "$W/d$1$q")" "$2"))); done; echo $t; }
ok "voidLast=1 puts dead ends last (deadEndLast=$(sum 1 deadEndLast)) and cuts dead-end drops ($(sum 1 voidDrops) < $(sum 0 voidDrops), four runs)" '[ "$(sum 0 deadEndLast)" = 0 ] && [ "$(sum 1 deadEndLast)" -gt 0 ] && [ "$(sum 1 voidDrops)" -lt "$(sum 0 voidDrops)" ]'
ok "v2: a node sends a packet at most 1 + 3 times (most: $(most "$W/v6"))" '[ "$(most "$W/v6")" = 4 ]'
ok "the ordering rule is the best of all orders (brute force)" 'python3 "$(dirname "$0")/../scripts/check_order_rule.py" >/dev/null'
# node types (docs/36): off by default; buoys and floor sensors never move; vehicles keep their speed; cables limit the swing
D0="${C/--rounds=10/--rounds=15} --sharedWorld=1 --protocol=qlfr"
$BIN $D0 --trace="$W/n0" >"$W/no0" 2>&1 & $BIN $D0 --deploy=0 --current=1 --nMobile=3 --floatShare=1 --qTime=0 --trace="$W/n1" >"$W/no1" 2>&1 &
$BIN $D0 --deploy=1 --current=0 --trace="$W/n2" >"$W/no2" 2>&1 & $BIN $D0 --deploy=1 --current=0.3 --trace="$W/n3" >"$W/no3" 2>&1 &
$BIN $D0 --deploy=1 --nMobile=3 --mobileSpeed=2 --floatShare=1 --trace="$W/n4" >"$W/no4" 2>&1 &
$BIN $D0 $ER --deploy=1 --nMobile=3 --mobileSpeed=2 --floatShare=1 --trace="$W/n5" >"$W/no5" 2>&1 & wait
ok "node types are off by default and their settings then change nothing" 'cmp -s "$W/no0" "$W/no1" && cmp -s "$W/n0" "$W/n1"'
ok "no current and no vehicles: nothing moves" '[ "$(grep -c "^P," "$W/n2")" = 0 ]'
types() { python3 "$(dirname "$0")/../scripts/check_node_types.py" "$@"; }
ok "moored relays swing on their cables; buoys and floor sensors stay ($(types moored "$W/n3"))" 'types moored "$W/n3" >/dev/null'
ok "vehicles and floating relays ($(types mixed "$W/n4" 3 2 0.3))" 'types mixed "$W/n4" 3 2 0.3 >/dev/null'
ok "every protocol sees the same movement" 'cmp -s <(grep "^[NPG]," "$W/n4") <(grep "^[NPG]," "$W/n5")'
# what the Q-values do: nothing in v3 (the fixed depth rule replaces them), everything with qTime
$BIN $V3 --voidLast=1 --wLq=0 >"$W/w0" 2>&1 & $BIN $V3 --voidLast=1 --wLq=5 >"$W/w1" 2>&1 &
$BIN ${V3/--rankTime=250/} --wLq=0 >"$W/w2" 2>&1 & $BIN ${V3/--rankTime=250/} --wLq=5 >"$W/w3" 2>&1 & wait
ok "with --rankTime the Q-values have no effect; without it they order the list" 'cmp -s "$W/w0" "$W/w1" && ! cmp -s "$W/w2" "$W/w3"'
# LAQR-E v4 (docs/36): Q-learning of the remaining time
NR="${V3/--rankTime=250/}"
$BIN $V3 --voidLast=0 >"$W/u0" 2>&1 & $BIN $NR --qTime=1 --qNow=1 --qGamma=0 >"$W/u1" 2>&1 & $BIN $NR --qTime=1 --qNow=1 --qGamma=0.8 >"$W/u2" 2>&1 &
$BIN $NR --qGamma=0.8 --qLink=1 --qNow=1 --qAlpha=0.1 >"$W/u3" 2>&1 & $BIN $NR >"$W/u4" 2>&1 & wait
ok "discount 0 gives exactly the fixed depth rule of v3; 0.8 does not" 'cmp -s "$W/u0" "$W/u1" && ! cmp -s "$W/u0" "$W/u2"'
ok "the settings of the Q-learning do nothing while it is off" 'cmp -s "$W/u3" "$W/u4"'
for q in 1 2 3 4; do for f in 0 0.8; do $BIN ${NR/--seed=0/--seed=$q} --qTime=1 --qNow=1 --qLink=1 --qGamma=$f >"$W/dg$f$q" 2>&1 & done; done; wait
ok "learned values steer around dead ends: fewer dead-end drops ($(sum g0.8 voidDrops) < $(sum g0 voidDrops), four runs)" '[ "$(sum g0.8 voidDrops)" -lt "$(sum g0 voidDrops)" ]'
# LAQR-E v5 (docs/38): open retries, gate, repeated buoy notices, packets named as delivered
V5="$NR --qTime=1 --qNow=1 --qGamma=1 --ackMode=0 --ageModel=0"
O5="--openRetry=2 --openEmpty=1 --openHeard=1 --thin=10 --gate=4 --gateRelease=1 --gateAttempts=1 --goneIds=2 --listMax=6 --answer=1 --sinkAgain=0.5 --ackWait=0.3 --retxJitter=0.5"
$BIN $V5 --trace="$W/z0" >"$W/y0" 2>&1 & $BIN $V5 $O5 --trace="$W/z1" >"$W/y1" 2>&1 & $BIN $V5 $O5 --openHeard=0 --trace="$W/z2" >"$W/y2" 2>&1 &
$BIN $V5 --openHeard=1 --openEmpty=1 --thin=0 --thinOpen=1 --openSpan=0.2 --goneAge=5 >"$W/y3" 2>&1 & $BIN $V5 $O5 --goneIds=0 >"$W/y4" 2>&1 & wait
opened() { python3 "$(dirname "$0")/../scripts/check_open_retries.py" "$@"; }
ok "v5 options are off by default and their settings then change nothing" 'cmp -s "$W/y0" "$W/y3" && opened "$W/z0" --none >/dev/null'
ok "unlisted nodes step in only on copies from deeper nodes with one sender heard; buoys repeat a notice after 0.5 s at the earliest ($(opened "$W/z1"))" 'opened "$W/z1" >/dev/null'
ok "the trace check notices when the one-sender rule is off" '! opened "$W/z2" >/dev/null && opened "$W/z2" --several >/dev/null'
ok "data packets that name delivered packets cut retries of delivered packets ($(val "$(cat "$W/y1")" retryDead) < $(val "$(cat "$W/y4")" retryDead))" '[ "$(val "$(cat "$W/y1")" retryDead)" -lt "$(val "$(cat "$W/y4")" retryDead)" ]'
# LAQR-E v6 (docs/39): a node that stepped in on an open copy retries at most --stepRetx times
$BIN $V5 $O5 --stepRetx=1 --trace="$W/z3" >"$W/y5" 2>&1 & $BIN $V5 $O5 --stepRetx=-1 --calm=0 --loadBack=0 --expBack=0 --calmAll=1 --calmWait=2 >"$W/y6" 2>&1 &
$BIN $V5 --stepRetx=0 >"$W/y7" 2>&1 & wait
ok "a node that stepped in retries at most once with --stepRetx=1 ($(opened "$W/z3" --stepRetx=1)), more often without it" 'opened "$W/z3" --stepRetx=1 >/dev/null && ! opened "$W/z1" --stepRetx=1 >/dev/null'
ok "v6 options are off by default, and --stepRetx does nothing without open copies" 'cmp -s "$W/y1" "$W/y6" && cmp -s "$W/y0" "$W/y7"'
# the level of the buoys' notices in the base paper's setting (docs/41)
PS="--nodes=100 --sources=5 --rounds=10 --seed=0 --rangeCut=150 --fadingK=0 --txPowerDb=123 --k=0.05"; N6="${V5/$D0/} --protocol=laqr --rho=1.01 --notice=1 --retx=3"
far() { python3 "$(dirname "$0")/../scripts/check_notice_range.py" "$@"; }
$BIN $PS $N6 --noticeDb=135 --trace="$W/r0" >"$W/s0" 2>&1 & $BIN $PS $N6 --noticeDb=135 --noticeFar=1 --trace="$W/r1" >"$W/s1" 2>&1 &
$BIN $PS --protocol=qlfr >"$W/s2" 2>&1 & $BIN $PS --protocol=qlfr --noticeDb=135 --noticeFar=1 >"$W/s3" 2>&1 & wait
ok "with --noticeFar=1 notices are heard beyond the sensors' range R ($(far "$W/r1")), without it never ($(far "$W/r0")); data never" 'far "$W/r1" --beyond >/dev/null && far "$W/r0" --within >/dev/null'
ok "--noticeFar and --noticeDb change nothing for QLFR, which has no notices" 'cmp -s <(grep -v noticeDb= "$W/s2") <(grep -v noticeDb= "$W/s3")'
rm -r "${W:?}"
echo "passed $pass, failed $fail"
[ $fail -eq 0 ]
