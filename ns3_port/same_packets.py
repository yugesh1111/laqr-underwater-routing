#!/usr/bin/env python3
"""Delay on the same packets (base paper's setting, k = 0.05 s, 3 m/s).

A protocol's mean delay counts only the packets it delivered, and the packets a weak protocol delivers are the easy ones. Packets are
the same for every protocol on a seed (--sharedWorld=1), so this compares each pair on the packets that both delivered.
Usage: python3 ns3_port/same_packets.py --ns3 NS3_DIR --bin BINARY --out CSV [--seeds 380-389] [--nodes 100,300,500] [--jobs 2] [--variants A,B,...] [--extra "OPTIONS"]
"""
import argparse
import csv
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import batch  # noqa: E402
import paper_tests  # noqa: E402

a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
a.add_argument("--ns3", required=True)
a.add_argument("--bin", required=True)
a.add_argument("--out", required=True)
a.add_argument("--seeds", default="380-389")
a.add_argument("--nodes", default="100,300,500")
a.add_argument("--jobs", type=int, default=2)
a.add_argument("--variants", default="qlfr95,laqr_v4,laqr_v5,qlfr_v5")
a.add_argument("--extra", default="", help="options added to every run")
o = a.parse_args()
VARIANTS = o.variants.split(",")
env = {**os.environ, "DYLD_LIBRARY_PATH": f"{o.ns3}/build/lib", "LD_LIBRARY_PATH": f"{o.ns3}/build/lib"}


def packets(job):
    n, s, v = job
    batch.wait_for_power()
    p = subprocess.run([o.bin, *f"{paper_tests.ARGS} --k=0.05 --speed=3 --nodes={n} --seed={s} {batch.VARIANTS[v]} {o.extra} --perPacket=1".split()],
                       capture_output=True, text=True, env=env, check=True)
    m = re.search(r"pkts=(\S*)", p.stderr)
    return job, {tuple(x.split(":")[:-1]): float(x.split(":")[-1]) for x in m.group(1).split(";") if x}


lo, hi = map(int, o.seeds.split("-"))
jobs = [(n, s, v) for n in map(int, o.nodes.split(",")) for s in range(lo, hi + 1) for v in VARIANTS]
with ThreadPoolExecutor(o.jobs) as ex:
    got = dict(ex.map(packets, jobs))
with open(o.out, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["nodes", "seed", "a", "b", "both", "delay_a", "delay_b"])
    for n in map(int, o.nodes.split(",")):
        for s in range(lo, hi + 1):
            for i, x in enumerate(VARIANTS):
                for y in VARIANTS[i + 1:]:
                    A, B = got[n, s, x], got[n, s, y]
                    c = A.keys() & B.keys()
                    w.writerow([n, s, x, y, len(c), round(sum(A[k] for k in c) / len(c), 4), round(sum(B[k] for k in c) / len(c), 4)])
print("finished", o.out)
