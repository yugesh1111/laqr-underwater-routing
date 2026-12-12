#!/usr/bin/env bash
# Real captures for the demo video: fresh clone of the public repository, build from scratch, regression test,
# one simulation. Each transcript starts with the command line, then its output and the elapsed time.
D=/home/user/demo_fresh; T=$D/transcripts
cap() { local f=$1; shift; echo "\$ $*" > $T/$f; local s=$(date +%s); ( eval "$@" ) >> $T/$f 2>&1; echo "rc=$? elapsed=$(( $(date +%s) - s ))s" >> $T/$f; }
cd $D
cap 01_clone.txt "git clone https://github.com/yugesh1111/laqr-underwater-routing"
cd $D/laqr-underwater-routing
cap 02_ls.txt "ls"
cap 03_log.txt "git log -3 --format='%h %an  %s'"
cap 04_build.txt "nice -n 10 bash ns3_port/build_ns3.sh $D/ns-3"
cap 05_regression.txt "nice -n 10 bash ns3_port/regression_test.sh $D/ns-3"
B=$D/ns-3/build/scratch/laqr-sim/ns3.44-laqr-sim
C="--rounds=50 --rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=114 --k=0.15 --roundS=20 --cutHolds=0 --retxJitter=1 --fadingK=9 --nodes=300 --sources=10 --speed=3 --seed=0 --dataJitter=3.5"
E="--protocol=laqr --ackMode=3 --ackWait=0.5 --ageModel=1 --helloEvery=2 --freshRounds=2 --rho=0.95 --retx=1"
cap 06_run_qlfr.txt "LD_LIBRARY_PATH=$D/ns-3/build/lib $B $C --protocol=qlfr --pdrTh=0.90"
cap 07_run_laqr_e.txt "LD_LIBRARY_PATH=$D/ns-3/build/lib $B $C $E"
cap 08_run_laqr_e_n.txt "LD_LIBRARY_PATH=$D/ns-3/build/lib $B $C $E --notice=1 --noticeDb=126 --noticeCensor=1"
echo done > $D/capture.done
