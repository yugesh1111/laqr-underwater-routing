"""Delivery notices under carrier sensing (journal plan, step 8): the held-out grid with UanMacCw.

results/ns3_eval_notice_cw.csv (run_eval_st.sh SET=cw): the frozen configurations of the ALOHA evaluation, unchanged, with
the ns-3 UanMacCw MAC (carrier sense, contention-window backoff, one-packet buffer). Under this MAC a notice can wait
in the buffer; the simulator keeps it at +12 dB until its transmission starts. Seeds 0-9, 8 scenarios, K = 9 and no
fading: 16 cases per comparison, each comparison one Holm family. Energy is sensor energy.
Writes results/ns3_summary_cw.md. Usage: python3 report_cw.py
"""

import pandas as pd
from report_headline20 import LABEL, counts
from report_notice_eval import COLS, R, SETS, ci95, paired, ratio_cell, scenarios

PAIRS = [("laqr_e_n", "laqr_e"), ("laqr_pm2_n", "laqr_pm2"), ("laqr_pm2_n", "laqr_e"), ("laqr_e", "qlfr"),
         ("laqr_e", "qlfr_r"), ("laqr_e", "qlfr_h2r"), ("laqr_e_n", "qlfr"), ("laqr_e_n", "qlfr_r"),
         ("laqr_e_n", "qlfr_h2r"), ("laqr_pm2_n", "qlfr_r"), ("laqr_pm2_n", "qlfr_h2r"),
         ("laqr_pm2_n", "qlfr"), ("laqr_pm2_n", "laqr_e_n")]


def main():
    d = pd.read_csv(R / "ns3_eval_notice_cw.csv")[COLS].dropna(subset=["pdr"])
    n = d.groupby("variant").size()
    out = ["# Delivery notices under carrier sensing (UanMacCw), held-out seeds 0-9", "",
           "Frozen ALOHA configurations, unchanged; MAC = ns-3 UanMacCw. 8 scenarios × {K = 9, no fading} = 16 cases "
           "per comparison; ΔPDR paired by seed, 95% t interval; Holm over the 16 cases. Runs per variant: "
           + ", ".join(f"{LABEL[v]} {n.get(v, 0)}" for v in LABEL if v in n) + ".", "",
           "## Delivery (PDR) and sensor energy by scenario", "",
           "| Case | " + " | ".join(LABEL[v] for v in LABEL if v in n) + " |", "|---|" + "---|" * int((n > 0).sum())]
    for ss, sl in SETS:
        for lab, g in scenarios(d[d.seedset == ss]):
            if g.empty:
                continue
            q = g[g.variant == "qlfr"].energy_used.mean()
            cells = [f"{g[g.variant == v].pdr.mean():.3f} ({g[g.variant == v].energy_used.mean() / q:.2f}×)"
                     for v in LABEL if v in n]
            out.append(f"| {lab}, {'K = 9' if ss == 'kmeas9_eval' else 'no fading'} | " + " | ".join(cells) + " |")
    out += ["", "Energy in brackets: relative to QLFR in the same case.", "", "## Paired comparisons", "",
            "| Comparison | Cases | Higher / lower (95%) | Higher / lower (Holm) | ΔPDR range (pts) | Energy ratio |",
            "|---|---|---|---|---|---|"]
    detail = []
    for a, b in PAIRS:
        if a not in n or b not in n:
            continue
        fam = []
        for ss, _ in SETS:
            for lab, g in scenarios(d[d.seedset == ss]):
                x, y, k = paired(g, a, b)
                if k >= 2:
                    fam.append((f"{lab}, {'K = 9' if ss == 'kmeas9_eval' else 'no fading'}", x, y))
        if not fam:
            continue
        dps, adj, raw, cor = counts(fam)
        er = [(x.energy_used / y.energy_used).mean() for _, x, y in fam]
        mm = [dp.mean() for dp in dps]
        out.append(f"| {LABEL[a]} vs {LABEL[b]} | {len(fam)} | {raw[0]} / {raw[1]} | **{cor[0]} / {cor[1]}** | "
                   f"{min(mm):+.1f} to {max(mm):+.1f} | {min(er):.2f}–{max(er):.2f} |")
        detail += [f"### {LABEL[a]} vs {LABEL[b]}", "", "| Case | Seeds | ΔPDR (pts) | Holm p | Energy ratio |",
                   "|---|---|---|---|---|"]
        for (lab, x, y), dp, q in zip(fam, dps, adj):
            c = 100 * ci95(dp / 100)
            cell = f"{dp.mean():+.1f} ± {c:.1f}"
            detail.append(f"| {lab} | {len(dp)} | {'**' + cell + '**' if q < 0.05 else cell} | {q:.3f} | "
                          f"{ratio_cell(x.energy_used / y.energy_used)[0]} |")
        detail.append("")
    text = "\n".join(out + [""] + detail)
    (R / "ns3_summary_cw.md").write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
