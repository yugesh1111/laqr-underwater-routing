"""Held-out evaluation of delivery notices (seeds 0-9; configuration frozen on development seeds 101-103).

Notice variants (results/ns3_eval_notice.csv, run_eval_st.sh SET=notice): the receiving surface sink broadcasts a
delivery notice at +12 dB (126 dB), with notice censoring.
  laqr_e_n    LAQR-E + notice                      control laqr_e   (ns3_eval_v2.csv / ns3_eval_measured.csv)
  laqr_pm2_n  LAQR-E + memory + 2 retries + notice  control laqr_pm2 (ns3_eval_pm.csv)
Every comparison is paired by seed within each of the 8 scenarios (as report_er.py), 95% t interval (9 degrees of
freedom with all 10 seeds); a difference counts only when the interval excludes zero. Energy is sensor energy (sinks are powered
buoys); lifetime is the time to the first sensor death.
Writes results/ns3_summary_notice.md. Usage: python3 report_notice_eval.py
"""

from pathlib import Path

import numpy as np
import pandas as pd
from holm import holm, paired_p, t95

R = Path(__file__).resolve().parent / "results"
SETS = (("kmeas9_eval", "sea-measured fading (K = 9)"), ("eval", "no fading"))
COLS = ["seedset", "experiment", "scenario", "variant", "sources", "nodes", "seed", "speed", "pdr", "delay",
        "energy_used", "lifetime"]
FILES = {  # variant -> {seed set: file}
    "laqr_e": {"kmeas9_eval": "ns3_eval_measured.csv", "eval": "ns3_eval_v2.csv"},
    "laqr_pm2": dict.fromkeys(("kmeas9_eval", "eval"), "ns3_eval_pm.csv"),
    "laqr_e_n": dict.fromkeys(("kmeas9_eval", "eval"), "ns3_eval_notice.csv"),
    "laqr_pm2_n": dict.fromkeys(("kmeas9_eval", "eval"), "ns3_eval_notice.csv"),
    "qlfr": {"kmeas9_eval": "ns3_eval_measured.csv", "eval": "ns3_eval_er.csv"},
    "lqt2or_r": dict.fromkeys(("kmeas9_eval", "eval"), "ns3_eval_2026_heldout.csv"),
}
LABEL = {"laqr_e": "LAQR-E", "laqr_pm2": "LAQR-E + memory + 2 retries", "laqr_e_n": "LAQR-E + notice",
         "laqr_pm2_n": "LAQR-E + memory + 2 retries + notice", "qlfr": "QLFR (base paper)",
         "lqt2or_r": "LQ-T2OR (2026) + 1 retry"}
PAIRS = [("laqr_e_n", "laqr_e"), ("laqr_pm2_n", "laqr_pm2"), ("laqr_pm2_n", "laqr_e"), ("laqr_e_n", "qlfr"),
         ("laqr_pm2_n", "lqt2or_r")]


def load():
    cache, parts = {}, []
    for v, files in FILES.items():
        for ss, f in files.items():
            if f not in cache:
                p = R / f
                cache[f] = pd.read_csv(p)[COLS] if p.exists() else pd.DataFrame(columns=COLS)
            d = cache[f]
            parts.append(d[(d.seedset == ss) & (d.variant == v)])
    d = pd.concat(parts, ignore_index=True).dropna(subset=["pdr"])
    return d


def scenarios(d):
    out = [(f"density, {sc}", d[(d.experiment == "density") & (d.scenario == sc)]) for sc in ("desync", "sync")]
    out += [(f"{s} sources", d[(d.experiment == "load") & (d.sources == s)]) for s in (1, 2, 5, 10)]
    out += [(f"{s} m/s", d[(d.experiment == "speed") & (d.speed == s)]) for s in (1, 5)]
    return out


T95 = {2: 12.706, 3: 4.303, 4: 3.182, 5: 2.776, 6: 2.571, 7: 2.447, 8: 2.365, 9: 2.306, 10: 2.262}


def ci95(x):
    """Half-width of the 95% t interval (n - 1 degrees of freedom; 2.262 for the full 10 seeds)."""
    x = np.asarray(x, float)
    return (T95.get(len(x)) or t95(len(x))) * x.std(ddof=1) / np.sqrt(len(x)) if len(x) > 1 else float("nan")


def ratio_cell(r):
    """Mean ratio ± 95% t interval; bold when the interval excludes 1. Returns (cell, -1/0/+1 vs 1)."""
    m, c = r.mean(), ci95(r)
    side = -1 if m + c < 1 else (1 if m - c > 1 else 0)
    cell = f"{m:.2f} ± {c:.2f}"
    return (f"**{cell}**" if side else cell), side


def paired(g, a, b):
    """Runs matched one to one (same seed, nodes, sources, speed), then per-seed means over the matched runs."""
    cols = ["pdr", "energy_used", "lifetime", "delay"]
    key = ["seed", "nodes", "sources", "speed"]
    m = g[g.variant == a][key + cols].merge(g[g.variant == b][key + cols], on=key, suffixes=("", "_b"))
    x = m.groupby("seed")[cols].mean()
    y = m.groupby("seed")[[c + "_b" for c in cols]].mean().set_axis(cols, axis=1)
    return x, y, len(x)


def main():
    d = load()
    out = ["# Delivery notices: held-out evaluation (seeds 0-9)", "",
           "Configuration frozen on development seeds 101-103 before these runs: the receiving surface sink "
           "broadcasts a delivery notice at +12 dB, with notice censoring. Paired by seed within each scenario; "
           "ΔPDR in points with its 95% t interval (n - 1 degrees of freedom; 9 with all 10 seeds); **bold** = the interval excludes zero. "
           "Energy and lifetime are paired ratios with their 95% t interval, bold when it excludes 1 (sensor energy; first sensor death). Holm p: paired t-test on the per-seed ΔPDR, Holm-adjusted within each comparison over its 16 scenario-channel cases (8 scenarios × 2 channels).", ""]
    fam = {}  # Holm family: one comparison over all 16 scenario-channel cases
    for a, b in PAIRS:
        keys, ps = [], []
        for ss, _ in SETS:
            for lab, g in scenarios(d[d.seedset == ss]):
                x, y, n = paired(g, a, b)
                if n >= 2:
                    keys.append((ss, lab))
                    ps.append(paired_p(100 * (x.pdr - y.pdr)))
        fam[a, b] = dict(zip(keys, holm(ps)))
    for ss, sl in SETS:
        ds = d[d.seedset == ss]
        for a, b in PAIRS:
            if not (ds.variant == a).any() or not (ds.variant == b).any():
                continue
            out += [f"## {LABEL[a]} vs {LABEL[b]}, {sl}", "",
                    "| Scenario | Seeds | PDR | ΔPDR (pts) | Holm p | Energy ratio | Lifetime ratio | Δdelay (s) |",
                    "|---|---|---|---|---|---|---|---|"]
            wins = losses = e_less = l_more = 0
            cells, ps = [], []
            for lab, g in scenarios(ds):
                x, y, n = paired(g, a, b)
                if n < 2:
                    continue
                dp = 100 * (x.pdr - y.pdr)
                c = 100 * ci95(dp / 100)
                sig = dp.mean() - c > 0 or dp.mean() + c < 0
                wins += dp.mean() - c > 0
                losses += dp.mean() + c < 0
                cell = f"{dp.mean():+.1f} ± {c:.1f}"
                er, lr = ratio_cell(x.energy_used / y.energy_used), ratio_cell(x.lifetime / y.lifetime)
                e_less += er[1] < 0
                l_more += lr[1] > 0
                ps.append(paired_p(dp))
                cells.append((lab, n, x.pdr.mean(), "**" + cell + "**" if sig else cell, er[0], lr[0],
                              (x.delay - y.delay).mean(), dp.mean()))
            adj = [fam[a, b][ss, cl[0]] for cl in cells]
            hw = sum(1 for cl, q in zip(cells, adj) if q < 0.05 and cl[7] > 0)
            hl = sum(1 for cl, q in zip(cells, adj) if q < 0.05 and cl[7] < 0)
            for (lab, n, pdr, cell, er, lr, dd, _), q in zip(cells, adj):
                out.append(f"| {lab} | {n} | {pdr:.3f} | {cell} | {q:.3f} | {er} | {lr} | {dd:+.2f} |")
            out += ["", f"Delivery higher in {wins}, lower in {losses} (after Holm over the 16 cases: "
                    f"higher in {hw}, lower in {hl}); sensor energy lower in {e_less}; lifetime longer "
                    f"in {l_more} of the scenarios shown.", ""]
    text = "\n".join(out)
    (R / "ns3_summary_notice.md").write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
