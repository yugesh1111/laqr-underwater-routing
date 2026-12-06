"""Held-out evaluation of delivery notices (seeds 0-9; configuration frozen on development seeds 101-103).

Notice variants (results/ns3_eval_notice.csv, run_eval_st.sh SET=notice): the receiving surface sink broadcasts a
delivery notice at +12 dB (126 dB), with notice censoring.
  laqr_e_n    LAQR-E + notice                      control laqr_e   (ns3_eval_v2.csv / ns3_eval_measured.csv)
  laqr_pm2_n  LAQR-E + memory + 2 retries + notice  control laqr_pm2 (ns3_eval_pm.csv)
Every comparison is paired by seed within each of the 8 scenarios (as report_er.py), 95% t interval with 9 degrees
of freedom; a difference counts only when the interval excludes zero. Energy is sensor energy (sinks are powered
buoys); lifetime is the time to the first sensor death.
Writes results/ns3_summary_notice.md. Usage: python3 report_notice_eval.py
"""

from pathlib import Path

import numpy as np
import pandas as pd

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


def ci95(x):
    x = np.asarray(x, float)
    return 2.262 * x.std(ddof=1) / np.sqrt(len(x)) if len(x) > 1 else float("nan")


def paired(g, a, b):
    """Per-seed means over the scenario's runs, then paired differences."""
    cols = ["pdr", "energy_used", "lifetime", "delay"]
    x = g[g.variant == a].groupby("seed")[cols].mean()
    y = g[g.variant == b].groupby("seed")[cols].mean()
    k = x.index.intersection(y.index)
    return x.loc[k], y.loc[k], len(k)


def main():
    d = load()
    out = ["# Delivery notices: held-out evaluation (seeds 0-9)", "",
           "Configuration frozen on development seeds 101-103 before these runs: the receiving surface sink "
           "broadcasts a delivery notice at +12 dB, with notice censoring. Paired by seed within each scenario; "
           "ΔPDR in points with its 95% t interval (9 degrees of freedom); **bold** = the interval excludes zero. "
           "Energy and lifetime are ratios (sensor energy; first sensor death).", ""]
    for ss, sl in SETS:
        ds = d[d.seedset == ss]
        for a, b in PAIRS:
            if not (ds.variant == a).any() or not (ds.variant == b).any():
                continue
            out += [f"## {LABEL[a]} vs {LABEL[b]}, {sl}", "",
                    "| Scenario | Seeds | PDR | ΔPDR (pts) | Energy ratio | Lifetime ratio | Δdelay (s) |",
                    "|---|---|---|---|---|---|---|"]
            wins = losses = 0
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
                out.append(f"| {lab} | {n} | {x.pdr.mean():.3f} | {'**' + cell + '**' if sig else cell} | "
                           f"{(x.energy_used / y.energy_used).mean():.2f} | {(x.lifetime / y.lifetime).mean():.2f} | "
                           f"{(x.delay - y.delay).mean():+.2f} |")
            out += ["", f"Delivery higher in {wins}, lower in {losses} of the scenarios shown.", ""]
    text = "\n".join(out)
    (R / "ns3_summary_notice.md").write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
