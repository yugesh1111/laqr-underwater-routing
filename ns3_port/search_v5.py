#!/usr/bin/env python3
"""Joint random search over the options of LAQR-E v5, on development seeds only (101-120).

Each stage draws random settings from its own space and runs each one on a few seeds.
Usage: python3 ns3_port/search_v5.py --ns3 NS3_DIR --out DIR --draw 120 [--stage 1] [--seed 1] [--jobs 8]
       python3 ns3_port/search_v5.py --out DIR --show 20
The score of a setting is the mean over the node counts of
       delivery gain over v4 (points) - 0.2 x energy change (%) - 0.1 x delay change (%),
so 5% less energy or 10% less delay counts as much as one point of delivery. v4 itself scores 0.
"""
import argparse
import collections
import csv
import random
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SPACE = {1: {  # stage 1: every idea
    "route": ["", "", "--qTime=0 --route=1", "--qTime=0 --route=1", "--qTime=0 --route=1 --helloWave=0.85",
              "--qTime=0 --route=1 --helloWave=0.85"],
    "routeAge": [2, 3, 4],
    "helloDense": [0, 0, 6, 9, 12],
    "listMax": [3, 4, 5, 6, 8],
    "openRetry": [0, 1, 1, 1, 2],
    "openHeard": [0, 1, 1, 2],
    "openSpan": [0.2, 0.4],
    "retryHeard": [0, 2, 3, 4],
    "sinkAgain": [0, 0.5, 0.5],
    "goneIds": [0, 2, 2],
    "answer": [0, 1, 2],
    "noticeRelay": [0, 0.3],
    "retx": [2, 3, 4],
    "helloEvery": [2, 2, 2, 3],
    "ackWait": [0.3, 0.5],
    "retxJitter": [0.5, 1],
    "rho": [0.9, 0.99, 1.01],
}, 2: {  # stage 2: without the learned routes (they gave no better trade-off than the rest), with beacon skipping and gating
    "helloDense": [0, 0, 6, 9],
    "listMax": [2, 3, 4, 5, 6],
    "openRetry": [1],
    "openHeard": [1, 2],
    "openSpan": [0.2, 0.4],
    "retryHeard": [0, 0, 3],
    "sinkAgain": [0.5],
    "goneIds": [2, 2, 3],
    "answer": ["1", "1", "2", "2 --answerAlive=1", "2 --answerAlive=1"],
    "answerOpen": [0, 1],
    "noticeRelay": [0, 0.3],
    "suppressHello": [0, 2],
    "gate": [0, 0, "2 --gateRelease=1 --gateAttempts=1", "3 --gateRelease=1 --gateAttempts=1"],
    "retx": [2, 3, 3, 4],
    "helloEvery": [2],
    "ackWait": [0.3, 0.4],
    "retxJitter": [0.3, 0.5, 1],
    "rho": [1.01],
}}


def draw(rng, stage):
    c = {k: rng.choice(v) for k, v in SPACE[stage].items()}
    if not c.get("route"):
        c["routeAge"] = 2
    if not c["openRetry"]:
        c["openHeard"], c["openSpan"] = 0, 0.4
    if c["listMax"] == 8 and c["goneIds"]:
        c["goneIds"] = 0  # the packet would grow
    return c

def options(c):
    o = ["{V4}"]
    if c.get("route"):
        o += [c["route"], f"--routeAge={c['routeAge']}"]
    for k in ("helloDense", "retryHeard", "sinkAgain", "goneIds", "answer", "answerOpen", "noticeRelay", "suppressHello", "gate"):
        if c.get(k):
            o.append(f"--{k}={c[k]}")
    if c["openRetry"]:
        o += [f"--openRetry={c['openRetry']}", "--openEmpty=1", f"--openSpan={c['openSpan']}"]
        if c["openHeard"]:
            o.append(f"--openHeard={c['openHeard']}")
    o += [f"--listMax={c['listMax']}", f"--retx={c['retx']}", f"--ackWait={c['ackWait']}", f"--retxJitter={c['retxJitter']}",
          f"--rho={c['rho']}"]
    if c["helloEvery"] == 3:
        o.append("--helloEvery=3 --freshRounds=3")
    return " ".join(o)


def table(path):
    g = collections.defaultdict(lambda: collections.defaultdict(dict))
    opts = {}
    with path.open() as f:
        for r in csv.DictReader(f):
            setting = (r["world"], r["sinks"], r["sources"], r["k_s"], r["speed"], int(r["nodes"]))
            g[r["variant"]][setting][r["seed"]] = r
            opts[r["variant"]] = r["options"]
    return g, opts


def score(g, v):
    out, j = {}, []
    for s, runs in g[v].items():
        base = g["v4"].get(s, {})
        both = [x for x in runs if x in base]
        if not both:
            continue
        m = [sum(float(d[x][c]) for x in both) / len(both) for d in (runs, base) for c in ("pdr", "energy_used", "delay")]
        dp, de, dt = 100 * (m[0] - m[3]), 100 * (m[1] / m[4] - 1), 100 * (m[2] / m[5] - 1)
        out[s] = (100 * m[0], dp, 1 + de / 100, m[2], len(both))
        j.append(dp - 0.2 * de - 0.1 * dt)
    return (sum(j) / len(j) if j else -999), out


def show(path, n):
    g, opts = table(path)
    base = opts["v4"]
    rank = sorted(((score(g, v), v) for v in g), key=lambda x: -x[0][0])
    for (j, per), v in rank[:n] + ([] if "v4" in [r[1] for r in rank[:n]] else [r for r in rank if r[1] == "v4"]):
        cells = "  ".join(f"{s[-1]}{'' if s[1] == '5' else 'b' + s[1]}: {a[0]:5.1f} ({a[1]:+5.1f}) x{a[2]:.2f} {a[3]:.2f}s n{a[4]}"
                          for s, a in sorted(per.items()))
        print(f"{j:+6.1f} {v:7s} {cells}  {opts[v].replace(base, '').strip()}")


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--ns3")
    a.add_argument("--out", required=True)
    a.add_argument("--draw", type=int, default=0)
    a.add_argument("--seed", type=int, default=1)
    a.add_argument("--stage", type=int, default=1, choices=(1, 2))
    a.add_argument("--jobs", default="8")
    a.add_argument("--show", type=int, default=0)
    o = a.parse_args()
    path = Path(o.out) / "search.csv"
    if o.draw:
        rng = random.Random(o.seed)
        variants = ["v4={V4}"] + [f"s{o.seed}_{i:03d}={options(draw(rng, o.stage))}" for i in range(o.draw)]
        for nodes, seeds in (("100", "101-106"), ("300", "101-102")):
            r = subprocess.run([sys.executable, str(HERE / "dev_v5.py"), "--ns3", o.ns3, "--out", str(path), "--seeds", seeds,
                                "--nodes", nodes, "--jobs", o.jobs, *variants])
            if r.returncode:
                return r.returncode
    if o.show:
        show(path, o.show)
    return 0


if __name__ == "__main__":
    sys.exit(main())
