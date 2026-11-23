"""Retry test tables for docs/16. Usage: python3 report_retry.py [results/ns3_retry_dev.csv]

For every truly failed first attempt that was retried, compares the retry's true failure with the
failure rate of first attempts at the same list length (what an independent new draw would give).
"""
import csv
import math
import statistics as st
import sys

path = sys.argv[1] if len(sys.argv) > 1 else "results/ns3_retry_dev.csv"
rows = list(csv.DictReader(open(path)))


def ci(x, t=2.262):
    return f"{st.mean(x):.3f}±{t * st.stdev(x) / math.sqrt(len(x)):.3f}"


def parse(r):
    return [tuple(map(float, t.split(":"))) for t in r["retry"].split(";")]  # a0N a0F a1N a1F


print("config src | PDR | first-attempt fail | retry fail (given first truly failed) | "
      "independent expectation (same L) | retry/indep | 2-attempt hop fail | spurious/retx")
for c in ["cb", "e"]:
    for s in ["1", "2", "5", "10"]:
        g = [r for r in rows if r["config"] == c and r["sources"] == s]
        f0, rf, ex, ratio, two, sp = [], [], [], [], [], []
        for r in g:
            b = parse(r)
            a0n = sum(x[0] for x in b); a0f = sum(x[1] for x in b)
            a1n = sum(x[2] for x in b); a1f = sum(x[3] for x in b)
            if a1n == 0:
                continue
            exp = sum(x[2] * (x[1] / x[0] if x[0] else 0) for x in b) / a1n
            f0.append(a0f / a0n); rf.append(a1f / a1n); ex.append(exp); ratio.append((a1f / a1n) / exp)
            two.append(a0f / a0n * a1f / a1n)
            sp.append(float(r["spurious"]) / max(1.0, float(r["retxTx"])))
        print(f"{c:>2} {s:>2} | {ci([float(r['pdr']) for r in g])} | {ci(f0)} | {ci(rf)} | {ci(ex)} | "
              f"{ci(ratio)} | {ci(two)} | {ci(sp)}")

print("\nBy list length, pooled over seeds (retry fail vs first-attempt fail at that L):")
for c in ["cb", "e"]:
    for s in ["5", "10"]:
        acc = [[0.0] * 4 for _ in range(8)]
        for r in rows:
            if r["config"] == c and r["sources"] == s:
                for L, x in enumerate(parse(r)):
                    for k in range(4):
                        acc[L][k] += x[k]
        line = []
        for L, (n0, f0, n1, f1) in enumerate(acc, 1):
            if n1 >= 100 and n0 > 0:
                line.append(f"L{L}: {f1 / n1:.2f} vs {f0 / n0:.2f} (n={int(n1)})")
        print(f"  {c} {s:>2} src: " + "; ".join(line))
