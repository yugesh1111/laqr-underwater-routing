"""Development-seed screening of three list-rule upgrades against QLFR's fixed-length delivery-energy curve.

Reads results/ns3_mu_dev.csv (QLFR fixed L, LAQR-MU) and results/ns3_coord_dev.csv (LAQR-CA with and without
coordination), all on development seeds 101-103, 300 nodes, ALOHA. Writes results/ns3_summary_dev_models.md.
The LAQR-CC check (learned exponent theta) is from single development runs; its numbers are quoted in docs/08c.
"""

from pathlib import Path

import numpy as np
import pandas as pd

R = Path(__file__).resolve().parent / "results"
NAMES = {
    "laqr_mu_am3": "LAQR-MU (raw estimates), λ",
    "laqr_mu_am4": "LAQR-MU (bias-corrected), λ",
    "laqr_ca_coord0": "LAQR-CA, ρ",
    "laqr_ca_coord0.2": "LAQR-CA + coordination (τ = 0.2), ρ",
}


def gain(fixed, src, r):
    q = fixed[(fixed.sources == src) & (fixed.seed == r.seed)].sort_values("energy_used")
    if not (q.energy_used.min() <= r.energy_used <= q.energy_used.max()):
        return np.nan
    return r.pdr - np.interp(r.energy_used, q.energy_used, q.pdr)


def main():
    mu = pd.read_csv(R / "ns3_mu_dev.csv")
    co = pd.read_csv(R / "ns3_coord_dev.csv")
    fixed = mu[mu.variant == "qlfr_fixedL"]
    cand = pd.concat([mu[mu.variant != "qlfr_fixedL"], co], ignore_index=True)
    out = [
        "# Development screening of list-rule upgrades (ns-3, seeds 101–103)",
        "",
        "300 nodes, spread-out traffic, ALOHA. Each run is compared with QLFR's fixed-length curve (L = 1…8) of the "
        "same seed, interpolated at the run's energy: the equal-energy PDR gain in points (positive = above the "
        "best global list length). Development seeds only. None of the upgrades was promoted to the evaluation seeds.",
    ]
    for src in sorted(cand.sources.unique()):
        out += [
            "",
            f"## {src} sources",
            "",
            "| Rule | Setting | PDR | Energy (J) | Equal-energy gain (points) |",
            "|---|---|---|---|---|",
        ]
        for (v, k), g in cand[cand.sources == src].groupby(["variant", "knob"]):
            gg = np.array([gain(fixed, src, r) for _, r in g.iterrows()])
            gg = gg[~np.isnan(gg)]
            gs = f"{100 * gg.mean():+.1f} (min {100 * gg.min():+.1f}, max {100 * gg.max():+.1f})" if len(gg) else "—"
            out.append(f"| {NAMES.get(v, v)} | {k:g} | {g.pdr.mean():.3f} | {g.energy_used.mean():,.0f} | {gs} |")
    (R / "ns3_summary_dev_models.md").write_text("\n".join(out) + "\n")
    print("wrote", R / "ns3_summary_dev_models.md")


if __name__ == "__main__":
    main()
