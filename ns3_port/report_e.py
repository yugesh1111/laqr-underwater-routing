"""LAQR-E evaluation against the base paper (QLFR): tables, paired statistics and figure.

Reads results/ns3_eval_e.csv (LAQR-E and QLFR with the same sparse beaconing, seeds 0-9) and the committed QLFR
(as published: beacon every round) and LAQR-CA rows of ns3_eval.csv, ns3_eval_ca.csv, ns3_load_sweep.csv and
ns3_speed_sweep.csv (same seeds, topologies and settings). Writes results/ns3_summary_e.md and results/ns3_eval_e.png.

Paired statistics: per seed, each metric is averaged over the scenario's densities (if several); the difference
(or ratio) between two protocols is taken per seed; mean ± 95% CI (t, 9 d.o.f.) over the 10 seeds.
"""

from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402  (backend must be set first)

R = Path(__file__).resolve().parent / "results"
NAMES = {
    "qlfr": "QLFR (base paper, as published)",
    "qlfr_h2": "QLFR + sparse beacons (same as ours)",
    "laqr_ca": "LAQR-CA",
    "laqr_ca_h2": "LAQR-E without the survival model (ablation)",
    "laqr_e": "**LAQR-E (ours)**",
}
M = ["pdr", "delay", "energy_used", "lifetime", "tx_per_pkt", "helloTx"]


def ci95(x):
    x = np.asarray(x, float)
    return 2.262 * x.std(ddof=1) / np.sqrt(len(x)) if len(x) > 1 else float("nan")


def load():
    e = pd.read_csv(R / "ns3_eval_e.csv").dropna(subset=["pdr"])
    e = e.rename(columns={"variant": "v"})
    frames = [e[["experiment", "scenario", "sources", "speed", "nodes", "seed", "v", *M]]]
    ev = pd.concat([pd.read_csv(R / "ns3_eval.csv"), pd.read_csv(R / "ns3_eval_ca.csv")])
    ev = ev[ev.protocol.isin(["qlfr", "laqr_ca"])].assign(experiment="density", sources=5, v=lambda x: x.protocol)
    frames.append(ev[["experiment", "scenario", "sources", "speed", "nodes", "seed", "v", *M]])
    ld = pd.read_csv(R / "ns3_load_sweep.csv")
    ld = ld[ld.protocol.isin(["qlfr", "laqr_ca"])].assign(experiment="load", scenario="desync", v=lambda x: x.protocol)
    frames.append(ld[["experiment", "scenario", "sources", "speed", "nodes", "seed", "v", *M]])
    sp = pd.read_csv(R / "ns3_speed_sweep.csv")
    sp = sp[sp.protocol.isin(["qlfr", "laqr_ca"]) & sp.speed.isin([1.0, 5.0])]
    sp = sp.assign(experiment="speed", sources=5, v=lambda x: x.protocol)
    frames.append(sp[["experiment", "scenario", "sources", "speed", "nodes", "seed", "v", *M]])
    d = pd.concat(frames, ignore_index=True)
    d["nodes"] = d.nodes.astype(int)
    d["seed"] = d.seed.astype(int)
    d["speed"] = d.speed.astype(float)
    return d.drop_duplicates(["experiment", "scenario", "sources", "speed", "nodes", "seed", "v"])


def groups(d):
    out = []
    for sc in ["desync", "sync"]:
        out.append(
            (
                f"Density 100–500 nodes, {'spread-out' if sc == 'desync' else 'simultaneous'} traffic, 5 sources",
                d[(d.experiment == "density") & (d.scenario == sc)],
            )
        )
    for src in [1, 2, 5, 10]:
        out.append(
            (
                f"Offered load: {src} source{'s' if src > 1 else ''}, 300 nodes",
                d[(d.experiment == "load") & (d.sources == src)],
            )
        )
    for sp in [1.0, 5.0]:
        out.append((f"Mobility {sp:g} m/s, 300 nodes, 5 sources", d[(d.experiment == "speed") & (d.speed == sp)]))
    return out


def per_seed(g, v):
    return g[g.v == v].groupby("seed")[M].mean()


def main():
    d = load()
    out = [
        "# LAQR-E against the base paper (ns-3, ALOHA, evaluation seeds 0–9)",
        "",
        "LAQR-E has three parts:",
        "",
        "- rank-attributed per-hop candidate lists (LAQR-CA, ρ = 0.9999);",
        "- a learned link-survival model g(age) applied to each candidate's estimate;",
        "- routing state carried in every data header, so each node beacons every 2 rounds instead of every round.",
        "",
        "Settings were fixed on development seeds 101–103 before these runs.",
        "",
        "Baselines:",
        "",
        "- QLFR exactly as published (beacon every round);",
        "- QLFR given the same sparse beaconing, a stronger baseline we constructed for fairness.",
        "",
        "Mean ± 95% CI over 10 seeds. Paired columns compare the same seeds and topologies. "
        "Verdicts use the 95% CIs: a difference counts only if its CI excludes zero (PDR) or one (energy ratio).",
    ]
    summary = []
    fig, axs = plt.subplots(2, 4, figsize=(17, 8))
    for ax, (title, g) in zip(axs.flat, groups(d), strict=False):
        if g.empty or "laqr_e" not in set(g.v):
            continue
        out += [
            "",
            f"## {title}",
            "",
            "| Protocol | PDR | Delay (s) | Energy (J) | Lifetime (s) | Tx/packet | Beacons | Seeds |",
            "|---|---|---|---|---|---|---|---|",
        ]
        for v in ["qlfr", "qlfr_h2", "laqr_ca", "laqr_ca_h2", "laqr_e"]:
            ps = per_seed(g, v)
            if ps.empty:
                continue
            out.append(
                f"| {NAMES[v]} | {ps.pdr.mean():.3f} ± {ci95(ps.pdr):.3f} | {ps.delay.mean():.2f} | "
                f"{ps.energy_used.mean():,.0f} ± {ci95(ps.energy_used):,.0f} | {ps.lifetime.mean():,.0f} | "
                f"{ps.tx_per_pkt.mean():.1f} | {ps.helloTx.mean():,.0f} | {len(ps)} |"
            )
            ax.errorbar(
                ps.energy_used.mean(),
                ps.pdr.mean(),
                xerr=ci95(ps.energy_used),
                yerr=ci95(ps.pdr),
                fmt={"qlfr": "o", "qlfr_h2": "o", "laqr_ca": "s", "laqr_ca_h2": "^", "laqr_e": "D"}[v],
                ms=8,
                capsize=3,
                color={
                    "qlfr": "black",
                    "qlfr_h2": "#9e9e9e",
                    "laqr_ca": "#4c9be8",
                    "laqr_ca_h2": "#edae49",
                    "laqr_e": "#d1495b",
                }[v],
                label=NAMES[v].replace("*", ""),
            )
        ax.set(title=title.replace(", 300 nodes", "").replace(" nodes", ""), xlabel="Energy (J)", ylabel="PDR")
        ax.grid(alpha=0.3)
        out += [
            "",
            "| LAQR-E vs | ΔPDR | ΔDelay (s) | Energy ratio | Lifetime ratio | Seeds | Verdict |",
            "|---|---|---|---|---|---|---|",
        ]
        e = per_seed(g, "laqr_e")
        for b in ["qlfr", "qlfr_h2", "laqr_ca_h2"]:
            q = per_seed(g, b)
            k = e.index.intersection(q.index)
            if len(k) < 2:
                continue
            dp = e.pdr[k] - q.pdr[k]
            dd = e.delay[k] - q.delay[k]
            er = e.energy_used[k] / q.energy_used[k]
            lr = e.lifetime[k] / q.lifetime[k]
            lo, hi = dp.mean() - ci95(dp), dp.mean() + ci95(dp)
            e_lo, e_hi = er.mean() - ci95(er), er.mean() + ci95(er)
            if lo > 0 and e_hi < 1:
                verdict = "**better on both** (higher PDR, lower energy)"
            elif lo > 0:
                verdict = "higher PDR, more energy" if e_lo > 1 else "higher PDR, same energy"
            elif hi < 0:
                verdict = "lower PDR, lower energy" if e_hi < 1 else "**worse** (lower PDR)"
            elif e_hi < 1:
                verdict = "**same PDR, lower energy**"
            elif e_lo > 1:
                verdict = "same PDR, more energy"
            else:
                verdict = "no significant difference"
            out.append(
                f"| {NAMES[b]} | {dp.mean():+.3f} ± {ci95(dp):.3f} | {dd.mean():+.2f} ± {ci95(dd):.2f} | "
                f"{er.mean():.2f} ± {ci95(er):.2f} | {lr.mean():.2f} | {len(k)} | {verdict} |"
            )
            summary.append(
                (title, NAMES[b], f"{dp.mean():+.3f} ± {ci95(dp):.3f}", f"{er.mean():.2f} ± {ci95(er):.2f}", verdict)
            )
    axs.flat[0].legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(R / "ns3_eval_e.png", dpi=130)
    head = [
        "",
        "## Summary: LAQR-E against both QLFR baselines",
        "",
        "| Scenario | Baseline | ΔPDR | Energy ratio | Verdict |",
        "|---|---|---|---|---|",
    ]
    head += [f"| {' | '.join(s)} |" for s in summary]
    out = (
        out[: out.index("## " + groups(d)[0][0]) - 1] + head + out[out.index("## " + groups(d)[0][0]) - 1 :]
        if summary
        else out
    )
    (R / "ns3_summary_e.md").write_text("\n".join(out) + "\n")
    print("wrote", R / "ns3_summary_e.md")


if __name__ == "__main__":
    main()
