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


UNSEEN = range(310, 320)  # v2 only
FINAL = range(320, 330)  # v3, never used before
SETS = {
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
        "earlyRetries", "sinkRetries", "answersGone", "answersAhead", "retryDead", "dataDead"]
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
            extra = " ".join(x for x in (c["extra"], o.extra) if x)
            for v, args in variants.items():
                meta = (v, c["experiment"], c["scenario"], c["nodes"], c["sources"], c["speed"], c["jitter"], c["fadingK"], extra, s)
                if tuple(map(str, meta)) in have:
                    continue
                cmd = (f"{COMMON} --nodes={c['nodes']} --sources={c['sources']} --speed={c['speed']} --dataJitter={c['jitter']} "
                       f"--fadingK={c['fadingK']} --seed={s} {args} {extra}").split()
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
