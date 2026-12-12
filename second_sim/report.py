"""Second-simulator check (journal plan, step 10): the key comparison in uwsim2, side by side with ns-3.

Reads results/sim2_<tag>.csv (run.sh) and, for the same cases (300 nodes, 3 m/s, 2/5/10 sources, K = 9 and
no fading, seeds 0-9), the stored ns-3 runs through ns3_port/report_headline20.load(). Each comparison is one
Holm family over its 6 cases; ΔPDR is paired by seed (95% t interval, paired t-test, Holm-adjusted), the
energy ratio is the mean of the per-seed ratios of sensor energy.
Writes results/sim2_summary_<tag>.md. Usage: python3 report.py [tag]
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "ns3_port"))
from holm import holm, paired_p, t95  # noqa: E402

PAIRS = [("laqr_e_n", "qlfr"), ("laqr_e_n", "qlfr_r"), ("laqr_e_n", "laqr_e"), ("laqr_e", "qlfr"),
         ("laqr_e", "qlfr_r")]
LABEL = {"qlfr": "QLFR", "qlfr_r": "QLFR+R", "laqr_e": "LAQR-E", "laqr_e_n": "LAQR-E+N"}
CASES = [(s, f) for f in ("K9", "none") for s in (2, 5, 10)]


def ns3_rows():
    """The same cases from the ns-3 runs: {(variant, sources, fading): DataFrame indexed by seed}."""
    try:
        sys.argv = [sys.argv[0]]
        import report_headline20 as r
        d = r.load()
    except Exception as e:  # the ns-3 results are optional for this report
        print("ns-3 results not loaded:", e)
        return {}
    d = d[(d.experiment == "load") & (d.seed <= 9) & d.sources.isin([2, 5, 10])]
    out = {}
    for (v, s, ss), g in d.groupby(["variant", "sources", "seedset"]):
        f = "K9" if ss == "kmeas9_eval" else "none"
        out[(v, int(s), f)] = g.drop_duplicates("seed").set_index("seed")
    return out


def compare(get, a, b):
    rows = []
    for s, f in CASES:
        x, y = get(a, s, f), get(b, s, f)
        if x is None or y is None:
            rows.append(None)
            continue
        seeds = sorted(set(x.index) & set(y.index))
        if len(seeds) < 2:
            rows.append(None)
            continue
        dp = 100 * (x.loc[seeds, "pdr"].values - y.loc[seeds, "pdr"].values)
        er = (x.loc[seeds, "energy_used"].values / y.loc[seeds, "energy_used"].values).mean()
        rows.append((dp, er, len(seeds)))
    ps = [paired_p(r[0]) if r else 1.0 for r in rows]
    adj = holm(ps)
    return rows, adj


def main():
    tag = sys.argv[1] if len(sys.argv) > 1 else "eval"
    d = pd.read_csv(HERE / "results" / f"sim2_{tag}.csv")
    sim = {k: g.drop_duplicates("seed").set_index("seed") for k, g in d.groupby(["protocol", "sources", "fading"])}
    ns3 = ns3_rows()
    lines = [f"# Second simulator (uwsim2, tag `{tag}`) against ns-3, held-out seeds 0-9", "",
             "300 nodes, 3 m/s, 50 rounds. Each comparison: one Holm family over its 6 cases. "
             "ΔPDR in points (mean ± 95% half-width); bold: Holm-adjusted p < 0.05. Energy: ratio of sensor energy.", "",
             f"Runs in this file: {len(d)}.", ""]
    summary = ["| Comparison | uwsim2 higher / lower (Holm) | uwsim2 ΔPDR range | uwsim2 energy | "
               "ns-3 higher / lower (Holm) | ns-3 ΔPDR range | ns-3 energy |", "|---|---|---|---|---|---|---|"]
    detail = []
    for a, b in PAIRS:
        res = {}
        for name, src in (("uwsim2", sim), ("ns-3", ns3)):
            res[name] = compare(lambda v, s, f, src=src: src.get((v, s, f)), a, b)
        cells = []
        for name in ("uwsim2", "ns-3"):
            rows, adj = res[name]
            ok = [(r, q) for r, q in zip(rows, adj) if r]
            if not ok:
                cells += ["–", "–", "–"]
                continue
            hi = sum(q < 0.05 and r[0].mean() > 0 for r, q in ok)
            lo = sum(q < 0.05 and r[0].mean() < 0 for r, q in ok)
            m = [r[0].mean() for r, _ in ok]
            e = [r[1] for r, _ in ok]
            cells += [f"{hi} / {lo} of {len(ok)}", f"{min(m):+.1f} to {max(m):+.1f}", f"{min(e):.2f}–{max(e):.2f}"]
        summary.append(f"| {LABEL[a]} vs {LABEL[b]} | " + " | ".join(cells) + " |")
        detail += [f"## {LABEL[a]} vs {LABEL[b]}", "",
                   "| Case | uwsim2 ΔPDR | uwsim2 energy | ns-3 ΔPDR | ns-3 energy |", "|---|---|---|---|---|"]
        for c, (s, f) in enumerate(CASES):
            row = [f"{s} sources, {'K = 9' if f == 'K9' else 'no fading'}"]
            for name in ("uwsim2", "ns-3"):
                rows, adj = res[name]
                r = rows[c]
                if not r:
                    row += ["–", "–"]
                    continue
                dp, er, n = r
                h = t95(n) * dp.std(ddof=1) / np.sqrt(n)
                cell = f"{dp.mean():+.1f} ± {h:.1f}"
                row += [f"**{cell}**" if adj[c] < 0.05 else cell, f"{er:.2f}"]
            detail.append("| " + " | ".join(row) + " |")
        detail.append("")
    means = ["## Mean delivery and sensor energy per case (uwsim2)", "",
             "| Case | " + " | ".join(LABEL[v] for v in LABEL) + " |", "|---|" + "---|" * len(LABEL)]
    for s, f in CASES:
        row = [f"{s} sources, {'K = 9' if f == 'K9' else 'no fading'}"]
        for v in LABEL:
            g = sim.get((v, s, f))
            row.append("–" if g is None else f"{g.pdr.mean():.3f} / {g.energy_used.mean():.0f} J")
        means.append("| " + " | ".join(row) + " |")
    text = "\n".join(lines + summary + [""] + detail + means) + "\n"
    (HERE / "results" / f"sim2_summary_{tag}.md").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
