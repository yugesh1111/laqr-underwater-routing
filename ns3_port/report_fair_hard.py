"""The fair comparison under harder conditions, held-out seeds 0-9: carrier sensing, larger networks and fewer or more sinks,
and channels recorded at sea.

Our two versions (LAQR-E full, and the same with longer lists) against QLFR with every add-on and no delivery cap. Data:
ns3_eval_fair_cw.csv (run_eval_st.sh SET=fair_cw), ns3_eval_fair_scale.csv and ns3_eval_fair_trace.csv (SET=fair of
run_eval_scale.sh and run_eval_trace.sh). Paired by seed, 95% t interval; one Holm family per comparison and condition.
Written before the runs were made. Writes results/ns3_summary_fair_hard.md.
"""
import pandas as pd
from report_headline20 import counts
from report_notice_eval import COLS, R, SETS, ci95, paired, ratio_cell, scenarios
from report_scale import CHANNELS, NETS
from report_trace import SITES

LABEL = {"laqr_pm2_n": "LAQR-E full", "laqr_full_long": "LAQR-E full, longer lists", "qlfr_all_max": "QLFR + every add-on, no cap"}
PAIRS = [("laqr_pm2_n", "qlfr_all_max"), ("laqr_full_long", "qlfr_all_max"), ("laqr_full_long", "laqr_pm2_n")]


def read(name, expected):
    d = pd.read_csv(R / f"ns3_eval_fair_{name}.csv")
    if len(d) != expected or d.pdr.isna().any():
        raise SystemExit(f"ns3_eval_fair_{name}.csv: {d.pdr.notna().sum()} good rows of {expected}; not complete, no report")
    return d


def families():
    d = read("cw", 960)[COLS]
    yield "Carrier sensing (UanMacCw), 16 cases", [
        (f"{lab}, {'K = 9' if ss == 'kmeas9_eval' else 'no fading'}", g)
        for ss, _ in SETS for lab, g in scenarios(d[d.seedset == ss])]
    d = read("scale", 240)[COLS]
    yield "Larger networks, fewer or more sinks, 8 cases", [
        (f"{lab}, {sl}", d[(d.seedset == ss) & (d.scenario == sc)])
        for ss, sl in CHANNELS for sc, lab in NETS if sc != "sinks5"]
    d = read("trace", 630)
    d["seedset"] = d.site
    d = d[COLS]
    yield "Channels recorded at sea, 21 cases", [
        (f"{lab}, {src} sources", d[(d.seedset == s) & (d.sources == src)]) for src in (2, 5, 10) for s, lab in SITES]


def main():
    out = ["# The fair comparison under harder conditions (held-out seeds 0-9)", "",
           "**QLFR + every add-on, no cap:** QLFR with 2 retries, retry suppression, progress memory, delivery notices and sparse "
           "beacons, and no 0.90 delivery cap. Bold: Holm-adjusted p < 0.05.", "",
           "| Condition | Comparison | Higher / lower (Holm) | ΔPDR range (pts) | Mean ΔPDR (pts) | Energy ratio | Mean delay difference (s) |",
           "|---|---|---|---|---|---|---|"]
    detail = []
    for title, cases in families():
        for a, b in PAIRS:
            fam = [(lab, *paired(g, a, b)[:2]) for lab, g in cases]
            dps, adj, _, cor = counts(fam)
            mm = [x.mean() for x in dps]
            er = [(x.energy_used / y.energy_used).mean() for _, x, y in fam]
            dl = [(x.delay - y.delay).mean() for _, x, y in fam]
            out.append(f"| {title} | {LABEL[a]} vs {LABEL[b]} | **{cor[0]} / {cor[1]}** | {min(mm):+.1f} to {max(mm):+.1f} | "
                       f"{sum(mm) / len(mm):+.1f} | {min(er):.2f}–{max(er):.2f} | {sum(dl) / len(dl):+.2f} |")
            detail += [f"## {title}: {LABEL[a]} vs {LABEL[b]}", "",
                       "| Case | Delivery | ΔPDR (pts) | Holm p | Energy ratio |", "|---|---|---|---|---|"]
            for (lab, x, y), dp, q in zip(fam, dps, adj):
                cell = f"{dp.mean():+.1f} ± {100 * ci95(dp / 100):.1f}"
                detail.append(f"| {lab} | {x.pdr.mean():.3f} vs {y.pdr.mean():.3f} | {'**' + cell + '**' if q < 0.05 else cell} | "
                              f"{q:.3f} | {ratio_cell(x.energy_used / y.energy_used)[0]} |")
            detail.append("")
    text = "\n".join(out + [""] + detail)
    (R / "ns3_summary_fair_hard.md").write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
