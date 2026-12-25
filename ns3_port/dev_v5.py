#!/usr/bin/env python3
"""Development runs for LAQR-E v5, on development seeds only (101-120): variants in the base paper's setting and in our own.

Usage: python3 ns3_port/dev_v5.py --ns3 NS3_DIR --out X.csv --seeds 101-104 --nodes 100,300 --kv 0.05,3 [--world paper|rare|ours]
           [--sinks 5] [--jobs 8] NAME="OPTIONS" ...        {V4}, {V5}, {QLFR} in OPTIONS are expanded
   or, for several cases in one pool: --case WORLD:NODES:SOURCES:SINKS:K:SPEED ...
A run already in the file is not run again.
"""
import argparse
import csv
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import batch  # noqa: E402
import paper_tests  # noqa: E402

RARE = "--rateBps=2000000 --bwHz=2000000 --txPowerDb=143"
KEYS = ["world", "variant", "nodes", "k_s", "speed", "sources", "sinks", "extra", "seed"]
VALS = ["pdr", "delay", "delayP50", "delayP90", "energy_used", "lifetime", "tx_per_pkt", "helloTx", "gen", "retrySent",
        "retrySentSpurious", "retrySuppressed", "exhausted", "voidDrops", "meanList", "noticeTx", "dataTx", "sinkRetries", "dataDead", "noticeRelays", "relaysCancelled", "thinHellos", "routeFallbacks", "openHeld", "openSent", "openEmptySent", "retryCrowded", "noticesAgain", "wall_s", "options"]


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--ns3", required=True)
    a.add_argument("--bin")
    a.add_argument("--out", required=True)
    a.add_argument("--seeds", default="101-104")
    a.add_argument("--nodes", default="100,300")
    a.add_argument("--kv", action="append")
    a.add_argument("--case", action="append")
    a.add_argument("--world", default="paper", choices=("paper", "rare", "ours"))
    a.add_argument("--sources", type=int, default=5)
    a.add_argument("--sinks", type=int, default=5)
    a.add_argument("--extra", default="")
    a.add_argument("--jobs", type=int, default=8)
    a.add_argument("variants", nargs="+")
    o = a.parse_args()
    lo, hi = map(int, o.seeds.split("-"))
    assert 101 <= lo <= hi <= 120, "development seeds only"
    binary = o.bin or f"{o.ns3}/build/scratch/laqr-sim/ns3.44-laqr-sim"
    env = {**os.environ, "LD_LIBRARY_PATH": f"{o.ns3}/build/lib", "DYLD_LIBRARY_PATH": f"{o.ns3}/build/lib"}
    names = {"V4": batch.VARIANTS["laqr_v4"], "V5": batch.VARIANTS["laqr_v5"], "QLFR": batch.VARIANTS["qlfr"].replace("0.90", "0.95")}
    out = Path(o.out)
    have = set()
    if out.exists() and out.stat().st_size:
        with out.open() as f:
            have = {tuple(r[c] for c in KEYS) for r in csv.DictReader(f)}
    todo = []
    cases = [c.split(":") for c in o.case or []] or [
        [o.world, n, str(o.sources), str(o.sinks), *kv.split(",")] for kv in o.kv or ["0.05,3"] for n in o.nodes.split(",")]
    for s in range(lo, hi + 1):
        for world, n, src, sinks, k, v in cases:
            for x in o.variants:
                name, opts = x.split("=", 1)
                opts = opts.format(**names)
                key = (world, name, n, k, v, src, sinks, o.extra, str(s))
                if key in have:
                    continue
                base = (f"{batch.COMMON} --dataJitter=3.5 --fadingK=9" if world == "ours"
                        else paper_tests.ARGS + (" " + RARE if world == "rare" else ""))
                cmd = f"{base} --nodes={n} --k={k} --speed={v} --sources={src} --nSinks={sinks} --seed={s} {opts} {o.extra}".split()
                todo.append((key, opts, cmd))
    print(f"{out.name}: {len(have)} kept, {len(todo)} to do", flush=True)
    new, bad, t0 = not have, 0, time.monotonic()

    def one(cmd):
        t = time.monotonic()
        row, err = batch.simulate(binary, env, cmd)
        return row, err, time.monotonic() - t

    with out.open("a", newline="") as f, ThreadPoolExecutor(o.jobs) as ex:
        w = csv.writer(f)
        if new:
            w.writerow(KEYS + VALS)
        futs = {ex.submit(one, cmd): (key, opts) for key, opts, cmd in todo}
        for fu in as_completed(futs):
            row, err, wall = fu.result()
            key, opts = futs[fu]
            if row is None:
                bad += 1
                print("FAILED", key, err, flush=True)
                continue
            row["wall_s"], row["options"] = round(wall, 1), opts
            w.writerow([*key, *(row[c] for c in VALS)])
            f.flush()
    print(f"{out.name}: finished in {time.monotonic() - t0:.0f} s, {bad} failed", flush=True)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
