#!/usr/bin/env bash
# See ns-3 run in a plain terminal: no browser, no page. Each line comes from the simulator as it happens.
#   bash ns3_port/run_terminal.sh                 live, 300 nodes: QLFR and LAQR-E v6 in two panes (1 s simulated = 1 s real)
#   bash ns3_port/run_terminal.sh live 100 5      live, 100 nodes, 5 rounds of 20 s
#   bash ns3_port/run_terminal.sh raw qlfr 100    ns-3's event codes exactly as printed, nothing added (or: raw ours 100)
#   bash ns3_port/run_terminal.sh menu            asks which of these to run (the Desktop shortcut opens this)
#   bash ns3_port/run_terminal.sh sizes           100-500 nodes, both protocols, 50 rounds: ns-3's own result lines
# NS3_DIR=/path/to/ns-3 if ns-3 is not next to the repository. Same settings as gui/run_demo_scale.sh (seed 0).
set -uo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
NS3=${NS3_DIR:-$HERE/../../ns-3}
BIN=$NS3/build/scratch/laqr-sim/ns3.44-laqr-sim
export DYLD_LIBRARY_PATH=$NS3/build/lib LD_LIBRARY_PATH=$NS3/build/lib
[ -x "$BIN" ] || { echo "ns-3 program not found: $BIN" >&2; exit 1; }
C="--rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=114 --k=0.15 --roundS=20 --cutHolds=0 --retxJitter=1 --fadingK=9 --sources=10 --speed=3 --dataJitter=3.5 --sharedWorld=1 --seed=0"
args() {
  case $1 in
  qlfr) echo "--protocol=qlfr --pdrTh=0.95" ;;   # the paper's P_th (Sec. IV-D)
  ours) echo "--protocol=laqr --rho=1.01 --qTime=1 --qNow=1 --qGamma=1 --retxSuppress=1 --progressMemory=1 --helloEvery=2 --freshRounds=2 --notice=1 --noticeDb=126 --noticeCensor=1 --retx=3 --noticeLast=3 --sinkRetry=1 --openRetry=2 --openEmpty=1 --thin=10 --goneIds=2 --listMax=6 --answer=1 --sinkAgain=0.5 --ackWait=0.5 --retxJitter=1 --stepRetx=1" ;;   # LAQR-E v6, as ns3_port/batch.py (laqr_v6)
  *) echo "unknown protocol: $1 (qlfr or ours)" >&2; return 1 ;;
  esac
}
name() { [ "$1" = qlfr ] && echo "QLFR (base paper)" || echo "LAQR-E v6 (ours)"; }

# ns-3's event codes in words. Skips positions, energy and single receptions; counts beacons and packets per round.
words() {
  awk -F, '
    function bar(r) {
      if (r > 0 && r > done) { done = r; printf "\033[1;%sm== ROUND %d OVER: %d of %d arrived | total %d of %d = %.0f%% | %d copies ==\033[0m\n", col, r, got[r], gen[r], G, T, T ? 100 * G / T : 0, copies; fflush() }
    }
    BEGIN { col = (side == "qlfr") ? "35" : "32" }
    /^#/ || /^[NPERLQ],/ { if ($1 == "L") { gsub(";", ", ", $6); printf "%8.2f s  node %d sends packet %d to nodes %s\n", $2, $3, $5, $6; fflush() } ; next }
    $1 ~ /^[TGDK]$/ { r = int($2 / 20) + 1; if (r > cur) { bar(cur); cur = r; printf "\033[1m-- round %d: nodes exchange beacons (hello messages) --\033[0m\n", r; fflush() } }
    $1 == "T" && $4 == 1 { copies++; next }
    $1 == "G" { T++; gen[r]++; src[$4] = $3; at[$4] = r; printf "\033[36m            source %d will create packet %d at %.2f s\033[0m\n", $3, $4, $2; fflush(); next }
    $1 == "D" && !($5 in seen) { seen[$5] = 1; if ($5 in at) got[at[$5]]++; G++; printf "\033[1;32m%8.2f s  DELIVERED: packet %d reached buoy %d after %.2f s\033[0m\n", $2, $5, $3, $6; fflush(); next }
    $1 == "K" { printf "\033[33m%8.2f s  buoy %d announces: packet %d has arrived, stop sending it\033[0m\n", $2, $3, $5; fflush(); next }
    /^(qlfr|laqr),/ { bar(cur); printf "\n\033[1mns-3 printed at the end:\033[0m\n%s\n\033[1;%sm  delivered %.1f%%   mean delay %.2f s   sensor energy %.1f J\033[0m\n", $0, col, 100 * $5, $6, $7; fflush() }
  ' side="$1"
}

one() { # one pane: protocol nodes rounds
  a=$(args "$1") || exit 1
  printf '\033[1;7m %s, %s nodes, %s rounds of 20 s, real time \033[0m\n$ ns3.44-laqr-sim --nodes=%s --rounds=%s %s ...\n\n' "$(name "$1")" "$2" "$3" "$2" "$3" "$a"
  "$BIN" $C $a --nodes="$2" --rounds="$3" --realtime=1 --trace=/dev/stdout 2>/dev/null | words "$1"
}

case ${1:-live} in
live)
  n=${2:-300}; r=${3:-3}
  command -v tmux >/dev/null || { echo "needs tmux (brew install tmux)" >&2; exit 1; }
  read -r lines cols < <(stty size </dev/tty 2>/dev/null || echo 40 80); way=-v; [ "$cols" -ge 150 ] && way=-h   # side by side if the window is wide
  s=laqr$$
  me="NS3_DIR='$NS3' bash '$HERE/run_terminal.sh'"
  end="; echo; echo 'Finished. Ctrl-b then d leaves; Return closes this pane.'; read -r _"
  unset TMUX   # its own tmux server, so your other tmux windows are not touched
  tmux -L "$s" new-session -d -s "$s" -x "$cols" -y "$lines" "$me one qlfr $n $r$end" \; \
    split-window $way "$me one ours $n $r$end" \; set -g mouse on \; set -g pane-border-status top \; \
    set -g pane-border-format " #{?#{==:#{pane_index},0},QLFR (base paper),LAQR-E v6 (ours)} - ns-3, $n nodes, real time " \; set -g status-left "" \; set -g status-right-length 120 \; \
    set -g status-right "both are running ns-3 programs | scroll: mouse wheel | leave: Ctrl-b then d" \; set -g window-status-current-format ""
  trap 'tmux -L "$s" kill-server 2>/dev/null' EXIT HUP TERM   # leaving or closing the window stops both runs
  tmux -L "$s" attach -t "$s" ;;
one) one "$2" "$3" "$4" ;;
raw)
  a=$(args "${2:-qlfr}") || exit 1
  set -x; "$BIN" $C $a --nodes="${3:-100}" --rounds="${4:-3}" --realtime=1 --trace=/dev/stdout ;;
sizes)
  echo "ns-3.44, 50 rounds, 500 packets per run, seed 0, same start, drift and packets for both. Each line is ns-3's own output:"
  echo "protocol,nodes,seed,speed,DELIVERY,delay_s,sensorEnergy_J,lifetime_s,copiesPerPacket,beacons,failedSends"
  for n in ${2:-100 200 300 400 500}; do
    t=$(mktemp -d)
    for p in qlfr ours; do "$BIN" $C $(args $p) --nodes="$n" --rounds=50 2>/dev/null | head -1 >"$t/$p" & done; wait
    q=$(cut -d, -f5 "$t/qlfr"); o=$(cut -d, -f5 "$t/ours"); echo; cat "$t/qlfr" "$t/ours"
    awk -v n="$n" -v q="$q" -v o="$o" 'BEGIN { printf "\033[1m  %d nodes:  \033[35mQLFR %.1f%%   \033[32mours %.1f%%\033[0m\n", n, 100 * q, 100 * o }'
    rm -r "${t:?}"
  done ;;
menu)
  printf '\033[8;45;175t'; sleep 0.5   # ask the window to be wide enough for side by side
  while :; do
    printf '\n\033[1mns-3 in the terminal\033[0m\n  1  Watch it live: QLFR and ours side by side (real time, 3 rounds = 1 minute)\n  2  Compare 100, 200, 300, 400 and 500 nodes (ns-3 result lines)\n  3  Raw ns-3 events, exactly as printed\n  q  Quit\n'
    read -r -p "Choose 1, 2, 3 or q: " k || exit 0
    case $k in
    1) read -r -p "How many nodes? (100 to 500, Return = 300): " n; "$HERE/run_terminal.sh" live "${n:-300}" 3 ;;
    2) "$HERE/run_terminal.sh" sizes ;;
    3) read -r -p "qlfr or ours? (Return = ours): " p; "$HERE/run_terminal.sh" raw "${p:-ours}" 100 1 ;;
    q) exit 0 ;;
    esac
  done ;;
*) sed -n '2,8p' "$0" ;;
esac
