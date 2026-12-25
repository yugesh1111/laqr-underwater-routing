#!/usr/bin/env python3
"""Judge the seven rules of docs/39, section 4, from the result files. Usage: python3 scripts/check_rules.py [v6]   (v5 checks the script)

Every difference is new version minus v4, paired by seed; +- is the 95% interval (Student t). A rule with missing runs is marked as not final.
"""
import collections
import csv
import math
import statistics as st
import sys
from pathlib import Path

V = sys.argv[1] if len(sys.argv) > 1 else "v6"
R = Path(__file__).resolve().parent.parent / "ns3_port/results"
T = {1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365, 8: 2.306, 9: 2.262, 19: 2.093, 29: 2.045}


def load(path, batch):
    """{case: {"new" or "v4": {seed: (delivery %, delay s, energy J)}}}"""
    d = collections.defaultdict(lambda: {"new": {}, "v4": {}})
    if not path.exists():
        return d
    for r in csv.DictReader(path.open()):
        if batch:
            who = {f"laqr_{V}": "new", "laqr_v4": "v4"}.get(r["variant"])
            case = (r["experiment"], r["scenario"], int(r["nodes"]), int(r["sources"]), r["speed"], r["fadingK"], r["extra"])
            x = (100 * float(r["pdr"]), float(r["delay"]), float(r["energy_used"]))
        else:
            who = {f"LAQR-E {V} (ours)": "new", "LAQR-E v4 (ours)": "v4"}.get(r["protocol"])
            if float(r["k_s"]) != 0.05 or float(r["speed_mps"]) != 3:
                continue
            case = (int(r["nodes"]),)
            x = (100 * float(r["pdr"]), float(r["delay_s"]), float(r["energy_J"]))
        if who:
            d[case][who][r["seed"]] = x
    return d


def compare(d, need):
    """Rows (case, runs, delivery v4, new, difference, +-, delay ratio, delay difference, energy ratio) and the number of missing runs."""
    out, missing = [], 0
    for c in sorted(d):
        a, b = d[c]["new"], d[c]["v4"]
        s = sorted(a.keys() & b.keys())
        missing += max(0, need(c) - len(s))
        if len(s) < 2:
            continue
        diff = [a[k][0] - b[k][0] for k in s]
        m = lambda x, i: st.mean(x[k][i] for k in s)  # noqa: E731
        t = T.get(len(s) - 1, 2.262 if len(s) > 9 else 2.776)  # between the table's rows: the wider interval
        out.append((c, len(s), m(b, 0), m(a, 0), st.mean(diff), t * st.stdev(diff) / math.sqrt(len(s)), m(a, 1) / m(b, 1), m(a, 1) - m(b, 1),
                    m(a, 2) / m(b, 2)))
    return out, missing


def show(name, rows):
    print(f"\n{name}")
    for c, n, p4, p, dp, ci, dr, dd, er in rows:
        print(f"  {' '.join(map(str, c)):58s} n{n:3d}  {p4:5.1f} -> {p:5.1f}%  {dp:+5.1f} +- {ci:3.1f}  delay x{dr:.2f} ({dd:+.2f} s)  energy x{er:.3f}"
              + ("   CLEARLY LOWER" if low(dp, ci) else ""))


def low(dp, ci):
    return dp < -0.5 and dp + ci < 0


def rule(no, text, ok, missing, cases, want):
    state = ("passed" if ok else "missed") + f" so far, not final: {missing} runs missing" if missing else "PASSED" if ok else "MISSED"
    state = f"not judged: {cases} of {want} cases started" if cases < want else state
    print(f"Rule {no}: {state}. {text}")


old = V == "v5"  # v5's files: 10 runs everywhere
P = R / "paper_tests" / V
paper, mp = compare(load(P / f"paper_{V}.csv", False), lambda c: 30 if c[0] <= 150 and not old else 10)
main, mm = compare(load(R / f"ns3_{V}_main.csv", True), lambda c: 30 if c[2] == 100 and not old else 10)
heavy, mh = compare({c: x for c, x in load(R / ("ns3_v5_harsh.csv" if old else f"ns3_{V}_heavy.csv"), True).items() if c[3] >= 10}, lambda c: 30 if c[2] == 100 and not old else 10)
rare, mr = compare(load(P / f"paper_{V}_rare.csv", False), lambda c: 30 if c[0] <= 150 and not old else 10)
for name, rows in (("Paper, k = 0.05 s, 3 m/s", paper), ("Ours, main cases", main), ("Heavy traffic", heavy), ("Paper with rare collisions", rare)):
    show(name, rows)
print()
mean = lambda rows, i: st.mean(r[i] for r in rows) if rows else float("nan")  # noqa: E731
top = lambda rows, i, f=max: f((r[i] for r in rows), default=float("nan"))  # noqa: E731
big = [r for r in paper if r[0][0] >= 200]
thin = [r for r in paper if r[0][0] == 100]
rule(1, f"100 nodes {top(thin, 4):+.1f} points; lowest at any node count {top(paper, 4, min):+.1f}", top(thin, 4) > 0 and top(paper, 4, min) >= -0.5, mp, len(paper), 9)
rule(2, f"energy from 200 nodes up x{top(big, 8, min):.3f} to x{top(big, 8):.3f}", top(big, 8) <= 0.9, mp, len(paper), 9)
rule(3, f"delay from 200 nodes up x{top(big, 6, min):.2f} to x{top(big, 6):.2f}", top(big, 6) <= 1.05, mp, len(paper), 9)
strict = sum(r[4] < -0.5 for r in main)
rule(4, f"{sum(low(r[4], r[5]) for r in main)} cases clearly lower, worst {top(main, 4, min):+.1f}; v5's stricter rule missed in {strict}",
     not any(low(r[4], r[5]) for r in main), mm, len(main), 32)
rule(5, f"average energy x{mean(main, 8):.3f}, delay {mean(main, 7):+.2f} s, delivery {mean(main, 4):+.1f} points", mean(main, 8) <= 1.05 and mean(main, 7) <= 0.3, mm, len(main), 32)
rule(6, f"{sum(low(r[4], r[5]) for r in heavy)} cases clearly lower, average {mean(heavy, 4):+.1f} points, energy x{mean(heavy, 8):.3f}, delay x{mean(heavy, 6):.2f}",
     not any(low(r[4], r[5]) for r in heavy) and mean(heavy, 4) > 0 and mean(heavy, 8) <= 1.1 and mean(heavy, 6) <= 1.25, mh, len(heavy), 3 if old else 9)
rule(7, f"{sum(low(r[4], r[5]) for r in rare)} node counts clearly lower, average {mean(rare, 4):+.1f} points, energy x{mean(rare, 8):.3f}, delay {mean(rare, 7):+.2f} s",
     not any(low(r[4], r[5]) for r in rare) and mean(rare, 8) < 1 and mean(rare, 7) <= 0.3, mr, len(rare), 9)
