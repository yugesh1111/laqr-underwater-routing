#!/usr/bin/env python3
"""Run a set of laqr-sim experiments in parallel and keep every finished row, so a stopped batch continues.

Every run has the retry limit kept across rounds (--strictRetx=1) and the same start, drift and packet times for every
protocol on a seed (--sharedWorld=1). Identical runs (300 nodes, 5 sources appears in two scenarios) are simulated once.

  python3 ns3_port/batch.py --ns3 /path/to/ns-3 --set main --variants qlfr,laqr_full_long --out results/x.csv [--jobs 6]
  python3 ns3_port/batch.py --list            shows the sets and the variants
"""
import argparse
import csv
import os
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

HERE = Path(__file__).resolve().parent
COMMON = ("--rounds=50 --rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=114 --k=0.15 --roundS=20 --cutHolds=0 "
          "--retxJitter=1 --sharedWorld=1 --strictRetx=1 --SchedulerType=ns3::PriorityQueueScheduler")
SPARSE = "--helloEvery=2 --freshRounds=2"
NOTICE = "--notice=1 --noticeDb=126 --noticeCensor=1"
MEMORY = "--retxSuppress=1 --progressMemory=1"
LEARN = "--protocol=laqr --ackMode=3 --ageModel=1 --ackWait=0.5"
ADDONS = f"--ackWait=0.5 --retx=2 {MEMORY} {SPARSE} {NOTICE}"
FULL = f"{LEARN} --retx=2 {MEMORY} {SPARSE} {NOTICE}"
V2 = "--retx=3 --noticeLast=3 --sinkRetry=1"

VARIANTS = {
    "qlfr": "--protocol=qlfr --pdrTh=0.90",
    "qlfr_r": "--protocol=qlfr --pdrTh=0.90 --retx=1 --ackWait=0.5",
    "qlfr_sr": f"--protocol=qlfr --pdrTh=0.90 --retx=1 --ackWait=0.5 {SPARSE}",
    "qlfr_all_max": f"--protocol=qlfr --pdrTh=1.01 {ADDONS}",
    "lqt2or_r": "--protocol=lqt2or --retx=1",
    "laqr_e_n": f"{LEARN} --rho=0.95 --retx=1 {SPARSE} {NOTICE}",
    "laqr_pm2_n": f"{FULL} --rho=0.95",
    "laqr_full_long": f"{FULL} --rho=0.9999",
    # LAQR-E v2, frozen on 20 Dec 2026 after development seeds 101-110 (docs/35): longer lists, 3 retries, notices that repeat
    # the last 3 deliveries, a retry on the last hop when no notice comes back, candidates ordered by expected time
    "laqr_v2": f"{FULL} --rho=0.9999 {V2} --rankTime=250",
    "qlfr_v2": f"--protocol=qlfr --pdrTh=1.01 {ADDONS} {V2}",  # QLFR with every change that does not need learned links
}
# LAQR-E v3: v2 lost packets in light traffic on seeds 310-319, because depth does not show dead ends and its lists stopped
# short. v3 adds a dead-end flag to beacons and always fills the list. Chosen on development seeds 101-112, frozen on 20 Dec 2026
# before any run on seeds 320-329.
_V3 = VARIANTS["laqr_v2"].replace("--rho=0.9999", "--rho=1.01") + " --voidLast=1"
VARIANTS["laqr_v3"] = _V3


def without(*changes):
    """v3 with some options changed; every change must hit."""
    v = _V3
    for a, b in changes:
        assert a in v, a
        v = v.replace(a, b)
    return v


VARIANTS.update({  # v3 without one part (step 2)
    "v3_no_notice": without((NOTICE, ""), (" --noticeLast=3 --sinkRetry=1", "")),
    "v3_no_repeat_ids": without(("--noticeLast=3", "--noticeLast=0")),
    "v3_no_lasthop_retry": without(("--sinkRetry=1", "--sinkRetry=0")),
    "v3_no_time_order": without(("--rankTime=250", "--rankTime=0")),
    "v3_no_deadend_flag": without(("--voidLast=1", "--voidLast=0")),
    "v3_no_learning": without(("--ackMode=3 --ageModel=1", "--ackMode=0 --ageModel=0")),
    "v3_no_age_model": without(("--ageModel=1", "--ageModel=0")),  # links still learned, but not how fast they go stale
    "v3_no_memory": without(("--progressMemory=1", "--progressMemory=0")),
    "v3_no_suppression": without(("--retxSuppress=1", "--retxSuppress=0")),
    "v3_no_sparse_beacons": without((SPARSE, "--helloEvery=1 --freshRounds=1")),
    "v3_no_retry": without(("--retx=3", "--retx=0"), ("--sinkRetry=1", "--sinkRetry=0")),
    "v3_two_retries": without(("--retx=3", "--retx=2")),
    "v3_list_rho95": without(("--rho=1.01", "--rho=0.95")),
    "v3_no_jitter": _V3 + " --retxJitter=0",
})

# The fixed depth rule of v3 (--rankTime) does not use the Q-values at all. These put the Q-learning back (docs/36): "qorder" ranks
# by QLFR's Q-value, "qt1" and "qt2" learn the remaining time to a buoy, which replaces the depth rule and the dead-end flag.
_NO_RULE = without((" --rankTime=250", ""), (" --voidLast=1", ""))
VARIANTS.update({"qorder": _NO_RULE, "qt1": _NO_RULE + " --qTime=1", "qt2": _NO_RULE + " --qTime=2",
                 "qt2_no_learning": _NO_RULE.replace("--ackMode=3 --ageModel=1", "--ackMode=0 --ageModel=0") + " --qTime=2",
                 # no learning of any kind: shallowest candidate first (1 m of depth outweighs any link estimate)
                 "depth_only": without(("--ackMode=3 --ageModel=1", "--ackMode=0 --ageModel=0"), ("--rankTime=250", "--rankTime=0.01"))})

# LAQR-E v4 (docs/36): Q-learning of the remaining time with QLFR's own learning rate (0.5) and discount (0.8). It replaces v3's
# depth rule and dead-end flag. Links learned from data choose the candidates when there are more than the list holds. Chosen on
# development seeds 101-110, frozen on 20 Dec 2026 before any run on seeds 340-359.
_V4 = _NO_RULE + " --qTime=1 --qNow=1 --qGamma=0.8 --qLink=1"
VARIANTS["laqr_v4"] = _V4


def without4(*changes):
    """v4 with some options changed; every change must hit."""
    v = _V4
    for a, b in changes:
        assert a in v, a
        v = v.replace(a, b)
    return v


VARIANTS.update({  # v4 without one part
    "v4_no_notice": without4((NOTICE, ""), (" --noticeLast=3 --sinkRetry=1", "")),
    "v4_no_repeat_ids": without4(("--noticeLast=3", "--noticeLast=0")),
    "v4_no_lasthop_retry": without4(("--sinkRetry=1", "--sinkRetry=0")),
    "v4_no_retry": without4(("--retx=3", "--retx=0"), ("--sinkRetry=1", "--sinkRetry=0")),
    "v4_two_retries": without4(("--retx=3", "--retx=2")),
    "v4_no_jitter": _V4 + " --retxJitter=0",
    "v4_no_suppression": without4(("--retxSuppress=1", "--retxSuppress=0")),
    "v4_no_memory": without4(("--progressMemory=1", "--progressMemory=0")),
    "v4_no_sparse_beacons": without4((SPARSE, "--helloEvery=1 --freshRounds=1")),
    "v4_list_rho95": without4(("--rho=1.01", "--rho=0.95")),
    "v4_qlfr_q": without4((" --qTime=1 --qNow=1 --qGamma=0.8 --qLink=1", "")),  # ordered by QLFR's Q-value
    "v4_fixed_rule": without4(("--qGamma=0.8", "--qGamma=0")),  # no Q-learning: depth and beacon links
    "v4_no_discount": without4(("--qGamma=0.8", "--qGamma=1")),
    "v4_beacons_only": without4(("--ackMode=3 --ageModel=1", "--ackMode=0 --ageModel=0")),  # no links learned from data
    "v4_links_in_q": without4((" --qLink=1", " --qLink=0")),  # links learned from data also inside the Q-values
    "v4_no_age_model": without4(("--ageModel=1", "--ageModel=0")),
})

# LAQR-E v5 (docs/38), frozen on 24 Dec 2026 after development seeds 101-120 and before any run on seeds 380 and above. New: open
# retries, thin-area rule, gate on the first copy, two delivered packets named in every data packet, "delivered" answers, buoys that
# repeat a notice for late copies, shorter waits. Gone: the discount and the links learned from data, which brought nothing.
V5_PARTS = ("--openRetry=2 --openEmpty=1 --openHeard=1 --thin=10 --gate=4 --gateRelease=1 --gateAttempts=1 --goneIds=2 --listMax=6 "
            "--answer=1 --sinkAgain=0.5 --ackWait=0.3 --retxJitter=0.5")
_RECOVERY = f"{MEMORY} {SPARSE} {NOTICE} {V2} {V5_PARTS}"
_V5 = f"--protocol=laqr --rho=1.01 --qTime=1 --qNow=1 --qGamma=1 {_RECOVERY}"
VARIANTS["laqr_v5"] = _V5
VARIANTS["qlfr_v5"] = f"--protocol=qlfr --pdrTh=1.01 {_RECOVERY}"  # QLFR's own Q-learning and list order with every recovery part
# LQ-T2OR (2026) with the recovery parts of v5 that need no candidate list (--t2Recover in laqr-sim.cc)
VARIANTS["lqt2or"] = "--protocol=lqt2or"
VARIANTS["lqt2or_v5"] = (f"--protocol=lqt2or --t2Recover=1 {MEMORY} {SPARSE} {NOTICE} --retx=3 --noticeLast=3 --goneIds=2 --sinkAgain=0.5 "
                         "--retxJitter=0.5")
VARIANTS["qlfr95"] = "--protocol=qlfr --pdrTh=0.95"  # QLFR with the PDR threshold of its paper


def without5(*changes):
    """v5 with some options changed; every change must hit."""
    v = _V5
    for a, b in changes:
        assert a in v, a
        v = v.replace(a, b)
    return v


VARIANTS.update({  # v5 without one part
    "v5_no_open": without5(("--openRetry=2 --openEmpty=1 --openHeard=1 --thin=10", "--openRetry=0")),
    "v5_no_thin": without5((" --thin=10", "")),
    "v5_no_heard_rule": without5(("--openHeard=1", "--openHeard=0")),
    "v5_no_gate": without5(("--gate=4", "--gate=0")),
    "v5_no_gone_ids": without5(("--goneIds=2", "--goneIds=0")),
    "v5_no_answer": without5(("--answer=1", "--answer=0")),
    "v5_no_buoy_repeat": without5(("--sinkAgain=0.5", "--sinkAgain=0")),
    "v5_long_waits": without5(("--ackWait=0.3 --retxJitter=0.5", "--ackWait=0.5 --retxJitter=1")),
    "v5_discount": without5(("--qGamma=1", "--qGamma=0.8")),
    "v5_data_links": _V5 + " --ackMode=3 --ageModel=1 --qLink=1",  # links learned from data, as in v4
    "v5_fixed_rule": without5(("--qGamma=1", "--qGamma=0")),  # no Q-learning: depth and beacon links
    "v5_no_notice": without5((NOTICE, ""), (" --noticeLast=3 --sinkRetry=1", ""), ("--sinkAgain=0.5 ", ""), ("--goneIds=2 ", ""), ("--answer=1 ", "")),
    "v5_no_retry": without5(("--retx=3", "--retx=0"), ("--sinkRetry=1", "--sinkRetry=0")),
})

# LAQR-E v6 (docs/39), frozen on 24 Dec 2026 after development seeds 101-120 and before any run on seeds 410 and above. v5 without its
# breakdown in heavy traffic: a node that stepped in on an open copy retries at most once, and the waits are v4's again. Simpler: no
# gate and no one-sender rule.
V6_PARTS = ("--openRetry=2 --openEmpty=1 --thin=10 --goneIds=2 --listMax=6 --answer=1 --sinkAgain=0.5 --ackWait=0.5 --retxJitter=1 "
            "--stepRetx=1")
_RECOVERY6 = f"{MEMORY} {SPARSE} {NOTICE} {V2} {V6_PARTS}"
_V6 = f"--protocol=laqr --rho=1.01 --qTime=1 --qNow=1 --qGamma=1 {_RECOVERY6}"
VARIANTS["laqr_v6"] = _V6
VARIANTS["qlfr_v6"] = f"--protocol=qlfr --pdrTh=1.01 {_RECOVERY6}"  # QLFR's own Q-learning and list order with every recovery part
VARIANTS["lqt2or_v6"] = (f"--protocol=lqt2or --t2Recover=1 {MEMORY} {SPARSE} {NOTICE} --retx=3 --noticeLast=3 --goneIds=2 --sinkAgain=0.5 "
                         "--ackWait=0.5 --retxJitter=1")


def without6(*changes):
    """v6 with some options changed; every change must hit."""
    v = _V6
    for a, b in changes:
        assert a in v, a
        v = v.replace(a, b)
    return v


VARIANTS.update({  # v6 without one part, or with one that was left out
    "v6_no_step_limit": without6((" --stepRetx=1", "")),
    "v6_no_open": without6(("--openRetry=2 --openEmpty=1 --thin=10", "--openRetry=0")),
    "v6_no_thin": without6((" --thin=10", "")),
    "v6_no_gone_ids": without6(("--goneIds=2", "--goneIds=0")),
    "v6_no_answer": without6(("--answer=1", "--answer=0")),
    "v6_no_buoy_repeat": without6(("--sinkAgain=0.5", "--sinkAgain=0")),
    "v6_short_waits": without6(("--ackWait=0.5 --retxJitter=1", "--ackWait=0.3 --retxJitter=0.5")),
    "v6_discount": without6(("--qGamma=1", "--qGamma=0.8")),
    "v6_fixed_rule": without6(("--qGamma=1", "--qGamma=0")),  # no Q-learning: depth and beacon links
    "v6_no_notice": without6((NOTICE, ""), (" --noticeLast=3 --sinkRetry=1", ""), ("--sinkAgain=0.5 ", ""), ("--goneIds=2 ", ""), ("--answer=1 ", "")),
    "v6_no_retry": without6(("--retx=3", "--retx=0"), ("--sinkRetry=1", "--sinkRetry=0")),
    "v6_with_gate": _V6 + " --gate=4 --gateRelease=1 --gateAttempts=1",
    "v6_data_links": _V6 + " --ackMode=3 --ageModel=1 --qLink=1",
})


def case(exp, sc, nodes, src, speed, jitter, k, extra=""):
    return dict(experiment=exp, scenario=sc, nodes=nodes, sources=src, speed=speed, jitter=jitter, fadingK=k, extra=extra)


def main_cases():
    out = []
    for k in (9, -1):
        out += [case("load", "desync", 300, s, 3, 3.5, k) for s in (1, 2, 5, 10)]
        out += [case("speed", "desync", 300, 5, v, 3.5, k) for v in (1, 5)]
        for n in (100, 200, 300, 400, 500):
            out += [case("density", "desync", n, 5, 3, 3.5, k), case("density", "sync", n, 5, 3, 0.5, k)]
    return out


def dev_cases():
    return [case("dev", "desync", n, s, 3, 3.5, k) for n, s, k in ((100, 10, 9), (300, 10, 9), (300, 2, 9), (300, 5, -1))]


def light_cases():
    return [c for c in main_cases() if c["experiment"] == "load" and c["sources"] < 5]


def ablation_cases():
    return [case("ablation", "desync", n, s, 3, 3.5, k) for n, s, k in ((100, 10, 9), (300, 2, 9), (300, 10, 9), (500, 5, 9), (300, 5, -1))]


def shortlist_cases():
    return [case("list", "desync", n, 10, 3, 3.5, 9, f"--listMax={m}") for n, ms in ((100, (2, 3, 4)), (300, (2, 3, 4, 6)), (500, (3,)))
            for m in ms]


def devlight_cases():
    return [case("devlight", "desync", 300, n, 3, 3.5, k) for k in (-1, 9) for n in (1, 2)]


SITES = ("red_1", "green", "purple_5", "blue_1", "yellow_4", "black", "pink_3")


def cw_cases():
    """The 16 main cases with carrier sensing (UanMacCw) instead of ALOHA."""
    return [{**c, "experiment": "cw_" + c["experiment"], "extra": "--mac=cw --maxAttempts=400"} for c in main_cases()]


def trace_cases():
    """Fading replayed from recordings at 7 sea sites ({DATA} is the repository's folder of recordings)."""
    return [case("trace_" + site, "desync", 300, s, 3, 3.5, -1, f"--fadeTrace={{DATA}}/{site}_wideband_gain.csv")
            for s in (2, 5, 10) for site in SITES]


def scale_cases():
    """1,000 nodes in a 750 m cube with 11 buoys, and 300 nodes with 1, 3 or 10 buoys."""
    return [case("scale", "desync", n, 5, 3, 3.5, k, x) for n, x in ((1000, "--area=750 --nSinks=11"), (300, "--nSinks=1"),
                                                                     (300, "--nSinks=3"), (300, "--nSinks=10")) for k in (9, -1)]


def real_cases(sizes=(300, 100)):
    """Node types as in real deployments (docs/36): buoys and floor sensors fixed, relays on cables or floating, 3 vehicles."""
    three = "--deploy=1 --current=0.3 --nMobile=3 --mobileSpeed="
    kinds = [("fixed", "--deploy=1 --current=0"), ("moored", "--deploy=1 --current=0.3"),
             ("moored_auv1", three + "1"), ("moored_auv2", three + "2"), ("moored_auv3", three + "3"),
             ("moored_strong", "--deploy=1 --current=1 --moorTilt=30 --nMobile=3 --mobileSpeed=2"),
             ("moored_auvrelay", three + "2 --mobileSrc=0"), ("floating", "--deploy=1 --current=0.3 --floatShare=1"),
             ("floating_auv2", three + "2 --floatShare=1"), ("walk", "")]
    return [case("real", name, n, 5, 3, 3.5, 9, x) for n in sizes for name, x in kinds]


def real_ablation_cases():
    return [c for c in real_cases() if c["scenario"] in ("fixed", "moored_auv2")]


def v4_ablation_cases():
    return ablation_cases() + real_ablation_cases()


def payload_cases():
    """32 bytes of sensor data in every packet, so each listed candidate costs 4 bytes of air time (header 30 + 4 per candidate)."""
    return [case("payload", "desync", n, 10, 3, 3.5, 9, f"--payloadBytes=32 --listMax={m}") for n in (100, 300) for m in (2, 3, 4, 8)]


def buoy_cases():
    """Few buoys. Added after v4 stood out with 1 buoy on seeds 330-339; tested on seeds that had never been used."""
    three = "--deploy=1 --current=0.3 --nMobile=3 --mobileSpeed=2 "
    return ([case("buoys", "desync", 300, 5, 3, 3.5, 9, f"--nSinks={b}") for b in (1, 2, 3)]
            + [case("buoys", "desync", 300, 5, 3, 3.5, -1, "--nSinks=1")]
            + [case("buoys", "desync", 500, 5, 3, 3.5, 9, f"--area=600 --nSinks={b}") for b in (1, 2)]
            + [case("buoys", "moored_auv2", 300, 5, 3, 3.5, 9, three + "--nSinks=1")])


def devq_cases():
    """Development cases for the choice of the ordering rule: full and short lists, sparse to dense, light and heavy traffic."""
    return ([case("devq", "desync", n, s, 3, 3.5, k) for n, s, k in ((100, 10, 9), (100, 5, -1), (300, 2, 9), (300, 10, 9), (500, 5, 9))]
            + [case("devq", "desync", n, 10, 3, 3.5, 9, "--listMax=3") for n in (100, 300)]
            + [case("devq", "moored_auv2", n, 5, 3, 3.5, 9, "--deploy=1 --current=0.3 --nMobile=3 --mobileSpeed=2") for n in (100, 300)])


def harsh_cases():
    """Conditions that v4 was never tested in: failing nodes and buoys, an empty region, links that stay bad for several rounds (rough
    sea), wrong depth gauges, no common clock, and 20 or 50 sources."""
    kinds = [("fail_nodes20", "--killRound=25 --killFrac=0.2"), ("fail_nodes40", "--killRound=25 --killFrac=0.4"),
             ("fail_buoys3", "--killRound=25 --killSink=3"), ("hole100", "--holeR=100"), ("hole150", "--holeR=150"),
             ("shadow6", "--shadowDb=6 --shadowRounds=5"), ("shadow10", "--shadowDb=10 --shadowRounds=5"),
             ("depth2", "--depthErr=2"), ("depth10", "--depthErr=10"), ("clock2", "--clockErr=2"), ("clock10", "--clockErr=10")]
    return ([case("harsh", name, n, 5, 3, 3.5, 9, x) for n in (300, 150) for name, x in kinds]
            + [case("sources", "desync", n, s, 3, 3.5, 9) for n, s in ((300, 20), (300, 50), (500, 20))])


def v5_ablation_cases():
    """Each part of v5 on its own merits: thin and dense networks, light and heavy traffic, one buoy."""
    return ([case("ablation", "desync", n, s, 3, 3.5, 9) for n, s in ((100, 5), (100, 10), (300, 5), (300, 10))]
            + [case("ablation", "desync", 300, 5, 3, 3.5, 9, "--nSinks=1")])


def heavy_cases():
    """Heavy traffic, where v5 broke down (docs/38, section 13): 10 to 50 sources."""
    return [case("heavy", "desync", n, s, 3, 3.5, k) for n, s, k in
            ((100, 20, 9), (300, 15, 9), (300, 20, 9), (300, 20, -1), (300, 30, 9), (300, 50, 9), (500, 10, 9), (500, 20, 9), (500, 20, -1))]


def v6_ablation_cases():
    """As for v5, and heavy traffic."""
    return v5_ablation_cases() + [case("ablation", "desync", 500, 20, 3, 3.5, 9)]


UNSEEN = range(310, 320)  # v2 only
FINAL = range(320, 330)  # v3, never used before
HARD = range(330, 340)  # v3 under harder conditions, never used before
REAL = range(340, 350)  # realistic node types, never used before
V4 = range(350, 360)  # v4, never used before
SETS = {
    "hard_cw": (cw_cases, HARD),
    "dev_real": (real_cases, range(101, 105)),
    "real": (real_cases, REAL),
    "v4_main": (main_cases, V4),
    "v4_light": (light_cases, V4),
    "v4_short": (shortlist_cases, V4),
    "v4_ablation": (v4_ablation_cases, V4),
    "v4_payload": (payload_cases, V4),
    "v4_buoys": (buoy_cases, range(360, 370)),
    "real_ablation": (real_ablation_cases, REAL),
    "v5_harsh": (harsh_cases, range(400, 410)),  # never used before v5
    "v5_ablation": (v5_ablation_cases, range(390, 400)),
    "v6_ablation": (v6_ablation_cases, range(480, 490)),  # never used before v6
    "heavy": (heavy_cases, range(470, 480)),  # v6, never used before
    "devq": (devq_cases, range(101, 111)),
    "hard_trace": (trace_cases, HARD),
    "hard_scale": (scale_cases, HARD),
    "devlight": (devlight_cases, range(101, 121)),  # 111-120 are development seeds from 20 Dec 2026 on
    "unseen": (main_cases, UNSEEN),
    "unseen_light": (light_cases, UNSEEN),
    "final": (main_cases, FINAL),
    "final_light": (light_cases, FINAL),
    "ablation": (ablation_cases, FINAL),
    "shortlist": (shortlist_cases, FINAL),
    # name: (cases, seeds)
    "main": (main_cases, range(0, 10)),
    "dev": (dev_cases, range(101, 106)),
    "dev2": (dev_cases, range(106, 111)),
    # short candidate lists: does the choice of candidates matter once few fit in the header?
    "devlist": (lambda: [case("list", "desync", n, 10, 3, 3.5, 9, f"--listMax={m}") for n in (100, 300) for m in (2, 3, 4)],
                range(101, 106)),
    # links that stay good or bad for several rounds (log-normal shadowing): 300 nodes, 5 sources, 1 m/s
    "devshadow": (lambda: [case("shadow", "desync", 300, 5, 1, 3.5, 9, f"--shadowDb={d} --shadowRounds={r}")
                           for d, r in ((6, 5), (10, 5), (6, 50))], range(101, 106)),
}

OUTCOLS = ["protocol", "n", "s", "v", "pdr", "delay", "energy_used", "lifetime", "tx_per_pkt", "helloTx", "sendFails"]
DIAG = ["delayP50", "delayP90", "delayP99", "lifeP50", "energyJain", "meanList", "fwdNodes", "retrySent", "retrySentSpurious",
        "retrySuppressed", "exhausted", "voidDrops", "gen", "dataTx", "lostFate", "noticeTx", "estMean", "trueMean", "ackFail",
        "earlyRetries", "sinkRetries", "answersGone", "answersAhead", "retryDead", "dataDead",
        "pdrAnchored", "pdrMobile", "delayAnchored", "delayMobile",
        "noticeRelays", "relaysCancelled", "thinHellos", "routeFallbacks", "openHeld", "openSent", "openEmptySent", "retryCrowded", "noticesAgain", "pkts"]
COLS = (["variant", "experiment", "scenario", "nodes", "sources", "speed", "jitter", "fadingK", "extra", "seed"]
        + ["pdr", "delay", "energy_used", "lifetime", "tx_per_pkt", "helloTx", "sendFails"] + DIAG)


_power = [0.0, True]


def wait_for_power():
    """On a Mac, start no new simulation while the battery is nearly empty: below 10% when unplugged; from 5% until it is back
    at 8% when plugged in, because a weak charger can drain while the simulations run."""
    while sys.platform == "darwin":
        if time.monotonic() - _power[0] > 30:
            t = subprocess.run(["pmset", "-g", "batt"], capture_output=True, text=True).stdout
            m = re.search(r"(\d+)%", t)
            pct = int(m.group(1)) if m else 100
            ok = pct >= 10 if "Battery Power" in t else pct > 5 if _power[1] else pct >= 8
            _power[:] = [time.monotonic(), ok]
        if _power[1]:
            return
        time.sleep(20)


def simulate(binary, env, args):
    wait_for_power()
    p = subprocess.run([binary, *args], capture_output=True, text=True, env=env)
    first = p.stdout.split("\n", 1)[0].split(",")
    if p.returncode != 0 or len(first) != len(OUTCOLS):
        return None, f"exit {p.returncode}: {p.stderr[-200:]}"
    row = dict(zip(OUTCOLS, first))
    for key in DIAG:
        m = re.search(rf"(?:^|\s){key}=(\S+)", p.stderr)
        row[key] = m.group(1) if m else ""
    return row, None


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--ns3")
    a.add_argument("--bin")
    a.add_argument("--set", default="dev")
    a.add_argument("--seeds", help="first-last, instead of the set's own seeds")
    a.add_argument("--nodes", help="only the cases with these node counts, e.g. 100,150")
    a.add_argument("--variants", default="")
    a.add_argument("--add", action="append", default=[], metavar="NAME=ARGS", help="extra variant; {FULL} etc. are expanded")
    a.add_argument("--extra", default="", help="arguments added to every run (recorded in the column extra)")
    a.add_argument("--out")
    a.add_argument("--jobs", type=int, default=6)
    a.add_argument("--list", action="store_true")
    o = a.parse_args()
    if o.list:
        for s, (c, seeds) in SETS.items():
            print(f"set {s}: {len(c())} cases, seeds {seeds[0]}-{seeds[-1]}")
        for v, x in VARIANTS.items():
            print(f"{v}: {x}")
        return 0
    if not o.ns3 or not o.out:
        a.error("--ns3 and --out are needed")
    blocks = {k: v for k, v in globals().items() if k.isupper() and isinstance(v, str)}
    variants = {v: VARIANTS[v] for v in o.variants.split(",") if v}
    for x in o.add:
        name, args = x.split("=", 1)
        variants[name] = args.format(**blocks)
    binary = o.bin or f"{o.ns3}/build/scratch/laqr-sim/ns3.44-laqr-sim"
    env = {**os.environ, "LD_LIBRARY_PATH": f"{o.ns3}/build/lib", "DYLD_LIBRARY_PATH": f"{o.ns3}/build/lib"}
    cases, seeds = SETS[o.set]
    if o.seeds:
        lo, hi = map(int, o.seeds.split("-"))
        seeds = range(lo, hi + 1)
    out = Path(o.out)
    have, cols = set(), COLS
    if out.exists() and out.stat().st_size:
        with out.open() as f:
            rd = csv.DictReader(f)
            have = {tuple(r[c] for c in COLS[:10]) for r in rd}
            cols = rd.fieldnames  # a file keeps the columns it was started with
    todo = {}
    for s in seeds:
        for c in cases():
            if o.nodes and str(c["nodes"]) not in o.nodes.split(","):
                continue
            extra = " ".join(x for x in (c["extra"], o.extra) if x)
            for v, args in variants.items():
                meta = (v, c["experiment"], c["scenario"], c["nodes"], c["sources"], c["speed"], c["jitter"], c["fadingK"], extra, s)
                if tuple(map(str, meta)) in have:
                    continue
                cmd = (f"{COMMON} --nodes={c['nodes']} --sources={c['sources']} --speed={c['speed']} --dataJitter={c['jitter']} "
                       f"--fadingK={c['fadingK']} --seed={s} {args} {extra}").replace("{DATA}", str(HERE.parent / "data/uwa_channels_sample")).split()
                todo.setdefault(tuple(cmd), []).append(meta)
    total = sum(map(len, todo.values()))
    print(f"{out.name}: {len(have)} rows kept, {total} to do ({len(todo)} simulations), {o.jobs} at a time", flush=True)
    new = not out.exists() or out.stat().st_size == 0
    bad = 0
    with out.open("a", newline="") as f, ThreadPoolExecutor(o.jobs) as pool:
        w = csv.writer(f)
        if new:
            w.writerow(cols)
        jobs = {pool.submit(simulate, binary, env, cmd): metas for cmd, metas in todo.items()}
        for done in as_completed(jobs):
            row, err = done.result()
            for meta in jobs[done]:
                if err:
                    bad += 1
                    print("failed:", *meta, err, file=sys.stderr, flush=True)
                else:
                    w.writerow([*meta, *(row[c] for c in cols[10:])])
            f.flush()
    print(f"{out.name}: finished, {bad} failed", flush=True)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
