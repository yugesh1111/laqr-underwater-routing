#!/usr/bin/env python3
"""Effect of the retry limit at round ends -> results/ns3_summary_strict_retx.md

In all results up to December 2026 a node's retry count for a packet is reset when a round ends (--strictRetx=0), so a packet that is
still on its way then can get up to --retx more retries from the same node. --strictRetx=1 keeps the count. Paired by variant, size and
seed: results/ns3_strict_retx.csv (kept) against gui/traces/demo_scale.csv (reset). Refuses unless all 200 runs are there; with
--partial it prints what is there and writes nothing.
"""
import csv
import math
import os
import statistics as st
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
T = {2: 12.706, 3: 4.303, 4: 3.182, 5: 2.776, 6: 2.571, 7: 2.447, 8: 2.365, 9: 2.306, 10: 2.262}
VARS = [("laqr_e_n", "LAQR-E + notice (1 retry)"), ("laqr_pm2_n", "LAQR-E full (2 retries)"),
        ("laqr_full_long", "LAQR-E full, longer lists"), ("qlfr_all_max", "QLFR + every add-on, no cap")]
partial = "--partial" in sys.argv
COL = "variant,protocol,nodes,seed,speed,delivery,meanDelay_s,sensorEnergy_J,lifetime_s,txPerPkt,beaconsSent,sendFails".split(",")


def load(path):
    rows = [r for r in csv.reader(open(os.path.join(HERE, path))) if r and r[0] != "variant"]
    d = {}
    for r in rows:
        assert len(r) == len(COL), r
        x = dict(zip(COL, r))
        k = (x["variant"], int(x["nodes"]), int(x["seed"]))
        assert k not in d, k
        d[k] = x
    return d


new = load("results/ns3_strict_retx.csv" + (".part" if partial and not os.path.exists(os.path.join(HERE, "results/ns3_strict_retx.csv")) else ""))
old = load("gui/traces/demo_scale.csv")
assert partial or len(new) == 200, len(new)
out = ["# Retry limit kept at round ends, against reset (ns-3, demo setting, 10 paired seeds)", "",
       "Delivery in percent; differences are kept − reset, mean ± 95% CI. Bold: the interval excludes 0.", "",
       "| Version | nodes | reset | kept | difference (points) | sensor energy (kept ÷ reset) | delay difference (s) | seeds |",
       "|---|---|---|---|---|---|---|---|"]


def pair(v, n, col):
    s = [k[2] for k in new if k[:2] == (v, n) and k in old]
    return [float(old[(v, n, i)][col]) for i in s], [float(new[(v, n, i)][col]) for i in s]


ci = lambda d: T[len(d)] * st.stdev(d) / math.sqrt(len(d))  # noqa: E731
for v, name in VARS:
    every = []
    for n in (100, 200, 300, 400, 500):
        a, b = pair(v, n, "delivery")
        if len(a) < 2:
            continue
        d = [100 * (y - x) for x, y in zip(a, b)]
        every += d
        m, h = st.mean(d), ci(d)
        e0, e1 = pair(v, n, "sensorEnergy_J")
        t0, t1 = pair(v, n, "meanDelay_s")
        cell = f"{m:+.2f} ± {h:.2f}"
        out.append(f"| {name} | {n} | {100 * st.mean(a):.1f} | {100 * st.mean(b):.1f} | {'**' + cell + '**' if abs(m) > h else cell} "
                   f"| {st.mean(y / x for x, y in zip(e0, e1)):.3f} | {st.mean(y - x for x, y in zip(t0, t1)):+.2f} | {len(d)} |")
    if every:
        out.append(f"| {name} | all | | | {st.mean(every):+.2f} (mean) | | | {len(every)} |")
out += ["", "## LAQR-E full against QLFR with the count kept", "",
        "Published QLFR has no retries, so its runs do not change.", "",
        "| nodes | QLFR | full, kept | difference (points) | full better in |", "|---|---|---|---|---|"]
for n in (100, 200, 300, 400, 500):
    s = [k[2] for k in new if k[:2] == ("laqr_pm2_n", n)]
    if len(s) < 2:
        continue
    q, f = [100 * float(old[("qlfr", n, i)]["delivery"]) for i in s], [100 * float(new[("laqr_pm2_n", n, i)]["delivery"]) for i in s]
    d = [y - x for x, y in zip(q, f)]
    out.append(f"| {n} | {st.mean(q):.1f} | {st.mean(f):.1f} | {st.mean(d):+.1f} ± {ci(d):.1f} | {sum(x > 0 for x in d)} of {len(d)} |")
print("\n".join(out))
if not partial:
    open(os.path.join(HERE, "results", "ns3_summary_strict_retx.md"), "w").write("\n".join(out) + "\n")
