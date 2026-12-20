"""LAQR-E full against QLFR given every add-on it has, held-out seeds 0-9, 16 cases.

Data: results/ns3_eval_fair.csv, ns3_eval_fair_max.csv (run_eval_st.sh SET=fair and SET=fair_max) and the LAQR-E full and QLFR rows of ns3_eval_delay.csv
(SET=delay), all run on one platform, so pairs share their starting positions. Settings were fixed before the run.
Paired by seed, 95% t interval, Holm over the 16 cases. Writes results/ns3_summary_fair.md.
"""
import pandas as pd
from report_headline20 import counts
from report_notice_eval import COLS, R, SETS, ci95, paired, ratio_cell, scenarios

LABEL = {"qlfr": "QLFR", "qlfr_pm2": "QLFR + 2 retries + memory", "qlfr_all": "QLFR + every add-on",
         "qlfr_all_max": "QLFR + every add-on, no cap",
         "laqr_pm2_n": "LAQR-E full"}
PAIRS = [("laqr_pm2_n", "qlfr_all_max"), ("laqr_pm2_n", "qlfr_all"), ("laqr_pm2_n", "qlfr_pm2"), ("qlfr_all", "qlfr"),
         ("qlfr_all_max", "qlfr"), ("laqr_pm2_n", "qlfr")]


HEAD = ["# LAQR-E full against QLFR with the same add-ons (held-out seeds 0-9)", "",
        "**QLFR + 2 retries + memory:** 2 retries, retry suppression and progress memory, as in LAQR-E full. "
        "**QLFR + every add-on:** also delivery notices and sparse beacons, so what remains different is the learned "
        "link quality and the per-hop list length. QLFR as published shrinks its list once delivery passes 0.90, so it "
        "stops near 0.90. **No cap:** the same with that target raised to 1.01, so the list can grow to L_max = 8; this was "
        "the best of five targets on development seeds 101-105 (ns3_fair_dev.csv)."]


def report(files, label, pairs, head, name, sets=None):
    """Paired tables for `pairs` of variants in results/ns3_eval_<file>.csv -> results/<name>.
    sets: seed-set names in the files, as {name: "kmeas9_eval" or "eval"}, when they differ from those two."""
    d = pd.concat([pd.read_csv(R / f"ns3_eval_{f}.csv") for f in files], ignore_index=True)
    d["seedset"] = d.seedset.replace(sets or {})
    d = d[d.variant.isin(label)][COLS].dropna(subset=["pdr"])
    cases = [(f"{lab}, {'K = 9' if ss == 'kmeas9_eval' else 'no fading'}", g)
             for ss, _ in SETS for lab, g in scenarios(d[d.seedset == ss])]
    out = [*head, "", "## Summary", "",
           "| Comparison | Higher / lower (95%) | Higher / lower (Holm) | ΔPDR range (pts) | Mean ΔPDR (pts) | "
           "Energy ratio | Energy per delivered packet | Mean delay difference (s) |", "|---|---|---|---|---|---|---|---|"]
    detail = []
    for a, b in pairs:
        fam = [(lab, *paired(g, a, b)[:2]) for lab, g in cases]
        dps, adj, raw, cor = counts(fam)
        mm = [x.mean() for x in dps]
        er = [(x.energy_used / y.energy_used).mean() for _, x, y in fam]
        ed = [((x.energy_used / x.pdr) / (y.energy_used / y.pdr)).mean() for _, x, y in fam]
        dl = [(x.delay - y.delay).mean() for _, x, y in fam]
        out.append(f"| {label[a]} vs {label[b]} | {raw[0]} / {raw[1]} | **{cor[0]} / {cor[1]}** | {min(mm):+.1f} to "
                   f"{max(mm):+.1f} | {sum(mm) / len(mm):+.1f} | {min(er):.2f}–{max(er):.2f} | {min(ed):.2f}–{max(ed):.2f} | "
                   f"{sum(dl) / len(dl):+.2f} |")
        detail += [f"## {label[a]} vs {label[b]}", "", "| Case | Delivery | ΔPDR (pts) | Holm p | Energy ratio | Delay (s) |",
                   "|---|---|---|---|---|---|"]
        for (lab, x, y), dp, q in zip(fam, dps, adj):
            cell = f"{dp.mean():+.1f} ± {100 * ci95(dp / 100):.1f}"
            detail.append(f"| {lab} | {x.pdr.mean():.3f} vs {y.pdr.mean():.3f} | {'**' + cell + '**' if q < 0.05 else cell} | "
                          f"{q:.3f} | {ratio_cell(x.energy_used / y.energy_used)[0]} | {x.delay.mean():.2f} vs {y.delay.mean():.2f} |")
        detail.append("")
    text = "\n".join(out + [""] + detail)
    (R / name).write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    report(("fair", "fair_max", "delay"), LABEL, PAIRS, HEAD, "ns3_summary_fair.md")
