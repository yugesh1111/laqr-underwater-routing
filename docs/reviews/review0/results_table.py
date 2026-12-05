"""Density-sweep delivery table shared by the Review 0 deck and report, computed from the Linux held-out runs.

Setting: no fading, evaluation seeds 0-9, density sweep with spread-out traffic (5 sources, 3 m/s). A protocol is
listed only when all 10 seeds at all 5 densities exist, so a run still in progress never shows half-done numbers.
"""

import os
from decimal import ROUND_HALF_UP, Decimal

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
