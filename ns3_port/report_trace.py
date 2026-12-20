"""Measured-channel replay (docs/32_measured_channel_replay.md), held-out seeds 0-9.

Each link replays the wideband gain recorded at sea at one of seven sites (run_eval_trace.sh), so fades last as long
as they did at sea and a retry can meet the same fade. Configurations are the frozen held-out ones; nothing was tuned
on these runs. Load scenario: 300 nodes, 3 m/s, 2/5/10 sources.

Tables:
  1. delivery and sensor energy of every protocol, per site and number of sources;
  2. paired comparisons (by seed) per site: ΔPDR in points with its 95% t interval, energy ratio with its interval;
  3. replay against independent per-packet fading at the measured level (K = 9, same scenario and seeds), to show
     whether fade persistence changes the results.
Only (site, sources) cells with all 5 protocols x 10 seeds are reported.
Writes results/ns3_summary_trace.md. Usage: python3 report_trace.py
"""

from pathlib import Path

import pandas as pd
from report_notice_eval import ci95, ratio_cell
from holm import holm_counts

R = Path(__file__).resolve().parent / "results"
SITES = [("red_1", "Singapore, 0.1–0.4 km"), ("green", "Norway, 0.27 km"), ("purple_5", "N. Atlantic, 1 km"),
         ("blue_1", "N. Atlantic, 3–7 km"), ("yellow_4", "Hawaii, 7 km"), ("black", "Mariana Trench, 8.7 km"),
         ("pink_3", "Japan, 14 km")]
VARIANTS = ["qlfr", "qlfr_r", "laqr_e", "laqr_e_n", "laqr_pm2_n"]
LABEL = {"qlfr": "QLFR", "qlfr_r": "QLFR + 1 retry", "laqr_e": "LAQR-E", "laqr_e_n": "LAQR-E + notice",
         "laqr_pm2_n": "LAQR-E + memory + 2 retries + notice"}
PAIRS = [("laqr_e_n", "qlfr"), ("laqr_e_n", "qlfr_r"), ("laqr_e", "qlfr_r"), ("laqr_pm2_n", "qlfr_r"),
         ("laqr_pm2_n", "qlfr")]
IID = {  # independent per-packet fading at K = 9, same scenario and seeds: variant -> file
    "qlfr": "ns3_eval_measured.csv", "qlfr_r": "ns3_eval_measured.csv", "laqr_e": "ns3_eval_measured.csv",
    "laqr_e_n": "ns3_eval_notice.csv", "laqr_pm2_n": "ns3_eval_notice.csv"}


def complete(d):
    """(site, sources) cells where every protocol has all 10 seeds."""
    n = d.groupby(["site", "sources", "variant"]).seed.nunique().unstack()
    n = n.reindex(columns=VARIANTS)
    return {k for k, row in n.iterrows() if (row == 10).all()}


def paired(g, a, b, cols=("pdr", "energy_used")):
    key = ["seed"]
    m = g[g.variant == a][key + list(cols)].merge(g[g.variant == b][key + list(cols)], on=key, suffixes=("", "_b"))
    return m


def load_iid():
    parts = []
    for v, f in IID.items():
        d = pd.read_csv(R / f)
        parts.append(d[(d.seedset == "kmeas9_eval") & (d.experiment == "load") & (d.variant == v)
                       & (d.nodes == 300) & (d.speed == 3)])
    return pd.concat(parts, ignore_index=True).dropna(subset=["pdr"])


def main():
    d = pd.read_csv(R / "ns3_eval_trace.csv").dropna(subset=["pdr"])
    done = complete(d)
    srcs = sorted({s for _, s in done})
    out = ["# Measured-channel replay: held-out seeds 0-9, seven sea sites", "",
           "Each link replays the gain recorded at sea (Underwater Acoustic Channel Library) from its own hydrophone "
           "and time offset, so fades last as long as they did at sea. Frozen held-out configurations; 300 nodes, "
           "3 m/s. Sensor energy (sinks are powered buoys). Paired by seed; 95% t interval (9 degrees of freedom); "
           "**bold** = the interval excludes zero (ΔPDR) or one (energy ratio).", ""]
    if not done:
        out.append("No complete (site, sources) cell yet.")
    for src in srcs:
        cells = [(s, lab) for s, lab in SITES if (s, src) in done]
        g = d[d.sources == src]
        out += [f"## {src} sources: delivery (PDR) and sensor energy relative to QLFR", "",
                "| Site | " + " | ".join(LABEL[v] for v in VARIANTS) + " |", "|---|" + "---|" * len(VARIANTS)]
        for s, lab in cells:
            gs = g[g.site == s]
            q = gs[gs.variant == "qlfr"].energy_used.mean()
            row = []
            for v in VARIANTS:
                x = gs[gs.variant == v]
                row.append(f"{x.pdr.mean():.3f} ({x.energy_used.mean() / q:.2f}×)")
            out.append(f"| {lab} | " + " | ".join(row) + " |")
        out.append("")
        for a, b in PAIRS:
            out += [f"### {LABEL[a]} vs {LABEL[b]}, {src} sources", "",
                    "| Site | ΔPDR (pts) | Energy ratio |", "|---|---|---|"]
            up = down = less = 0
            for s, lab in cells:
                m = paired(g[g.site == s], a, b)
                dp = 100 * (m.pdr - m.pdr_b)
                c = 100 * ci95(dp / 100)
                cell = f"{dp.mean():+.1f} ± {c:.1f}"
                sig = dp.mean() - c > 0 or dp.mean() + c < 0
                up += dp.mean() - c > 0
                down += dp.mean() + c < 0
                er = ratio_cell(m.energy_used / m.energy_used_b)
                less += er[1] < 0
                out.append(f"| {lab} | {'**' + cell + '**' if sig else cell} | {er[0]} |")
            out += ["", f"Delivery higher at {up}, lower at {down} of {len(cells)} sites; sensor energy lower at "
                    f"{less}.", ""]
    if srcs:
        out += ["## Holm check", "",
                "Each comparison is one family over every complete (site, sources) cell; paired t-test on per-seed "
                "ΔPDR, Holm-adjusted, 0.05.", "",
                "| Comparison | Cells | Higher / lower (95% interval) | Higher / lower (after Holm) |", "|---|---|---|---|"]
        for a, b in PAIRS:
            diffs = []
            for src in srcs:
                g = d[d.sources == src]
                for s, _ in SITES:
                    if (s, src) in done:
                        m = paired(g[g.site == s], a, b)
                        diffs.append((m.pdr - m.pdr_b).values)
            raw, cor, n = holm_counts(diffs)
            out.append(f"| {LABEL[a]} vs {LABEL[b]} | {n} | {raw[0]} / {raw[1]} | {cor[0]} / {cor[1]} |")
        out.append("")
    iid = load_iid()
    rows = []
    for src in srcs:
        cells = [s for s, _ in SITES if (s, src) in done]
        for v in VARIANTS:
            rep = d[(d.sources == src) & (d.variant == v) & d.site.isin(cells)]
            ind = iid[(iid.sources == src) & (iid.variant == v)]
            if rep.empty or ind.seed.nunique() < 10:
                continue
            per_site = rep.groupby("site").pdr.mean()
            rows.append(f"| {src} | {LABEL[v]} | {ind.pdr.mean():.3f} | {per_site.min():.3f}–{per_site.max():.3f} | "
                        f"{100 * (per_site.mean() - ind.pdr.mean()):+.1f} |")
    if rows:
        out += ["## Replay against independent per-packet fading (K = 9, same scenario and seeds)", "",
                "| Sources | Protocol | PDR, independent fading | PDR, replay (range over sites) | "
                "Replay − independent (pts, mean over sites) |", "|---|---|---|---|---|"] + rows + [""]
    text = "\n".join(out)
    (R / "ns3_summary_trace.md").write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
