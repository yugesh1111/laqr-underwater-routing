#!/usr/bin/env python3
"""Tables of the hard cases (docs/42): where LAQR-E v6 loses, is not usable, or costs too much.

Usage: python3 scripts/report_stress.py [--fill docs/42_stress_tests.md] [--file CSV]
Differences are paired by seed; "lower"/"higher" are significant after Holm's correction over the hard cases (the reference cases are not in the family).
"""
import collections
import contextlib
import csv
import io
import json
import re
import statistics as st
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "ns3_port"))
from holm import holm, paired_p, t95  # noqa: E402

FILE = ROOT / "ns3_port/results/paper_tests/v6_loud/stress.csv"
OURS, QLFR, RETRY, DBR = "LAQR-E v6 (ours)", "QLFR (base paper)", "QLFR + 3 retries", "DBR"
OTHERS = (QLFR, RETRY, DBR)
KEYS = ("pdr", "pdr_1s", "pdr_2s", "pdr_5s")
SHORT = {"thin network": "few nodes", "6 dB weaker": "all senders 6 dB weaker", "5 kbit/s": "5 kbit/s modem", "same moment": "all sources at the same moment", "failures": "40% of nodes and 2 buoys fail",
         "empty centre": "no nodes near the centre", "all at once": "20 sources, 1 buoy, 5 m/s"}


def load(f=FILE):
    d = collections.OrderedDict()
    for r in csv.DictReader(open(f)):
        d.setdefault((r["case"], int(r["nodes"])), {}).setdefault(r["protocol"], {})[r["seed"]] = {k: float(r[k]) for k in (*KEYS, "delay", "energy_used", "lifetime", "tx_per_pkt")}
    order = ["reference", "20 sources", "50 sources", "thin network", "10 m/s", "1 buoy", "failures", "6 dB weaker", "5 kbit/s", "same moment", "empty centre", "k = 0.01 s, 5 m/s", "all at once"]
    return collections.OrderedDict(sorted(d.items(), key=lambda x: (order.index(x[0][0]), x[0][1])))


def mean(x, k):
    return st.mean(r[k] for r in x.values())


def diff(x, other, k):
    s = sorted(x[OURS].keys() & x[other].keys())
    return [100 * (x[OURS][i][k] - x[other][i][k]) for i in s]


def ratio(x, other, k):
    """Ratio of the means. Runs in which one of the two delivered nothing have no delay (nan) and are left out for both."""
    seeds = [i for i in x[OURS].keys() & x[other].keys() if x[OURS][i][k] == x[OURS][i][k] and x[other][i][k] == x[other][i][k]]
    a, b = st.mean(x[OURS][i][k] for i in seeds), st.mean(x[other][i][k] for i in seeds)
    return a / b if b else float("nan")


def no_delivery(d):
    """Runs without any delivered packet: {(case, protocol): number}."""
    return {(name(c), p): n for c, x in d.items() for p, r in x.items() if (n := sum(v["pdr"] == 0 for v in r.values()))}


def judge(d):
    """{(other, key): {case: (mean, half width, verdict)}}, Holm over the hard cases for each protocol and deadline."""
    out = {}
    hard = [c for c in d if c[0] != "reference"]
    for o in OTHERS:
        for k in KEYS:
            ds = {c: diff(d[c], o, k) for c in d}
            adj = dict(zip(hard, holm([paired_p(ds[c]) for c in hard])))
            for c, x in ds.items():
                p = adj.get(c, paired_p(x))  # a reference case is judged alone
                m = st.mean(x)
                h = t95(len(x)) * st.stdev(x) / len(x) ** 0.5
                out.setdefault((o, k), {})[c] = (m, h, "higher" if p < 0.05 and m > 0 else "lower" if p < 0.05 and m < 0 else "")
    return out


def name(c):
    return f"{SHORT.get(c[0], c[0])}, {c[1]} nodes"


def table(head, rows):
    print("| " + " | ".join(head) + " |\n|" + "---|" * len(head))
    for r in rows:
        print("| " + " | ".join(r) + " |")
    print()


def summary(d):
    j = judge(d)
    hard = [c for c in d if c[0] != "reference"]
    pick = lambda o, k, v: [name(c) for c in hard if j[o, k][c][2] == v]  # noqa: E731
    return {
        "runs": sum(len(p) for x in d.values() for p in x.values()), "cases": len(hard),
        "higher": {o: len(pick(o, "pdr", "higher")) for o in OTHERS}, "lower": {o: pick(o, "pdr", "lower") for o in OTHERS},
        "below80": {name(c): round(100 * mean(d[c][OURS], "pdr"), 1) for c in hard if mean(d[c][OURS], "pdr") < 0.8},
        "energy15": {name(c): round(ratio(d[c], QLFR, "energy_used"), 2) for c in d if ratio(d[c], QLFR, "energy_used") > 1.5},
        "delay2": {name(c): round(ratio(d[c], QLFR, "delay"), 2) for c in d if ratio(d[c], QLFR, "delay") > 2},
        "nothing": {f"{c}, {p}": n for (c, p), n in no_delivery(d).items()},
        "late": {o: {k: [name(c) for c in d if j[o, k][c][2] == "lower"] for k in KEYS[1:]} for o in OTHERS},
        "cells": {name(c): {"v6": round(100 * mean(d[c][OURS], "pdr"), 1), "qlfr": round(100 * mean(d[c][QLFR], "pdr"), 1), "retry": round(100 * mean(d[c][RETRY], "pdr"), 1),
                            "dbr": round(100 * mean(d[c][DBR], "pdr"), 1), "e": round(ratio(d[c], QLFR, "energy_used"), 2), "dr": round(ratio(d[c], QLFR, "delay"), 2)} for c in d}}


def main_table(d):
    j = judge(d)
    rows = []
    for c, x in d.items():
        v = lambda o: f"{j[o, 'pdr'][c][0]:+.1f} +- {j[o, 'pdr'][c][1]:.1f}" + (" **lower**" if j[o, "pdr"][c][2] == "lower" else " (n.s.)" if not j[o, "pdr"][c][2] else "")  # noqa: E731
        rows.append([name(c), *(f"{100 * mean(x[p], 'pdr'):.1f}%" for p in (QLFR, RETRY, DBR, OURS)), v(QLFR), v(RETRY), v(DBR), f"x{ratio(x, QLFR, 'delay'):.2f}", f"x{ratio(x, QLFR, 'energy_used'):.2f}",
                     f"x{ratio(x, RETRY, 'energy_used'):.2f}", f"x{ratio(x, QLFR, 'lifetime'):.2f}"])
    table(["Case", "QLFR", "QLFR + 3 retries", "DBR", "v6", "v6 - QLFR", "v6 - QLFR + 3 retries", "v6 - DBR", "Delay / QLFR", "Energy / QLFR", "Energy / QLFR + 3 retries", "Lifetime / QLFR"], rows)


def deadlines(d):
    j = judge(d)
    rows = []
    for c, x in d.items():
        cell = lambda k: (f"{100 * mean(x[QLFR], k):.1f} / {100 * mean(x[RETRY], k):.1f} / {100 * mean(x[DBR], k):.1f} / {100 * mean(x[OURS], k):.1f}"  # noqa: E731
                          + "".join(f", **lower than {n}**" for o, n in ((QLFR, "QLFR"), (RETRY, "QLFR + 3 retries"), (DBR, "DBR")) if j[o, k][c][2] == "lower"))
        rows.append([name(c), cell("pdr_1s"), cell("pdr_2s"), cell("pdr_5s")])
    table(["Case (QLFR / QLFR + 3 retries / DBR / v6, % of all packets)", "within 1 s", "within 2 s", "within 5 s"], rows)


if __name__ == "__main__":
    a = sys.argv[1:]
    d = load(a[a.index("--file") + 1] if "--file" in a else FILE)
    parts = {"stress": main_table, "deadlines": deadlines}
    if "--fill" in a:
        doc = Path(a[a.index("--fill") + 1])

        def text(m):
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                parts[m[2]](d)
            return f"{m[1]}{out.getvalue().strip()}\n{m[3]}"
        s, n = re.subn(r"(<!-- table:(\w+) -->\n).*?(<!-- end -->)", text, doc.read_text(), flags=re.S)
        doc.write_text(s)
        print(n, "tables renewed")
    else:
        for f in parts.values():
            f(d)
        print(json.dumps(summary(d), indent=1))
