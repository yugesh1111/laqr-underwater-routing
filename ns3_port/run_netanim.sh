#!/usr/bin/env bash
# Two NetAnim windows side by side, QLFR (base paper) on the left and ours on the right, same clock, real time.
# NetAnim is ns-3's own animation program; it plays the .xml files that ns-3 wrote during the runs.
#
# Usage: bash ns3_port/run_netanim.sh paper [side|top] [rounds to load, default 10] [speed, default 1 = real time]
#   The base paper's test (QLFR, IEEE IoT-J 2021, Table II): 300 nodes, k = 0.05 s, v = 3 m/s, seed 510;
#   QLFR with the paper's P_th 0.95 against LAQR-E v6. The same run as gui/paper_demo.sh and the demo slide. The first time,
#   it runs that demo (about a minute) and keeps its files in gui/netanim/paper_v6. With MODE=rare in front (collisions made
#   rare, as in the paper's model) it uses gui/netanim/paper_v6_rare instead.
# Usage: bash ns3_port/run_netanim.sh [nodes: 100 200 300 400 500] [side|top] [rounds] [speed]
#   Older runs of 19 Dec 2026 (gui/run_demo_sizes.sh: seed 0, 10 sources): QLFR with P_th 0.90 against LAQR-E full, the
#   version before v4.
#   side: x and depth, sea surface at the top (netanim_prepare.py puts it in); top: x and y from above, as ns-3 writes it.
# Without arguments it asks. NETANIM=/path/to/netanim uses another build; NS3=/path/to/ns-3 another ns-3.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
ROOT=$(cd "$HERE/../.." && pwd)
APP=${NETANIM:-$ROOT/netanim/build/bin/netanim}
A=$HERE/gui/netanim
T=$HERE/gui/traces/sizes
[ -x "$APP" ] || { echo "NetAnim is not built yet: bash $HERE/gui/setup_netanim.sh"; exit 1; }
N=${1:-}
if [ -z "$N" ]; then
  read -r -p "Which run? paper = the base paper's test with v6 (Return), or 100-500 = the older runs of 19 Dec: " N
  N=${N:-paper}
fi
VIEW=${2:-side}
ROUNDS=${3:-10}
SPEED=${4:-1}
case $VIEW in side | top) ;; *) echo "View: side or top"; exit 1 ;; esac

if [ "$N" = paper ]; then
  P=$A/paper_v6; [ "${MODE:-real}" = rare ] && P=$A/paper_v6_rare   # MODE=rare: collisions made rare, kept apart from the real-modem run
  if ! [ -s "$P/READY" ]; then
    echo "First time: running the base paper's test in ns-3 to write the NetAnim files (about a minute) ..."
    rm -f "$P/READY"
    PAUSE=0 bash "$HERE/gui/paper_demo.sh" "${NS3:-$ROOT/ns-3}" "$P"
    for f in qlfr ours; do [ -s "$P/$f.xml" ] && [ -s "$P/$f.csv" ] || { echo "The run did not write $P/$f.xml"; exit 1; }; done
    echo "gui/paper_demo.sh (MODE=${MODE:-real}): QLFR with P_th 0.95, LAQR-E v6; 300 nodes, k = 0.05 s, v = 3 m/s, seed 510" >"$P/READY"
  fi
  QX=$P/qlfr.xml QC=$P/qlfr.csv QO=$P/qlfr.out OX=$P/ours.xml OC=$P/ours.csv OO=$P/ours.out
  QNAME="QLFR (base paper, P_th 0.95)" ONAME="LAQR-E v6 (ours)" WHAT="300 nodes, the base paper's test"
  SRC=5 PKTS=250
else
  for v in qlfr laqr_pm2_n; do
    [ -s "$A/n${N}_$v.xml" ] || { echo "No recorded run with $N nodes. Choose paper, or 100, 200, 300, 400 or 500."; exit 1; }
  done
  QX=$A/n${N}_qlfr.xml QC=$T/n${N}_qlfr.csv QO=$T/n${N}_qlfr.out
  OX=$A/n${N}_laqr_pm2_n.xml OC=$T/n${N}_laqr_pm2_n.csv OO=$T/n${N}_laqr_pm2_n.out
  QNAME="QLFR (base paper, P_th 0.90)" ONAME="LAQR-E full (ours, before v4)" WHAT="$N nodes, older run of 19 Dec"
  SRC=10 PKTS=500
fi

PAIR=$(mktemp -d)
pct() { head -1 "$1" | awk -F, '{printf "%.1f", 100 * $5}'; }
Q=$(pct "$QO")
O=$(pct "$OO")
python3 "$HERE/gui/netanim_prepare.py" "$QX" "$QC" "$PAIR/qlfr.xml" --view "$VIEW" --seconds $((ROUNDS * 20)) >"$PAIR/qlfr.txt" &
python3 "$HERE/gui/netanim_prepare.py" "$OX" "$OC" "$PAIR/ours.xml" --view "$VIEW" --seconds $((ROUNDS * 20)) >"$PAIR/ours.txt" &
wait
"$APP" "$PAIR/qlfr.xml" "$QNAME, $WHAT: $Q% delivered in the whole run" left "$SPEED" "$PAIR" >"$PAIR/left.log" 2>&1 &
L=$!
"$APP" "$PAIR/ours.xml" "$ONAME, $WHAT: $O% delivered in the whole run" right "$SPEED" "$PAIR" >"$PAIR/right.log" 2>&1 &
K=$!
cat <<TXT

Two NetAnim windows are opening: LEFT = $QNAME, RIGHT = $ONAME. $WHAT; the same network and packet times.

  red dots     the $SRC sources (send the data)$([ "$VIEW" = side ] && echo ", on the sea floor")
  blue dots    the 5 sinks (data must get there)$([ "$VIEW" = side ] && echo ", on the surface")
  green dots   the relay nodes, drifting; they jump once every 20 s, when a round ends
  circles and arrows   one node sends; an arrow points to every node its sound reaches
  number at the top    simulated seconds; it plays at ${SPEED}x real time

A round is 20 s: it starts with short hello messages (QLFR every round; ours every 2nd round), then the data packets climb.
What to look for after the hellos: on the RIGHT a blue sink sends too. That is our delivery notice, which tells the relays to
stop sending copies of that packet. On the LEFT the sinks never do this.

Other tabs (they fill by themselves):
  Packets   the journey of the last packet that arrived: which node passed it to which, and when; below it, the same as a table
  Stats     packets made and arrived so far, sends so far (hello, data, notice), energy left in every node; for the first $ROUNDS rounds
ns-3's own result for the whole run (50 rounds, $PKTS packets): QLFR $Q%, ours $O%.

Close both windows when you are done.
TXT
wait "$L" "$K" || true
