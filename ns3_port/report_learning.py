"""Learning curves and reaction to change (run_learning.sh). Standard library only.

Usage: python3 report_learning.py   (reads results/ns3_learning.csv; writes results/ns3_summary_learning.md and
results/ns3_learning_curves.csv, the seed-averaged delivery per round for plotting)

Per protocol and event, delivery per round of generation is averaged over the 20 seeds (5 packets per seed per round,
so 100 packets per point). Smoothed = 3-round moving average.
- Cold start: first round whose smoothed delivery reaches 97% of the settled level (mean of rounds 15-24).
- Event at round 25: pre = rounds 20-24, dip = rounds 25-29, settled after = rounds 40-49; recovery = first round >= 25
  whose smoothed delivery is within 3 points of the settled-after level; loss = paired difference (event - no event)
  in delivery over rounds 25-49, per seed, mean +/- 95% CI (t, 19 d.o.f.).
"""
import csv
import os
import math
import statistics as st
from pathlib import Path

R = Path(os.environ.get("LAQR_RESULTS", Path(__file__).resolve().parent / "results"))  # LAQR_RESULTS=results/macos reads the earlier macOS runs
PLAT = "macOS" if "macos" in R.parts else "Linux"
rows = [r for r in csv.DictReader(open(R / "ns3_learning.csv")) if r["pdr"] and r["curve"]]
NAMES = {"qlfr": "QLFR", "qlfr_r": "QLFR+R", "qlfr_h2r": "QLFR-SR", "qlar": "QLAR", "laqr_e": "LAQR-E", "laqr_e_s": "LAQR-E + suppression"}
EVENTS = ["none", "kill10", "killsink"]
T = 2.093  # t(0.975, 19)


def curve(r):
    return [float(x) if x not in ("nan", "") else float("nan") for x in r["curve"].split(";")]


def nanmean(xs):
    xs = [x for x in xs if not math.isnan(x)]
    return st.mean(xs) if xs else float("nan")


data = {}
for r in rows:
    data.setdefault((r["event"], r["variant"]), {})[r["seed"]] = curve(r)


def avg(ev, v):
    cs = list(data.get((ev, v), {}).values())
    if not cs:
        return []
    return [nanmean([c[i] for c in cs if i < len(c)]) for i in range(max(len(c) for c in cs))]


def smooth(c):
    return [nanmean(c[max(0, i - 1):i + 2]) for i in range(len(c))]


def ci(x):
    return st.mean(x), (T * st.stdev(x) / math.sqrt(len(x)) if len(x) > 1 else float("nan"))


out = ["# Learning curves and reaction to change", "",
       "300 nodes, 5 sources, 3 m/s, ALOHA, Rician K = 9, 50 rounds of 20 s, seeds 0–19 (100 packets per round per point). "
       "Events at round 25: 10% of non-source sensors fail (kill10), or one surface sink fails (killsink).", ""]
def smooth5(c):
    return [nanmean(c[max(0, i - 2):i + 3]) for i in range(len(c))]


def ahead_from(v):
    """First round from which v's 5-round centred mean stays above both QLFR+R and QLFR-SR in every later round."""
    c, bs = smooth5(avg("none", v)), [smooth5(avg("none", b)) for b in ("qlfr_r", "qlfr_h2r")]
    if not c or not all(bs):
        return None
    return next((r0 for r0 in range(len(c)) if all(c[r] > max(b[r] for b in bs) for r in range(r0, len(c)))), None)


out += ["## Cold start (no event)", "",
        "Ahead from: first round from which the 5-round centred mean stays above both QLFR+R and QLFR-SR in every later round (0–49).", "",
        "| Protocol | Settled delivery (rounds 15–24) | Round reaching 97% of it | Delivery, rounds 0–4 | Ahead from |", "|---|---|---|---|---|"]
for v in NAMES:
    c = avg("none", v)
    if not c:
        continue
    settled = nanmean(c[15:25])
    s = smooth(c)
    conv = next((i for i, x in enumerate(s) if x >= 0.97 * settled), None)
    lead = ahead_from(v) if v.startswith("laqr") else "–"
    out.append(f"| {NAMES[v]} | {settled:.3f} | {conv} | {nanmean(c[0:5]):.3f} | {lead} |")
out.append("")
for ev, title in [("kill10", "10% of sensors fail at round 25"), ("killsink", "one sink fails at round 25")]:
    out += [f"## {title}", "", "| Protocol | Before (20–24) | Dip (25–29) | Settled after (40–49) | Recovery round | Loss vs no event, rounds 25–49 (points) |", "|---|---|---|---|---|---|"]
    for v in NAMES:
        c = avg(ev, v)
        if not c:
            continue
        pre, dip, after = nanmean(c[20:25]), nanmean(c[25:30]), nanmean(c[40:50])
        s = smooth(c)
        rec = next((i for i in range(25, len(s)) if s[i] >= after - 0.03), None)
        a, b = data.get((ev, v), {}), data.get(("none", v), {})
        k = sorted(set(a) & set(b))
        d = [100 * (nanmean(a[x][25:50]) - nanmean(b[x][25:50])) for x in k]
        m, h = ci(d) if len(d) > 1 else (float("nan"), float("nan"))
        out.append(f"| {NAMES[v]} | {pre:.3f} | {dip:.3f} | {after:.3f} | {rec} | {m:+.1f} ± {h:.1f} |")
    out.append("")
(R / "ns3_summary_learning.md").write_text("\n".join(out) + "\n")
with open(R / "ns3_learning_curves.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["event", "variant", "round", "pdr_mean"])
    for ev in EVENTS:
        for v in NAMES:
            for i, x in enumerate(avg(ev, v)):
                w.writerow([ev, v, i, f"{x:.4f}"])
print("\n".join(out))
