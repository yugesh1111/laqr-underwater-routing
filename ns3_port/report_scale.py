"""Larger and harder networks (journal plan, step 11), held-out seeds 0-9, frozen configurations.

results/ns3_eval_scale.csv (run_eval_scale.sh): 1,000 nodes in a 750 m cube with 11 sinks, and 300 nodes with 1, 3
or 10 sinks; the 5-sink case is the stored held-out load row (300 nodes, 5 sources, 3 m/s). K = 9 and no fading.
Each comparison is one Holm family over the networks shown; ΔPDR paired by seed. Energy is sensor energy.
Writes results/ns3_summary_scale.md. Usage: python3 report_scale.py
"""

import pandas as pd
from report_headline20 import LABEL, OLD, counts
from report_notice_eval import COLS, R, ci95, paired, ratio_cell

VARIANTS = ["qlfr", "qlfr_r", "qlfr_h2r", "laqr_e", "laqr_e_n", "laqr_pm2_n"]
PAIRS = [("laqr_e_n", "laqr_e"), ("laqr_e", "qlfr"), ("laqr_e", "qlfr_h2r"), ("laqr_e_n", "qlfr"),
         ("laqr_e_n", "qlfr_r"), ("laqr_e_n", "qlfr_h2r"), ("laqr_pm2_n", "qlfr_h2r"),
         ("laqr_pm2_n", "qlfr"), ("laqr_pm2_n", "qlfr_r"), ("laqr_pm2_n", "laqr_e_n")]
NETS = [("n1000_a750", "1,000 nodes, 750 m, 11 sinks"), ("sinks1", "300 nodes, 1 sink"),
        ("sinks3", "300 nodes, 3 sinks"), ("sinks5", "300 nodes, 5 sinks (stored)"), ("sinks10", "300 nodes, 10 sinks")]
CHANNELS = [("kmeas9_eval", "K = 9"), ("eval", "no fading")]


def load():
    d = pd.read_csv(R / "ns3_eval_scale.csv")[COLS].dropna(subset=["pdr"])
    parts = [d]
    for v in VARIANTS:  # the 5-sink network is the stored held-out load row with 5 sources
        for ss, f in OLD[v].items():
            s = pd.read_csv(R / f)[COLS]
            s = s[(s.seedset == ss) & (s.variant == v) & (s.experiment == "load") & (s.sources == 5)]
            parts.append(s.assign(experiment="sinks", scenario="sinks5"))
    return pd.concat(parts, ignore_index=True)


def main():
    d = load()
    out = ["# Larger and harder networks (held-out seeds 0-9)", "",
           "Frozen configurations, 5 sources, 3 m/s. Delivery (PDR) with sensor energy relative to QLFR in brackets.", ""]
    for ss, sl in CHANNELS:
        out += [f"## {sl}", "", "| Network | " + " | ".join(LABEL[v] for v in VARIANTS) + " |",
                "|---|" + "---|" * len(VARIANTS)]
        for sc, lab in NETS:
            g = d[(d.seedset == ss) & (d.scenario == sc)]
            if g.empty:
                continue
            q = g[g.variant == "qlfr"].energy_used.mean()
            out.append(f"| {lab} | " + " | ".join(
                f"{g[g.variant == v].pdr.mean():.3f} ({g[g.variant == v].energy_used.mean() / q:.2f}×)"
                if (g.variant == v).any() else "–" for v in VARIANTS) + " |")
        out.append("")
    out += ["## Paired comparisons (Holm over every network × channel cell)", "",
            "| Comparison | Cells | Higher / lower (95%) | Higher / lower (Holm) | ΔPDR range (pts) | Energy ratio |",
            "|---|---|---|---|---|---|"]
    detail = []
    for a, b in PAIRS:
        fam = []
        for ss, sl in CHANNELS:
            for sc, lab in NETS:
                g = d[(d.seedset == ss) & (d.scenario == sc)]
                x, y, k = paired(g, a, b)
                if k >= 2:
                    fam.append((f"{lab}, {sl}", x, y))
        if not fam:
            continue
        dps, adj, raw, cor = counts(fam)
        er = [(x.energy_used / y.energy_used).mean() for _, x, y in fam]
        mm = [dp.mean() for dp in dps]
        out.append(f"| {LABEL[a]} vs {LABEL[b]} | {len(fam)} | {raw[0]} / {raw[1]} | **{cor[0]} / {cor[1]}** | "
                   f"{min(mm):+.1f} to {max(mm):+.1f} | {min(er):.2f}–{max(er):.2f} |")
        detail += [f"### {LABEL[a]} vs {LABEL[b]}", "", "| Network | Seeds | ΔPDR (pts) | Holm p | Energy ratio |",
                   "|---|---|---|---|---|"]
        for (lab, x, y), dp, q in zip(fam, dps, adj):
            c = 100 * ci95(dp / 100)
            cell = f"{dp.mean():+.1f} ± {c:.1f}"
            detail.append(f"| {lab} | {len(dp)} | {'**' + cell + '**' if q < 0.05 else cell} | {q:.3f} | "
                          f"{ratio_cell(x.energy_used / y.energy_used)[0]} |")
        detail.append("")
    text = "\n".join(out + [""] + detail)
    (R / "ns3_summary_scale.md").write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
