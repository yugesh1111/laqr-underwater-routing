"""Spurious-retry suppression screen (docs/16). Usage: python3 report_suppress.py [results/ns3_suppress_dev.csv]

Paired by scenario and seed against LAQR-E without suppression. A delivery verdict counts only when the 95%
interval of the paired difference excludes zero; energy and lifetime verdicts use the paired ratio and one.
"""
import csv
import math
import statistics as st
import sys

path = sys.argv[1] if len(sys.argv) > 1 else "results/ns3_suppress_dev.csv"
rows = list(csv.DictReader(open(path)))
T = 2.262  # t(0.975, 9)


def key(r):
    return (r["experiment"], r["scenario"], r["sources"], r["nodes"], r["speed"])


def name(k):
    x, sc, src, n, sp = k
    return {"load": f"{src} src", "speed": f"{sp} m/s", "density": f"{n} {sc}"}[x]


by = {}
for r in rows:
    by.setdefault((key(r), r["variant"]), {})[r["seed"]] = r
scen = sorted({key(r) for r in rows}, key=lambda k: (k[0], k[1], int(k[2]), int(k[3]), int(k[4])))


def interval(x):
    m = st.mean(x)
    h = T * st.stdev(x) / math.sqrt(len(x)) if len(x) > 1 else 0.0
    return m, h


f = lambda r, c: float(r[c])
summary = {}
for v in ["s1", "s2_05", "s2_10"]:
    print(f"\n== {v} vs off (paired, 10 dev seeds)")
    print("scenario      | dPDR (pts)     | energy ratio  | delay diff (s) | lifetime ratio | retries sent ratio | spurious removed")
    worse = better = cheaper = costlier = 0
    for k in scen:
        a, b = by.get((k, "off"), {}), by.get((k, v), {})
        seeds = sorted(set(a) & set(b))
        if len(seeds) < 2:
            continue
        dp = [100 * (f(b[s], "pdr") - f(a[s], "pdr")) for s in seeds]
        er = [f(b[s], "energy_used") / f(a[s], "energy_used") for s in seeds]
        dd = [f(b[s], "delay") - f(a[s], "delay") for s in seeds]
        lr = [f(b[s], "lifetime") / f(a[s], "lifetime") for s in seeds]
        rs = [f(b[s], "retrySent") / max(1.0, f(a[s], "retrySent")) for s in seeds]
        sp_off = sum(f(a[s], "retrySentSpurious") for s in seeds)
        sp_v = sum(f(b[s], "retrySentSpurious") for s in seeds)
        removed = 1 - sp_v / sp_off if sp_off else 0.0
        (mp, hp), (me, he), (md, hd), (ml, hl), (mr, hr) = map(interval, (dp, er, dd, lr, rs))
        worse += mp + hp < 0
        better += mp - hp > 0
        cheaper += me + he < 1
        costlier += me - he > 1
        print(f"{name(k):13s} | {mp:+5.1f} ± {hp:4.1f}   | {me:.3f}±{he:.3f}   | {md:+.2f}±{hd:.2f}     | "
              f"{ml:.3f}±{hl:.3f}    | {mr:.2f}±{hr:.2f}          | {100 * removed:3.0f}%")
    summary[v] = (worse, better, cheaper, costlier)
    print(f"verdicts over {len(scen)} scenarios: PDR worse {worse}, better {better}; energy lower {cheaper}, higher {costlier}")
