"""Fading statistics of the seven gain series that laqr-sim --fadeTrace replays (data/uwa_channels_sample/).

Per hydrophone: moment-matched Rician K (Var(G)/E[G]^2 = (1+2K)/(1+K)^2), the 1% fade depth (dB below the mean
gain), and the decorrelation time (first lag where the autocorrelation of G falls below 1/e, and below 0.5 as in
uwa_channel_stats.py). Reports the median over hydrophones (and the lowest K). These are what docs/32 compares the
correlated-fading model (--fadeCorrS) against.
Writes ns3_port/results/uwa_gain_stats.json. Usage: python3 scripts/uwa_gain_stats.py
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "uwa_channels_sample"
SITES = ["red_1", "green", "purple_5", "blue_1", "yellow_4", "black", "pink_3"]


def k_moment(g):
    r = (g / g.mean()).var()
    if r >= 1:
        return 0.0
    a, b, c = r, 2 * r - 2, r - 1
    return float((-b + np.sqrt(b * b - 4 * a * c)) / (2 * a))


def decor(g, dt, level):
    x = g - g.mean()
    n = len(x)
    ac = np.correlate(x, x, "full")[n - 1:] / (x.var() * n)
    i = np.where(ac < level)[0]
    return float(i[0] * dt) if len(i) else float("nan")


def main():
    out = {}
    for s in SITES:
        d = pd.read_csv(DATA / f"{s}_wideband_gain.csv")
        dt = float(np.median(np.diff(d.time_s)))
        rows = []
        for h in d.columns[1:]:
            g = d[h].to_numpy(float)
            g = g / g.mean()
            rows.append((k_moment(g), 10 * np.log10(np.quantile(g, 0.01)), decor(g, dt, np.exp(-1)), decor(g, dt, 0.5)))
        a = np.array(rows)
        out[s] = {"hydrophones": len(rows), "length_s": float(d.time_s.iloc[-1]), "step_s": dt,
                  "K_median": float(np.median(a[:, 0])), "K_min": float(a[:, 0].min()),
                  "fade1pct_db_median": float(np.median(a[:, 1])),
                  "decor_1e_s_median": float(np.nanmedian(a[:, 2])), "decor_half_s_median": float(np.nanmedian(a[:, 3]))}
        o = out[s]
        print(f"{s:9s} n={o['hydrophones']:2d} K={o['K_median']:8.1f} (min {o['K_min']:6.1f}) "
              f"1%={o['fade1pct_db_median']:6.2f} dB  Tc(1/e)={o['decor_1e_s_median']:5.2f} s  "
              f"Tc(0.5)={o['decor_half_s_median']:5.2f} s")
    (ROOT / "ns3_port" / "results" / "uwa_gain_stats.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
