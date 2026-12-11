"""Time-correlated fading (docs/32_measured_channel_replay.md, Sec. 4), held-out seeds 0-9.

Rician K = 9 (the lowest K measured at sea) in two forms: drawn afresh for every packet (iid; ns3_eval_measured.csv,
ns3_eval_notice.csv) and with each link's scattered part following a Gauss-Markov process with correlation
exp(-dt/Tc) (run_eval_corr.sh, Tc = 1 s and 5 s). Same marginal law, same scenario, same seeds, same frozen
configurations; only the fade duration changes. Load scenario: 300 nodes, 3 m/s, 2/5/10 sources.

Tables:
  1. delivery and sensor energy of every protocol per channel and number of sources;
  2. paired comparisons (by seed) per channel: ΔPDR in points with its 95% t interval, energy ratio;
  3. what a retry buys (QLFR + 1 retry minus QLFR) per channel: lasting fades should make it buy less;
  4. correlated minus iid, per protocol (paired by seed).
Only (channel, sources) cells with all 5 protocols x 10 seeds are reported.
Writes results/ns3_summary_corr.md. Usage: python3 report_corr.py
"""

from pathlib import Path

import pandas as pd
from report_notice_eval import ci95, ratio_cell
from holm import holm_counts
from report_trace import LABEL, PAIRS, VARIANTS, load_iid

R = Path(__file__).resolve().parent / "results"
CHANNELS = [("k9_iid", "iid (per packet)"), ("k9_tc1", "Tc = 1 s"), ("k9_tc5", "Tc = 5 s")]


def load():
    iid = load_iid().assign(channel="k9_iid")
    f = R / "ns3_eval_corr.csv"
    cor = pd.read_csv(f).dropna(subset=["pdr"]) if f.exists() else pd.DataFrame(columns=iid.columns)
    cols = ["channel", "variant", "sources", "seed", "pdr", "energy_used", "tx_per_pkt"]
    d = pd.concat([iid[cols], cor[cols]], ignore_index=True)
    d = d[d.sources.isin([2, 5, 10])]
    n = d.groupby(["channel", "sources", "variant"]).seed.nunique().unstack().reindex(columns=VARIANTS)
    done = {k for k, row in n.iterrows() if (row == 10).all()}
    return d, done


def pdiff(x, y):
    """Paired ΔPDR (points) cell and whether the 95% interval excludes zero."""
    dp = 100 * (x - y)
    c = 100 * ci95(dp / 100)
    cell = f"{dp.mean():+.1f} ± {c:.1f}"
    sig = dp.mean() - c > 0 or dp.mean() + c < 0
    return ("**" + cell + "**" if sig else cell), dp.mean()


def by_seed(g, v):
    return g[g.variant == v].set_index("seed").sort_index()


def main():
    d, done = load()
    chans = [(c, lab) for c, lab in CHANNELS if any((c, s) in done for s in (2, 5, 10))]
    srcs = [s for s in (2, 5, 10) if all((c, s) in done for c, _ in chans)]
    out = ["# Time-correlated fading: held-out seeds 0-9", "",
           "Rician K = 9 drawn afresh per packet (iid) or with fades lasting Tc (Gauss-Markov, correlation "
           "exp(-dt/Tc); same marginal law). Frozen held-out configurations; 300 nodes, 3 m/s. Sensor energy. "
           "Paired by seed; 95% t interval (9 degrees of freedom); **bold** = the interval excludes zero.", ""]
    if len(chans) < 2 or not srcs:
        out.append("No complete correlated cell yet.")
    for src in srcs:
        out += [f"## {src} sources: delivery (PDR) and sensor energy relative to QLFR", "",
                "| Channel | " + " | ".join(LABEL[v] for v in VARIANTS) + " |", "|---|" + "---|" * len(VARIANTS)]
        for c, lab in chans:
            g = d[(d.channel == c) & (d.sources == src)]
            q = g[g.variant == "qlfr"].energy_used.mean()
            out.append(f"| {lab} | " + " | ".join(
                f"{g[g.variant == v].pdr.mean():.3f} ({g[g.variant == v].energy_used.mean() / q:.2f}×)"
                for v in VARIANTS) + " |")
        out += ["", f"### Paired comparisons, {src} sources", "",
                "| Comparison | " + " | ".join(lab for _, lab in chans) + " |", "|---|" + "---|" * len(chans)]
        for a, b in [("qlfr_r", "qlfr")] + PAIRS:
            row = []
            for c, _ in chans:
                g = d[(d.channel == c) & (d.sources == src)]
                x, y = by_seed(g, a), by_seed(g, b)
                cell, _ = pdiff(x.pdr, y.pdr)
                row.append(f"{cell} pts, {ratio_cell(x.energy_used / y.energy_used)[0]}")
            out.append(f"| {LABEL[a]} vs {LABEL[b]} | " + " | ".join(row) + " |")
        out += ["", f"### Correlated minus iid, {src} sources (ΔPDR, points)", "",
                "| Protocol | " + " | ".join(lab for c, lab in chans if c != "k9_iid") + " |",
                "|---|" + "---|" * (len(chans) - 1)]
        base = d[(d.channel == "k9_iid") & (d.sources == src)]
        for v in VARIANTS:
            row = []
            for c, _ in chans:
                if c == "k9_iid":
                    continue
                g = d[(d.channel == c) & (d.sources == src)]
                row.append(pdiff(by_seed(g, v).pdr, by_seed(base, v).pdr)[0])
            out.append(f"| {LABEL[v]} | " + " | ".join(row) + " |")
        out.append("")
    if srcs:
        out += ["## Holm check", "",
                "Each comparison is one family over every (channel, sources) cell; paired t-test on per-seed ΔPDR, "
                "Holm-adjusted, 0.05.", "",
                "| Comparison | Cells | Higher / lower (95% interval) | Higher / lower (after Holm) |", "|---|---|---|---|"]
        for a, b in [("qlfr_r", "qlfr")] + PAIRS:
            diffs = []
            for src in srcs:
                for c, _ in chans:
                    g = d[(d.channel == c) & (d.sources == src)]
                    x, y = by_seed(g, a), by_seed(g, b)
                    diffs.append((x.pdr - y.pdr).dropna().values)
            raw, cor, n = holm_counts(diffs)
            out.append(f"| {LABEL[a]} vs {LABEL[b]} | {n} | {raw[0]} / {raw[1]} | {cor[0]} / {cor[1]} |")
        out.append("")
    text = "\n".join(out)
    (R / "ns3_summary_corr.md").write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
