"""Tables for docs/16 (conditional-estimator and common-mode mixture tests).

Usage: python3 report_mixture.py [results/ns3_mixture_dev.csv]
"""
import csv
import math
import statistics as st
import sys

path = sys.argv[1] if len(sys.argv) > 1 else "results/ns3_mixture_dev.csv"
rows = list(csv.DictReader(open(path)))


def ci(x, t=2.262):  # t(0.975, 9) for 10 seeds
    m = st.mean(x)
    return f"{m:.3f}±{t * st.stdev(x) / math.sqrt(len(x)):.3f}"


def by_len(r):
    out = {}
    for L, t in enumerate(r["byL"].split(";"), 1):
        n, miss, marg, rule, mix = map(float, t.split(":"))
        out[L] = (n, miss, marg, rule, mix)
    return out


print("Online: observed hop failure vs the rule's independent prediction vs the online mixture")
for a in "34":
    for s in ["1", "2", "5", "10"]:
        g = [r for r in rows if r["ackMode"] == a and r["sources"] == s]
        f = lambda k: [float(r[k]) for r in g]
        rule = [sum(v[3] for v in by_len(r).values()) / sum(v[0] for v in by_len(r).values()) for r in g]
        print("CA" if a == "3" else "CB", f"{s:>2}", "obs", ci(f("hopMiss")), "rule", ci(rule),
              "mix", ci(f("hopPredMix")), "pi", ci(f("meanPi")))

print("\nModel form by list length (CB): pi fitted on seeds 101-105, tested on 106-110")
for s in ["1", "2", "5", "10"]:
    g = [r for r in rows if r["ackMode"] == "4" and r["sources"] == s]

    def pool(rs):
        acc = {L: [0.0, 0.0, 0.0] for L in range(1, 9)}
        for r in rs:
            for L, v in by_len(r).items():
                for k in range(3):
                    acc[L][k] += v[k]
        return acc

    A = pool([r for r in g if int(r["seed"]) <= 105])
    B = pool([r for r in g if int(r["seed"]) > 105])
    # least squares through obs - marg = pi * (1 - marg), hop-weighted
    den = sum(A[L][0] - A[L][2] for L in A)
    pi = max(0.0, sum(A[L][1] - A[L][2] for L in A) / den) if den > 0 else 0.0
    print(f"sources {s}: pi = {pi:.3f}")
    for L in range(1, 9):
        n, miss, marg = B[L]
        if n < 200:
            continue
        o, ind = miss / n, marg / n
        print(f"  L={L} hops={int(n):6d} obs={o:.3f}±{1.96 * math.sqrt(o * (1 - o) / n):.3f} "
              f"indep={ind:.3f} mixture={pi + (1 - pi) * ind:.3f}")
