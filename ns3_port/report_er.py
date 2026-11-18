"""Final LAQR-E against the base paper: paired statistics on evaluation seeds 0-9 and fresh seeds 200-209.

Reads results/ns3_eval_er.csv (LAQR-E, QLFR as published, QLFR with one implicit-ACK retransmission; all run on
both seed sets). Writes results/ns3_summary_er.md and results/ns3_eval_er.png.

Per seed, metrics are averaged over the scenario's densities; differences and ratios are taken per seed; mean and
95% CI (t, 9 d.o.f.). Energy per delivered packet = network energy / delivered packets (sources x 50 rounds x PDR).
A difference counts only if its 95% CI excludes zero (ΔPDR) or one (ratios).
"""

from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402  (backend must be set first)

R = Path(__file__).resolve().parent / "results"
ROUNDS = 50
NAMES = {
    "qlfr": "QLFR (base paper, as published)",
    "qlfr_r": "QLFR + same retransmission",
    "qlfr_h2r": "QLFR + same sparse beacons + same retransmission",
    "laqr_e": "LAQR-E (ours)",
}
COLORS = {"qlfr": "black", "qlfr_r": "#9e9e9e", "qlfr_h2r": "#4c9be8"}
M = ["pdr", "delay", "energy_used", "lifetime", "jpp"]


def ci95(x):
    x = np.asarray(x, float)
    return 2.262 * x.std(ddof=1) / np.sqrt(len(x)) if len(x) > 1 else float("nan")


def load():
    d = pd.read_csv(R / "ns3_eval_er.csv")
    for extra in ["ns3_eval_er_cw.csv", "ns3_eval_h2r.csv"]:
        if (R / extra).exists():
            d = pd.concat([d, pd.read_csv(R / extra)], ignore_index=True)
    d = d.dropna(subset=["pdr"])
    d["jpp"] = d.energy_used / (d.sources * ROUNDS * d.pdr.clip(lower=1e-3))
    return d


def scenarios(d):
    out = []
    for sc, lab in [("desync", "Density 100–500, spread-out"), ("sync", "Density 100–500, simultaneous")]:
        out.append((lab, d[(d.experiment == "density") & (d.scenario == sc)]))
    for src in [1, 2, 5, 10]:
        out.append((f"{src} source{'s' if src > 1 else ''}", d[(d.experiment == "load") & (d.sources == src)]))
    for sp in [1, 5]:
        out.append((f"{sp} m/s", d[(d.experiment == "speed") & (d.speed == sp)]))
    return out


def per_seed(g, v):
    return g[g.variant == v].groupby("seed")[M].mean()


def verdict(dp, er, jr):
    lo, hi = dp.mean() - ci95(dp), dp.mean() + ci95(dp)
    e_lo, e_hi = er.mean() - ci95(er), er.mean() + ci95(er)
    j_hi = jr.mean() + ci95(jr)
    if lo > 0 and e_hi < 1:
        return "**better on both**"
    if lo > 0 and j_hi < 1:
        return "**higher PDR, less energy per delivered packet**"
    if lo > 0:
        return "higher PDR, more energy" if e_lo > 1 else "higher PDR, same energy"
    if hi < 0:
        return "**worse** (lower PDR)"
    if e_hi < 1:
        return "same PDR, less energy"
    return "no significant difference"


def consistency():
    """QLFR rows of this file must equal the committed earlier runs (same binary defaults, seeds 0-9)."""
    d = pd.read_csv(R / "ns3_eval_er.csv")
    q = d[(d.seedset == "eval") & (d.variant == "qlfr")]
    old = pd.concat(
        [
            pd.read_csv(R / "ns3_eval.csv").query("protocol == 'qlfr'").assign(experiment="density", sources=5),
            pd.read_csv(R / "ns3_load_sweep.csv").query("protocol == 'qlfr'").assign(experiment="load"),
        ]
    )
    key = ["experiment", "nodes", "seed", "sources"]
    q2 = q[q.experiment.isin(["density", "load"]) & ((q.experiment == "load") | (q.scenario == "desync"))]
    old = old[(old.experiment == "load") | (old.get("scenario") == "desync")]
    j = q2.merge(old, on=key, suffixes=("", "_old"))
    return len(j), int((np.isclose(j.pdr, j.pdr_old) & np.isclose(j.energy_used, j.energy_used_old)).sum())


def stress_section(d):
    """Stress (7 m/s, 20 sources, 100 rounds) and one-at-a-time sensitivity of LAQR-E's settings."""
    p = R / "ns3_stress_er.csv"
    if not p.exists():
        return []
    st = pd.read_csv(p).dropna(subset=["pdr"])
    st["jpp"] = st.energy_used / (st.sources * st.rounds * st.pdr.clip(lower=1e-3))
    names = {"speed7": "7 m/s", "sources20": "20 sources", "rounds100": "100 rounds (twice as long)"}
    out = [
        "",
        "## Stress tests (seeds 0–9, 300 nodes)",
        "",
        "| Scenario | Baseline | ΔPDR | Energy ratio | J/pkt ratio | ΔDelay (s) | Verdict |",
        "|---|---|---|---|---|---|---|",
    ]
    for sc, lab in names.items():
        g = st[(st.experiment == "stress") & (st.scenario == sc)]
        if g.empty:
            continue
        e = per_seed(g, "laqr_e")
        for b in ["qlfr", "qlfr_r"]:
            q = per_seed(g, b)
            k = e.index.intersection(q.index)
            if len(k) < 2:
                continue
            dp, er, jr = e.pdr[k] - q.pdr[k], e.energy_used[k] / q.energy_used[k], e.jpp[k] / q.jpp[k]
            out.append(
                f"| {lab} | {NAMES[b]} | {dp.mean():+.3f} ± {ci95(dp):.3f} | {er.mean():.2f} ± {ci95(er):.2f} | "
                f"{jr.mean():.2f} ± {ci95(jr):.2f} | {(e.delay[k] - q.delay[k]).mean():+.2f} | "
                f"{verdict(dp, er, jr)} |"
            )
    base = d[(d.seedset == "eval") & (d.experiment == "load") & (d.sources == 5)]
    q = per_seed(base, "qlfr")
    e0 = per_seed(base, "laqr_e")
    out += [
        "",
        "## Sensitivity: one LAQR-E setting changed at a time (300 nodes, 5 sources, seeds 0–9)",
        "",
        "Default: ρ = 0.95, beacon every 2 rounds, 1 retransmission.",
        "",
        "| Setting | PDR | Energy (J) | ΔPDR vs QLFR | Energy ratio vs QLFR | Verdict vs QLFR |",
        "|---|---|---|---|---|---|",
        f"| default | {e0.pdr.mean():.3f} | {e0.energy_used.mean():,.0f} | — | — | — |",
    ]
    sens = {"rho0.9": "ρ = 0.9", "rho0.99": "ρ = 0.99", "hello3": "beacon every 3 rounds", "retx2": "2 retransmissions"}
    for sc, lab in sens.items():
        g = st[(st.experiment == "sens") & (st.scenario == sc)]
        if g.empty:
            continue
        e = per_seed(g, "laqr_e")
        k = e.index.intersection(q.index)
        dp, er, jr = e.pdr[k] - q.pdr[k], e.energy_used[k] / q.energy_used[k], e.jpp[k] / q.jpp[k]
        out.append(
            f"| {lab} | {e.pdr.mean():.3f} | {e.energy_used.mean():,.0f} | {dp.mean():+.3f} ± {ci95(dp):.3f} | "
            f"{er.mean():.2f} ± {ci95(er):.2f} | {verdict(dp, er, jr)} |"
        )
    return out


def main():
    d = load()
    n_chk, n_eq = consistency()
    out = [
        "# Final LAQR-E against the base paper (ns-3, ALOHA)",
        "",
        "LAQR-E has four parts:",
        "",
        "- rank-attributed per-hop lists (ρ = 0.95);",
        "- routing state carried in data headers, with beacons every 2nd round;",
        "- a learned link-survival model;",
        "- one implicit-ACK retransmission when no forward is overheard.",
        "",
        "Settings were chosen on development seeds 101–103 (`ns3_retx_dev.csv`).",
        "",
        "The baselines are QLFR as published (beacon every round, no retransmission) and QLFR given the same "
        "retransmission. All three are run on the evaluation seeds 0–9 and on **fresh seeds 200–209**, which no "
        "earlier experiment had used.",
        "",
        "Verdicts use 95% CIs over 10 seeds (paired by seed and topology). J/pkt = network energy per delivered "
        "packet.",
        "",
        f"Consistency check: {n_eq} of {n_chk} QLFR runs on seeds 0–9 reproduce the committed earlier results exactly.",
    ]
    sets = [
        ("eval", "evaluation seeds 0–9"),
        ("fresh", "fresh seeds 200–209"),
        ("cw", "UanMacCw MAC, seeds 0–9 (no re-tuning)"),
    ]
    sets = [x for x in sets if (d.seedset == x[0]).any()]
    fig, axs = plt.subplots(len(sets), 2, figsize=(13, 4 * len(sets)), squeeze=False)
    for row, (sset, title) in enumerate(sets):
        ds = d[d.seedset == sset]
        out += [
            "",
            f"## {title[0].upper() + title[1:]}",
            "",
            "| Scenario | Baseline | ΔPDR | Energy ratio | J/pkt ratio | Lifetime ratio | ΔDelay (s) | Verdict |",
            "|---|---|---|---|---|---|---|---|",
        ]
        bases = [b for b in ["qlfr", "qlfr_r", "qlfr_h2r"] if (ds.variant == b).any()]
        labels, bars = [], {b: ([], [], [], []) for b in bases}
        abs_rows = []
        for lab, g in scenarios(ds):
            if g.empty:
                continue
            e = per_seed(g, "laqr_e")
            labels.append(lab)
            for v in [*bases, "laqr_e"]:
                ps = per_seed(g, v)
                abs_rows.append(
                    f"| {lab} | {NAMES[v]} | {ps.pdr.mean():.3f} ± {ci95(ps.pdr):.3f} | {ps.delay.mean():.2f} | "
                    f"{ps.energy_used.mean():,.0f} | {ps.jpp.mean():.1f} | {ps.lifetime.mean():,.0f} |"
                )
            for b in bases:
                q = per_seed(g, b)
                k = e.index.intersection(q.index)
                dp, er, jr = e.pdr[k] - q.pdr[k], e.energy_used[k] / q.energy_used[k], e.jpp[k] / q.jpp[k]
                dd, lr = e.delay[k] - q.delay[k], e.lifetime[k] / q.lifetime[k]
                out.append(
                    f"| {lab} | {NAMES[b]} | {dp.mean():+.3f} ± {ci95(dp):.3f} | {er.mean():.2f} ± {ci95(er):.2f} | "
                    f"{jr.mean():.2f} ± {ci95(jr):.2f} | {lr.mean():.2f} ± {ci95(lr):.2f} | {dd.mean():+.2f} | "
                    f"{verdict(dp, er, jr)} |"
                )
                bars[b][0].append(100 * dp.mean())
                bars[b][1].append(100 * ci95(dp))
                bars[b][2].append(jr.mean())
                bars[b][3].append(ci95(jr))
        out += [
            "",
            "Absolute values:",
            "",
            "| Scenario | Protocol | PDR | Delay (s) | Energy (J) | J/pkt | Lifetime (s) |",
            "|---|---|---|---|---|---|---|",
            *abs_rows,
        ]
        y = np.arange(len(labels))
        w = 0.8 / len(bases)
        for bi, b in enumerate(bases):
            off = (bi - (len(bases) - 1) / 2) * w
            col = COLORS[b]
            axs[row, 0].barh(y + off, bars[b][0], w, xerr=bars[b][1], color=col, label=f"vs {NAMES[b]}", capsize=2)
            axs[row, 1].barh(y + off, bars[b][2], w, xerr=bars[b][3], color=col, capsize=2)
        axs[row, 0].axvline(0, color="k", lw=0.8)
        axs[row, 1].axvline(1, color="k", lw=0.8)
        for ax in axs[row]:
            ax.set_yticks(y, labels)
            ax.invert_yaxis()
            ax.grid(alpha=0.3)
        axs[row, 0].set(xlabel="LAQR-E ΔPDR (points)", title=f"Delivery, {title}")
        axs[row, 1].set(xlabel="LAQR-E energy per delivered packet (ratio)", title=f"Efficiency, {title}")
    axs[0, 0].legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(R / "ns3_eval_er.png", dpi=130)
    out += stress_section(d)
    (R / "ns3_summary_er.md").write_text("\n".join(out) + "\n")
    print("wrote", R / "ns3_summary_er.md")


if __name__ == "__main__":
    main()
