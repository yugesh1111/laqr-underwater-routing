#!/usr/bin/env python3
"""Tables of docs/39 (v6) and docs/38 (v5) from the result files.

Usage: python3 scripts/report_final.py [v6|v5] [table ...]     print the tables
       python3 scripts/report_final.py v6 --fill FILE          renew every block between <!-- table:NAME --> and <!-- end --> in FILE

Tables: paper45 rare45 same buoys short real heavy harsh lqt2or ablation recorded cw sim2 (default: all). Only numbers, no conclusions.
Differences are paired by seed; +- is the 95% interval (Student t) over the runs. A case with fewer runs than planned is marked (n = ...).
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

V = sys.argv[1] if len(sys.argv) > 1 else "v6"
ROOT = Path(__file__).resolve().parent.parent
R = ROOT / "ns3_port/results"
OLD = V == "v5"
Q, W, N, P = "qlfr95", "laqr_v4", f"laqr_{V}", f"qlfr_{V}"
PAPER = {"QLFR (base paper)": Q, "LAQR-E v4 (ours)": W, f"LAQR-E {V} (ours)": N, "DBR": "dbr",
         f"LAQR-E {V} without Q-learning": f"{V}_fixed_rule",
         "QLFR + our recovery parts" if OLD else f"QLFR + recovery parts of {V}": P}
SHOW = {Q: "QLFR", W: "v4", "laqr_v5": "v5", N: V, P: "Q+", "dbr": "DBR", "lqt2or": "LQ-T2OR", f"lqt2or_{V}": "LQ-T2OR + parts"}
T95 = {1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365, 8: 2.306, 9: 2.262, 19: 2.093, 29: 2.045}


def half(x):
    n = len(x) - 1
    return T95.get(n, 2.262 if n > 9 else 12.706) * st.stdev(x) / math.sqrt(len(x)) if n > 0 else float("nan")


def load(name):
    """{case: {variant: {seed: row}}}, case = (experiment, scenario, nodes, sources, speed, K, extra)"""
    d = collections.defaultdict(lambda: collections.defaultdict(dict))
    f = R / f"ns3_{V}_{name}.csv"
    if f.exists():
        for r in csv.DictReader(f.open()):
            r = {**r, "pdr": 100 * float(r["pdr"])}
            d[r["experiment"], r["scenario"], int(r["nodes"]), int(r["sources"]), r["speed"], r["fadingK"], r["extra"]][r["variant"]][r["seed"]] = r
    return d


def load_paper(name):
    """{(k, speed, nodes): {variant: {seed: row}}} with the column names of the other files"""
    d = collections.defaultdict(lambda: collections.defaultdict(dict))
    f = R / "paper_tests" / V / f"{name}.csv"
    if f.exists():
        for r in csv.DictReader(f.open()):
            life = next(c for c in r if "life" in c)
            r = {**r, "pdr": 100 * float(r["pdr"]), "delay": r["delay_s"], "energy_used": r["energy_J"], "lifetime": r[life]}
            d[float(r["k_s"]), float(r["speed_mps"]), int(r["nodes"])][PAPER.get(r["protocol"], r["protocol"])][r["seed"]] = r
    return d


def mean(x, key):
    return st.mean(float(r[key]) for r in x.values())


def diffs(x, a, b, key="pdr"):
    """New minus old for every seed both have."""
    return [float(x[a][s][key]) - float(x[b][s][key]) for s in sorted(x[a].keys() & x[b].keys())]


def ratio(x, a, b, key):
    s = x[a].keys() & x[b].keys()
    return st.mean(float(x[a][i][key]) for i in s) / st.mean(float(x[b][i][key]) for i in s)


def complete(x, names):
    return all(len(x.get(n, {})) > 1 for n in names)


def pm(x):
    return f"{st.mean(x):+.1f} +- {half(x):.1f}"


def table(head, rows):
    print("| " + " | ".join(head) + " |\n|" + "---|" * len(head))
    for r in rows:
        print("| " + " | ".join(r) + " |")
    print()


def cases(d, label, order, planned, who=(Q, W, N, P)):
    """One row per case: delivery and delay of every version, then the new version against v4."""
    rows, skipped = [], 0
    for c in sorted(d, key=order):
        x = d[c]
        if not complete(x, who):
            skipped += 1
            continue
        n, want = len(diffs(x, N, W)), planned(c)
        rows.append([label(c) + (f" (n = {n} of {want})" if n < want else "")]
                    + [f"{mean(x[v], 'pdr'):.1f}%, {mean(x[v], 'delay'):.1f} s" for v in who]
                    + [pm(diffs(x, N, W)), f"x{ratio(x, N, W, 'delay'):.2f}", f"x{ratio(x, N, W, 'energy_used'):.2f}", f"x{ratio(x, N, W, 'lifetime'):.2f}"])
    table(["Case"] + [SHOW[v] for v in who] + [f"{V} against v4, points", "Delay", "Energy", "Lifetime"], rows)
    if skipped:
        print(f"({skipped} cases not run yet)\n")


def group(d, a, b, keep=lambda c: True):
    """Average over the cases with the range over the cases; +- over the seeds every case has."""
    C = [c for c in d if keep(c) and complete(d[c], (a, b))]
    if not C:
        return ["not run yet"] + [""] * 2
    per = [st.mean(diffs(d[c], a, b)) for c in C]
    seeds = set.intersection(*(d[c][a].keys() & d[c][b].keys() for c in C))
    avg = [st.mean(d[c][a][s]["pdr"] - d[c][b][s]["pdr"] for c in C) for s in seeds]
    ci = f" +- {half(avg):.1f}" if len(avg) > 1 else ""
    return [f"{st.mean(per):+.1f}{ci} ({min(per):+.1f} to {max(per):+.1f}), {len(C)} cases", f"x{st.mean(ratio(d[c], a, b, 'delay') for c in C):.2f}",
            f"x{st.mean(ratio(d[c], a, b, 'energy_used') for c in C):.2f}"]


def verdicts(d, a, b, names, keep=lambda c: True):
    """How many cases differ by more than their 95% interval, and which are clearly lower (docs/39, section 4)."""
    up, down, low = 0, 0, []
    for c in d:
        if keep(c) and complete(d[c], (a, b)):
            x = diffs(d[c], a, b)
            m, h = st.mean(x), half(x)
            up, down = up + (m - h > 0), down + (m + h < 0)
            low += [f"{names(c)} {m:+.1f} +- {h:.1f}"] if m < -0.5 and m + h < 0 else []
    return f"Delivery is higher beyond the interval in {up} and lower in {down}; clearly lower (section 4) in {len(low)}{': ' + '; '.join(low) if low else ''}."


def average(d, a, b, names, keep=lambda c: True):
    g = group(d, a, b, keep)
    print(f"- {SHOW[a]} against {SHOW[b]}: " + ("not run yet" if not g[1] else f"{g[0]}, delay {g[1]}, energy {g[2]}. " + verdicts(d, a, b, names, keep)))


# ---- paper's setting
def paper45(name):
    d = load_paper(name)
    span = lambda x, f="{:.1f}": f"{f.format(min(x))}-{f.format(max(x))}"  # noqa: E731
    rows = []
    for k, v in ((.01, 3), (.05, 1), (.05, 3), (.05, 5), (.1, 3)):
        C = [c for c in sorted(d) if c[:2] == (k, v) and complete(d[c], (Q, W, N, P))]
        if not C:
            continue
        rows.append([f"{k:g} s, {v:g} m/s" + (f" ({len(C)} of 9 node counts)" if len(C) < 9 else "")]
                    + [span([mean(d[c][p], "pdr") for c in C]) + "%" for p in (Q, W, N, P)]
                    + ["{:+.1f} to {:+.1f}".format(*(f(st.mean(diffs(d[c], N, W)) for c in C) for f in (min, max)))]
                    + ["x" + span([ratio(d[c], N, b, key) for c in C], "{:.2f}") for b in (W, Q, P) for key in ("delay", "energy_used")])
    table(["k, speed", "Delivery QLFR", "v4", V, "Q+", f"{V} against v4, points", f"Delay {V}/v4", f"Energy {V}/v4", f"Delay {V}/QLFR", f"Energy {V}/QLFR",
           f"Delay {V}/Q+", f"Energy {V}/Q+"], rows)
    label = lambda c: f"{c[2]} nodes, k {c[0]:g}, {c[1]:g} m/s"  # noqa: E731
    for b in (W, Q, P):
        average(d, N, b, label)
    print("- Lifetime against v4 by node count:", ", ".join(f"{n}: x{st.mean(ratio(d[c], N, W, 'lifetime') for c in d if c[2] == n and complete(d[c], (N, W))):.2f}"
                                                            for n in sorted({c[2] for c in d})))
    average(d, N, "dbr", label)
    dbr = [mean(d[c]["dbr"], "pdr") for c in d if len(d[c]["dbr"]) > 1]
    print(f"- DBR delivers {min(dbr):.1f}-{max(dbr):.1f}%." if dbr else "")


def same():
    d = collections.defaultdict(list)
    f = R / "paper_tests" / V / "same_packets.csv"
    for r in csv.DictReader(f.open()) if f.exists() else ():
        d[r["a"], r["b"], int(r["nodes"])].append((float(r["both"]), float(r["delay_a"]), float(r["delay_b"])))
    rows = []
    for (a, b, n), x in sorted(d.items()):
        if N in (a, b) and len(x) > 1:
            other = b if a == N else a
            i, j = (1, 2) if a == N else (2, 1)
            dif = [r[i] - r[j] for r in x]
            rows.append([f"{n}", SHOW.get(other, other), f"{st.mean(r[0] for r in x):.0f}", f"{st.mean(r[j] for r in x):.2f} s", f"{st.mean(r[i] for r in x):.2f} s",
                         f"{st.mean(dif):+.2f} +- {half(dif):.2f} s"])
    table(["Nodes", "Compared with", "Common packets", "Its delay", f"{V}", "Difference"], rows)


# ---- our setting
def buoys():
    def name(c):
        s = re.search(r"nSinks=(\d+)", c[6]).group(1)
        return (f"{c[2]} nodes{', 600 m cube' if 'area=600' in c[6] else ''}, {s} buoy{'s' if s != '1' else ''}{', no fading' if c[5] == '-1' else ''}"
                f"{', 3 vehicles' if 'auv' in c[1] else ''}")
    cases(load("buoys"), name, lambda c: (c[2], c[6], c[5]), lambda c: 10)


def short():
    cases(load("shortlist"), lambda c: f"{c[2]} nodes, {c[3]} sources, list of {c[6][-1]}", lambda c: (c[2], c[6]), lambda c: 30 if c[2] == 100 and not OLD else 10)


def real():
    kind = {"walk": "random movement", "fixed": "fixed sensors", "moored": "moored sensors, 0.3 m/s current", "floating": "floating sensors, 0.3 m/s current"}
    d = load("real")
    sensors = {c: x for c, x in d.items() if "nMobile" not in c[6]}
    cases(sensors, lambda c: f"{kind.get(c[1], c[1])}, {c[2]} nodes", lambda c: (c[2], c[1]), lambda c: 30 if c[2] == 100 and not OLD else 10)
    average(sensors, N, W, lambda c: f"{kind.get(c[1], c[1])}, {c[2]} nodes")
    average({c: x for c, x in d.items() if c not in sensors}, N, W, lambda c: f"{c[1]}, {c[2]} nodes")
    print("  (the second line: the same sensors with 3 moving vehicles added, kept out of the main results)\n")


def heavy():
    d = {c: x for c, x in load("harsh" if OLD else "heavy").items() if c[3] >= 10}
    cases(d, lambda c: f"{c[2]} nodes, {c[3]} sources{', no fading' if c[5] == '-1' else ''}", lambda c: (c[2], c[3], c[5]), lambda c: 30 if c[2] == 100 and not OLD else 10,
          (Q, W, N, P) if OLD else (Q, W, "laqr_v5", N, P))
    print("Transmissions per packet, v4 ->", V + ":", "; ".join(f"{c[2]}/{c[3]}{'' if c[5] != '-1' else ' no fading'}: {mean(d[c][W], 'tx_per_pkt'):.0f} -> {mean(d[c][N], 'tx_per_pkt'):.0f}"
                                                             for c in sorted(d) if complete(d[c], (W, N))), "\n")


HARSH = {"fail_nodes20": "20% of the nodes fail halfway", "fail_nodes40": "40% of the nodes fail halfway", "fail_buoys3": "3 of 5 buoys fail halfway",
         "hole100": "empty region, radius 100 m", "hole150": "empty region, radius 150 m", "shadow6": "rough sea, 6 dB, 5 rounds",
         "shadow10": "rough sea, 10 dB, 5 rounds", "depth2": "depth error 2 m", "depth10": "depth error 10 m",
         "clock2": "beacon times off by up to 2 s", "clock10": "beacon times off by up to 10 s"}


def harsh():
    d = {c: x for c, x in load("harsh").items() if c[0] == "harsh"}
    cases(d, lambda c: f"{HARSH.get(c[1], c[1])}, {c[2]} nodes", lambda c: (list(HARSH).index(c[1]) if c[1] in HARSH else 99, c[2]), lambda c: 30 if c[2] == 150 and not OLD else 10)
    for b in (W, Q, P):
        average(d, N, b, lambda c: f"{HARSH.get(c[1], c[1])}, {c[2]} nodes")
    print()


def lqt2or():
    L = f"lqt2or_{V}"
    G = [("Main set", load("main"), lambda c: True), ("Fewer buoys", load("buoys"), lambda c: True), ("Harsh conditions", load("harsh"), lambda c: c[0] == "harsh"),
         ("20 and 50 sources", load("harsh"), lambda c: c[0] == "sources")]
    rows = [[n] + group(d, L, "lqt2or", k) + group(d, N, L, k) for n, d, k in G]
    table(["Group", "LQ-T2OR + parts against LQ-T2OR, points", "Delay", "Energy", f"{V} against LQ-T2OR + parts, points", "Delay", "Energy"], rows)


def ablation():
    d = load("ablation")
    C = sorted(d, key=lambda c: (c[2], c[3], c[6]))
    text = {"no_retry": "retries", "no_open": "open retries and thin-area rule", "no_notice": "delivery notices", "no_step_limit": "one-retry limit for nodes that step in",
            "fixed_rule": "Q-learning (depth and link quality only)", "no_thin": "thin-area rule", "no_gone_ids": "delivered packets named in data",
            "no_answer": '"delivered" answers', "no_buoy_repeat": "repeated buoy notices", "short_waits": "v4's waits (v5's shorter waits instead)",
            "long_waits": "shorter waits (v4's waits instead)", "discount": "no discount (0.8 instead)", "no_gate": "gate", "no_heard_rule": "one-sender rule",
            "with_gate": "(v5's gate added)", "data_links": "no links learned from forwards (added back)"}
    rows = []
    for v, t in text.items():
        v = f"{V}_{v}"
        if any(v in d[c] for c in C):
            has = [c for c in C if complete(d[c], (v, N))]
            rows.append([t] + [pm(diffs(d[c], v, N)) if c in has else "" for c in C]
                        + [f"x{st.mean(ratio(d[c], v, N, 'delay') for c in has):.2f}", f"x{st.mean(ratio(d[c], v, N, 'energy_used') for c in has):.2f}"] if has else [t, "not run yet"])
    names = [f"{c[2]} nodes, {c[3]} sources{', ' + c[6].replace('--', '') if c[6] else ''} (n = {len(d[c][N])})" for c in C]
    table([f"{V} without ..."] + names + ["Delay, average", "Energy, average"], rows)


def noq():
    """What Q-learning itself brings: the new version against the same without Q-learning (depth and link quality only)."""
    F = f"{V}_fixed_rule"
    a, b, m, u, h = load_paper(f"paper_{V}"), load_paper(f"paper_{V}_rare"), load("main"), load("buoys"), load("heavy")
    G = [(f"Paper, {t}, {v} m/s, {'k = 0.05 s' if v != 3 else 'k = 0.01, 0.05, 0.1 s'}", d, lambda c, v=v: c[1] == v) for d, t in ((a, "normal packets"), (b, "rare collisions")) for v in (1, 3, 5)]
    G += [("Ours, main cases", m, lambda c: True), ("Ours, 1 buoy", u, lambda c: "nSinks=1" in c[6]), ("Ours, 2 or 3 buoys", u, lambda c: "nSinks=1" not in c[6]),
          ("Heavy traffic", h, lambda c: True)]
    rows = []
    for n, d, k in G:
        C = [c for c in d if k(c) and complete(d[c], (N, F))]
        x = [(st.mean(diffs(d[c], N, F)), half(diffs(d[c], N, F))) for c in C]
        rows.append([n] + group(d, N, F, k) + [f"{sum(m - q > 0 for m, q in x)} / {sum(m + q < 0 for m, q in x)}"])
    table(["Group", f"{V} against {V} without Q-learning, points", "Delay", "Energy", "Cases higher / lower beyond the interval"], rows)


def recorded():
    tr, sc = load("trace"), load("scale")
    rows = [[n] + group(d, N, W, k) + group(d, N, Q, k) + group(d, N, P, k) for n, d, k in (
        ("Fading recorded at 7 sea sites, 300 nodes", tr, lambda c: True), ("300 nodes, 1, 3 or 10 buoys", sc, lambda c: c[2] == 300), ("1,000 nodes, 750 m cube", sc, lambda c: c[2] == 1000))]
    table(["Group"] + [h for b in ("v4", "QLFR", "Q+") for h in (f"{V} against {b}, points", "Delay", "Energy")], rows)
    for c in sorted(sc):
        if c[2] == 1000 and complete(sc[c], (Q, W, N, P)):
            print("- 1,000 nodes, " + ("no fading" if c[5] == "-1" else f"K = {c[5]}") + ":", ", ".join(f"{SHOW[v]} {mean(sc[c][v], 'pdr'):.1f}% {mean(sc[c][v], 'delay'):.2f} s" for v in (Q, W, N, P)))
    print()


def cw():
    d = load("cw")
    for b in (W, Q, P):
        average(d, N, b, lambda c: f"{c[2]} nodes, {c[3]} sources, {c[4]} m/s")
    print()


def sim2():
    d = collections.defaultdict(lambda: collections.defaultdict(dict))
    f = ROOT / f"second_sim/results/sim2_{V}.csv"
    for r in csv.DictReader(f.open()) if f.exists() else ():
        d[r["case"]][{"qlfr": Q}.get(r["protocol"], r["protocol"])][r["seed"]] = {**r, "pdr": 100 * float(r["pdr"])}
    key = lambda c: (c.split("_")[0], int(c.split("_")[1]), c)  # noqa: E731
    cases(d, lambda c: c.replace("_", ", "), key, lambda c: 10)
    five = [f"{c.replace('_', ', ')}: {mean(d[c]['laqr_v5'], 'pdr'):.1f}%" for c in sorted(d, key=key) if len(d[c]["laqr_v5"]) > 1]
    if five and not OLD:
        print("- v5 for comparison:", "; ".join(five), "\n")


ALL = {"paper45": lambda: paper45(f"paper_{V}"), "rare45": lambda: paper45(f"paper_{V}_rare"), "same": same, "buoys": buoys, "short": short, "real": real, "heavy": heavy,
       "harsh": harsh, "lqt2or": lqt2or, "ablation": ablation, "noq": noq, "recorded": recorded, "cw": cw, "sim2": sim2}


def text(name):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        ALL[name]()
    body = out.getvalue().strip()
    return body if re.search(r"\d\.\d", body) else "Not run yet."


if sys.argv[2:3] == ["--fill"]:
    doc = Path(sys.argv[3])
    s, n = re.subn(r"(<!-- table:(\w+) -->\n).*?(<!-- end -->)", lambda m: f"{m[1]}{text(m[2])}\n{m[3]}", doc.read_text(), flags=re.S)
    doc.write_text(s)
    print(f"{n} tables renewed in {doc}")
else:
    for t in sys.argv[2:] or ALL:
        print(f"### {t}\n\n{text(t)}\n")
