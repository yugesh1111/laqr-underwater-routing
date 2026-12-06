"""Delivery notices against QLFR's best fixed list length at equal energy (development seeds 101-103).

The baseline is the strongest one list sizing alone can give: for every seed, load and channel, the upper concave hull
of all QLFR fixed-length runs (L = 1, 2, 3, 4, 6, 8; without and with one retry; beacons every round as published
and every second round as LAQR-E sends them, when results/ns3_notice_frontier_h2_dev.csv exists), in the
(sensor energy, delivery) plane. A point on a hull segment is reachable by alternating the two list lengths at its ends, so the hull is
achievable. Each protocol run is compared with that hull at the energy the run used, on the same seed:
  ΔPDR > 0 means more delivery than any mix of global list lengths could buy with that energy.
Runs that use less energy than the cheapest QLFR point are compared with that point (flagged "below"); runs that use
more than the dearest are compared with the dearest (flagged "above"; QLFR could not spend more).
Reads results/ns3_notice_frontier_dev.csv, results/ns3_notice_frontier_h2_dev.csv (if present) and
results/ns3_notice_dev.csv; writes results/ns3_notice_frontier_dev.md.
Usage: python3 report_notice_frontier.py
"""

from pathlib import Path

import numpy as np
import pandas as pd

R = Path(__file__).resolve().parent / "results"
KEY = ["fadingK", "sources", "seed"]
SHOW = {
    "e": "LAQR-E",
    "e_n1_126": "LAQR-E + notice (receiving sink, +12 dB)",
    "e_n2_126": "LAQR-E + notice (every sink, +12 dB)",
    "pm2": "LAQR-E + memory + 2 retries",
    "pm2_n1_126": "LAQR-E + memory + 2 retries + notice (receiving sink)",
    "pm2_n2_126": "LAQR-E + memory + 2 retries + notice (every sink)",
    "e_n1c_126": "LAQR-E + notice (receiving sink) + notice censoring",
    "pm2_n1c_126": "LAQR-E + memory + 2 retries + notice + notice censoring",
    "qlfr_L2_n1_126": "QLFR L = 2 + notice",
    "qlfr_L4_n1_126": "QLFR L = 4 + notice",
    "qlfr_L8_n1_126": "QLFR L = 8 + notice",
}


T95 = {2: 12.706, 3: 4.303, 4: 3.182, 5: 2.776, 6: 2.571, 7: 2.447, 8: 2.365, 9: 2.306, 10: 2.262}


def ci95(x):
    """Half-width of the 95% t interval (n - 1 degrees of freedom)."""
    x = np.asarray(x, float)
    return T95.get(len(x), 1.96) * x.std(ddof=1) / np.sqrt(len(x)) if len(x) > 1 else float("nan")


def hull(e, p):
    """Upper concave hull of points (e, p), as sorted arrays (energy, delivery), keeping only rising segments."""
    pts = sorted(zip(e, p, strict=True))
    h = []
    for x, y in pts:
        while len(h) >= 2 and (h[-1][0] - h[-2][0]) * (y - h[-2][1]) - (h[-1][1] - h[-2][1]) * (x - h[-2][0]) >= 0:
            h.pop()
        h.append((x, y))
    out = [h[0]]
    for x, y in h[1:]:
        if y > out[-1][1]:
            out.append((x, y))
    return np.array([a for a, _ in out]), np.array([b for _, b in out])


def main():
    f = pd.read_csv(R / "ns3_notice_frontier_dev.csv")
    h2 = R / "ns3_notice_frontier_h2_dev.csv"
    if h2.exists():
        f = pd.concat([f, pd.read_csv(h2)], ignore_index=True)
    f = f.dropna(subset=["pdr"])
    d = pd.read_csv(R / "ns3_notice_dev.csv")
    d = d[d.sources.isin(f.sources.unique())]
    runs = pd.concat([f, d], ignore_index=True)
    q = f[f.variant.str.match(r"qlfr(_r|_h2|_h2r)?_L\d+$")]
    out = ["# Delivery notices vs QLFR's best fixed list length at equal energy (development seeds 101-103)", "",
           "Baseline: per seed, the upper concave hull of QLFR with L = 1, 2, 3, 4, 6, 8, without and with one retry, "
           f"with beacons every round{' and every second round' if h2.exists() else ''} "
           "(achievable by alternating two list lengths). ΔPDR is the paired delivery difference to that hull at "
           "the energy the run used (points, mean ± 95% t interval over 3 seeds). Energy is sensor energy.",
           ""]
    for k, kl in ((-1, "no fading"), (9, "measured fading, K = 9")):
        for src in sorted(f.sources.unique()):
            out += [f"## {kl}, {src} sources", "",
                    "| Protocol | PDR | Energy (J) | ΔPDR vs QLFR hull (pts) | Seeds below / above hull range |",
                    "|---|---|---|---|---|"]
            best = q[(q.fadingK == k) & (q.sources == src)].groupby("variant")[["pdr", "energy_used"]].mean()
            if best.empty:
                out += ["(no QLFR runs yet)", ""]
                continue
            top = best.pdr.idxmax()
            out.append(f"| QLFR best single list length ({top}) | {best.pdr.max():.3f} | "
                       f"{best.loc[top, 'energy_used']:.0f} | 0 by definition | |")
            for v, lab in SHOW.items():
                rows = runs[(runs.variant == v) & (runs.fadingK == k) & (runs.sources == src)]
                if not len(rows):
                    continue
                gains, lo, hi = [], 0, 0
                for _, r in rows.iterrows():
                    qs = q[(q.fadingK == k) & (q.sources == src) & (q.seed == r.seed)]
                    if len(qs) < 2:
                        continue
                    he, hp = hull(qs.energy_used.to_numpy(), qs.pdr.to_numpy())
                    lo += r.energy_used < he[0]
                    hi += r.energy_used > he[-1]
                    gains.append(r.pdr - np.interp(r.energy_used, he, hp))
                g = 100 * np.array(gains)
                out.append(f"| {lab} | {rows.pdr.mean():.3f} | {rows.energy_used.mean():.0f} | "
                           f"{g.mean():+.1f} ± {100 * ci95(gains):.1f} | {lo} / {hi} of {len(g)} |")
            out.append("")
    text = "\n".join(out)
    (R / "ns3_notice_frontier_dev.md").write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
