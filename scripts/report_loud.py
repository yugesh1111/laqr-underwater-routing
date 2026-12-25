#!/usr/bin/env python3
"""Rules and tables of docs/41: the base paper's settings with buoy notices 12 dB louder than the sensors and heard beyond 150 m.

Usage: python3 scripts/report_loud.py [table ...]        print the tables (default: all)
       python3 scripts/report_loud.py --fill FILE        renew every block between <!-- table:NAME --> and <!-- end --> in FILE

Tables: rules main rare paper45 rare45 level same noq sim2. Differences are paired by seed; +- is the 95% interval (Student t) over the runs.
A rule with missing runs is marked as not final.
"""
import collections
import contextlib
import csv
import io
import math
import re
import statistics as st
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
R = ROOT / "ns3_port/results/paper_tests/v6_loud"
NAME = {"QLFR (base paper)": "qlfr", "LAQR-E v4 (ours)": "v4", "LAQR-E v6 (ours)": "v6", "QLFR + recovery parts of v6": "Q+", "DBR": "dbr",
        "LAQR-E v6 without Q-learning": "noq", "QLFR + 3 retries": "retry"}
SHOW = {"qlfr": "QLFR", "v4": "v4", "v6": "v6", "Q+": "Q+", "dbr": "DBR", "noq": "v6 without Q-learning", "old": "v6, old level", "retry": "QLFR + 3 retries", "retry99": "QLFR + 3 retries, target 99%", "qlfr99": "QLFR, target 99%"}
T95 = {1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365, 8: 2.306, 9: 2.262, 19: 2.093, 29: 2.045}
KV = ((.01, 3), (.05, 1), (.05, 3), (.05, 5), (.1, 3))
NODES = range(100, 501, 50)
MID = (.05, 3)


def half(x):
    n = len(x) - 1
    return T95.get(n, 2.262 if n > 9 else 12.706) * st.stdev(x) / math.sqrt(len(x)) if n > 0 else float("nan")


def load(name, into=None, rename=None):
    """{(k, speed, nodes): {protocol: {seed: row}}}"""
    d = collections.defaultdict(lambda: collections.defaultdict(dict)) if into is None else into
    f = R / f"{name}.csv"
    for r in csv.DictReader(f.open()) if f.exists() else ():
        x = {"pdr": 100 * float(r["pdr"]), "delay": float(r["delay_s"]), "p90": float(r["delay_p90_s"]), "energy": float(r["energy_J"]), "life": float(r["lifetime_s"]),
             "tx": float(r["tx_per_packet"])}
        d[float(r["k_s"]), float(r["speed_mps"]), int(r["nodes"])][rename or NAME[r["protocol"]]][r["seed"]] = x
    return d


NORMAL = load("retries", load("old_level", load("loud"), "old"))
RARE = load("retries_rare", load("old_level_rare", load("loud_rare"), "old"))
load("retries99", NORMAL, "retry99"), load("retries99_rare", RARE, "retry99"), load("qlfr99_rare", RARE, "qlfr99")  # QLFR with the delivery target P_th = 0.99 (section 5b)


def want(c, p="v6"):
    return 30 if c[2] <= 150 else 10


def seeds(x, a, b):
    return sorted(x[a].keys() & x[b].keys())


def mean(x, p, key):
    return st.mean(r[key] for r in x[p].values())


def diffs(x, a, b, key="pdr"):
    return [x[a][s][key] - x[b][s][key] for s in seeds(x, a, b)]


def ratio(x, a, b, key):
    s = seeds(x, a, b)
    return st.mean(x[a][i][key] for i in s) / st.mean(x[b][i][key] for i in s)


def low(x, a, b):
    d = diffs(x, a, b)
    return st.mean(d) < -0.5 and st.mean(d) + half(d) < 0


def have(d, cs, a, b):
    """The cases that have both protocols, and how many planned runs are missing."""
    got = [c for c in cs if len(seeds(d[c], a, b)) > 1]
    return got, sum(max(0, want(c) - len(seeds(d[c], a, b))) for c in cs)


def pm(x):
    return f"{st.mean(x):+.1f} +- {half(x):.1f}"


def table(head, rows):
    print("| " + " | ".join(head) + " |\n|" + "---|" * len(head))
    for r in rows:
        print("| " + " | ".join(r) + " |")
    print()


def rules():
    mid = [(*MID, n) for n in NODES]
    all45 = [(*kv, n) for kv in KV for n in NODES]
    rows = []

    def rule(no, d, cs, b, judge):
        got, missing = have(d, cs, "v6", b)
        if not got:
            rows.append([str(no), "not run yet", ""])
            return
        text, ok = judge(d, got)
        rows.append([str(no), ("passed" if ok else "missed") + f" so far, {missing} runs missing" if missing else "**Passed**" if ok else "**Missed**", text])

    def gain(d, c, b):
        return st.mean(diffs(d[c], "v6", b))

    def avg(d, cs, b, key):
        return st.mean(ratio(d[c], "v6", b, key) for c in cs)

    def names(d, cs, b):
        bad = [f"{c[2]} nodes {pm(diffs(d[c], 'v6', b))}" for c in cs if low(d[c], "v6", b)]
        return f"clearly lower at {len(bad)} node counts" + (f" ({'; '.join(bad)})" if bad else "")

    def r1(d, cs):
        g = {c[2]: gain(d, c, "v4") for c in cs}
        return f"100 nodes {pm(diffs(d[cs[0]], 'v6', 'v4'))} points; lowest at any node count {min(g.values()):+.1f}", g.get(100, -1) > 0 and min(g.values()) >= -0.5

    def r2(d, cs):
        x = [ratio(d[c], "v6", "v4", "energy") for c in cs]
        return f"energy x{min(x):.2f} to x{max(x):.2f}", max(x) <= 0.9

    def r3(d, cs):
        x = [ratio(d[c], "v6", "v4", "delay") for c in cs]
        return f"delay x{min(x):.2f} to x{max(x):.2f}", max(x) <= 1.05

    def r4(d, cs):
        dd = st.mean(st.mean(diffs(d[c], "v6", "v4", "delay")) for c in cs)
        e = avg(d, cs, "v4", "energy")
        return f"{names(d, cs, 'v4')}; energy x{e:.2f}, delay {dd:+.2f} s", not any(low(d[c], "v6", "v4") for c in cs) and e < 1 and dd <= 0.3

    def r5(d, cs):
        x = [diffs(d[c], "v6", "qlfr") for c in cs]
        up = sum(st.mean(i) - half(i) > 0 for i in x)
        return f"higher beyond the interval in {up} of {len(cs)}; {min(map(st.mean, x)):+.1f} to {max(map(st.mean, x)):+.1f} points", up == len(cs)

    def r6(d, cs):
        e, li = ([ratio(d[c], "v6", "qlfr", k) for c in cs] for k in ("energy", "life"))
        return (f"energy x{st.mean(e):.2f} on average (x{min(e):.2f} to x{max(e):.2f}, less in {sum(i < 1 for i in e)} of {len(cs)}); lifetime x{st.mean(li):.2f} "
                f"(x{min(li):.2f} to x{max(li):.2f}, longer in {sum(i > 1 for i in li)} of {len(cs)})"), st.mean(e) < 1 < st.mean(li)

    def r78(most_energy, most_delay):
        def f(d, cs):
            e, t = avg(d, cs, "old", "energy"), avg(d, cs, "old", "delay")
            return f"{names(d, cs, 'old')}; energy x{e:.2f}, delay x{t:.2f}", not any(low(d[c], "v6", "old") for c in cs) and e < most_energy and t <= most_delay
        return f

    rule(1, NORMAL, mid, "v4", r1)
    rule(2, NORMAL, mid[2:], "v4", r2)
    rule(3, NORMAL, mid[2:], "v4", r3)
    rule(4, RARE, mid, "v4", r4)
    rule(5, NORMAL, all45, "qlfr", r5)
    rule(6, NORMAL, [c for c in all45 if c[2] >= 200], "qlfr", r6)
    rule(7, NORMAL, mid, "old", r78(0.8 + 1e-9, 1.0))
    rule(8, RARE, mid, "old", r78(1.0, 1.05))
    table(["Rule", "Result", "Measured"], rows)


def by_nodes(d):
    """k = 0.05 s, 3 m/s: every protocol by node count, then v6 against each."""
    who = ("qlfr", "dbr", "v4", "Q+", "old", "v6")
    for key, title, f in (("pdr", "Delivery, %", "{:.1f}"), ("delay", "Mean delay, s", "{:.2f}"), ("energy", "Energy, kJ", "{:.1f}"), ("life", "Lifetime, h", "{:.2f}")):
        scale = {"energy": 1000, "life": 3600}.get(key, 1)
        table([title] + [SHOW[p] for p in who], [[f"{n} nodes" + ("" if len(d[(*MID, n)]["v6"]) == want((0, 0, n)) else f" (n = {len(d[(*MID, n)]['v6'])})")]
                                                 + [f.format(mean(d[(*MID, n)], p, key) / scale) if len(d[(*MID, n)][p]) > 1 else "" for p in who] for n in NODES if len(d[(*MID, n)]["v6"]) > 1])
    rows = []
    for b in ("qlfr", "dbr", "v4", "Q+", "old"):
        cs, _ = have(d, [(*MID, n) for n in NODES], "v6", b)
        if cs:
            g = [st.mean(diffs(d[c], "v6", b)) for c in cs]
            rows.append([SHOW[b], f"{st.mean(g):+.1f} ({min(g):+.1f} to {max(g):+.1f})"]
                        + [f"x{st.mean(x):.2f} ({min(x):.2f}-{max(x):.2f})" for x in ([ratio(d[c], "v6", b, k) for c in cs] for k in ("delay", "energy", "life"))])
    table(["v6 against", "Delivery, points", "Delay", "Energy", "Lifetime"], rows)


def groups45(d):
    rows = []
    for kv in KV:
        for b in ("qlfr", "v4", "Q+"):
            cs, _ = have(d, [(*kv, n) for n in NODES], "v6", b)
            if cs:
                g = [st.mean(diffs(d[c], "v6", b)) for c in cs]
                rows.append([f"{kv[0]:g} s, {kv[1]:g} m/s" + (f" ({len(cs)} of 9 node counts)" if len(cs) < 9 else ""), SHOW[b],
                             f"{min(mean(d[c], b, 'pdr') for c in cs):.1f}-{max(mean(d[c], b, 'pdr') for c in cs):.1f}%", f"{min(mean(d[c], 'v6', 'pdr') for c in cs):.1f}-{max(mean(d[c], 'v6', 'pdr') for c in cs):.1f}%",
                             f"{min(g):+.1f} to {max(g):+.1f}"] + [f"x{min(x):.2f}-{max(x):.2f}" for x in ([ratio(d[c], "v6", b, k) for c in cs] for k in ("delay", "energy", "life"))])
    table(["k, speed", "Compared with", "Its delivery", "v6's delivery", "Points", "Delay", "Energy", "Lifetime"], rows)
    for b in ("qlfr", "v4", "Q+"):
        for title, keep in (("all node counts", lambda n: True), ("200-500 nodes", lambda n: n >= 200), ("100 and 150 nodes", lambda n: n < 200)):
            cs, _ = have(d, [(*kv, n) for kv in KV for n in NODES if keep(n)], "v6", b)
            if not cs:
                continue
            x = [diffs(d[c], "v6", b) for c in cs]
            up, down = sum(st.mean(i) - half(i) > 0 for i in x), sum(st.mean(i) + half(i) < 0 for i in x)
            print(f"- v6 against {SHOW[b]}, {title}, {len(cs)} settings: {st.mean(map(st.mean, x)):+.1f} points, higher beyond the interval in {up}, lower in {down}; "
                  + ", ".join(f"{t} x{st.mean(ratio(d[c], 'v6', b, k) for c in cs):.2f}" for t, k in (("delay", "delay"), ("energy", "energy"), ("lifetime", "life"))) + ".")
    print()


def level():
    """How loud must the buoys be? v6 at k = 0.05 s, 3 m/s on seeds 510-519."""
    L = [("123 dB, heard up to 150 m (like the sensors)", load("level_123_cut")), ("126 dB, heard up to 150 m (old level)", load("old_level")),
         ("123 dB, no range cut", load("level_123")), ("129 dB, no range cut", load("level_129")), ("135 dB, no range cut (now)", load("loud"))]
    rows = []
    for n in (100, 300, 500):
        c = (*MID, n)
        q = {s: r for s, r in NORMAL[c]["qlfr"].items() if int(s) < 520}
        for t, d in L:
            x = {s: r for s, r in d[c]["v6"].items() if int(s) < 520}
            if len(x) > 1 and len(q) > 1:
                m = lambda k: st.mean(r[k] for r in x.values())  # noqa: E731
                z = lambda k: st.mean(r[k] for r in q.values())  # noqa: E731
                rows.append([f"{n}", t, f"{m('pdr'):.1f}%", f"{m('delay'):.2f} s", f"{m('energy') / 1000:.1f} kJ", f"x{m('delay') / z('delay'):.2f}", f"x{m('energy') / z('energy'):.2f}",
                             f"x{m('life') / z('life'):.2f}"])
    table(["Nodes", "Notices of the buoys", "Delivery", "Delay", "Energy", "Delay against QLFR", "Energy", "Lifetime"], rows)


def same():
    d = collections.defaultdict(list)
    f = R / "same_packets.csv"
    for r in csv.DictReader(f.open()) if f.exists() else ():
        d[r["a"], r["b"], int(r["nodes"])].append((float(r["both"]), float(r["delay_a"]), float(r["delay_b"])))
    rows = []
    for (a, b, n), x in sorted(d.items(), key=lambda i: (i[0][2], i[0][:2])):
        if "laqr_v6" in (a, b) and len(x) > 1:
            other, i, j = (b, 1, 2) if a == "laqr_v6" else (a, 2, 1)
            dif = [r[i] - r[j] for r in x]
            rows.append([str(n), {"qlfr95": "QLFR", "laqr_v4": "v4", "qlfr_v6": "Q+"}[other], f"{st.mean(r[0] for r in x):.0f}", f"{st.mean(r[j] for r in x):.2f} s",
                         f"{st.mean(r[i] for r in x):.2f} s", f"{st.mean(dif):+.2f} +- {half(dif):.2f} s"])
    table(["Nodes", "Compared with", "Common packets", "Its delay", "v6", "Difference"], rows)


def noq():
    rows = []
    for t, d in (("normal packets", NORMAL), ("rare collisions", RARE)):
        cs, _ = have({c: x for c, x in d.items() if "noq" in x} or d, [(*MID, n) for n in NODES], "v6", "noq")
        cs = [c for c in cs if len(d[c]["noq"]) > 1]
        if cs:
            x = [diffs(d[c], "v6", "noq") for c in cs]
            rows.append([t, f"{st.mean(map(st.mean, x)):+.1f} ({min(map(st.mean, x)):+.1f} to {max(map(st.mean, x)):+.1f})",
                         f"{sum(st.mean(i) - half(i) > 0 for i in x)} / {sum(st.mean(i) + half(i) < 0 for i in x)} of {len(cs)}"]
                        + [f"x{st.mean(ratio(d[c], 'v6', 'noq', k) for c in cs):.2f}" for k in ("delay", "energy", "life")])
    table(["k = 0.05 s, 3 m/s", "v6 against v6 without Q-learning, points", "Higher / lower beyond the interval", "Delay", "Energy", "Lifetime"], rows)


def sim2():
    d = collections.defaultdict(lambda: collections.defaultdict(dict))
    f = ROOT / "second_sim/results/sim2_v6_loud.csv"
    for r in csv.DictReader(f.open()) if f.exists() else ():
        d[int(r["case"].split("_")[1])][{"laqr_v4": "v4", "laqr_v6": "v6", "qlfr_v6": "Q+"}.get(r["protocol"], r["protocol"])][r["seed"]] = {
            "pdr": 100 * float(r["pdr"]), "delay": float(r["delay"]), "energy": float(r["energy_used"]), "life": float(r["lifetime"])}
    rows = []
    for n in sorted(d):
        x = d[n]
        if all(len(x[p]) > 1 for p in ("qlfr", "v4", "v6", "Q+")):
            rows.append([f"{n}" + (f" (n = {len(x['v6'])})" if len(x["v6"]) < 10 else "")] + [f"{mean(x, p, 'pdr'):.1f}%, {mean(x, p, 'delay'):.2f} s" for p in ("qlfr", "v4", "Q+", "v6")]
                        + [pm(diffs(x, "v6", "qlfr"))] + [f"x{ratio(x, 'v6', 'qlfr', k):.2f}" for k in ("delay", "energy", "life")])
    table(["Nodes", "QLFR", "v4", "Q+", "v6", "v6 against QLFR, points", "Delay", "Energy", "Lifetime"], rows)


def retries():
    """QLFR with up to 3 plain retries (section 5), k = 0.05 s, 3 m/s."""
    rows = []
    for t, d in (("Normal packets", NORMAL), ("Rare collisions", RARE)):
        for n in NODES:
            x = d[(*MID, n)]
            if all(len(x[p]) > 1 for p in ("qlfr", "retry", "v6")):
                rows.append([f"{t}, {n} nodes"] + [f"{mean(x, p, 'pdr'):.1f}%, {mean(x, p, 'delay'):.2f} s, {mean(x, p, 'energy') / 1000:.{1 if d is NORMAL else 2}f} kJ" for p in ("qlfr", "retry", "v6")]
                            + [pm(diffs(x, "v6", "retry"))] + [f"x{ratio(x, 'v6', 'retry', k):.2f}" for k in ("delay", "energy", "life")])
    table(["Setting", "QLFR", "QLFR + 3 retries", "v6", "v6 against QLFR + 3 retries, points", "Delay", "Energy", "Lifetime"], rows)


def target():
    """QLFR with the delivery target 0.99 instead of the paper's 0.95 (section 5b), k = 0.05 s, 3 m/s."""
    f = lambda x, p: f"{mean(x, p, 'pdr'):.1f}%, {mean(x, p, 'delay'):.2f} s, {mean(x, p, 'energy') / 1000:.2f} kJ"  # noqa: E731
    for t, d, a, b in (("Normal packets: QLFR + 3 retries", NORMAL, "retry", "retry99"), ("Rare collisions: QLFR without retries", RARE, "qlfr", "qlfr99"), ("Rare collisions: QLFR + 3 retries", RARE, "retry", "retry99")):
        rows = []
        for n in NODES:
            x = d[(*MID, n)]
            if all(len(x[p]) > 1 for p in (a, b, "v6")):
                rows.append([str(n), f(x, a), f(x, b), f(x, "v6"), pm(diffs(x, "v6", b))] + [f"x{ratio(x, 'v6', b, k):.2f}" for k in ("delay", "energy", "life")])
        if rows:
            table([t + ", nodes", "target 95% (the paper's)", "target 99%", "v6", "v6 against target 99%, points", "Delay", "Energy", "Lifetime"], rows)


ALL = {"rules": rules, "main": lambda: by_nodes(NORMAL), "rare": lambda: by_nodes(RARE), "paper45": lambda: groups45(NORMAL), "rare45": lambda: groups45(RARE), "level": level, "same": same,
       "noq": noq, "sim2": sim2, "retries": retries, "target": target}


def text(name):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        ALL[name]()
    body = out.getvalue().strip()
    return body if re.search(r"\d\.\d", body) else "Not run yet."


if __name__ == "__main__":
    if sys.argv[1:2] == ["--fill"]:
        doc = Path(sys.argv[2])
        s, n = re.subn(r"(<!-- table:(\w+) -->\n).*?(<!-- end -->)", lambda m: f"{m[1]}{text(m[2])}\n{m[3]}", doc.read_text(), flags=re.S)
        doc.write_text(s)
        print(f"{n} tables renewed in {doc}")
    else:
        for t in sys.argv[1:] or ALL:
            print(f"### {t}\n\n{text(t)}\n")
