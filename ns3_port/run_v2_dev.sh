#!/usr/bin/env bash
# Development screens behind LAQR-E v2 (docs/35), seeds 101-112 only. Their rows are kept in results/ns3_v2_dev.csv.
# Rule for the choice: highest mean delivery over the four settings; among versions within one standard error, the shortest
# delay; no more delay or energy than the version it replaces (laqr_full_long). Screens 4 and 7 came after the choice of v2.
# Screens 8-14 led to v3, after v2 lost packets in light traffic on seeds 310-319.
# Usage: bash ns3_port/run_v2_dev.sh /path/to/ns-3 [jobs]   -> results/ns3_v2_dev_<screen>.csv
set -euo pipefail
NS3=${1:?give the ns-3 directory}; J=${2:-6}
H=$(cd "$(dirname "$0")" && pwd)
L='{FULL} --rho=0.9999'; Q='--protocol=qlfr --pdrTh=1.01 {ADDONS}'
run() { local n=$1; shift; "${PYTHON:-python3}" "$H/batch.py" --ns3 "$NS3" --jobs "$J" --out "$H/results/ns3_v2_dev_$n.csv" "$@"; }
# 1 first ideas
run a --set dev --seeds 101-103 --variants laqr_full_long,qlfr_all_max --add "early.3=$L --earlyRetry=0.3" --add "early.6=$L --earlyRetry=0.6" \
  --add "inv.33=$L --rankInv=0.33" --add "inv.67=$L --rankInv=0.67" --add "time200=$L --rankTime=200" --add "sink=$L --sinkRetry=1" --add "busy3=$L --retryBusy=3"
# 2 notices that repeat deliveries, answers
run b --set dev --seeds 101-103 --variants laqr_full_long --add "ans1=$L --answer=1" --add "ans2=$L --answer=2" --add "last3=$L --noticeLast=3" \
  --add "last3_ans2=$L --noticeLast=3 --answer=2" --add "last3_ans2_sink=$L --noticeLast=3 --answer=2 --sinkRetry=1" --add "rep1=$L --noticeRepeat=1" \
  --add "last6=$L --noticeLast=6" --add "last10=$L --noticeLast=10" --add "last6_allsinks=$L --noticeLast=6 --notice=2" --add "last6_sink=$L --noticeLast=6 --sinkRetry=1" \
  --add "last6_time200=$L --noticeLast=6 --rankTime=200" --add "last6_time400=$L --noticeLast=6 --rankTime=400" --add "last6_retx3=$L --noticeLast=6 --retx=3" \
  --add "qlfr_last6=$Q --noticeLast=6"
# 3 combinations
A="$L --noticeLast=3 --sinkRetry=1"; B="$Q --noticeLast=3 --sinkRetry=1"
run c --set dev --variants laqr_full_long --add "A_l3s=$A" --add "B_t400=$A --rankTime=400" --add "C_t250=$A --rankTime=250" --add "D_t400r3=$A --rankTime=400 --retx=3" \
  --add "E_q=$B" --add "F_q_r3=$B --retx=3" --add "G_t400_j.5=$A --rankTime=400 --retxJitter=0.5" --add "H_t400_busy=$A --rankTime=400 --retryBusy=3" \
  --add "I_t250r3=$A --rankTime=250 --retx=3" --add "J_t250r3_L6=$A --rankTime=250 --retx=3 --listMax=6" --add "K_t250r3_L5=$A --rankTime=250 --retx=3 --listMax=5" \
  --add "M_t150r3_L5=$A --rankTime=150 --retx=3 --listMax=5" --add "N_q_r3_L6=$B --retx=3 --listMax=6" --add "O_q_r3_L5=$B --retx=3 --listMax=5"
# 4 confirmation on seeds 106-110
N='{LEARN} --ackMode=0 --ageModel=0 {MEMORY} {SPARSE} {NOTICE} --noticeLast=3 --sinkRetry=1'
run d --set dev2 --variants laqr_full_long --add "new=$A --rankTime=250 --retx=3" --add "new_r4=$A --rankTime=250 --retx=4" --add "qlfr_same=$B --retx=3" \
  --add "nolearn=$N --rho=0.9999 --rankTime=250 --retx=3"
# 5 links that stay good or bad for many rounds
run s --set devshadow --seeds 101-103 --add "ours=$A" --add "ours_t400=$A --rankTime=400" --add "ours_t150=$A --rankTime=150" --add "q_same=$B" \
  --add "beacon_t400=$N --retx=2 --rho=0.9999 --rankTime=400"
# 6 short lists; the control without learning stopped its lists early (rho 0.9999 with optimistic beacon estimates)
run l --set devlist --seeds 101-102 --add "ours=$A" --add "ours_t400=$A --rankTime=400" --add "ours_t150=$A --rankTime=150" --add "q_same=$B" \
  --add "beacon_t150=$N --retx=2 --rho=0.9999 --rankTime=150"
# 7 the same with full lists for every version (rho above 1)
F='{FULL} --noticeLast=3 --sinkRetry=1 --retx=3 --rho=1.01'
run l2 --set devlist --seeds 101-104 --add "learn_t250=$F --rankTime=250" --add "learn_t150=$F --rankTime=150" --add "learn_Qrank=$F" --add "q_same=$B --retx=3" \
  --add "beacon_t250=$N --retx=3 --rho=1.01 --rankTime=250"
# 8, 9, 12 light traffic: v2's weakness and its corrections
W='{FULL} {V2}'
run e --set devlight --seeds 101-112 --variants laqr_full_long,laqr_v2,qlfr_v2 --add "v2_no_time_order=$W --rho=0.9999"
run f --set devlight --seeds 101-112 --variants laqr_v2 --add "full_t250=$W --rho=1.01 --rankTime=250" --add "inv.67=$W --rho=0.9999 --rankInv=0.67" \
  --add "full_inv.67=$W --rho=1.01 --rankInv=0.67" --add "full_Q=$W --rho=1.01"
run i --set devlight --seeds 101-112 --add "void_t250=$W --rho=0.9999 --rankTime=250 --voidLast=1" --add "void_full=$W --rho=1.01 --rankTime=250 --voidLast=1"
# 10, 11, 13, 14 the corrections with short lists and with heavy traffic (void_full = laqr_v3)
run g --set devlist --seeds 101-102 --add "full_inv.67=$W --rho=1.01 --rankInv=0.67" --add "full_inv2=$W --rho=1.01 --rankInv=2"
run h --set dev --seeds 101-104 --add "full_inv.67=$W --rho=1.01 --rankInv=0.67" --add "full_inv2=$W --rho=1.01 --rankInv=2" --add "full_t250=$W --rho=1.01 --rankTime=250"
run j --set dev --seeds 101-104 --add "void_t250=$W --rho=0.9999 --rankTime=250 --voidLast=1" --add "void_full=$W --rho=1.01 --rankTime=250 --voidLast=1"
run k --set devlist --seeds 101-104 --variants laqr_v3
