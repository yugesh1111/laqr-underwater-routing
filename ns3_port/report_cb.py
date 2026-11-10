"""LAQR-CB (bias-corrected estimator, --ackMode=4) evaluation: tables and figure.

Reads results/ns3_eval_cb.csv and ns3_load_cb.csv (LAQR-CB runs), and the QLFR / LAQR-CA rows of ns3_eval.csv,
ns3_eval_ca.csv and ns3_load_sweep.csv (same seeds, settings and topologies).
Writes results/ns3_summary_cb.md and results/ns3_eval_cb.png.
"""

from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402  (backend must be set first)

R = Path(__file__).resolve().parent / "results"
NAMES = {
    "qlfr": "QLFR",
    "laqr": "LAQR v1",
    "laqr_ca": "LAQR-CA",
    "laqr_cb": "LAQR-CB (ρ = 0.999)",
    "laqr_cb_hr": "LAQR-CB-HR (ρ = 0.9999)",
}
M = ["pdr", "delay", "lifetime", "energy_used", "tx_per_pkt"]


def ci95(x):
    x = np.asarray(x, float)
    return 2.262 * x.std(ddof=1) / np.sqrt(len(x)) if len(x) > 1 else float("nan")


def read(name):
    p = R / name
    return pd.read_csv(p).dropna(subset=["pdr"]).drop_duplicates() if p.exists() else None


def paired(df, a, b, keys=("nodes", "seed")):
    A = df[df.protocol == a].set_index(list(keys))
    B = df[df.protocol == b].set_index(list(keys))
    j = A.join(B, lsuffix="_a", rsuffix="_b", how="inner")
    if j.empty:
        return None
    by = j.groupby(level="seed")
    dp = by.apply(lambda x: (x.pdr_a - x.pdr_b).mean())
    er = by.apply(lambda x: (x.energy_used_a / x.energy_used_b).mean())
    lr = by.apply(lambda x: (x.lifetime_a / x.lifetime_b).mean())
    dd = by.apply(lambda x: (x.delay_a - x.delay_b).mean())
    return f"{dp.mean():+.3f} ± {ci95(dp):.3f} | {dd.mean():+.2f} | {er.mean():.2f} ± {ci95(er):.2f} | {lr.mean():.2f} | {len(dp)}"


def means(df, protos, label_col=None):
    rows = []
    for p in protos:
        s = df[df.protocol == p].groupby("seed")[M].mean()
        if len(s):
            rows.append(
                f"| {NAMES[p]} | {s.pdr.mean():.3f} ± {ci95(s.pdr):.3f} | {s.delay.mean():.2f} | {s.lifetime.mean():,.0f} | "
                f"{s.energy_used.mean():,.0f} ± {ci95(s.energy_used):,.0f} | {s.tx_per_pkt.mean():.1f} |"
            )
    return rows


def accuracy(df):
    out = []
    for (sc, n), h in df.groupby(["scenario", "nodes"]):
        N = h.gtN.sum()
        w = {k: (h[k] * h.gtN).sum() / N for k in ("estMean", "estCorr", "trueMean")}
        out.append(
            f"| {sc} | {n} | {int(N):,} | {w['trueMean']:.3f} | {w['estMean']:.3f} ({w['estMean'] - w['trueMean']:+.3f}) | "
            f"{w['estCorr']:.3f} ({w['estCorr'] - w['trueMean']:+.3f}) |"
        )
    return out


def main():
    cb = read("ns3_eval_cb.csv")
    base = pd.concat([read("ns3_eval.csv"), read("ns3_eval_ca.csv")], ignore_index=True)
    base = base[base.protocol.isin(["qlfr", "laqr_ca"])]
    dens = pd.concat([base, cb.drop(columns=[c for c in cb.columns if c not in base.columns])], ignore_index=True)
    out = [
        "# LAQR-CB: bias-corrected estimator (ns-3, ALOHA, evaluation seeds 0–9)",
        "",
        "LAQR-CB divides the rank-attributed estimate by the measured overhearing rate (`--ackMode=4`). Settings were "
        "fixed on development seeds 101–103 before these runs: LAQR-CB uses ρ = 0.999, LAQR-CB-HR ρ = 0.9999. "
        "QLFR and LAQR-CA rows come from the earlier evaluations (same seeds, settings and topologies). "
        "Mean ± 95% CI over seeds; paired columns: ΔPDR | ΔDelay (s) | energy ratio | lifetime ratio | seeds.",
        "",
    ]
    for sc, label in (("desync", "spread-out traffic"), ("sync", "simultaneous traffic")):
        g = dens[dens.scenario == sc]
        out += (
            [
                f"## Density 100–500 nodes, {label}",
                "",
                "| Protocol | PDR | Delay (s) | Lifetime (s) | Energy (J) | Tx/packet |",
                "|---|---|---|---|---|---|",
            ]
            + means(g, ["qlfr", "laqr_ca", "laqr_cb", "laqr_cb_hr"])
            + [""]
        )
        out += [
            "| Paired comparison | ΔPDR | ΔDelay (s) | Energy ratio | Lifetime ratio | Seeds |",
            "|---|---|---|---|---|---|",
        ]
        for a, b in (("laqr_cb", "qlfr"), ("laqr_cb_hr", "qlfr"), ("laqr_cb", "laqr_ca"), ("laqr_cb_hr", "laqr_ca")):
            r = paired(g, a, b)
            if r:
                out.append(f"| {NAMES[a]} vs {NAMES[b]} | {r} |")
        out.append("")
    out += (
        [
            "## Estimator accuracy against ns-3 ground truth (LAQR-CB runs, ρ = 0.999 and 0.9999 pooled)",
            "",
            "Reception probability of the candidates on the recorded samples: ground truth, the raw rank-attributed "
            "estimate (as in LAQR-CA) and the bias-corrected estimate (LAQR-CB); bias in brackets.",
            "",
            "| Traffic | Nodes | Samples | True | Raw (bias) | Corrected (bias) |",
            "|---|---|---|---|---|---|",
        ]
        + accuracy(cb)
        + [""]
    )
    ld = read("ns3_load_cb.csv")
    if ld is not None:
        lb = read("ns3_load_sweep.csv")
        load = pd.concat([lb, ld.drop(columns=[c for c in ld.columns if c not in lb.columns])], ignore_index=True)
        out += ["## Offered load (300 nodes, spread-out traffic)", ""]
        for src, g in load.groupby("sources"):
            out += [
                f"### {src} source(s)",
                "",
                "| Protocol | PDR | Delay (s) | Lifetime (s) | Energy (J) | Tx/packet |",
                "|---|---|---|---|---|---|",
            ]
            out += means(g, ["qlfr", "laqr", "laqr_ca", "laqr_cb", "laqr_cb_hr"]) + [""]
            out += [
                "| Paired comparison | ΔPDR | ΔDelay (s) | Energy ratio | Lifetime ratio | Seeds |",
                "|---|---|---|---|---|---|",
            ]
            for a, b in (("laqr_cb", "qlfr"), ("laqr_cb_hr", "qlfr"), ("laqr_cb", "laqr_ca")):
                r = paired(g, a, b)
                if r:
                    out.append(f"| {NAMES[a]} vs {NAMES[b]} | {r} |")
            out.append("")
    (R / "ns3_summary_cb.md").write_text("\n".join(out) + "\n")
    print("\n".join(out))

    fig, axs = plt.subplots(1, 2, figsize=(12, 4.2))
    acc = cb[cb.protocol == "laqr_cb"]
    for sc, c in (("desync", "#1f77b4"), ("sync", "#d62728")):
        h = acc[acc.scenario == sc].groupby("nodes")
        w = lambda k, h=h: h.apply(lambda d: (d[k] * d.gtN).sum() / d.gtN.sum())  # noqa: E731
        t = w("trueMean")
        axs[0].plot(t.index, t, "-o", color=c, label=f"ground truth ({sc})")
        axs[0].plot(t.index, w("estCorr"), "-D", color=c, alpha=0.6, label=f"bias-corrected ({sc})")
        axs[0].plot(t.index, w("estMean"), "--s", color=c, alpha=0.4, label=f"raw ({sc})")
    axs[0].set(
        xlabel="Number of nodes", ylabel="Candidate reception probability", title="Estimator vs ns-3 ground truth"
    )
    for p, mk in (("qlfr", "o"), ("laqr_ca", "s"), ("laqr_cb", "D"), ("laqr_cb_hr", "^")):
        s = dens[(dens.protocol == p) & (dens.scenario == "desync")].groupby("seed")[["pdr", "energy_used"]].mean()
        axs[1].errorbar(
            s.energy_used.mean(),
            s.pdr.mean(),
            xerr=ci95(s.energy_used),
            yerr=ci95(s.pdr),
            fmt=mk,
            capsize=3,
            ms=7,
            label=NAMES[p],
        )
    axs[1].set(
        xlabel="Network energy (J)", ylabel="PDR", title="Delivery vs energy (spread-out traffic, 100–500 nodes)"
    )
    for ax in axs:
        ax.grid(alpha=0.3)
        ax.legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(R / "ns3_eval_cb.png", dpi=130)


if __name__ == "__main__":
    main()
