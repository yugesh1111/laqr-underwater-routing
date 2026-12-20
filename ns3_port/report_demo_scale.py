"""Delivery, energy and delay against network size: the 100-500 node runs of the demo (gui/run_demo_scale.sh).

Reads gui/traces/demo_scale.csv (5 variants x 5 sizes x seeds 0-9 = 250 runs; on one seed every variant has the same start,
drift and packets) and refuses to report if it is not complete. Each comparison is one Holm family over the 5 sizes, paired by
seed. Energy ratios: ratio of the means, as in the slides and the video. Written before the results. Writes results/ns3_summary_demo_scale.md.
"""
from pathlib import Path

import numpy as np
import pandas as pd
from holm import holm, paired_p, t95

HERE = Path(__file__).resolve().parent
SIZES = (100, 200, 300, 400, 500)
LABEL = {"qlfr": "QLFR", "laqr_e_n": "LAQR-E + notice", "laqr_pm2_n": "LAQR-E full",
         "laqr_full_long": "LAQR-E full, longer lists", "qlfr_all_max": "QLFR + every add-on, no cap"}
PAIRS = [("laqr_pm2_n", "qlfr"), ("laqr_pm2_n", "laqr_e_n"), ("laqr_full_long", "qlfr"), ("laqr_pm2_n", "qlfr_all_max"),
         ("laqr_full_long", "qlfr_all_max"), ("laqr_full_long", "laqr_pm2_n"), ("qlfr_all_max", "qlfr")]


def load():
    d = pd.read_csv(HERE / "gui" / "traces" / "demo_scale.csv")
    if len(d) != 250 or d.delivery.isna().any() or d.duplicated(["variant", "nodes", "seed"]).any():
        raise SystemExit(f"{len(d)} rows of 250, or blanks or duplicates: not complete, no report")
    d["epd"] = d.sensorEnergy_J / (500 * d.delivery)  # 10 sources x 50 rounds = 500 packets
    return {k: g.sort_values("seed").set_index("seed") for k, g in d.groupby(["variant", "nodes"])}


def compare(g, a, b):
    """Per size: ΔPDR (points) by seed, Holm p, energy ratio, energy-per-delivered ratio, delay difference."""
    rows = []
    for n in SIZES:
        x, y = g[(a, n)], g[(b, n)]
        assert list(x.index) == list(y.index) == list(range(10))
        rows.append((100 * (x.delivery - y.delivery).values, x.sensorEnergy_J.mean() / y.sensorEnergy_J.mean(),
                     (x.sensorEnergy_J.mean() / x.delivery.mean()) / (y.sensorEnergy_J.mean() / y.delivery.mean()), (x.meanDelay_s - y.meanDelay_s).mean()))
    return rows, holm([paired_p(r[0]) for r in rows])


def main():
    g = load()
    out = ["# Network size: 100 to 500 nodes, seeds 0-9", "",
           "10 sources, 5 buoys, 500 m cube, K = 9 fading, 3 m/s, ALOHA, 50 rounds of 20 s; 250 runs. On one seed every variant has "
           "the same start, drift and packets (`--sharedWorld=1`).", "",
           "## Means", "", "| Nodes | " + " | ".join(LABEL.values()) + " |", "|---|" + "---|" * len(LABEL)]
    for n in SIZES:
        out.append(f"| {n} | " + " | ".join(
            f"{100 * x.delivery.mean():.1f}%, {x.meanDelay_s.mean():.2f} s, {x.epd.mean():.1f} J" for x in (g[(v, n)] for v in LABEL)) + " |")
    out += ["", "Each cell: packets delivered, mean delay, sensor energy per delivered packet.", "",
            "## Comparisons (Holm over the 5 sizes; energy columns: ratio of the means)", ""]
    for a, b in PAIRS:
        rows, adj = compare(g, a, b)
        m = [r[0].mean() for r in rows]
        hi, lo = (sum(q < 0.05 and k * v > 0 for v, q in zip(m, adj)) for k in (1, -1))
        wins = sum((r[0] > 0).sum() for r in rows)
        ties = sum((r[0] == 0).sum() for r in rows)
        out += [f"### {LABEL[a]} vs {LABEL[b]}: {hi} higher, {lo} lower of 5; higher in {wins} of 50 paired runs, equal in {ties}", "",
                "| Nodes | ΔPDR, points | Holm p | Energy | Energy per delivered packet | Delay difference |", "|---|---|---|---|---|---|"]
        for n, (dp, e, epd, dl), q in zip(SIZES, rows, adj):
            c = f"{dp.mean():+.1f} ± {t95(len(dp)) * dp.std(ddof=1) / np.sqrt(len(dp)):.1f}"
            out.append(f"| {n} | {'**' + c + '**' if q < 0.05 else c} | {q:.3g} | {e:.2f}× | {epd:.2f}× | {dl:+.2f} s |")
        out.append("")
    text = "\n".join(out) + "\n"
    (HERE / "results" / "ns3_summary_demo_scale.md").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
