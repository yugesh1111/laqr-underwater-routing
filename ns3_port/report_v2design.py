"""Steps 1 to 5 of the plan of 20 Dec 2026 (docs/35): strict retry limit, the v2 and v3 designs, light traffic, short lists and
the removal of single parts. The comparisons were fixed before the runs they use: those of v2 before seeds 310-319 and those of
v3 before seeds 320-329. v3 exists because v2 lost packets in light traffic on seeds 310-319.

Data (all written by batch.py, every run with --strictRetx=1 --sharedWorld=1):
  results/ns3_eval_strict.csv     16 cases, seeds 0-9: the existing versions and baselines
  results/ns3_eval_v2design.csv   16 cases, seeds 310-319 (never used before): v2, and LQ-T2OR + R at 1 and 2 sources
  results/ns3_eval_v3.csv         16 cases, seeds 320-329 (never used before): v3, and LQ-T2OR + R at 1 and 2 sources
  results/ns3_eval_shortlist.csv  lists of 2, 3, 4 and 6 candidates, seeds 320-329
  results/ns3_ablation_v3.csv     v3 without one part, 5 cases, seeds 320-329
  results/ns3_ablation_light.csv  v3 without one part at 1 and 2 sources, seeds 320-329
The light-traffic removals and "no age model" were added after the v3 results were known, with v3 already frozen: they explain
which part does what and were not used to choose anything.
Differences are paired by seed. A case counts as higher or lower only if its paired t-test survives Holm's correction over
the cases of that comparison. "Mean" is the average over cases for each seed, with a 95% t interval over the seeds.

Usage: python3 ns3_port/report_v2design.py [--partial]   -> results/ns3_summary_v2design.md
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from holm import holm, paired_p, t95

R = Path(__file__).resolve().parent / "results"
PARTIAL = "--partial" in sys.argv
LABEL = {
    "qlfr": "QLFR (published)", "qlfr_r": "QLFR + 1 retry", "qlfr_sr": "QLFR-SR", "qlfr_all_max": "QLFR + old add-ons, no cap",
    "lqt2or_r": "LQ-T2OR + 1 retry", "laqr_e_n": "LAQR-E + notice", "laqr_pm2_n": "LAQR-E full",
    "laqr_full_long": "LAQR-E full, longer lists", "laqr_v2": "LAQR-E v2", "laqr_v3": "LAQR-E v3", "qlfr_v2": "QLFR + the same add-ons",
    "v3_no_notice": "no delivery notices", "v3_no_repeat_ids": "notices do not repeat earlier deliveries",
    "v3_no_lasthop_retry": "no retry on the last hop", "v3_no_time_order": "candidates ordered by Q only",
    "v3_no_deadend_flag": "no dead-end flag in beacons", "v3_no_learning": "links estimated from beacons only",
    "v3_no_age_model": "links learned, age of entries ignored", "v3_no_memory": "no progress memory", "v3_no_suppression": "no retry suppression",
    "v3_no_sparse_beacons": "beacons every round", "v3_no_retry": "no retries", "v3_two_retries": "2 retries instead of 3",
    "v3_list_rho95": "lists stop at 95% reliability", "v3_no_jitter": "no random retry delay",
    "qorder": "ordered by Q, no dead-end flag", "qt1": "Q-learning of the remaining time (best candidate)",
    "depth_only": "shallowest first, nothing learned",
    "laqr_v4": "LAQR-E v4", "v4_no_notice": "no delivery notices", "v4_no_repeat_ids": "notices do not repeat earlier deliveries",
    "v4_no_lasthop_retry": "no retry on the last hop", "v4_no_retry": "no retries", "v4_two_retries": "2 retries instead of 3",
    "v4_no_jitter": "no random retry delay", "v4_no_suppression": "no retry suppression", "v4_no_memory": "no progress memory",
    "v4_no_sparse_beacons": "beacons every round", "v4_list_rho95": "lists stop at 95% reliability",
    "v4_qlfr_q": "ordered by QLFR's Q-value", "v4_fixed_rule": "no Q-learning: fixed depth rule", "v4_no_discount": "no discount",
    "v4_beacons_only": "links from beacons only", "v4_links_in_q": "learned links also inside the Q-values",
    "v4_no_age_model": "learned links, age of entries ignored",
    "qt2": "Q-learning of the remaining time (whole list)", "qt2_no_learning": "the same, links from beacons only",
}


def load(name, want):
    p = R / name
    if not p.exists() or p.stat().st_size == 0:
        return None
    d = pd.read_csv(p)
    d["extra"] = d["extra"].fillna("")
    key = ["variant", "experiment", "scenario", "nodes", "sources", "speed", "fadingK", "extra", "seed"]
    assert not d.duplicated(key).any(), f"{name}: duplicate rows"
    assert d.pdr.notna().all(), f"{name}: rows without a result"
    if len(d) != want and not PARTIAL:
        sys.exit(f"{name}: {len(d)} rows of {want}; use --partial for an early look")
    print(f"{name}: {len(d)} of {want} rows")
    d["e_del"] = d.energy_used / (d.pdr * d.gen).clip(lower=1)
    return d


def case_names(d):
    if "name" in d:  # report_v3_hard.py brings its own names
        return d["name"]
    fade = np.where(d.fadingK < 0, "no fading", "K = 9")
    load_ = d.sources.astype(str) + np.where(d.sources == 1, " source, ", " sources, ") + fade
    speed = d.speed.astype(str) + " m/s, " + fade
    dens = "100-500 nodes, " + np.where(d.scenario == "sync", "simultaneous, ", "spread, ") + fade
    lst = d.nodes.astype(str) + " nodes, list of " + d.extra.str.extract(r"listMax=(\d+)", expand=False).fillna("8")
    abl = d.nodes.astype(str) + " nodes, " + d.sources.astype(str) + " sources, " + fade
    return np.select([d.experiment == e for e in ("load", "speed", "density", "list", "ablation")], [load_, speed, dens, lst, abl], "")


def compare(d, a, b):
    """Per-case and pooled paired differences a - b."""
    cols = ["pdr", "delay", "delayP90", "energy_used", "lifetime", "e_del"]
    g = d.assign(case=case_names(d)).groupby(["variant", "case", "seed"])[cols].mean()
    if a not in g.index.get_level_values(0) or b not in g.index.get_level_values(0):
        return None
    x, y = g.loc[a].align(g.loc[b], join="inner")
    if not len(x):
        return None
    dp, dd, d90 = 100 * (x.pdr - y.pdr), x.delay - y.delay, x.delayP90 - y.delayP90
    rows = []
    for c in dict.fromkeys(x.index.get_level_values(0)):
        v, w = dp.loc[c], dd.loc[c]
        n = len(v)
        ci = lambda s: t95(n) * s.std(ddof=1) / n**0.5 if n > 1 else float("nan")
        rows.append(dict(case=c, n=n, a=100 * x.pdr.loc[c].mean(), b=100 * y.pdr.loc[c].mean(), dp=v.mean(), ci=ci(v), p=paired_p(v),
                         da=x.delay.loc[c].mean(), db=y.delay.loc[c].mean(), dd=w.mean(), cid=ci(w), pd=paired_p(w),
                         e=(x.energy_used.loc[c] / y.energy_used.loc[c]).mean(), ed=(x.e_del.loc[c] / y.e_del.loc[c]).mean(),
                         life=(x.lifetime.loc[c] / y.lifetime.loc[c]).mean()))
    t = pd.DataFrame(rows)
    t["hp"], t["hd"] = holm(t.p), holm(t.pd)
    full = dp.groupby(level=1).count() == len(t)  # seeds that have every case
    seeds = full[full].index

    def pooled(s):
        m = s.groupby(level=1).mean().loc[seeds]
        return m.mean(), (t95(len(m)) * m.std(ddof=1) / len(m) ** 0.5 if len(m) > 1 else float("nan"))

    return dict(t=t, dp=pooled(dp), dd=pooled(dd), d90=pooled(d90), seeds=len(seeds), wins=int((dp > 0).sum()), pairs=len(dp))


def count(t, col, p, sign):
    return int(((t[p] < 0.05) & (sign * t[col] > 0)).sum())


def summary(d, pairs, out):
    out += ["| Comparison | Cases | Delivery higher / lower (Holm) | Mean change in delivery (points) | Range over cases | Delay shorter / longer (Holm) "
            "| Mean change in delay (s) | Slowest 10% of packets (s) | Energy | Energy per delivered packet | First-node lifetime |",
            "|---|---|---|---|---|---|---|---|---|---|---|"]
    for a, b in pairs:
        r = compare(d, a, b)
        if r is None:
            continue
        t = r["t"]
        out.append(f"| {LABEL[a]} vs {LABEL[b]} | {len(t)} | **{count(t, 'dp', 'hp', 1)} / {count(t, 'dp', 'hp', -1)}** "
                   f"| {r['dp'][0]:+.2f} ± {r['dp'][1]:.2f} | {t.dp.min():+.1f} to {t.dp.max():+.1f} "
                   f"| {count(t, 'dd', 'hd', -1)} / {count(t, 'dd', 'hd', 1)} | {r['dd'][0]:+.2f} ± {r['dd'][1]:.2f} "
                   f"| {r['d90'][0]:+.2f} ± {r['d90'][1]:.2f} | {t.e.min():.2f}-{t.e.max():.2f}× (mean {t.e.mean():.2f}) "
                   f"| {t.ed.min():.2f}-{t.ed.max():.2f}× | {t.life.min():.2f}-{t.life.max():.2f}× |")
    out.append("")


def detail(d, a, b, out):
    r = compare(d, a, b)
    if r is None:
        return
    out += [f"### {LABEL[a]} vs {LABEL[b]}", "", "| Case | Delivery | Change (points) | Holm p | Delay (s) | Change (s) | Holm p | Energy |",
            "|---|---|---|---|---|---|---|---|"]
    for _, x in r["t"].iterrows():
        b1 = "**" if x.hp < 0.05 else ""
        b2 = "**" if x.hd < 0.05 else ""
        out.append(f"| {x.case} | {x.a:.1f}% vs {x.b:.1f}% | {b1}{x.dp:+.1f} ± {x.ci:.1f}{b1} | {x.hp:.3f} | {x.da:.2f} vs {x.db:.2f} "
                   f"| {b2}{x.dd:+.2f} ± {x.cid:.2f}{b2} | {x.hd:.3f} | {x.e:.2f}× |")
    out += ["", f"Higher in {r['wins']} of {r['pairs']} paired values.", ""]


def means(d, variants, out):
    g = d.assign(case=case_names(d)).groupby(["variant", "case"])[["pdr", "delay", "energy_used"]].mean()
    cases = list(dict.fromkeys(case_names(d)))
    out += ["| Case | " + " | ".join(LABEL[v] for v in variants) + " |", "|---" * (len(variants) + 1) + "|"]
    for c in cases:
        cells = [f"{100 * g.loc[(v, c), 'pdr']:.1f}%, {g.loc[(v, c), 'delay']:.2f} s" if (v, c) in g.index else "" for v in variants]
        out.append(f"| {c} | " + " | ".join(cells) + " |")
    out.append("")


def main():
    out = ["# Strict retry limit, LAQR-E v2 and v3, light traffic, short lists and single parts (20 Dec 2026)", "",
           *__doc__.split("\n")[4:17], ""]
    s = load("ns3_eval_strict.csv", 2560)
    if s is not None:
        out += ["## 1. The main tests with the retry limit kept across rounds (seeds 0-9)", ""]
        ours = ("laqr_full_long", "laqr_pm2_n", "laqr_e_n")
        summary(s, [(a, b) for a in ours for b in ("qlfr", "qlfr_r", "qlfr_sr", "qlfr_all_max", "lqt2or_r")], out)
        means(s, ["qlfr", "qlfr_r", "qlfr_sr", "qlfr_all_max", "lqt2or_r", *reversed(ours)], out)
    v = load("ns3_eval_v2design.csv", 1320)
    if v is not None:
        out += ["## 2. LAQR-E v2 on unused seeds (310-319)", ""]
        summary(v, [("laqr_v2", "laqr_full_long"), ("laqr_v2", "qlfr"), ("laqr_v2", "qlfr_v2"), ("qlfr_v2", "qlfr"),
                    ("laqr_full_long", "qlfr")], out)
        for b in ("laqr_full_long", "qlfr", "qlfr_v2"):
            detail(v, "laqr_v2", b, out)
        light = v[(v.experiment == "load") & (v.sources < 5)]
        out += ["### Light traffic, 1 and 2 sources: where v2 falls short", ""]
        summary(light, [("laqr_v2", "lqt2or_r"), ("laqr_full_long", "lqt2or_r"), ("qlfr_v2", "lqt2or_r")], out)
        detail(light, "laqr_v2", "lqt2or_r", out)
    w = load("ns3_eval_v3.csv", 1320)
    if w is not None:
        out += ["## 3. LAQR-E v3 on unused seeds (320-329)", ""]
        summary(w, [("laqr_v3", "laqr_full_long"), ("laqr_v3", "qlfr"), ("laqr_v3", "qlfr_v2"), ("qlfr_v2", "qlfr")], out)
        for b in ("laqr_full_long", "qlfr", "qlfr_v2"):
            detail(w, "laqr_v3", b, out)
        out += ["### Light traffic: 1 and 2 sources against LQ-T2OR + 1 retry (seeds 320-329)", ""]
        light = w[(w.experiment == "load") & (w.sources < 5)]
        summary(light, [("laqr_v3", "lqt2or_r"), ("laqr_full_long", "lqt2or_r"), ("qlfr_v2", "lqt2or_r")], out)
        detail(light, "laqr_v3", "lqt2or_r", out)
    h = load("ns3_eval_shortlist.csv", 400)
    if h is not None:
        out += ["## 4. Short candidate lists: where the learned links pay (10 sources, K = 9, seeds 320-329)", ""]
        summary(h, [("laqr_v3", "qlfr_v2"), ("laqr_v3", "v3_no_learning"), ("laqr_v3", "v3_no_time_order"), ("v3_no_time_order", "qlfr_v2"),
                    ("v3_no_learning", "qlfr_v2"), ("laqr_v3", "v3_no_age_model"), ("v3_no_age_model", "v3_no_learning")], out)
        means(h, ["qlfr_v2", "v3_no_learning", "v3_no_time_order", "v3_no_age_model", "laqr_v3"], out)
        detail(h, "laqr_v3", "qlfr_v2", out)
    b = load("ns3_ablation_v3.csv", 700)
    if b is not None:
        out += ["## 5. v3 without one part (seeds 320-329)", "", "Each row is the version without the part, compared with the complete v3.", ""]
        summary(b, [(x, "laqr_v3") for x in LABEL if x.startswith("v3_")], out)
        means(b, ["laqr_v3", *(x for x in LABEL if x.startswith("v3_"))], out)
    c = load("ns3_ablation_light.csv", 160)
    if c is not None and w is not None:
        c = pd.concat([c, w[(w.variant == "laqr_v3") & (w.experiment == "load") & (w.sources < 5)]])
        out += ["### The same at 1 and 2 sources (300 nodes)", ""]
        parts = ["v3_no_deadend_flag", "v3_list_rho95", "v3_no_time_order", "v3_no_learning"]
        summary(c, [(x, "laqr_v3") for x in parts], out)
        means(c, ["laqr_v3", *parts], out)
    if PARTIAL:
        print("\n".join(out))
        return
    (R / "ns3_summary_v2design.md").write_text("\n".join(out) + "\n")
    print("wrote results/ns3_summary_v2design.md")


if __name__ == "__main__":
    main()
