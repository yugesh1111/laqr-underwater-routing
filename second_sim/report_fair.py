"""The fair comparison (docs/34, section 6) in the second simulator: our protocols against QLFR given the same add-ons.

Reads results/sim2_<tag>.csv (run_fair.sh, 540 runs) and, next to it, the same cases in ns-3 (load scenarios of
ns3_eval_delay, _fair_max and _fair_paper, seeds 0-9). Each comparison is one Holm family over its 6 cases, paired by seed.
Written before the runs were made. Writes results/sim2_summary_<tag>.md. Usage: python3 report_fair.py [fair|fair_permin]
"""
import sys

import numpy as np
import pandas as pd
from report import CASES, HERE, compare
from holm import t95

NS3 = HERE.parent / "ns3_port" / "results"
LABEL = {"qlfr": "QLFR", "qlfr_r": "QLFR + 1 retry", "laqr_e": "LAQR-E", "laqr_e_n": "LAQR-E + notice",
         "qlfr_sr_n": "QLFR-SR + notice", "qlfr_sr_n_max": "QLFR-SR + notice, no cap", "laqr_full": "LAQR-E full",
         "laqr_full_long": "LAQR-E full, longer lists", "qlfr_all_max": "QLFR + every add-on, no cap"}
PAIRS = [("laqr_e_n", "qlfr_sr_n_max"), ("laqr_e_n", "qlfr_sr_n"), ("laqr_full", "qlfr_all_max"),
         ("laqr_full_long", "qlfr_all_max"), ("laqr_full_long", "laqr_full"), ("laqr_full", "qlfr"),
         ("qlfr_all_max", "qlfr"), ("qlfr_sr_n", "qlfr_r")]


def ns3_rows():
    out = {}
    for f in ("delay", "fair_max", "fair_paper"):
        d = pd.read_csv(NS3 / f"ns3_eval_{f}.csv").replace({"variant": {"laqr_pm2_n": "laqr_full"}})
        for (v, s, ss), g in d[d.experiment == "load"].groupby(["variant", "sources", "seedset"]):
            out[(v, int(s), "K9" if ss == "kmeas9_eval" else "none")] = g.drop_duplicates("seed").set_index("seed")
    return out


def main():
    tag = sys.argv[1] if len(sys.argv) > 1 else "fair"
    d = pd.read_csv(HERE / "results" / f"sim2_{tag}.csv")
    key = ["protocol", "sources", "fading", "seed"]
    if len(d) != 540 or d.pdr.isna().any() or d.duplicated(key).any():
        raise SystemExit(f"{tag}: {len(d)} rows of 540, or blanks or duplicates; not complete, no report")
    sim = {k: g.set_index("seed") for k, g in d.groupby(["protocol", "sources", "fading"])}
    rule = "ns-3's worst-SINR rule" if tag.endswith("permin") else "bit errors per interference segment"
    out = [f"# The fair comparison in the second simulator ({rule}), held-out seeds 0-9", "",
           "300 nodes, 3 m/s, 50 rounds, 2, 5 and 10 sources, K = 9 and no fading: 6 cases, 540 runs. ΔPDR in points, Holm over the "
           "6 cases. Energy: ratio of sensor energy. ns-3: the same cases, where they were run.", "",
           "| Comparison | Higher / lower (Holm) | ΔPDR range | Mean | Energy | ns-3 higher / lower (Holm) | ns-3 ΔPDR range | ns-3 mean |",
           "|---|---|---|---|---|---|---|---|"]
    detail, ns3 = [], ns3_rows()
    for a, b in PAIRS:
        cells, keep = [], None
        for src in (sim, ns3):
            rows, adj = compare(lambda v, s, f: src.get((v, s, f)), a, b)
            if any(r is None for r in rows):
                cells += ["–"] * 3
                continue
            m = [r[0].mean() for r in rows]
            hi, lo = (sum(q < 0.05 and k * x > 0 for x, q in zip(m, adj)) for k in (1, -1))
            cells += [f"{hi} / {lo}", f"{min(m):+.1f} to {max(m):+.1f}", f"{np.mean(m):+.1f}"]
            if src is sim:
                keep = rows, adj
                cells.append(f"{min(r[1] for r in rows):.2f}–{max(r[1] for r in rows):.2f}")
        out.append(f"| {LABEL[a]} vs {LABEL[b]} | " + " | ".join(cells) + " |")
        detail += [f"## {LABEL[a]} vs {LABEL[b]}", "", "| Case | ΔPDR | Holm p | Energy |", "|---|---|---|---|"]
        for (s, f), (dp, er, n), q in zip(CASES, *keep):
            c = f"{dp.mean():+.1f} ± {t95(n) * dp.std(ddof=1) / np.sqrt(n):.1f}"
            detail.append(f"| {s} sources, {'K = 9' if f == 'K9' else 'no fading'} | {'**' + c + '**' if q < 0.05 else c} | {q:.3f} | {er:.2f} |")
        detail.append("")
    out += ["", "## Mean delivery per case", "", "| Case | " + " | ".join(LABEL.values()) + " |", "|---|" + "---|" * len(LABEL)]
    for s, f in CASES:
        out.append(f"| {s} sources, {'K = 9' if f == 'K9' else 'no fading'} | " + " | ".join(f"{sim[(v, s, f)].pdr.mean():.3f}" for v in LABEL) + " |")
    text = "\n".join(out + [""] + detail) + "\n"
    (HERE / "results" / f"sim2_summary_{tag}.md").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
