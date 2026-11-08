"""Tables and figure for the ns-3 sweeps: DBR baseline, mobility, offered load and estimator ground truth.

Reads results/ns3_eval.csv, ns3_eval_ca.csv, ns3_eval_dbr.csv, ns3_speed_sweep.csv, ns3_load_sweep.csv and
ns3_estimator_truth.csv (whichever exist). Rows with an empty result (interrupted runs) are dropped and identical
repeats are removed. Writes results/ns3_summary_sweeps.md and results/ns3_sweeps.png.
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
    "qlfr_retx1": "QLFR + R",
    "laqr": "LAQR v1",
    "laqr_ca": "LAQR-CA",
    "laqr_ca_r": "LAQR-CA+R",
    "dbr": "DBR",
}
METRICS = ["pdr", "delay", "lifetime", "energy_used", "tx_per_pkt"]


def ci95(x):
    x = np.asarray(x, float)
    return 2.262 * x.std(ddof=1) / np.sqrt(len(x)) if len(x) > 1 else float("nan")


def load(name, key):
    path = R / name
    if not path.exists():
        return None
    df = pd.read_csv(path)
    df = df[
        df.columns[: list(df.columns).index("sendFails") + 1].tolist()
        + [c for c in df.columns if c.startswith(("gt", "est", "true", "all", "fn", "fp"))]
    ]
    df = df.dropna(subset=["pdr"]).drop_duplicates()
    dup = df.duplicated(subset=key, keep=False)
    if dup.any():
        raise SystemExit(f"{name}: conflicting results for the same configuration: {df[dup].head()}")
    return df


def mean_table(df, group, protocols):
    rows = []
    for g, h in df.groupby(group):
        for p in protocols:
            s = h[h.protocol == p].groupby("seed")[METRICS].mean()
            if len(s):
                rows.append((g, p, *[s[m].mean() for m in METRICS], ci95(s.pdr), len(s)))
    return pd.DataFrame(rows, columns=[group, "protocol", *METRICS, "pdr_ci", "n"])


def paired(df, group, a, b):
    out = []
    for g, h in df.groupby(group):
        A = h[h.protocol == a].set_index(["nodes", "seed"])
        B = h[h.protocol == b].set_index(["nodes", "seed"])
        j = A.join(B, lsuffix="_a", rsuffix="_b", how="inner")
        if j.empty:
            continue
        dp = (j.pdr_a - j.pdr_b).groupby(level="seed").mean()
        er = (j.energy_used_a / j.energy_used_b).groupby(level="seed").mean()
        lr = (j.lifetime_a / j.lifetime_b).groupby(level="seed").mean()
        tr = (j.tx_per_pkt_a / j.tx_per_pkt_b).groupby(level="seed").mean()
        out.append((g, dp.mean(), ci95(dp), er.mean(), lr.mean(), tr.mean(), len(dp)))
    return pd.DataFrame(out, columns=[group, "dpdr", "dpdr_ci", "energy_ratio", "lifetime_ratio", "tx_ratio", "n"])


def fmt_means(t, group, label):
    lines = [
        f"| {label} | Protocol | PDR | Delay (s) | Lifetime (s) | Energy (J) | Tx/packet | seeds |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for _, r in t.iterrows():
        lines.append(
            f"| {r[group]} | {NAMES.get(r.protocol, r.protocol)} | {r.pdr:.3f} ± {r.pdr_ci:.3f} | {r.delay:.2f} | "
            f"{r.lifetime:,.0f} | {r.energy_used:,.0f} | {r.tx_per_pkt:.1f} | {int(r.n)} |"
        )
    return lines


def fmt_paired(t, group, label, title):
    lines = [
        f"**{title}**",
        "",
        f"| {label} | ΔPDR | Energy ratio | Lifetime ratio | Tx ratio | seeds |",
        "|---|---|---|---|---|---|",
    ]
    for _, r in t.iterrows():
        lines.append(
            f"| {r[group]} | {r.dpdr:+.3f} ± {r.dpdr_ci:.3f} | {r.energy_ratio:.2f} | {r.lifetime_ratio:.2f} | "
            f"{r.tx_ratio:.2f} | {int(r.n)} |"
        )
    return lines


def main():
    out = [
        "# ns-3 sweeps: DBR baseline, mobility, offered load, estimator ground truth",
        "",
        "Evaluation seeds 0–9, ALOHA MAC, 50 rounds of 20 s. Mean ± 95% CI over seeds; paired comparisons use the "
        "same seed and topology.",
        "",
    ]
    fig, axs = plt.subplots(1, 3, figsize=(15, 4.2))

    # --- DBR alongside QLFR, LAQR v1 and LAQR-CA over density
    parts = [
        load("ns3_eval.csv", ["scenario", "protocol", "nodes", "seed"]),
        load("ns3_eval_ca.csv", ["scenario", "protocol", "nodes", "seed"]),
        load("ns3_eval_dbr.csv", ["scenario", "protocol", "nodes", "seed"]),
    ]
    if parts[2] is not None:
        dens = pd.concat([p for p in parts if p is not None], ignore_index=True)
        dens = dens[dens.protocol.isin(["qlfr", "laqr", "laqr_ca", "dbr"])]
        for sc, label in (("desync", "spread-out traffic"), ("sync", "simultaneous traffic")):
            t = mean_table(dens[dens.scenario == sc], "scenario", ["qlfr", "laqr", "laqr_ca", "dbr"])
            out += (
                [f"## Classic baseline DBR, {label} (averaged over 100–500 nodes)", ""]
                + fmt_means(t, "scenario", "Traffic")
                + [""]
            )
            out += fmt_paired(
                paired(dens[dens.scenario == sc], "scenario", "laqr_ca", "dbr"),
                "scenario",
                "Scenario",
                "LAQR-CA vs DBR (paired)",
            ) + [""]

    # --- mobility
    sp = load("ns3_speed_sweep.csv", ["protocol", "speed", "seed", "nodes"])
    if sp is not None:
        t = mean_table(sp, "speed", ["qlfr", "qlfr_retx1", "laqr_ca", "laqr_ca_r", "dbr"])
        out += ["## Mobility (300 nodes, spread-out traffic)", ""] + fmt_means(t, "speed", "Speed (m/s)") + [""]
        out += fmt_paired(
            paired(sp, "speed", "laqr_ca", "qlfr"), "speed", "Speed (m/s)", "LAQR-CA vs QLFR (paired)"
        ) + [""]
        out += fmt_paired(
            paired(sp, "speed", "laqr_ca_r", "qlfr_retx1"), "speed", "Speed (m/s)", "LAQR-CA+R vs QLFR + R (paired)"
        ) + [""]
        for p in ["qlfr", "qlfr_retx1", "laqr_ca", "laqr_ca_r", "dbr"]:
            s = t[t.protocol == p]
            axs[0].errorbar(s.speed, s.pdr, yerr=s.pdr_ci, marker="o", capsize=3, label=NAMES[p])
        axs[0].set(xlabel="Node speed (m/s)", ylabel="PDR", title="Mobility (300 nodes)")

    # --- offered load
    ld = load("ns3_load_sweep.csv", ["protocol", "sources", "seed"])
    if ld is not None:
        t = mean_table(ld, "sources", ["qlfr", "laqr", "laqr_ca"])
        out += ["## Offered load (300 nodes, spread-out traffic): number of sea-floor sources", ""]
        out += fmt_means(t, "sources", "Sources") + [""]
        out += fmt_paired(
            paired(ld, "sources", "laqr_ca", "qlfr"), "sources", "Sources", "LAQR-CA vs QLFR (paired)"
        ) + [""]
        out += fmt_paired(paired(ld, "sources", "laqr", "qlfr"), "sources", "Sources", "LAQR v1 vs QLFR (paired)") + [
            ""
        ]
        for p in ["qlfr", "laqr", "laqr_ca"]:
            s = t[t.protocol == p]
            axs[1].plot(s.energy_used, s.pdr, marker="o", label=NAMES[p])
            for _, r in s.iterrows():
                axs[1].annotate(
                    f"{int(r.sources)}", (r.energy_used, r.pdr), fontsize=8, xytext=(3, 3), textcoords="offset points"
                )
        axs[1].set(xlabel="Network energy (J)", ylabel="PDR", title="Offered load (labels = sources)")

    # --- estimator ground truth
    gt = load("ns3_estimator_truth.csv", ["scenario", "protocol", "nodes", "seed"])
    if gt is not None:
        out += [
            "## Estimator ground truth (LAQR-CA, no retransmission)",
            "",
            "For every sample the estimator records (failure or success for one candidate), ns-3 also logs whether "
            "that candidate really decoded the packet. `estimated` is the mean recorded success, `true` the mean "
            "real reception on the same samples. Missed forwards = received and forwarded, but the sender did not "
            "hear the forward; not forwarded = received but never forwarded; false success = forwarded a copy "
            "received from another sender.",
            "",
            "| Traffic | Nodes | Samples | Estimated | True | Bias | Missed forwards | Not forwarded | False success |",
            "|---|---|---|---|---|---|---|---|---|",
        ]
        for (sc, n), h in gt.groupby(["scenario", "nodes"]):
            N = h.gtN.sum()
            est = (h.estMean * h.gtN).sum() / N
            tru = (h.trueMean * h.gtN).sum() / N
            out.append(
                f"| {sc} | {n} | {int(N):,} | {est:.3f} | {tru:.3f} | {est - tru:+.3f} | "
                f"{h.fnMissed.sum() / N:.3f} | {h.fnNotFwd.sum() / N:.3f} | {h.fpOther.sum() / N:.3f} |"
            )
        out.append("")
        for sc, color in (("desync", "#1f77b4"), ("sync", "#d62728")):
            h = gt[gt.scenario == sc].groupby("nodes")
            est = h.apply(lambda d: (d.estMean * d.gtN).sum() / d.gtN.sum())
            tru = h.apply(lambda d: (d.trueMean * d.gtN).sum() / d.gtN.sum())
            axs[2].plot(est.index, tru, marker="o", color=color, label=f"true ({sc})")
            axs[2].plot(est.index, est, marker="s", ls="--", color=color, label=f"estimated ({sc})")
        axs[2].set(xlabel="Number of nodes", ylabel="Reception probability", title="Estimator vs ns-3 ground truth")

    for ax in axs:
        ax.grid(alpha=0.3)
        if ax.has_data():
            ax.legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(R / "ns3_sweeps.png", dpi=130)
    (R / "ns3_summary_sweeps.md").write_text("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
