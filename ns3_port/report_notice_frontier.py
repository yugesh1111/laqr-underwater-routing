"""Delivery notices against QLFR's best fixed list length at equal energy (development seeds 101-103).

The baseline is the strongest one list sizing alone can give: for every seed, load and channel, the upper concave hull
of all QLFR fixed-length runs (L = 1, 2, 3, 4, 6, 8; without and with one retry; beacons every round as published
and every second round as LAQR-E sends them, when results/ns3_notice_frontier_h2_dev.csv exists), in the
(sensor energy, delivery) plane. A point on a hull segment is reachable by alternating the two list lengths at its ends, so the hull is
achievable. Each protocol run is compared with that hull at the energy the run used, on the same seed:
  ΔPDR > 0 means more delivery than any mix of global list lengths could buy with that energy.
Runs outside the hull's energy range get no equal-energy difference; they are compared at equal delivery instead
(energy ratio), or counted as beyond QLFR when no QLFR mix reaches their delivery at their energy.
Reads results/ns3_notice_frontier_dev.csv, results/ns3_notice_frontier_h2_dev.csv (if present) and
results/ns3_notice_dev.csv; writes results/ns3_notice_frontier_dev.md.
Usage: python3 report_notice_frontier.py [dev|eval]   (eval: held-out seeds 0-9, ns3_notice_frontier_eval.csv)
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from holm import holm, holm_counts, paired_p, t95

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
    return (T95.get(len(x)) or t95(len(x))) * x.std(ddof=1) / np.sqrt(len(x)) if len(x) > 1 else float("nan")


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


# held-out mode: LAQR rows from the load scenario of the held-out evaluation, renamed to the screen's variants
HELDOUT = {  # variant in the evaluation files -> (variant shown, {seed set: file})
    "laqr_e": ("e", {"kmeas9_eval": "ns3_eval_measured.csv", "eval": "ns3_eval_v2.csv"}),
    "laqr_pm2": ("pm2", dict.fromkeys(("kmeas9_eval", "eval"), "ns3_eval_pm.csv")),
    "laqr_e_n": ("e_n1c_126", dict.fromkeys(("kmeas9_eval", "eval"), "ns3_eval_notice.csv")),
    "laqr_pm2_n": ("pm2_n1c_126", dict.fromkeys(("kmeas9_eval", "eval"), "ns3_eval_notice.csv")),
}


def heldout_runs(sources):
    parts = []
    for v, (shown, files) in HELDOUT.items():
        for ss, fn in files.items():
            p = R / fn
            if not p.exists():
                continue
            d = pd.read_csv(p)
            d = d[(d.seedset == ss) & (d.variant == v) & (d.experiment == "load") & d.sources.isin(sources)]
            parts.append(d.assign(variant=shown, fadingK=9 if ss == "kmeas9_eval" else -1))
    return pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()


def qlfr_notice_pairs(f):
    """QLFR fixed L + notice against the same QLFR without notices (same beacons), paired by seed."""
    out = ["## QLFR with delivery notices against the same QLFR without", "",
           "Same list length and beacons (every round, as published); paired by seed; ratios are means of per-seed "
           "ratios; ΔPDR in points, mean ± 95% t interval over 10 seeds; **bold** = the interval excludes zero. "
           "Last column: ΔPDR at equal energy against the hull of QLFR with the same beacons (L = 1-8, without and with "
           "one retry, beacons every round; number of runs inside its energy range).", "",
           "| Channel | Sources | L | Data tx per packet | Energy | ΔPDR (pts) | vs same-beacon hull (pts) |",
           "|---|---|---|---|---|---|---|"]
    same = f[f.variant.str.match(r"qlfr(_r)?_L\d+$")]
    rows = 0
    for k, kl in ((-1, "no fading"), (9, "K = 9")):
        for src in sorted(f.sources.unique()):
            for L in (2, 4, 8):
                a = f[(f.variant == f"qlfr_L{L}_n1_126") & (f.fadingK == k) & (f.sources == src)]
                b = f[(f.variant == f"qlfr_L{L}") & (f.fadingK == k) & (f.sources == src)]
                m = a.merge(b, on="seed", suffixes=("", "_b"))
                if len(m) < 2:
                    continue
                rows += 1
                dp = m.pdr - m.pdr_b
                c = ci95(dp)
                cell = f"{100 * dp.mean():+.1f} ± {100 * c:.1f}"
                if dp.mean() - c > 0 or dp.mean() + c < 0:
                    cell = f"**{cell}**"
                g = []
                for _, r in a.iterrows():
                    qs = same[(same.fadingK == k) & (same.sources == src) & (same.seed == r.seed)]
                    he, hp = hull(qs.energy_used.to_numpy(), qs.pdr.to_numpy())
                    if he[0] <= r.energy_used <= he[-1]:
                        g.append(r.pdr - np.interp(r.energy_used, he, hp))
                hc = "–"
                if len(g) > 1:
                    gm, gc = np.mean(g), ci95(g)
                    hc = f"{100 * gm:+.1f} ± {100 * gc:.1f} ({len(g)})"
                    hc = f"**{hc}**" if gm - gc > 0 or gm + gc < 0 else hc
                out.append(f"| {kl} | {src} | {L} | {(m.tx_per_pkt / m.tx_per_pkt_b).mean():.2f}× | "
                           f"{(m.energy_used / m.energy_used_b).mean():.2f}× | {cell} | {hc} |")
    return out + [""] if rows else []


def main(mode="dev"):
    if mode == "eval":
        f = pd.read_csv(R / "ns3_notice_frontier_eval.csv").dropna(subset=["pdr"])
        h2 = R / "ns3_notice_frontier_eval.csv"
        runs = pd.concat([f, heldout_runs(sorted(f.sources.unique()))], ignore_index=True)
        title, seeds, md = "held-out seeds 0-9", "10 seeds", "ns3_notice_frontier_eval.md"
    elif mode == "eval20":
        # seeds 0-19: QLFR configurations from both frontier files, LAQR runs from the stored held-out files and
        # ns3_eval_ext.csv (seeds 10-19); QLFR + notice was run on seeds 0-9 only, so it is left out here
        f = pd.concat([pd.read_csv(R / "ns3_notice_frontier_eval.csv"), pd.read_csv(R / "ns3_notice_frontier_ext.csv")],
                      ignore_index=True).dropna(subset=["pdr"])
        f = f[~f.variant.str.contains("_n1_")]
        h2 = R / "ns3_notice_frontier_eval.csv"
        e = pd.read_csv(R / "ns3_eval_ext.csv")
        e = e[(e.experiment == "load") & e.sources.isin(f.sources.unique())
              & e.variant.isin(["laqr_e", "laqr_e_n", "laqr_pm2", "laqr_pm2_n"])]
        e = e.assign(fadingK=np.where(e.seedset == "kmeas9_ext", 9, -1),
                     variant=e.variant.map({"laqr_e": "e", "laqr_e_n": "e_n1c_126", "laqr_pm2": "pm2",
                                            "laqr_pm2_n": "pm2_n1c_126"}))
        runs = pd.concat([f, heldout_runs(sorted(f.sources.unique())), e], ignore_index=True)
        title, seeds, md = "held-out seeds 0-19", "20 seeds", "ns3_notice_frontier_eval20.md"
    else:
        f = pd.read_csv(R / "ns3_notice_frontier_dev.csv")
        h2 = R / "ns3_notice_frontier_h2_dev.csv"
        if h2.exists():
            f = pd.concat([f, pd.read_csv(h2)], ignore_index=True)
        f = f.dropna(subset=["pdr"])
        d = pd.read_csv(R / "ns3_notice_dev.csv")
        d = d[d.sources.isin(f.sources.unique())]
        runs = pd.concat([f, d], ignore_index=True)
        title, seeds, md = "development seeds 101-103", "3 seeds", "ns3_notice_frontier_dev.md"
    q = f[f.variant.str.match(r"qlfr(_r|_h2|_h2r)?_L\d+$")]
    out = [f"# Delivery notices vs QLFR's best fixed list length at equal energy ({title})", "",
           "Baseline: per seed, the upper concave hull of QLFR with L = 1, 2, 3, 4, 6, 8, without and with one retry, "
           f"with beacons every round{' and every second round' if h2.exists() else ''} "
           "(achievable by alternating two list lengths). Per run, on the same seed: ΔPDR at equal energy is the "
           "delivery difference to the hull at the energy the run used (only runs inside the hull's energy range; "
           "points, mean ± 95% t interval over " + seeds + ", number of runs); energy ratio at equal delivery is the run's energy over "
           "the energy the hull needs for the same delivery (only runs inside its delivery range); runs beyond QLFR "
           "deliver more than the hull reaches at any energy, or more than QLFR's cheapest point with less energy "
           "than it. Energy is sensor energy.",
           ""]
    fam = {}
    for k, kl in ((-1, "no fading"), (9, "measured fading, K = 9")):
        for src in sorted(f.sources.unique()):
            out += [f"## {kl}, {src} sources", "",
                    "| Protocol | PDR | Energy (J) | ΔPDR at equal energy (pts) | Energy ratio at equal delivery "
                    "| Runs beyond QLFR |",
                    "|---|---|---|---|---|---|"]
            best = q[(q.fadingK == k) & (q.sources == src)].groupby("variant")[["pdr", "energy_used"]].mean()
            if best.empty:
                out += ["(no QLFR runs yet)", ""]
                continue
            top = best.pdr.idxmax()
            out.append(f"| QLFR best single list length ({top}) | {best.pdr.max():.3f} | "
                       f"{best.loc[top, 'energy_used']:.0f} | | | |")
            for v, lab in SHOW.items():
                rows = runs[(runs.variant == v) & (runs.fadingK == k) & (runs.sources == src)]
                if not len(rows):
                    continue
                gains, ratios, beyond, n = [], [], 0, 0
                for _, r in rows.iterrows():
                    qs = q[(q.fadingK == k) & (q.sources == src) & (q.seed == r.seed)]
                    if len(qs) < 2:
                        continue
                    n += 1
                    he, hp = hull(qs.energy_used.to_numpy(), qs.pdr.to_numpy())
                    if he[0] <= r.energy_used <= he[-1]:
                        gains.append(r.pdr - np.interp(r.energy_used, he, hp))
                    if hp[0] <= r.pdr <= hp[-1] and len(hp) > 1:
                        ratios.append(r.energy_used / np.interp(r.pdr, hp, he))
                    # more delivery than QLFR reaches with this much energy or any less, beyond its cheapest point
                    beyond += r.energy_used < he[0] and r.pdr > hp[0]
                    beyond += r.pdr > hp[-1]
                g = 100 * np.array(gains)
                if len(g) >= 2:
                    fam.setdefault(v, []).append(g)
                ge = f"{g.mean():+.1f} ± {100 * ci95(gains):.1f} ({len(g)})" if len(g) else "–"
                re = f"{np.mean(ratios):.2f} ({len(ratios)})" if ratios else "–"
                out.append(f"| {lab} | {rows.pdr.mean():.3f} | {rows.energy_used.mean():.0f} | {ge} | {re} | "
                           f"{beyond} of {n} |")
            out.append("")
    out += ["## Holm check", "",
            "Each protocol is one family over the settings above; one-sample t-test of the per-seed ΔPDR at equal "
            "energy against zero (runs inside the hull's energy range only), Holm-adjusted, 0.05.", "",
            "| Protocol | Settings | Above / below the hull (95% interval) | Above / below (after Holm) |",
            "|---|---|---|---|"]
    for v, lab in SHOW.items():
        if v in fam:
            raw, cor, n = holm_counts(fam[v])
            out.append(f"| {lab} | {n} | {raw[0]} / {raw[1]} | {cor[0]} / {cor[1]} |")
    out.append("")
    if mode == "eval":
        out += qlfr_notice_pairs(f)
    text = "\n".join(out)
    (R / md).write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    main(*sys.argv[1:2])
