"""Notice power margin, held out (journal plan, step 7): does the delivery notice need +12 dB?

The frozen notice configuration sends the receiving sink's notice at 126 dB, 12 dB above the sensors' 114 dB. This
report reruns the same configuration with the notice at the sensors' own power (+0 dB, 114 dB) and at +6 dB (120 dB),
on held-out seeds 0-9, all 8 scenarios, K = 9 and no fading (results/ns3_eval_notice_db.csv, run_eval_st.sh
SET=notice_db). The +12 dB runs and the controls without notices are the stored held-out runs (report_notice_eval.py).
Every comparison is paired by seed within a scenario; ΔPDR in points, 95% t interval, Holm-adjusted p within each
comparison over its 16 scenario-channel cases. Energy is sensor energy (the sink is a powered buoy).
Writes results/ns3_summary_notice_db.md. Usage: python3 report_notice_db.py
"""

import numpy as np
import pandas as pd
from holm import holm, paired_p
from report_notice_eval import COLS, R, SETS, ci95, load, paired, scenarios

LEVELS = [("+0 dB", "_n0"), ("+6 dB", "_n6"), ("+12 dB", "_n")]
BASES = [("laqr_e", "LAQR-E"), ("laqr_pm2", "LAQR-E + memory + 2 retries")]


def load_all():
    d = load()
    p = R / "ns3_eval_notice_db.csv"
    if p.exists():
        d = pd.concat([d, pd.read_csv(p)[COLS].dropna(subset=["pdr"])], ignore_index=True)
    return d


def cells(d, a, b):
    """Per scenario-channel case: (label, per-seed ΔPDR in points, energy ratio per seed)."""
    out = []
    for ss, sl in SETS:
        ds = d[d.seedset == ss]
        for lab, g in scenarios(ds):
            x, y, n = paired(g, a, b)
            if n < 2:
                continue
            out.append((f"{lab}, {'K = 9' if ss.startswith('kmeas9') else 'no fading'}",
                        100 * (x.pdr - y.pdr), x.energy_used / y.energy_used))
    return out


def fmt(dp, q):
    c = 100 * ci95(dp / 100)
    cell = f"{dp.mean():+.1f} ± {c:.1f}"
    return f"**{cell}**" if q < 0.05 else cell


def main():
    d = load_all()
    out = ["# Notice power margin: +0, +6 and +12 dB (held-out seeds 0-9)", "",
           "Same frozen notice configuration (receiving sink only, one notice, censoring), notice sent at the "
           "sensors' power (+0 dB), +6 dB or +12 dB. ΔPDR against the same protocol without notices, in points, "
           "mean ± 95% t interval; **bold** = Holm-adjusted p < 0.05 within the comparison (16 cases: 8 scenarios × "
           "2 channels). Energy: paired sensor-energy ratio, range over cases.", ""]
    summary = []
    for base, blab in BASES:
        comps = [(lv, base + suf) for lv, suf in LEVELS if (d.variant == base + suf).any()]
        if not comps:
            continue
        table = {}
        for lv, v in comps:
            cs = cells(d, v, base)
            adj = holm([paired_p(dp) for _, dp, _ in cs])
            table[lv] = {lab: (dp, q, er) for (lab, dp, er), q in zip(cs, adj)}
            ups = sum(q < 0.05 and dp.mean() > 0 for dp, q, _ in table[lv].values())
            downs = sum(q < 0.05 and dp.mean() < 0 for dp, q, _ in table[lv].values())
            ers = [er.mean() for _, _, er in table[lv].values()]
            summary.append(f"| {blab} + notice {lv} | {len(cs)} | {ups} / {downs} | "
                           f"{min(ers):.2f}–{max(ers):.2f} |" if ers else f"| {blab} + notice {lv} | 0 | | |")
        labs = [lab for lab in next(iter(table.values()))]
        out += [f"## {blab} + notice vs {blab}", "",
                "| Case | " + " | ".join(lv for lv, _ in comps) + " |", "|---|" + "---|" * len(comps)]
        for lab in labs:
            row = [fmt(table[lv][lab][0], table[lv][lab][1]) if lab in table[lv] else "–" for lv, _ in comps]
            out.append(f"| {lab} | " + " | ".join(row) + " |")
        out.append("")
        # how much of the +12 dB gain the lower powers keep (mean over cases where +12 dB gains significantly)
        if "+12 dB" in table:
            sig = [lab for lab, (dp, q, _) in table["+12 dB"].items() if q < 0.05 and dp.mean() > 0]
            if sig:
                g12 = np.mean([table["+12 dB"][lab][0].mean() for lab in sig])
                keep = [f"{lv}: {np.mean([table[lv][lab][0].mean() for lab in sig if lab in table[lv]]) / g12:.0%}"
                        for lv, _ in comps if lv != "+12 dB" and all(lab in table[lv] for lab in sig)]
                out += [f"Share of the +12 dB delivery gain kept, over the {len(sig)} cases where +12 dB gains "
                        f"significantly: " + ", ".join(keep) + ".", ""]
    out += ["## Summary", "", "| Protocol | Cases | Delivery higher / lower (Holm) | Energy ratio |",
            "|---|---|---|---|"] + summary + [""]
    text = "\n".join(out)
    (R / "ns3_summary_notice_db.md").write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
