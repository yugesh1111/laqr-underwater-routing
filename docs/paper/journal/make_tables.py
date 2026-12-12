"""Write the journal version's main table from the result files (no hand-copied numbers).

sections/tab_main.tex: LAQR-E+N (and LAQR-E+M2+N) against every baseline on held-out seeds 0-19, 8 scenarios x
{K = 9, no fading} = 16 cases per comparison, Holm over the 16 cases (ns3_port/report_headline20.py does the same
computation and writes ns3_port/results/ns3_summary_headline20.md). Usage: python3 docs/paper/journal/make_tables.py
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "ns3_port"))
from report_headline20 import counts, family, load  # noqa: E402

ROWS = [  # (ours, baseline, label of the baseline)
    ("laqr_e_n", "qlfr", "QLFR~\\cite{zhou2021qlfr}"),
    ("laqr_e_n", "qlfr_r", "QLFR+R"),
    ("laqr_e_n", "qlfr_h2r", "QLFR-SR"),
    ("laqr_e_n", "lqt2or_r", "LQ-T2OR+R~\\cite{xie2026lqt2or}"),
    ("laqr_e_n", "lqarp_r", "LQARP+R~\\cite{liu2026lqarp}"),
    ("laqr_e_n", "qlar", "QLAR~\\cite{li2025linkaware}"),
    ("laqr_e_n", "laqr_e", "LAQR-E (no notices)"),
    ("laqr_pm2_n", "qlfr_h2r", "QLFR-SR"),
    ("laqr_pm2_n", "lqt2or_r", "LQ-T2OR+R"),
]


def rng(v, fmt):
    lo, hi = min(v), max(v)
    return fmt.format(lo) if f"{lo:.2f}" == f"{hi:.2f}" else (fmt + "--" + fmt).format(lo, hi)


def main():
    d = load()
    lines = [
        "\\begin{table}[t]",
        "\\centering",
        "\\scriptsize",
        "\\setlength{\\tabcolsep}{2.2pt}",
        "\\caption{LAQR-E with delivery notices against every baseline, held-out seeds: number of the 16 "
        "scenario--channel cases (8 scenarios, $K=9$ and no fading) in which delivery is significantly higher / lower "
        "after Holm correction, range of the mean delivery difference (points), and paired ratios of sensor energy and "
        "first-node lifetime (range over the 16 cases). Seeds 0--19; a superscript gives the number of seeds where fewer are in.}\\label{tab:main}",
        "\\begin{tabular}{@{}lcccc@{}}",
        "\\toprule",
        "Against & More / less & $\\Delta$PDR (pts) & Energy ($\\times$) & Lifetime ($\\times$) \\\\",
        "\\midrule",
        "\\multicolumn{5}{@{}l}{\\emph{LAQR-E+N (one retry)}} \\\\",
    ]
    cur = "laqr_e_n"
    for a, b, lab in ROWS:
        if a != cur:
            lines.append("\\midrule")
            lines.append("\\multicolumn{5}{@{}l}{\\emph{LAQR-E+M2+N (progress memory, two retries)}} \\\\")
            cur = a
        fam = family(d, a, b)
        if not fam:
            continue
        dps, _, _, cor = counts(fam)
        ns = min(len(dp) for dp in dps)
        mm = [dp.mean() for dp in dps]
        er = [(x.energy_used / y.energy_used).mean() for _, x, y in fam]
        lr = [(x.lifetime / y.lifetime).mean() for _, x, y in fam]
        mark = "" if ns >= 20 else f"$^{{{ns}}}$"  # superscript: number of seeds, until all 20 are in
        lines.append(f"{lab}{mark} & {cor[0]} / {cor[1]} & ${min(mm):+.1f}$--${max(mm):+.1f}$ & "
                     f"{rng(er, '{:.2f}')} & {rng(lr, '{:.2f}')} \\\\")
    lines += ["\\bottomrule", "\\end{tabular}", "\\end{table}", ""]
    (HERE / "sections" / "tab_main.tex").write_text("\n".join(lines))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
