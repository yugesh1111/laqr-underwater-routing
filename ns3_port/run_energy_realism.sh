#!/usr/bin/env bash
# Realistic modem energy and packet size (reviewer item 4). Sensitivity study: does the ranking hold with real modem
# power figures and a fixed payload? Power from the EvoLogics S2CM-HS product information (Dec 2016, p.1): stand-by
# 0.5 mW, receive 0.8 W (RS-232), transmit 3.5 W at 200 m range (our hops are <= 150 m). The datasheet gives no listen
# figure, so idle is bracketed: awake (idle = receive power, 0.8 W) or stand-by between packets (0.5 mW).
# Profiles (all with a fixed 64-byte payload plus the routing header, instead of the 63-byte total):
#   p_payload  QLFR's power model (2 W / 0.5 W / idle 0), 1000 J: isolates the payload change
#   p_awake    3.5 W / 0.8 W / idle 0.8 W, 10 kJ battery (so no node empties within the run)
#   p_standby  3.5 W / 0.8 W / idle 0.5 mW, 10 kJ battery
# The paper-power, 63-byte reference rows for the same seeds and scenarios are in results/ns3_ablation_final.csv
# (c0_qlfr, qlfr_r, l_lists = QLFR-SR, c6_jitter = LAQR-E, c7_suppress).
# K = 9, seeds 0-9, the 16 scenario rows. Writes results/ns3_energy_realism.csv. Usage: ./run_energy_realism.sh [ns3_dir] [jobs]
set -euo pipefail
NS3=${1:-/home/user/ns-3}; JOBS=${2:-4}
R=$(cd "$(dirname "$0")" && pwd)/results
export LD_LIBRARY_PATH=$NS3/build/lib DYLD_LIBRARY_PATH=$NS3/build/lib
BIN=${LAQR_BIN:-$NS3/build/scratch/laqr-sim/ns3.44-laqr-sim}
COMMON="--rounds=50 --rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=114 --k=0.15 --roundS=20 --cutHolds=0 --fadingK=9"
Q="--protocol=qlfr --pdrTh=0.90"
L="--protocol=laqr --rho=0.95 --ackWait=0.5"
E="$L --ackMode=3 --helloEvery=2 --freshRounds=2 --ageModel=1 --retx=1 --retxJitter=1"
declare -a P=(
  "p_payload   --payloadBytes=64"
  "p_awake     --payloadBytes=64 --psiT=3.5 --psiR=0.8 --psiIdle=0.8 --eIni=10000"
  "p_standby   --payloadBytes=64 --psiT=3.5 --psiR=0.8 --psiIdle=0.0005 --eIni=10000"
)
declare -a V=(
  "qlfr        $Q --helloEvery=1 --freshRounds=1"
  "qlfr_r      $Q --ackWait=0.5 --helloEvery=1 --freshRounds=1 --retx=1 --retxJitter=1"
  "qlfr_h2r    $Q --ackWait=0.5 --helloEvery=2 --freshRounds=2 --retx=1 --retxJitter=1"
  "laqr_e      $E"
  "laqr_e_s    $E --retxSuppress=2 --suppressWait=0.5"
)
run() { local pr=$1 x=$2 sc=$3 v=$4 n=$5 src=$6 sp=$7 s=$8 j=$9; shift 9
  local out m; out=$($BIN $COMMON --nodes=$n --sources=$src --speed=$sp --seed=$s --dataJitter=$j "$@" 2>&1)
  m=$(echo "$out" | grep -m1 '^metrics' | sed 's/^metrics //; s/[a-zA-Z0-9]*=//g; s/ /,/g')
  echo "$pr,$x,$sc,$v,$src,$(echo "$out" | head -1),${m:-,,,,,}"; }
export -f run; export BIN COMMON
OUT=$R/ns3_energy_realism.csv
if [ "${RESUME:-0}" = 1 ] && [ -s "$OUT" ]; then
  DONE=$(awk -F, 'NR>1 && NF==22 && $10!="" {print $1","$2","$3","$4","$5","$7","$8","$9}' "$OUT")
else
  DONE=""; echo "profile,experiment,scenario,variant,sources,protocol,nodes,seed,speed,pdr,delay,energy_used,lifetime,tx_per_pkt,helloTx,sendFails,delayP50,delayP90,delayP99,lifeP10,lifeP50,energyJain" > "$OUT"
fi
skip_done() { if [ -z "$DONE" ]; then cat; else
  DONE="$DONE" awk 'BEGIN{n=split(ENVIRON["DONE"],a,"\n"); for(i=1;i<=n;i++) d[a[i]]=1}
    { if (!(($1","$2","$3","$4","$6","$5","$8","$7) in d)) print }'; fi; }
{
for s in $(seq 0 9); do
 for pp in "${P[@]}"; do p=${pp%% *}; pa=$(echo "${pp#* }" | sed 's/^ *//')
  for vv in "${V[@]}"; do
    v=${vv%% *}; a="$(echo "${vv#* }" | sed 's/^ *//') $pa"
    for src in 1 2 5 10; do echo "$p load desync $v 300 $src 3 $s 3.5 $a"; done
    for sp in 1 5; do echo "$p speed desync $v 300 5 $sp $s 3.5 $a"; done
    for n in 100 200 300 400 500; do echo "$p density desync $v $n 5 3 $s 3.5 $a"; echo "$p density sync $v $n 5 3 $s 0.5 $a"; done
  done
 done
done
} | skip_done | xargs -r -P "$JOBS" -L 1 bash -c 'run "$@"' _ >> "$OUT"
echo "wrote $OUT"
