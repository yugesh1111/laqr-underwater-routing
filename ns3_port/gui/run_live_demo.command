#!/usr/bin/env bash
# Double-click on macOS (or run in a terminal) to watch ns-3 simulate QLFR and LAQR-E + delivery notices LIVE
# in the browser. Asks for the number of sensor nodes (100-500). Stop with Ctrl+C or by closing the window.
cd "$(dirname "$0")" || exit 1
REPO=$(cd ../.. && pwd)
NS3=${NS3_DIR:-$(cd "$REPO/.." && pwd)/ns-3}
read -r -p "Number of sensor nodes (100, 200, 300, 400 or 500) [100]: " N
N=${N:-100}
read -r -p "Rounds of 20 s to simulate [3]: " R
R=${R:-3}
exec python3 "$REPO/ns3_port/gui/live.py" --ns3 "$NS3" --nodes "$N" --rounds "$R" --sources 10 --fadingK 9 --protocols qlfr laqr_e_n
