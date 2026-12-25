#!/usr/bin/env bash
# One run of the base paper's test, live in a terminal: 300 nodes, k = 0.05 s, v = 3 m/s, seed 510.
# The same run is a row of results/paper_tests/v6_loud/loud.csv (docs/41); writing the trace and the NetAnim file does not
# change the simulation.
# It prints every setting, runs QLFR (base paper) and LAQR-E v6 (ours) one after the other with a clock, then the results.
# Each run also writes a NetAnim file and an event log into OUT_DIR, for gui/netanim_prepare.py.
#
# MODE=rare runs the same network with collisions made rare, as in the paper's model (no MAC): each packet 100 times shorter
# on air at the same signal-to-noise ratio (100 times the band, +20 dB). Those runs are rows of
# results/paper_tests/v6_loud/loud_rare.csv, and the script prints the paper's own value (Fig. 8) next to them.
#
# Usage: [MODE=rare] bash ns3_port/gui/paper_demo.sh NS3_DIR OUT_DIR [BINARY]
set -uo pipefail
NS3=${1:?give the ns-3 directory}
OUT=${2:?give an output folder}
BIN=${3:-$NS3/build/scratch/laqr-sim/ns3.44-laqr-sim}
export LD_LIBRARY_PATH=$NS3/build/lib DYLD_LIBRARY_PATH=$NS3/build/lib
mkdir -p "$OUT"
N=300 K=0.05 V=3 SEED=510
C="--area=500 --sources=5 --nSinks=5 --rangeCut=150 --fadingK=0 --psiT=2 --psiR=0.5 --eIni=1000 --listMax=8 --rateBps=20000
 --fcHz=40000 --bwHz=20000 --txPowerDb=123 --rounds=50 --roundS=20 --dataJitter=3.5 --cutHolds=0 --retxJitter=1 --sharedWorld=1
 --strictRetx=1 --SchedulerType=ns3::PriorityQueueScheduler --nodes=$N --k=$K --speed=$V --seed=$SEED"
QLFR="--protocol=qlfr --pdrTh=0.95"   # the paper's P_th (Sec. IV-D)
# LAQR-E v6, as in batch.py (laqr_v6); the buoys' notices are 12 dB louder than the sensors and heard beyond 150 m
OURS="--protocol=laqr --rho=1.01 --qTime=1 --qNow=1 --qGamma=1 --retxSuppress=1 --progressMemory=1
 --helloEvery=2 --freshRounds=2 --notice=1 --noticeDb=126 --noticeCensor=1 --retx=3 --noticeLast=3 --sinkRetry=1
 --openRetry=2 --openEmpty=1 --thin=10 --goneIds=2 --listMax=6 --answer=1 --sinkAgain=0.5 --ackWait=0.5 --retxJitter=1 --stepRetx=1"
LOUD="--noticeDb=135 --noticeFar=1"
MODE=${MODE:-real}
HERE=$(cd "$(dirname "$0")/../.." && pwd)
if [ "$MODE" = rare ]; then
  C="$C --rateBps=2000000 --bwHz=2000000 --txPowerDb=143"   # the last value of an option wins
  LOUD="--noticeDb=155 --noticeFar=1"
  SUF=_rare CSV=loud_rare.csv
  MODEM_ROW="Modem|2 Mbit/s, 2 MHz band, +20 dB|ours: packet 100x shorter on air"
  MAC_ROW="MAC|ALOHA, collisions now rare|as the paper's model (no MAC)"
  HEAD="the base paper's test with collisions made rare, as in its own model"
else
  SUF= CSV=loud.csv
  MODEM_ROW="Modem|20 kbit/s BPSK, 40 kHz|ours (not in paper)"
  MAC_ROW="MAC|ALOHA, real collisions|ours (paper: none)"
  HEAD="the base paper's test, with its own settings and a real modem"
fi
B=$(tput bold 2>/dev/null) R=$(tput sgr0 2>/dev/null)

clear
echo "${B}ns-3.44 simulation: $HEAD${R}"
echo "Base paper: QLFR, IEEE Internet of Things Journal 2021, Table II and Sec. VIII.   Run: $N nodes, seed $SEED"
echo
printf "${B}%-34s %-32s %s${R}\n" "Setting" "Value" "From"
while IFS='|' read -r a b c; do printf "%-34s %-32s %s\n" "$a" "$b" "$c"; done <<T
Volume|500 x 500 x 500 m|paper
Sensor nodes|300 (paper: 100-500)|paper
Sources (sea floor)|5|paper
Sinks (buoys, surface, fixed)|5|paper
Node movement|random walk, 3 m/s|paper
Maximal range R|150 m|paper
Fading|Rayleigh|paper
Sound speed|1500 m/s|paper
Transmit / receive power|2 W / 0.5 W|paper
Buoys' delivery notices|12 dB louder than sensors|ours (QLFR sends none)
Holding-time step k|0.05 s|paper
Battery per node|1000 J|ours (not in paper)
Packet / hello|63 / 30 bytes|ours (not in paper)
$MODEM_ROW
Links at 50 / 100 / 150 m|98.5% / 96% / 90%|ours, fits the paper
$MAC_ROW
Traffic|1 packet per source per round|ours (not in paper)
Rounds|50 x 20 s = 1000 s of sea time|ours (not in paper)
T
echo
sleep ${PAUSE:-9}

run() { # name args file
  local t0 now
  echo "${B}Running $1${R} ..."
  t0=$(python3 -c 'import time; print(time.time())')
  "$BIN" $C $2 --trace="$OUT/$3.csv" --anim="$OUT/$3.xml" >"$OUT/$3.out" 2>"$OUT/$3.err" &
  local pid=$!
  while kill -0 "$pid" 2>/dev/null; do
    now=$(python3 -c "import time; print(f'{time.time() - $t0:.1f}')")
    printf "\r  simulating 1000 s of sea time ... %s s of computer time so far" "$now"
    sleep 0.3
  done
  wait "$pid"
  now=$(python3 -c "import time; print(f'{time.time() - $t0:.1f}')")
  printf "\r  done: 1000 s of sea time simulated in %s s of computer time            \n" "$now"
  echo "$now" >"$OUT/$3.wall"
}
run "QLFR (base paper)" "$QLFR" qlfr$SUF
run "LAQR-E v6 (ours)" "$OURS $LOUD" ours$SUF
echo
row() { # file -> delivered generated pdr delay energy lifetime tx
  python3 - "$OUT/$1" <<'P'
import re, sys
o = open(sys.argv[1] + ".out").readline().split(",")
e = open(sys.argv[1] + ".err").read()
gen = int(re.search(r"\bgen=(\d+)", e).group(1))
pdr, delay, energy, life, tx = float(o[4]), float(o[5]), float(o[6]), float(o[7]), float(o[8])
wall = float(open(sys.argv[1] + ".wall").read())
print(f"{round(pdr * gen)}/{gen}|{100 * pdr:.1f}%|{round(pdr * gen) * 63 * 8 / 1000:.1f} bit/s|{delay:.2f} s|{energy / 1000:.1f} kJ|{life / 3600:.1f} h|{tx:.1f}|{wall:.1f} s")
P
}
printf "${B}%-20s %-10s %-9s %-12s %-9s %-11s %-10s %-11s %s${R}\n" "Protocol" "Arrived" "Delivery" "Throughput" "Delay" "Energy" "Lifetime" "Sends/pkt" "Computer time"
for p in "QLFR (base paper)|qlfr$SUF" "LAQR-E v6 (ours)|ours$SUF"; do
  IFS='|' read -r name f <<<"$p"
  IFS='|' read -r a b c d e g h i <<<"$(row "$f")"
  printf "%-20s %-10s %-9s %-12s %-9s %-11s %-10s %-11s %s\n" "$name" "$a" "$b" "$c" "$d" "$e" "$g" "$h" "$i"
done
echo
echo "Throughput = delivered packets x 63 bytes / 1000 s.  Energy = all sensors together.  Lifetime = until the first battery is empty."
echo "Delay = mean time from source to sink of the delivered packets."
if [ "$MODE" = rare ]; then
  python3 - "$HERE" <<'P'
import csv, statistics, sys
sys.path.insert(0, sys.argv[1] + "/qlfr_repro")
from paper_digitized import FIG8_PDR
rows = [r for r in csv.DictReader(open(sys.argv[1] + "/ns3_port/results/paper_tests/v6_loud/loud_rare.csv"))
        if r["nodes"] == "300" and r["k_s"] == "0.05" and r["speed_mps"] == "3" and r["protocol"] == "QLFR (base paper)"]
m = statistics.mean(float(r["pdr"]) for r in rows)
print(f"\nThe paper's Fig. 8 at 300 nodes (MATLAB, no MAC): QLFR {100 * FIG8_PDR['qlfr'][4]:.1f}%."
      f"  Our QLFR, collisions rare, mean of our {len(rows)} runs at 300 nodes: {100 * m:.1f}%.")
P
fi
echo
echo "${B}Where these numbers come from${R}: ns-3's own output line for each run (protocol,nodes,seed,speed,pdr,delay,energy,lifetime,tx/pkt,...)"
for f in qlfr$SUF ours$SUF; do echo "  $(head -1 "$OUT/$f.out" | cut -d, -f1-9)"; done
echo "The same runs, seed $SEED and $N nodes, are rows of ns3_port/results/paper_tests/v6_loud/$CSV."
