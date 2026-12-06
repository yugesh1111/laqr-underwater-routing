"""Density-sweep delivery table shared by the Review 0 deck and report, computed from the Linux held-out runs.

Setting: no fading, evaluation seeds 0-9, density sweep with spread-out traffic (5 sources, 3 m/s). A protocol is
listed only when all 10 seeds at all 5 densities exist, so a run still in progress never shows half-done numbers.
"""

import os
from decimal import ROUND_HALF_UP, Decimal

import numpy as np
import pandas as pd

RESULTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "ns3_port", "results")
NODES = (100, 200, 300, 400, 500)
# (result file, variant, label, ours)
SOURCES = [
    ("ns3_eval_pm.csv", "laqr_pm2", "LAQR-E + progress memory, 2 retries", True),
    ("ns3_eval_v2.csv", "laqr_e", "LAQR-E (ours)", True),
    ("ns3_eval_v2.csv", "qlfr_r", "QLFR + 1 retry", False),
    ("ns3_eval_er.csv", "qlfr", "QLFR (base paper)", False),
    ("ns3_eval_2026_heldout.csv", "lqt2or_r", "LQ-T2OR (2026) + 1 retry", False),
    ("ns3_eval_2026_heldout.csv", "lqt2or", "LQ-T2OR (2026)", False),
    ("ns3_eval_v2.csv", "qlar", "QLAR (2025)", False),
    ("ns3_eval_2026_heldout.csv", "lqarp_r", "LQARP (2026) + 1 retry", False),
    ("ns3_eval_2026_heldout.csv", "lqarp", "LQARP (2026)", False),
]


def r2(x):
    """Two decimals, rounded half up (0.945 -> 0.95)."""
    return str(Decimal(f"{x:.6f}").quantize(Decimal("0.01"), ROUND_HALF_UP))


def density_rows():
    """[(variant, label, ours, {nodes: mean delivery})] for every protocol with complete runs."""
    out = []
    for f, v, label, ours in SOURCES:
        path = os.path.join(RESULTS, f)
        if not os.path.exists(path):
            continue
        d = pd.read_csv(path)
        d = d[(d.seedset == "eval") & (d.experiment == "density") & (d.scenario == "desync") & (d.variant == v)]
        if len(d) < 10 * len(NODES):
            continue
        out.append((v, label, ours, d.groupby("nodes").pdr.mean().to_dict()))
    return out


def lead_at(rows, n, tol=0.005):
    """Labels of the protocols within tol of the best unrounded delivery at n nodes, best first."""
    top = max(m[n] for *_, m in rows)
    return [label for _, label, _, m in sorted(rows, key=lambda t: -t[3][n]) if m[n] >= top - tol], top


# ---- Full held-out comparison: all 8 scenarios, both channel settings (Review 0 deck, slide 11) ----
SETS = ("kmeas9_eval", "eval")  # sea-measured fading (Rician K = 9), no fading
FULL_RUNS = 160  # 16 configurations x 10 seeds per protocol and seed set
_MEAS, _V2 = "ns3_eval_measured.csv", "ns3_eval_v2.csv"
# (variant, label, ours, {seed set: result file})
FULL = [
    ("laqr_pm2", "LAQR-E + progress memory, 2 retries", True, dict.fromkeys(SETS, "ns3_eval_pm.csv")),
    ("laqr_e", "LAQR-E (ours)", True, {"kmeas9_eval": _MEAS, "eval": _V2}),
    ("qlfr_r", "QLFR + 1 retry", False, {"kmeas9_eval": _MEAS, "eval": _V2}),
    ("qlfr", "QLFR (base paper)", False, {"kmeas9_eval": _MEAS, "eval": "ns3_eval_er.csv"}),
    ("lqt2or_r", "LQ-T2OR (2026) + 1 retry", False, dict.fromkeys(SETS, "ns3_eval_2026_heldout.csv")),
    ("lqt2or", "LQ-T2OR (2026)", False, dict.fromkeys(SETS, "ns3_eval_2026_heldout.csv")),
    ("qlar", "QLAR (2025)", False, {"kmeas9_eval": _MEAS, "eval": _V2}),
    ("lqarp_r", "LQARP (2026) + 1 retry", False, dict.fromkeys(SETS, "ns3_eval_2026_heldout.csv")),
    ("lqarp", "LQARP (2026)", False, dict.fromkeys(SETS, "ns3_eval_2026_heldout.csv")),
]
_COLS = ["seedset", "experiment", "scenario", "variant", "sources", "nodes", "seed", "speed",
         "pdr", "delay", "energy_used", "lifetime"]


def full_runs():
    """Held-out runs of every FULL protocol whose runs are complete in both seed sets."""
    cache, parts = {}, []
    for v, _, _, files in FULL:
        got = []
        for ss, f in files.items():
            if f not in cache:
                path = os.path.join(RESULTS, f)
                cache[f] = pd.read_csv(path)[_COLS] if os.path.exists(path) else pd.DataFrame(columns=_COLS)
            d = cache[f]
            got.append(d[(d.seedset == ss) & (d.variant == v)])
        if all(len(g) >= FULL_RUNS for g in got):
            parts += got
    d = pd.concat(parts, ignore_index=True)
    d["jpp"] = d.energy_used / (d.sources * 50 * d.pdr.clip(lower=1e-3))  # 50 rounds per run, as report_st.py
    return d


def full_rows(d):
    """[(variant, label, ours, {metric: pooled mean})]; delivery for both settings, the rest at sea fading."""
    out = []
    for v, label, ours, _ in FULL:
        k9, nf = d[(d.seedset == "kmeas9_eval") & (d.variant == v)], d[(d.seedset == "eval") & (d.variant == v)]
        if len(k9) and len(nf):
            out.append((v, label, ours, dict(pdr_k9=k9.pdr.mean(), pdr_nf=nf.pdr.mean(), jpp=k9.jpp.mean(),
                                             delay=k9.delay.mean(), life=k9.lifetime.mean())))
    return out


def scenarios(d):
    """The 8 scenarios, split exactly as ns3_port/report_er.py does."""
    out = [(sc, d[(d.experiment == "density") & (d.scenario == sc)]) for sc in ("desync", "sync")]
    out += [(f"{s} src", d[(d.experiment == "load") & (d.sources == s)]) for s in (1, 2, 5, 10)]
    out += [(f"{s} m/s", d[(d.experiment == "speed") & (d.speed == s)]) for s in (1, 5)]
    return out


def _ci95(x):
    x = np.asarray(x, float)
    return 2.262 * x.std(ddof=1) / np.sqrt(len(x))  # t, 9 degrees of freedom


def paired(d, ours, base):
    """Seed-paired comparison per scenario and setting (95% CI, as report_er.verdict).
    Returns [(setting, scenario, sign of the delivery difference (+1, 0, -1), mean dPDR, total-energy ratio ours/base)]."""
    out = []
    for ss in SETS:
        for lab, g in scenarios(d[d.seedset == ss]):
            a = g[g.variant == ours].groupby("seed")[["pdr", "energy_used"]].mean()
            b = g[g.variant == base].groupby("seed")[["pdr", "energy_used"]].mean()
            k = a.index.intersection(b.index)
            dp = a.pdr[k] - b.pdr[k]
            sign = 1 if dp.mean() - _ci95(dp) > 0 else -1 if dp.mean() + _ci95(dp) < 0 else 0
            out.append((ss, lab, sign, dp.mean(), (a.energy_used[k] / b.energy_used[k]).mean()))
    return out


def notice_results():
    """Delivery-notice numbers for the deck, computed with the code of ns3_port/report_notice_eval.py and
    report_notice_frontier.py (held-out seeds 0-9).

    Returns (frontier, summary):
      frontier[(variant, fadingK, sources)] = (mean ΔPDR in points at equal energy, CI half-width, runs in range)
      summary = dict(energy=(lo, hi), life=(lo, hi), up=, down=, cases=) for LAQR-E + notice against LAQR-E.
    """
    import sys
    sys.path.insert(0, os.path.abspath(os.path.join(RESULTS, "..")))
    import report_notice_eval as ev
    import report_notice_frontier as fr

    f = pd.read_csv(os.path.join(RESULTS, "ns3_notice_frontier_eval.csv")).dropna(subset=["pdr"])
    runs = fr.heldout_runs(sorted(f.sources.unique()))
    q = f[f.variant.str.match(r"qlfr(_r|_h2|_h2r)?_L\d+$")]
    frontier = {}
    for (v, k, src), rows in runs.groupby(["variant", "fadingK", "sources"]):
        gains = []
        for _, r in rows.iterrows():
            qs = q[(q.fadingK == k) & (q.sources == src) & (q.seed == r.seed)]
            he, hp = fr.hull(qs.energy_used.to_numpy(), qs.pdr.to_numpy())
            if he[0] <= r.energy_used <= he[-1]:
                gains.append(r.pdr - np.interp(r.energy_used, he, hp))
        if gains:
            frontier[(v, int(k), int(src))] = (100 * np.mean(gains), 100 * ev.ci95(gains), len(gains))

    d = ev.load()
    er, lr, up, down, cases = [], [], 0, 0, 0
    for ss, _ in ev.SETS:
        for _, g in ev.scenarios(d[d.seedset == ss]):
            x, y, n = ev.paired(g, "laqr_e_n", "laqr_e")
            if n < 2:
                continue
            cases += 1
            dp = x.pdr - y.pdr
            c = ev.ci95(dp)
            up += dp.mean() - c > 0
            down += dp.mean() + c < 0
            er.append((x.energy_used / y.energy_used).mean())
            lr.append((x.lifetime / y.lifetime).mean())
    summary = dict(energy=(min(er), max(er)), life=(min(lr), max(lr)), up=up, down=down, cases=cases)
    return frontier, summary
