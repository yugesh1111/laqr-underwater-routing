#!/usr/bin/env bash
# Double-click (macOS) or run in a terminal: opens the ns-3 GUI in your browser.
# On the page: choose 100-500 nodes and the protocols, press "Start ns-3", and watch ns-3 run live.
# Keep this window open while you use the page; closing it (or Ctrl+C) stops ns-3.
cd "$(dirname "$0")" || exit 1
REPO=$(cd ../.. && pwd)
NS3=${NS3_DIR:-$(cd "$REPO/.." && pwd)/ns-3}
echo "Starting the ns-3 GUI (simulator in $NS3) ..."
python3 "$REPO/ns3_port/gui/live.py" --ns3 "$NS3" "$@"
status=$?
if [ "$status" -ne 0 ]; then
  echo
  echo "The GUI stopped with an error (see above). Press Return to close this window."
  read -r _
fi
