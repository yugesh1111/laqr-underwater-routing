"""Held-out test of audible-slot holding time (--holdHidden=0.3) in LAQR-E full, seeds 0-9, 16 cases.

Data: results/ns3_eval_delay.csv (run_eval_st.sh SET=delay): LAQR-E full with and without it, and QLFR, all on one
platform so pairs share their starting positions. Frozen on development seeds 101-110 (run_delay_dev.sh). Differences are
paired by seed, 95% t interval, Holm over the 16 cases. Writes results/ns3_summary_delay.md.
"""
import pandas as pd
from holm import holm, paired_p
from report_notice_eval import R, SETS, ci95, paired, scenarios

COLS = ["seedset", "experiment", "scenario", "variant", "sources", "nodes", "seed", "speed", "pdr", "delay",
        "energy_used", "lifetime"]
d = pd.read_csv(R / "ns3_eval_delay.csv")[COLS].dropna(subset=["pdr"])


def fam(a, b):
    return [(f"{lab}, {'K = 9' if ss == 'kmeas9_eval' else 'no fading'}", *paired(g, a, b)[:2])
            for ss, _ in SETS for lab, g in scenarios(d[d.seedset == ss])]


def wl(diffs):
    adj = holm([paired_p(x) for x in diffs])
    return [q < 0.05 for q in adj], (sum(q < 0.05 and x.mean() > 0 for q, x in zip(adj, diffs)),
                                     sum(q < 0.05 and x.mean() < 0 for q, x in zip(adj, diffs)))


out = ["# Audible-slot holding time in LAQR-E full: held-out seeds 0-9", "",
       "A candidate waits 0.3 instead of 1 slot for each better-ranked sensor it cannot hear.", ""]
for a, b, name in (("laqr_pm2_n_h3", "laqr_pm2_n", "With it vs LAQR-E full"), ("laqr_pm2_n_h3", "qlfr", "With it vs QLFR"),
                   ("laqr_pm2_n", "qlfr", "LAQR-E full vs QLFR")):
    f = fam(a, b)
    dp, dl = [100 * (x.pdr - y.pdr) for _, x, y in f], [x.delay - y.delay for _, x, y in f]
    sp, (h, l) = wl(dp)
    sd, (dh, dlow) = wl(dl)
    e = [((x.energy_used / x.pdr) / (y.energy_used / y.pdr)).mean() for _, x, y in f]
    rel = [100 * (x.delay.mean() / y.delay.mean() - 1) for _, x, y in f]
    out += [f"## {name}", "", f"Delivery higher / lower: **{h} / {l}** of {len(f)} (Holm). Delay longer / shorter: "
            f"**{dh} / {dlow}**. Mean change: {sum(x.mean() for x in dp) / len(dp):+.2f} points, "
            f"{sum(rel) / len(rel):+.1f}% delay; energy per delivered packet {min(e):.2f}-{max(e):.2f}x.", "",
            "| Case | Delivery | Change (points) | Delay (s) | Change (s) | Change | Energy per delivered |",
            "|---|---|---|---|---|---|---|"]
    for (lab, x, y), p, q, s1, s2, r, ee in zip(f, dp, dl, sp, sd, rel, e):
        B = lambda t, s: f"**{t}**" if s else t
        out.append(f"| {lab} | {x.pdr.mean():.3f} | {B(f'{p.mean():+.1f} ± {100 * ci95(p / 100):.1f}', s1)} | {x.delay.mean():.2f} | "
                   f"{B(f'{q.mean():+.2f} ± {ci95(q):.2f}', s2)} | {r:+.0f}% | {ee:.2f}x |")
    out.append("")
(R / "ns3_summary_delay.md").write_text("\n".join(out))
print("\n".join(out))
