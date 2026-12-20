#!/usr/bin/env bash
# Two NetAnim windows side by side: QLFR (base paper) on the left, LAQR-E full (ours) on the right, same clock, real time.
# NetAnim is ns-3's own animation program; it plays the .xml files that ns-3 wrote during the recorded runs
# (gui/run_demo_sizes.sh: 100 to 500 nodes, seed 0, 50 rounds, same starting positions, drift and packet times for both).
#
# Usage: bash ns3_port/run_netanim.sh [nodes: 100 200 300 400 500] [side|top] [rounds to load, default 10] [speed, default 1 = real time]
#   side: x and depth, sea surface at the top (netanim_prepare.py puts it in); top: x and y from above, as ns-3 writes it.
# Without arguments it asks. NETANIM=/path/to/netanim uses another build.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
APP=${NETANIM:-$(cd "$HERE/../.." && pwd)/netanim/build/bin/netanim}
A=$HERE/gui/netanim
T=$HERE/gui/traces/sizes
[ -x "$APP" ] || { echo "NetAnim is not built yet: bash $HERE/gui/setup_netanim.sh"; exit 1; }
N=${1:-}
if [ -z "$N" ]; then
  read -r -p "How many nodes? (100, 200, 300, 400 or 500; Return = 100): " N
  N=${N:-100}
fi
VIEW=${2:-side}
ROUNDS=${3:-10}
SPEED=${4:-1}
case $VIEW in side | top) ;; *) echo "View: side or top"; exit 1 ;; esac
for v in qlfr laqr_pm2_n; do
  [ -s "$A/n${N}_$v.xml" ] || { echo "No recorded run with $N nodes. Choose 100, 200, 300, 400 or 500."; exit 1; }
done
PAIR=$(mktemp -d)
pct() { head -1 "$T/n${N}_$1.out" | awk -F, '{printf "%.1f", 100 * $5}'; }
Q=$(pct qlfr)
O=$(pct laqr_pm2_n)
for v in qlfr laqr_pm2_n; do
  python3 "$HERE/gui/netanim_prepare.py" "$A/n${N}_$v.xml" "$T/n${N}_$v.csv" "$PAIR/$v.xml" --view "$VIEW" --seconds $((ROUNDS * 20)) >"$PAIR/$v.txt" &
done
wait
"$APP" "$PAIR/qlfr.xml" "QLFR (base paper), $N nodes: $Q% delivered in the whole run" left "$SPEED" "$PAIR" >"$PAIR/left.log" 2>&1 &
L=$!
"$APP" "$PAIR/laqr_pm2_n.xml" "LAQR-E full (ours), $N nodes: $O% delivered in the whole run" right "$SPEED" "$PAIR" >"$PAIR/right.log" 2>&1 &
K=$!
cat <<TXT

Two NetAnim windows are opening: LEFT = QLFR (base paper), RIGHT = LAQR-E full (ours). $N nodes, the same network.

  red dots     the 10 sources (send the data)$([ "$VIEW" = side ] && echo ", on the sea floor")
  blue dots    the 5 sinks (data must get there)$([ "$VIEW" = side ] && echo ", on the surface")
  green dots   the relay nodes, drifting; they jump once every 20 s, when a round ends
  circles and arrows   one node sends; an arrow points to every node its sound reaches
  number at the top    simulated seconds; it plays at ${SPEED}x real time

In each 20 s round, the first 6 s are short hello messages; then the data packets climb to the sinks.
What to look for after the hellos: on the RIGHT a blue sink sends too. That is our "arrived" notice, which tells the relays to
stop sending copies of that packet. On the LEFT the sinks never do this.

Other tabs (they fill by themselves):
  Packets   the journey of the last packet that arrived: which node passed it to which, and when; below it, the same as a table
  Stats     packets made and arrived so far, sends so far (hello, data, notice), energy left in every node; for the first $ROUNDS rounds
ns-3's own result for the whole run (50 rounds, 500 packets): QLFR $Q%, ours $O%.

Close both windows when you are done.
TXT
wait "$L" "$K" || true
rm -rf "${PAIR:?}"
