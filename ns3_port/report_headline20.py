"""Headline comparisons on 20 held-out seeds with Holm correction (journal plan, step 12).

Seeds 0-9 are the stored held-out runs; seeds 10-19 (results/ns3_eval_ext.csv, run_eval_st.sh SET=ext) are new,
never used for tuning, run with the same binary and settings (seed 0 reruns with the ext settings are
bit-identical to the stored rows). All 8 scenarios, K = 9 and no fading: 16 cases per comparison. Each comparison
is one Holm family over its 16 cases; ΔPDR paired by seed, 95% t interval (19 degrees of freedom), p from the
paired t-test, Holm-adjusted. Energy is sensor energy; lifetime is the time to the first sensor death.
Writes results/ns3_summary_headline20.md. Usage: python3 report_headline20.py
"""

import numpy as np
import pandas as pd
from holm import holm, paired_p
from report_notice_eval import COLS, R, SETS, ci95, paired, ratio_cell, scenarios

OLD = {  # variant -> {seed set: file} for seeds 0-9
    "laqr_e": {"kmeas9_eval": "ns3_eval_measured.csv", "eval": "ns3_eval_v2.csv"},
    "laqr_pm2": dict.fromkeys(("kmeas9_eval", "eval"), "ns3_eval_pm.csv"),
    "laqr_e_n": dict.fromkeys(("kmeas9_eval", "eval"), "ns3_eval_notice.csv"),
    "laqr_pm2_n": dict.fromkeys(("kmeas9_eval", "eval"), "ns3_eval_notice.csv"),
    "qlfr": {"kmeas9_eval": "ns3_eval_measured.csv", "eval": "ns3_eval_er.csv"},
    "qlfr_r": {"kmeas9_eval": "ns3_eval_measured.csv", "eval": "ns3_eval_v2.csv"},
    "qlfr_h2r": {"kmeas9_eval": "ns3_eval_measured.csv", "eval": "ns3_eval_v2.csv"},
    "lqt2or_r": dict.fromkeys(("kmeas9_eval", "eval"), "ns3_eval_2026_heldout.csv"),
    "lqarp_r": dict.fromkeys(("kmeas9_eval", "eval"), "ns3_eval_2026_heldout.csv"),
    "qlar": {"kmeas9_eval": "ns3_eval_measured.csv", "eval": "ns3_eval_v2.csv"},
}
LABEL = {"laqr_e": "LAQR-E", "laqr_pm2": "LAQR-E+M2", "laqr_e_n": "LAQR-E+N", "laqr_pm2_n": "LAQR-E+M2+N",
         "qlfr": "QLFR", "qlfr_r": "QLFR+R", "qlfr_h2r": "QLFR-SR", "lqt2or_r": "LQ-T2OR+R", "lqarp_r": "LQARP+R",
         "qlar": "QLAR"}
PAIRS = [("laqr_e_n", "laqr_e"), ("laqr_pm2_n", "laqr_e"), ("laqr_pm2_n", "laqr_pm2"), ("laqr_e", "qlfr"),
         ("laqr_e", "qlfr_r"), ("laqr_e", "qlfr_h2r"), ("laqr_e_n", "qlfr"), ("laqr_e_n", "qlfr_r"),
         ("laqr_e_n", "qlfr_h2r"), ("laqr_pm2_n", "qlfr_r"), ("laqr_pm2_n", "qlfr_h2r"),
         ("laqr_e_n", "lqt2or_r"), ("laqr_e_n", "lqarp_r"), ("laqr_e_n", "qlar"), ("laqr_pm2_n", "lqt2or_r"),
         ("laqr_pm2_n", "qlfr"), ("laqr_pm2_n", "lqarp_r"), ("laqr_pm2_n", "qlar"), ("laqr_pm2_n", "laqr_e_n")]
# seeds 10-19 of the three other baselines (run_eval_st.sh SET=ext2026); a pair is reported once both sides have them
EXT_FILES = ("ns3_eval_ext.csv", "ns3_eval_ext2026.csv")
EXT = {"kmeas9_ext": "kmeas9_eval", "eval_ext": "eval"}


def load():
    cache, parts = {}, []
    for v, files in OLD.items():
        for ss, f in files.items():
            if f not in cache:
                cache[f] = pd.read_csv(R / f)[COLS]
            d = cache[f]
            parts.append(d[(d.seedset == ss) & (d.variant == v)])
    for f in EXT_FILES:
        p = R / f
        if p.exists():
            e = pd.read_csv(p)[COLS]
            parts.append(e[e.seedset.isin(EXT)].assign(seedset=lambda x: x.seedset.map(EXT)))
    return pd.concat(parts, ignore_index=True).dropna(subset=["pdr"])


def family(d, a, b):
    """The 16 cases of one comparison: (case, per-seed x, per-seed y)."""
    out = []
    for ss, sl in SETS:
        for lab, g in scenarios(d[d.seedset == ss]):
            x, y, n = paired(g, a, b)
            if n >= 2:
                out.append((f"{lab}, {'K = 9' if ss == 'kmeas9_eval' else 'no fading'}", x, y))
    return out


def counts(fam):
    dps = [100 * (x.pdr - y.pdr) for _, x, y in fam]
    ps = [paired_p(dp) for dp in dps]
    adj = holm(ps)
    raw = (sum(p < 0.05 and dp.mean() > 0 for p, dp in zip(ps, dps)), sum(p < 0.05 and dp.mean() < 0 for p, dp in zip(ps, dps)))
    cor = (sum(q < 0.05 and dp.mean() > 0 for q, dp in zip(adj, dps)), sum(q < 0.05 and dp.mean() < 0 for q, dp in zip(adj, dps)))
    return dps, adj, raw, cor


def main():
    d = load()
    nseed = d.groupby("variant").seed.nunique()
    out = ["# Headline comparisons on 20 held-out seeds (0-19), Holm-corrected", "",
           "Seeds 0-9 stored held-out runs, seeds 10-19 new (never used for tuning). 8 scenarios × {K = 9, no fading} "
           "= 16 cases per comparison; ΔPDR paired by seed, mean ± 95% t interval; Holm over the 16 cases. "
           "Energy and lifetime: paired ratio range over the 16 cases. Seeds per variant: "
           + ", ".join(f"{LABEL[v]} {nseed.get(v, 0)}" for v in OLD) + ".", "",
           "## Summary", "",
           "| Comparison | Seeds | Delivery higher / lower, seeds 0-9 (95%) | All seeds (95%) | All seeds (Holm) "
           "| ΔPDR range (pts) | Energy ratio | Lifetime ratio |", "|---|---|---|---|---|---|---|---|"]
    detail = []
    delay = ["## Mean delay of delivered packets", "", "| Comparison | Delay (s), range over the 16 cases | Difference (s), "
             "range | Difference (s), mean over the cases |", "|---|---|---|---|"]
    for a, b in PAIRS:
        fam = family(d, a, b)
        if not fam:
            continue
        dps, adj, raw, cor = counts(fam)
        f10 = [(lab, x[x.index < 10], y[y.index < 10]) for lab, x, y in fam]
        _, _, raw10, _ = counts(f10)
        er = [(x.energy_used / y.energy_used).mean() for _, x, y in fam]
        lr = [(x.lifetime / y.lifetime).mean() for _, x, y in fam]
        mm = [dp.mean() for dp in dps]
        ns = min(len(dp) for dp in dps)
        out.append(f"| {LABEL[a]} vs {LABEL[b]} | {ns} | {raw10[0]} / {raw10[1]} | {raw[0]} / {raw[1]} | "
                   f"**{cor[0]} / {cor[1]}** | {min(mm):+.1f} to {max(mm):+.1f} | {min(er):.2f}–{max(er):.2f} | "
                   f"{min(lr):.2f}–{max(lr):.2f} |")
        dl = [(x.delay - y.delay).mean() for _, x, y in fam]
        da, db = [x.delay.mean() for _, x, _ in fam], [y.delay.mean() for _, _, y in fam]
        delay.append(f"| {LABEL[a]} vs {LABEL[b]} | {min(da):.2f}–{max(da):.2f} vs {min(db):.2f}–{max(db):.2f} | "
                     f"{min(dl):+.2f} to {max(dl):+.2f} | {sum(dl) / len(dl):+.2f} |")
        detail += [f"## {LABEL[a]} vs {LABEL[b]}", "",
                   "| Case | Seeds | PDR | ΔPDR (pts) | Holm p | Energy ratio | Lifetime ratio |",
                   "|---|---|---|---|---|---|---|"]
        for (lab, x, y), dp, q in zip(fam, dps, adj):
            c = 100 * ci95(dp / 100)
            cell = f"{dp.mean():+.1f} ± {c:.1f}"
            detail.append(f"| {lab} | {len(dp)} | {x.pdr.mean():.3f} | {'**' + cell + '**' if q < 0.05 else cell} | "
                          f"{q:.3f} | {ratio_cell(x.energy_used / y.energy_used)[0]} | "
                          f"{ratio_cell(x.lifetime / y.lifetime)[0]} |")
        detail.append("")
    text = "\n".join(out + [""] + detail + delay)
    (R / "ns3_summary_headline20.md").write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
