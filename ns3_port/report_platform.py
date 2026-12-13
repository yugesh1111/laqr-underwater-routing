"""Cross-platform reproduction check. Standard library only.

Usage: python3 report_platform.py   (writes results/ns3_platform_check.md)

The paper's final evaluation (results/ns3_eval_v2.csv) was run on Linux (GCC, libstdc++). The retry-suppression
evaluation (now results/macos/ns3_eval_suppress.csv) re-ran LAQR-E, QLFR+R and QLFR-SR without suppression on macOS
(Clang, libc++) with the same scenarios, seeds and settings. The two standard libraries draw different random
numbers from the same seed, so individual runs differ; the question is whether the conclusions do.

For every seed set (eval 0-9, fresh 200-209, K = 5) and each of the 8 scenarios it reports
 (1) each protocol's mean delivery and energy on both platforms, and their difference;
 (2) the paired verdict of LAQR-E against QLFR+R and against QLFR-SR on each platform (Holm-corrected within
     each platform's 48 comparisons; energy by the 95% CI of the paired ratio), and whether they agree.
"""
import csv
import math
import statistics as st
from pathlib import Path

import importlib.util

R = Path(__file__).resolve().parent / "results"
spec = importlib.util.spec_from_file_location("res", Path(__file__).resolve().parent / "report_eval_suppress.py")
res = importlib.util.module_from_spec(spec)
import sys

sys.argv = [sys.argv[0], str(R / "ns3_eval_suppress.csv")]
spec.loader.exec_module(res)

VARS = ["laqr_e", "qlfr_r", "qlfr_h2r"]
SETS = [s for s, _ in res.SETS]


def load(path):
    return [r for r in csv.DictReader(open(path)) if r["pdr"] and r["variant"] in VARS and r["seedset"] in SETS]


mac = load(R / "macos" / "ns3_eval_suppress.csv")
lin = load(R / "ns3_eval_v2.csv")


def verdicts(rows):
    res.rows = rows
    items = []
    for ss in SETS:
        for lab, pred in res.SCEN:
            for b in ("qlfr_r", "qlfr_h2r"):
                c = res.compare(ss, pred, "laqr_e", b)
                c.update(ss=ss, lab=lab, b=b)
                items.append(c)
    res.holm(items)
    for c in items:
        sig = c["p_holm"] < 0.05
        d = "higher" if sig and c["dp"][0] > 0 else ("lower" if sig else "same")
        lo, hi = c["er"][0] - c["er"][1], c["er"][0] + c["er"][1]
        e = "less" if hi < 1 else ("more" if lo > 1 else "same")
        c["v"] = (d, e)
    return {(c["ss"], c["lab"], c["b"]): c for c in items}


def means(rows, ss, pred, v):
    s = res.per_seed(ss, pred, v) if False else None
    return None


def mean_of(rows, ss, pred, v, k):
    res.rows = rows
    ps = res.per_seed(ss, pred, v)
    return st.mean(x[k] for x in ps.values()) if ps else float("nan")


out = ["# Cross-platform reproduction check (Linux/GCC vs macOS/Clang)", "",
       "Linux rows: `ns3_eval_v2.csv` (the paper's final evaluation). macOS rows: the variants without suppression in "
       "`macos/ns3_eval_suppress.csv`. Same scenarios, seeds, settings and randomised ACK timeout; the standard libraries "
       "draw different random numbers, so runs differ individually.", ""]

# (1) absolute means
out += ["## 1. Mean delivery (PDR) and energy, both platforms", "",
        "| Seed set | Scenario | Protocol | PDR Linux | PDR macOS | Δ (points) | Energy Linux (J) | Energy macOS (J) | Ratio |",
        "|---|---|---|---|---|---|---|---|---|"]
dpdr, erat = [], []
for ss in SETS:
    for lab, pred in res.SCEN:
        for v in VARS:
            pl, pm = mean_of(lin, ss, pred, v, 0), mean_of(mac, ss, pred, v, 0)
            el, em = mean_of(lin, ss, pred, v, 1), mean_of(mac, ss, pred, v, 1)
            dpdr.append(100 * (pm - pl))
            erat.append(em / el)
            out.append(f"| {ss} | {lab} | {res.NAMES[v]} | {pl:.3f} | {pm:.3f} | {100 * (pm - pl):+.1f} | {el:.0f} | {em:.0f} | {em / el:.3f} |")
out += ["", f"Over all {len(dpdr)} cells: |ΔPDR| mean {st.mean(abs(x) for x in dpdr):.2f} points, max {max(abs(x) for x in dpdr):.1f}; "
        f"energy ratio {min(erat):.3f}–{max(erat):.3f}.", ""]

# (2) verdict agreement
vl, vm = verdicts(lin), verdicts(mac)
agree_d = agree_e = 0
rows = []
for k in vl:
    a, b = vl[k]["v"], vm[k]["v"]
    agree_d += a[0] == b[0]
    agree_e += a[1] == b[1]
    rows.append(f"| {k[0]} | {k[1]} | {res.NAMES[k[2]]} | {vl[k]['dp'][0]:+.1f} ± {vl[k]['dp'][1]:.1f} | {a[0]} / {a[1]} | "
                f"{vm[k]['dp'][0]:+.1f} ± {vm[k]['dp'][1]:.1f} | {b[0]} / {b[1]} | {'✓' if a == b else '✗'} |")
n = len(vl)
out += ["## 2. Do the paper's verdicts reproduce? LAQR-E against QLFR+R and QLFR-SR", "",
        f"Delivery verdicts agree in **{agree_d} of {n}**; energy verdicts agree in **{agree_e} of {n}**. "
        "A verdict is higher / same / lower delivery (Holm-corrected) and less / same / more energy.", "",
        "| Seed set | Scenario | Against | ΔPDR Linux | Verdict Linux | ΔPDR macOS | Verdict macOS | Same? |",
        "|---|---|---|---|---|---|---|---|"] + rows + [""]
lost = [k for k in vl if vl[k]["v"][0] != "lower" and vm[k]["v"][0] == "lower"]
out += [f"Comparisons where LAQR-E delivers significantly less on macOS but not on Linux: {len(lost)}.", ""]
(R / "ns3_platform_check.md").write_text("\n".join(out) + "\n")
print(f"cells {len(dpdr)}: |dPDR| mean {st.mean(abs(x) for x in dpdr):.2f} max {max(abs(x) for x in dpdr):.1f}; energy ratio {min(erat):.3f}-{max(erat):.3f}")
print(f"delivery verdicts agree {agree_d}/{n}; energy verdicts agree {agree_e}/{n}; new losses on macOS: {len(lost)}")
for k in vl:
    if vl[k]["v"] != vm[k]["v"]:
        print("differs:", k, "linux", vl[k]["v"], f"{vl[k]['dp'][0]:+.1f}", "mac", vm[k]["v"], f"{vm[k]['dp'][0]:+.1f}")
