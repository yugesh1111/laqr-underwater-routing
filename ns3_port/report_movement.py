#!/usr/bin/env python3
"""Do the nodes move, and does it matter? -> results/ns3_summary_movement.md

1. Measured movement: positions at the start of every round, from ns-3's event logs of one run per network size
   (gui/traces/sizes/n<N>_<protocol>.csv, written by run_terminal.sh / run_netanim.sh; sinks have no position lines).
2. Delivery at 0, 1, 3 and 5 m/s: results/ns3_speed_demo.csv (run_speed_strict.sh, SET=speed) and, for 3 m/s, gui/traces/demo_scale.csv.
   Same seed = same start, same movement and same packet times for both protocols.
"""
import csv
import math
import os
import statistics as st
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
T9 = 2.262157  # Student t, 97.5%, 9 degrees of freedom
out = ["# Do the nodes move? (ns-3)", "", "## Measured movement, 50 rounds of 20 s, 3 m/s", "",
       "| nodes | sinks (fixed) | nodes that moved | relay: mean step per round (m) | source: mean step per round (m) "
       "| source: depth change (m) | start to end, mean (m) |", "|---|---|---|---|---|---|---|"]
for n in (100, 200, 300, 400, 500):
    pair = []
    for v in ("qlfr", "laqr_pm2_n"):
        role, pos = {}, defaultdict(list)
        for r in csv.reader(open(os.path.join(HERE, "gui", "traces", "sizes", f"n{n}_{v}.csv"))):
            if r and r[0] == "N":
                role[r[1]] = r[2]
                pos[r[1]].append(tuple(map(float, r[3:6])))
            elif r and r[0] == "P":
                pos[r[2]].append(tuple(map(float, r[3:6])))
        pair.append(dict(pos))
    assert pair[0] == pair[1], f"{n} nodes: the two protocols do not have the same movement"
    sensors = [i for i in role if role[i] != "sink"]
    assert all(len(pos[i]) == 1 for i in role if role[i] == "sink")
    step = {k: [math.dist(a, b) for i in sensors if (role[i] == "source") == (k == "source") for a, b in zip(pos[i], pos[i][1:])]
            for k in ("relay", "source")}
    dz = max(abs(p[2] - pos[i][0][2]) for i in sensors if role[i] == "source" for p in pos[i])
    moved = sum(any(math.dist(a, b) > 0.01 for a, b in zip(pos[i], pos[i][1:])) for i in sensors)
    far = st.mean(math.dist(pos[i][0], pos[i][-1]) for i in sensors)
    out.append(f"| {n} | {len(role) - len(sensors)} | {moved} of {len(sensors)} | {st.mean(step['relay']):.1f} "
               f"| {st.mean(step['source']):.1f} | {dz:.1f} | {far:.0f} |")
out += ["", "The movement is the same for both protocols in every file. Positions change once per round, at its start.", "",
        "## Delivery by speed, 10 paired seeds (0-9)", "",
        "| nodes | speed (m/s) | QLFR (%) | LAQR-E full (%) | difference (points, 95% CI) | full better in | QLFR delay (s) | full delay (s) |",
        "|---|---|---|---|---|---|---|---|"]
D = {}
for f in ("results/ns3_speed_demo.csv", "gui/traces/demo_scale.csv"):
    for r in csv.DictReader(open(os.path.join(HERE, f))):
        key = (int(r["nodes"]), float(r["speed"]), r["variant"], int(r["seed"]))
        assert key not in D, key
        D[key] = r
for n in (100, 300):
    for s in (0.0, 1.0, 3.0, 5.0):
        q, e = ([D[(n, s, v, k)] for k in range(10)] for v in ("qlfr", "laqr_pm2_n"))
        d = [100 * (float(b["delivery"]) - float(a["delivery"])) for a, b in zip(q, e)]
        m = lambda rows, c, f=1: f * st.mean(float(r[c]) for r in rows)  # noqa: E731
        out.append(f"| {n} | {s:.0f} | {m(q, 'delivery', 100):.1f} | {m(e, 'delivery', 100):.1f} "
                   f"| {st.mean(d):+.1f} ± {T9 * st.stdev(d) / math.sqrt(10):.1f} | {sum(x > 0 for x in d)} of 10 "
                   f"| {m(q, 'meanDelay_s'):.2f} | {m(e, 'meanDelay_s'):.2f} |")
path = os.path.join(HERE, "results", "ns3_summary_movement.md")
open(path, "w").write("\n".join(out) + "\n")
print("\n".join(out))
