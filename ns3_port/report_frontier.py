"""Delivery-energy trade-off curves and hop-level loss correlation: tables and figure.

Reads results/ns3_frontier.csv (QLFR with each fixed global list length; LAQR-CB across its target rho), the adaptive
QLFR and LAQR-CA rows of ns3_load_sweep.csv (same seeds and settings), and results/ns3_correlation.csv.
Writes results/ns3_summary_frontier.md and results/ns3_frontier.png.

Equal-energy comparison: for each seed, QLFR's fixed-length curve (PDR against energy) is interpolated linearly at the
energy the other protocol used on that seed; the paired difference is averaged over seeds.
"""

from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402  (backend must be set first)

R = Path(__file__).resolve().parent / "results"


def ci95(x):
    x = np.asarray(x, float)
    return 2.262 * x.std(ddof=1) / np.sqrt(len(x)) if len(x) > 1 else float("nan")


def load():
    f = pd.read_csv(R / "ns3_frontier.csv").dropna(subset=["pdr"])
    s = pd.read_csv(R / "ns3_load_sweep.csv")
    s = s[s.protocol.isin(["qlfr", "laqr_ca"]) & s.sources.isin(f.sources.unique()) & (s.nodes == 300)]
    s = s.assign(variant=s.protocol.map({"qlfr": "qlfr_adaptive", "laqr_ca": "laqr_ca"}), knob=np.nan)
    return pd.concat([f, s[f.columns]], ignore_index=True)


def fixed_curve(d, src, seed):
    q = d[(d.sources == src) & (d.variant == "qlfr_fixedL") & (d.seed == seed)].sort_values("energy_used")
    return q.energy_used.to_numpy(), q.pdr.to_numpy()


def equal_energy(d, src, variant, knob=None):
    """Paired PDR gain over QLFR's fixed-length curve at the same energy (per seed), and how many runs fall inside
    the curve's energy range."""
    rows = d[(d.sources == src) & (d.variant == variant)]
    if knob is not None:
        rows = rows[np.isclose(rows.knob, knob)]
    gains = []
    for _, r in rows.iterrows():
        e, p = fixed_curve(d, src, r.seed)
        if len(e) < 2 or not (e[0] <= r.energy_used <= e[-1]):
            continue
        gains.append(r.pdr - np.interp(r.energy_used, e, p))
    return np.array(gains), len(rows)


def fmt(x, ci=None, nd=3, signed=False):
    s = f"{x:+.{nd}f}" if signed else f"{x:.{nd}f}"
    return s + (f" ± {ci:.{nd}f}" if ci is not None else "")


def main():
    d = load()
    out = [
        "# Delivery-energy trade-off: QLFR with every fixed list length vs LAQR-CB across ρ (ns-3)",
        "",
        "300 nodes, spread-out traffic, ALOHA, evaluation seeds 0–9. QLFR fixed L uses `--fixedL` (no list "
        "adaptation); QLFR adaptive is the base paper's rule (P_th = 0.90). Mean ± 95% CI over seeds.",
        "",
        "**Equal-energy gain:** per seed, QLFR's fixed-L curve is interpolated at the energy the protocol used; "
        "the column is the paired PDR difference (positive = above QLFR's best achievable curve).",
    ]
    for src in sorted(d.sources.unique()):
        ds = d[d.sources == src]
        out += [
            "",
            f"## {src} sources",
            "",
            "| Protocol | Setting | PDR | Energy (J) | Tx/packet | Delay (s) | Equal-energy ΔPDR vs QLFR curve | Seeds |",
            "|---|---|---|---|---|---|---|---|",
        ]
        order = [("qlfr_fixedL", k) for k in sorted(ds[ds.variant == "qlfr_fixedL"].knob.unique())]
        order += [("qlfr_adaptive", None), ("laqr_ca", None)]
        order += [("laqr_cb", k) for k in sorted(ds[ds.variant == "laqr_cb"].knob.unique())]
        names = {
            "qlfr_fixedL": "QLFR fixed L",
            "qlfr_adaptive": "QLFR (adaptive, P_th = 0.90)",
            "laqr_ca": "LAQR-CA (ρ = 0.9999)",
            "laqr_cb": "LAQR-CB",
        }
        for v, k in order:
            g = ds[ds.variant == v]
            if k is not None:
                g = g[np.isclose(g.knob, k)]
            if g.empty:
                continue
            setting = "" if k is None else (f"L = {int(k)}" if v == "qlfr_fixedL" else f"ρ = {k:g}")
            if v == "qlfr_fixedL":
                gain = "(the curve)"
            else:
                gg, n = equal_energy(d, src, v, k)
                gain = (
                    f"{fmt(gg.mean(), ci95(gg), signed=True)} ({len(gg)}/{n} in range)" if len(gg) else "outside range"
                )
            out.append(
                f"| {names[v]} | {setting} | {fmt(g.pdr.mean(), ci95(g.pdr))} | {g.energy_used.mean():,.0f} | "
                f"{g.tx_per_pkt.mean():.1f} | {g.delay.mean():.2f} | {gain} | {g.seed.nunique()} |"
            )

    c = R / "ns3_correlation.csv"
    if c.exists():
        cc = pd.read_csv(c).dropna(subset=["hopMiss"])
        out += [
            "",
            "## Hop-level loss correlation (LAQR-CB, ρ = 0.999, 300 nodes, seeds 0–4)",
            "",
            "For every packet sent to a list without a sink: observed = fraction of packets that **no** listed candidate "
            "decoded (ns-3 ground truth); predicted = Π(1 − p) over the list, with p the list rule's own corrected "
            "estimate, or the true per-link reception rate (assuming independent losses). Ratio > 1 means losses are "
            "positively correlated: candidates fail together more often than independence predicts.",
            "",
            "| Sources | Hops | Observed hop failure | Predicted (rule's estimates) | Predicted (true marginals) | "
            "Observed / predicted (true) | Seeds |",
            "|---|---|---|---|---|---|---|",
        ]
        for src, g in cc.groupby("sources"):
            ratio = g.hopMiss / g.hopPredTrue
            out.append(
                f"| {src} | {g.hopN.sum():,.0f} | {fmt(g.hopMiss.mean(), ci95(g.hopMiss))} | "
                f"{fmt(g.hopPredRule.mean(), ci95(g.hopPredRule))} | {fmt(g.hopPredTrue.mean(), ci95(g.hopPredTrue))} | "
                f"{ratio.mean():.2f} ± {ci95(ratio):.2f} | {len(g)} |"
            )
    (R / "ns3_summary_frontier.md").write_text("\n".join(out) + "\n")

    srcs = sorted(d.sources.unique())
    fig, axs = plt.subplots(1, len(srcs), figsize=(5.2 * len(srcs), 3.8))
    for ax, src in zip(np.atleast_1d(axs), srcs, strict=True):
        ds = d[d.sources == src]
        for v, lab, col, mk, ls in [
            ("qlfr_fixedL", "QLFR, fixed L = 1…8", "#555555", "o", "-"),
            ("laqr_cb", "LAQR-CB, ρ = 0.9…0.9999", "#d1495b", "D", "-"),
        ]:
            g = ds[ds.variant == v].groupby("knob")[["energy_used", "pdr"]].mean().sort_values("energy_used")
            ax.plot(g.energy_used, g.pdr, ls, marker=mk, color=col, label=lab)
        for v, lab, col, mk in [
            ("qlfr_adaptive", "QLFR adaptive [base]", "black", "*"),
            ("laqr_ca", "LAQR-CA", "#4c9be8", "s"),
        ]:
            g = ds[ds.variant == v]
            if not g.empty:
                ax.plot(g.energy_used.mean(), g.pdr.mean(), mk, color=col, ms=10 if mk == "*" else 6, label=lab)
        ax.set(xlabel="Network energy used (J)", ylabel="Packet delivery ratio", title=f"{src} sources")
        ax.grid(alpha=0.3)
        ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(R / "ns3_frontier.png", dpi=150)
    print("wrote", R / "ns3_summary_frontier.md")


if __name__ == "__main__":
    main()
