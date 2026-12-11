"""Paper figures (vector PDF, IEEE column width) generated from the committed result CSVs.

Usage: python3 docs/paper/make_figures.py
  -> docs/paper/overleaf/figures/*.pdf (+ copies of two raster figures) and PNG previews in docs/paper/overleaf/previews/
"""

import shutil
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402  (backend must be set first)

ROOT = Path(__file__).resolve().parents[2]
NS3 = ROOT / "ns3_port" / "results"
PY = ROOT / "qlfr_repro" / "results"
OUT = Path(__file__).resolve().parent / "overleaf" / "figures"

plt.rcParams.update(
    {
        "font.size": 8,
        "axes.titlesize": 8,
        "axes.labelsize": 8,
        "legend.fontsize": 6.5,
        "xtick.labelsize": 7,
        "ytick.labelsize": 7,
        "lines.linewidth": 1.2,
        "lines.markersize": 4,
        "axes.grid": True,
        "grid.alpha": 0.3,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "savefig.bbox": "tight",
        "savefig.pad_inches": 0.02,
    }
)
COL_W = 3.45  # IEEE single column, inches
STYLE = {
    "qlfr": ("QLFR [base]", "#555555", "o"),
    "laqr": ("LAQR (beacon est.)", "#9e9e9e", "v"),
    "laqr_ca": ("LAQR-CA (raw est.)", "#4c9be8", "s"),
    "laqr_cb": ("LAQR-CB (ours)", "#d1495b", "D"),
    "laqr_cb_hr": ("LAQR-CB-HR (ours)", "#edae49", "^"),
    "dbr": ("DBR", "#8d6cab", "x"),
    "qlfr_retx1": ("QLFR + R", "#555555", "o"),
    "laqr_ca_r": ("LAQR-CA + R", "#4c9be8", "s"),
}


def read(name):
    p = NS3 / name
    if not p.exists():
        return None
    return pd.read_csv(p).dropna(subset=["pdr"]).drop_duplicates()


def seed_means(df, cols):
    return df.groupby("seed")[cols].mean()


def ci95(x):
    """Half-width of the 95% t interval (n - 1 degrees of freedom; 2.262 for 10 seeds)."""
    from scipy.stats import t
    x = np.asarray(x, float)
    return t.ppf(0.975, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x)) if len(x) > 1 else 0.0


def fig_delivery_energy():
    """Delivery vs energy over 100-500 nodes, ALOHA, both traffic patterns."""
    parts = [read("ns3_eval.csv"), read("ns3_eval_ca.csv"), read("ns3_eval_cb.csv"), read("ns3_eval_dbr.csv")]
    df = pd.concat([p for p in parts if p is not None], ignore_index=True)
    fig, axs = plt.subplots(1, 2, figsize=(COL_W * 2, 2.1))
    for ax, sc, title in zip(
        axs, ("desync", "sync"), ("(a) spread-out traffic", "(b) simultaneous traffic"), strict=True
    ):
        g = df[df.scenario == sc]
        for p in ("qlfr", "laqr", "laqr_ca", "laqr_cb", "laqr_cb_hr", "dbr"):
            s = g[g.protocol == p]
            if s.empty:
                continue
            m = seed_means(s, ["pdr", "energy_used"])
            lab, c, mk = STYLE[p]
            ax.errorbar(
                m.energy_used.mean(),
                m.pdr.mean(),
                xerr=ci95(m.energy_used),
                yerr=ci95(m.pdr),
                fmt=mk,
                color=c,
                label=lab,
                capsize=2,
                ms=5,
            )
        ax.set(xlabel="Network energy used (J)", ylabel="Packet delivery ratio", title=title)
    axs[0].legend(loc="lower right", ncol=2)
    fig.savefig(OUT / "delivery_energy.pdf")
    fig.savefig(OUT.parent / "previews" / "delivery_energy.png", dpi=200)
    plt.close(fig)


def fig_estimator():
    """Raw vs bias-corrected estimate against ns-3 ground truth, by density."""
    cb = read("ns3_eval_cb.csv")
    if cb is None:
        return
    cb = cb[cb.protocol == "laqr_cb"]
    fig, axs = plt.subplots(1, 2, figsize=(COL_W * 2, 2.0), sharey=True)
    for ax, sc, title in zip(
        axs, ("desync", "sync"), ("(a) spread-out traffic", "(b) simultaneous traffic"), strict=True
    ):
        g = cb[cb.scenario == sc]
        if g.empty:
            continue
        agg = g.groupby("nodes").apply(
            lambda d: pd.Series({k: (d[k] * d.gtN).sum() / d.gtN.sum() for k in ("estMean", "estCorr", "trueMean")})
        )
        ax.plot(agg.index, agg.trueMean, "k-o", label="ns-3 ground truth")
        ax.plot(agg.index, agg.estCorr, "-D", color=STYLE["laqr_cb"][1], label="bias-corrected (LAQR-CB)")
        ax.plot(agg.index, agg.estMean, "--s", color=STYLE["laqr_ca"][1], label="raw rank-attributed (LAQR-CA)")
        ax.set(xlabel="Number of nodes", title=title)
    axs[0].set_ylabel("Candidate reception probability")
    axs[0].legend(loc="upper right")
    fig.savefig(OUT / "estimator_accuracy.pdf")
    fig.savefig(OUT.parent / "previews" / "estimator_accuracy.png", dpi=200)
    plt.close(fig)


def fig_load():
    """PDR and energy vs number of sources (offered load), 300 nodes."""
    parts = [read("ns3_load_sweep.csv"), read("ns3_load_cb.csv")]
    if parts[0] is None:
        return
    if parts[1] is not None:
        parts[1] = parts[1].assign(sources=parts[1]["sources"])
    df = pd.concat([p for p in parts if p is not None], ignore_index=True)
    fig, axs = plt.subplots(1, 2, figsize=(COL_W * 2, 2.0))
    for p in ("qlfr", "laqr", "laqr_ca", "laqr_cb", "laqr_cb_hr"):
        s = df[df.protocol == p]
        if s.empty:
            continue
        g = s.groupby("sources")
        lab, c, mk = STYLE[p]
        axs[0].plot(g.pdr.mean().index, g.pdr.mean(), marker=mk, color=c, label=lab)
        axs[1].plot(g.energy_used.mean().index, g.energy_used.mean(), marker=mk, color=c, label=lab)
    axs[0].set(xlabel="Sources (offered load)", ylabel="Packet delivery ratio", title="(a) delivery")
    axs[1].set(xlabel="Sources (offered load)", ylabel="Network energy used (J)", title="(b) energy")
    axs[0].legend(loc="lower left")
    fig.savefig(OUT / "load.pdf")
    fig.savefig(OUT.parent / "previews" / "load.png", dpi=200)
    plt.close(fig)


def fig_mobility():
    df = read("ns3_speed_sweep.csv")
    if df is None:
        return
    fig, ax = plt.subplots(figsize=(COL_W, 2.1))
    for p in ("qlfr", "qlfr_retx1", "laqr_ca", "laqr_ca_r", "dbr"):
        s = df[df.protocol == p]
        g = s.groupby("speed").pdr
        lab, c, mk = STYLE[p]
        ls = "--" if p.endswith(("retx1", "_r")) else "-"
        ax.errorbar(g.mean().index, g.mean(), yerr=g.apply(ci95), marker=mk, color=c, ls=ls, label=lab, capsize=2)
    ax.set(xlabel="Node speed (m/s)", ylabel="Packet delivery ratio")
    ax.legend(loc="center right", ncol=1)
    fig.savefig(OUT / "mobility.pdf")
    fig.savefig(OUT.parent / "previews" / "mobility.png", dpi=200)
    plt.close(fig)


def fig_python():
    """Fading-dominated channel (Python simulator, no MAC): LAQR v1 vs QLFR on fresh seeds 200-209."""
    df = pd.read_csv(PY / "confirm_final.csv")
    fig, axs = plt.subplots(1, 2, figsize=(COL_W * 2, 2.0))
    names = {
        "QLFR (P_th=0.90)": ("QLFR, $P_{th}$=0.90", "#555555", "o"),
        "QLFR (P_th=0.97)": ("QLFR, $P_{th}$=0.97", "#9e9e9e", "v"),
        "LAQR (rho=0.99)": ("LAQR (per-hop lists)", STYLE["laqr_cb"][1], "D"),
    }
    for lab, (name, c, mk) in names.items():
        s = df[df.protocol == lab].groupby("sigma")
        axs[0].plot(s.pdr.mean().index, s.pdr.mean(), marker=mk, color=c, label=name)
        axs[1].plot(s.lifetime_s.mean().index, s.lifetime_s.mean() / 1000, marker=mk, color=c, label=name)
    axs[0].set(xlabel="Shadowing $\\sigma$ (dB)", ylabel="Packet delivery ratio", title="(a) delivery")
    axs[1].set(xlabel="Shadowing $\\sigma$ (dB)", ylabel="Lifetime (ks)", title="(b) lifetime")
    axs[0].legend(loc="lower left")
    fig.savefig(OUT / "python_fading.pdf")
    fig.savefig(OUT.parent / "previews" / "python_fading.png", dpi=200)
    plt.close(fig)


def fig_frontier():
    """Delivery-energy curves (QLFR at every fixed list length vs LAQR-CB across rho) and hop-level loss correlation."""
    f = read("ns3_frontier.csv")
    if f is None:
        return
    ls = read("ns3_load_sweep.csv")
    srcs = sorted(f.sources.unique())
    fig, axs = plt.subplots(1, len(srcs) + 1, figsize=(2 * COL_W + 0.2, 2.1))
    for ax, src, tag in zip(axs, srcs, "abc", strict=False):
        d = f[f.sources == src]
        for v, lab, col, mk in [
            ("qlfr_fixedL", "QLFR, fixed $L=1,\\dots,8$", "#555555", "o"),
            ("laqr_cb", "LAQR-CB, $\\rho=0.9,\\dots,0.9999$", STYLE["laqr_cb"][1], "D"),
        ]:
            g = d[d.variant == v].groupby("knob")[["energy_used", "pdr"]].mean().sort_values("energy_used")
            ax.plot(g.energy_used, g.pdr, "-", marker=mk, color=col, label=lab)
        if ls is not None:
            for p, lab, col, mk, ms in [
                ("qlfr", "QLFR adaptive [base]", "black", "*", 9),
                ("laqr_ca", "LAQR-CA", STYLE["laqr_ca"][1], "s", 5),
            ]:
                g = ls[(ls.sources == src) & (ls.protocol == p) & (ls.nodes == 300)]
                ax.plot(g.energy_used.mean(), g.pdr.mean(), mk, color=col, ms=ms, label=lab, ls="none")
        ax.set(xlabel="Network energy used (J)", title=f"({tag}) {src} sources")
        if tag == "a":
            ax.set_ylabel("Packet delivery ratio")
            ax.legend(loc="lower right")
    c = read("ns3_correlation.csv")
    ax = axs[-1]
    if c is not None:
        c = c.dropna(subset=["hopMiss"]).assign(ratio=lambda x: x.hopMiss / x.hopPredTrue)
        g = c.groupby("sources").ratio
        ax.errorbar(g.mean().index, g.mean(), yerr=g.apply(ci95), marker="o", color=STYLE["laqr_cb"][1], capsize=2)
        ax.axhline(1.0, color="k", ls=":", lw=1)
        ax.text(3, 0.85, "independent losses", fontsize=6.5)
        ax.set_xscale("log")
        ax.set_xticks([1, 2, 5, 10], ["1", "2", "5", "10"])
    ax.set(
        xlabel="Sources (offered load)",
        ylabel="Observed / independent\nhop failure",
        title=f"({'abc'[len(srcs)]}) loss correlation",
    )
    fig.tight_layout(w_pad=0.6)
    fig.savefig(OUT / "frontier.pdf")
    fig.savefig(OUT.parent / "previews" / "frontier.png", dpi=200)
    plt.close(fig)


def fig_eval_e():
    """LAQR-E against QLFR as published and against QLFR with the same sparse beaconing: paired differences."""
    if not (NS3 / "ns3_eval_e.csv").exists():
        return
    import importlib.util

    spec = importlib.util.spec_from_file_location("report_e", ROOT / "ns3_port" / "report_e.py")
    rep = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rep)
    d = rep.load()
    labels, rows = [], []
    short = [
        "Density, spread-out",
        "Density, simultaneous",
        "1 source",
        "2 sources",
        "5 sources",
        "10 sources",
        "1 m/s",
        "5 m/s",
    ]
    for lab, (_, g) in zip(short, rep.groups(d), strict=True):
        e = rep.per_seed(g, "laqr_e")
        r = []
        for b in ["qlfr", "qlfr_h2"]:
            q = rep.per_seed(g, b)
            k = e.index.intersection(q.index)
            dp = 100 * (e.pdr[k] - q.pdr[k])
            er = e.energy_used[k] / q.energy_used[k]
            r.append((dp.mean(), ci95(dp), er.mean(), ci95(er)))
        labels.append(lab)
        rows.append(r)
    y = np.arange(len(labels))
    fig, axs = plt.subplots(1, 2, figsize=(2 * COL_W + 0.2, 2.4), sharey=True)
    for bi, (name, col) in enumerate([("vs QLFR as published", "black"), ("vs QLFR, same sparse beacons", "#9e9e9e")]):
        off = -0.18 if bi == 0 else 0.18
        axs[0].barh(
            y + off,
            [r[bi][0] for r in rows],
            0.34,
            xerr=[r[bi][1] for r in rows],
            color=col,
            label=name,
            capsize=1.5,
            error_kw={"lw": 0.7},
        )
        axs[1].barh(
            y + off,
            [r[bi][2] for r in rows],
            0.34,
            xerr=[r[bi][3] for r in rows],
            color=col,
            capsize=1.5,
            error_kw={"lw": 0.7},
        )
    axs[0].axvline(0, color="k", lw=0.8)
    axs[1].axvline(1, color="k", lw=0.8)
    axs[1].set_xlim(0.6, 1.2)
    axs[0].set(
        yticks=y,
        yticklabels=labels,
        xlabel="LAQR-E $\\Delta$PDR (points, 95% CI)",
        title="(a) delivery: right of 0 = LAQR-E better",
    )
    axs[1].set(xlabel="LAQR-E energy ratio (95% CI)", title="(b) energy: left of 1 = LAQR-E better")
    axs[0].invert_yaxis()
    fig.tight_layout(w_pad=0.8)
    h, lb = axs[0].get_legend_handles_labels()
    fig.legend(h, lb, loc="upper center", ncol=2, bbox_to_anchor=(0.5, 1.07), fontsize=6.5, frameon=False)
    fig.savefig(OUT / "eval_e.pdf")
    fig.savefig(OUT.parent / "previews" / "eval_e.png", dpi=200)
    plt.close(fig)


def fig_eval_er():
    """Final LAQR-E vs QLFR as published and QLFR + same retransmission: paired differences, eval and fresh seeds."""
    if not (NS3 / "ns3_eval_er.csv").exists():
        return
    import importlib.util

    spec = importlib.util.spec_from_file_location("report_er", ROOT / "ns3_port" / "report_er.py")
    rep = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rep)
    d = rep.load()
    short = ["Density, spread-out", "Density, simultaneous", "1 source", "2 sources", "5 sources", "10 sources"]
    short += ["1 m/s", "5 m/s"]
    sets = [("eval", lab, g) for lab, (_, g) in zip(short, rep.scenarios(d[d.seedset == "eval"]), strict=True)]
    fresh = dict(zip(short, (g for _, g in rep.scenarios(d[d.seedset == "fresh"])), strict=True))
    cw = d[d.seedset == "cw"]
    if not cw.empty:
        for sc, lab in [("desync", "CW MAC, spread-out"), ("sync", "CW MAC, simultaneous")]:
            sets.append(("cw", lab, cw[cw.scenario == sc]))
    labels = [lab for _, lab, _ in sets]

    def stats(g, b):
        e, q = rep.per_seed(g, "laqr_e"), rep.per_seed(g, b)
        k = e.index.intersection(q.index)
        dp = 100 * (e.pdr[k] - q.pdr[k])
        er = e.energy_used[k] / q.energy_used[k]
        jr = e.jpp[k] / q.jpp[k]
        return [dp.mean(), ci95(dp), er.mean(), ci95(er), jr.mean(), ci95(jr)]

    y = np.arange(len(labels))
    fig, axs = plt.subplots(1, 3, figsize=(2 * COL_W + 0.2, 0.26 * len(labels) + 0.9), sharey=True)
    for bi, (b, name, col) in enumerate(
        [("qlfr", "vs QLFR as published", "black"), ("qlfr_r", "vs QLFR + same retransmission", "#9e9e9e")]
    ):
        off = -0.19 if bi == 0 else 0.19
        st = np.array([stats(g, b) for _, _, g in sets])
        fr = np.array([stats(fresh[lab], b) if lab in fresh else [np.nan] * 6 for lab in labels])
        for ax, c in zip(axs, [0, 2, 4], strict=True):
            ax.barh(
                y + off, st[:, c], 0.36, xerr=st[:, c + 1], color=col, label=name, capsize=1.5, error_kw={"lw": 0.7}
            )
            ax.plot(fr[:, c], y + off, "D", ms=2.6, color="#d1495b", label="fresh seeds 200–209" if bi else None)
    axs[0].axvline(0, color="k", lw=0.8)
    for ax in axs[1:]:
        ax.axvline(1, color="k", lw=0.8)
        ax.set_xlim(0.55, 1.25)
    axs[0].set(yticks=y, yticklabels=labels, xlabel="$\\Delta$PDR (points)", title="(a) delivery: right = better")
    axs[1].set(xlabel="energy ratio", title="(b) energy: left = better")
    axs[2].set(xlabel="energy per delivered packet", title="(c) J/packet: left = better")
    axs[0].invert_yaxis()
    fig.tight_layout(w_pad=0.6)
    h, lb = axs[0].get_legend_handles_labels()
    fig.legend(h, lb, loc="upper center", ncol=3, bbox_to_anchor=(0.5, 1.06), fontsize=6.5, frameon=False)
    fig.savefig(OUT / "eval_er.pdf")
    fig.savefig(OUT.parent / "previews" / "eval_er.png", dpi=200)
    plt.close(fig)


def notice_frontier_data():
    """QLFR fixed-length runs and the held-out LAQR runs of the equal-energy test, seeds 0-9 (and 10-19 once
    ns3_notice_frontier_ext.csv and ns3_eval_ext.csv hold every run)."""
    import sys
    sys.path.insert(0, str(ROOT / "ns3_port"))
    from report_notice_frontier import heldout_runs
    q = read("ns3_notice_frontier_eval.csv")
    q = q[q.variant.str.match(r"qlfr(_r|_h2|_h2r)?_L\d+$")]
    laqr = heldout_runs([2, 5, 10])
    qe, le = read("ns3_notice_frontier_ext.csv"), read("ns3_eval_ext.csv")
    seeds = "0-9"
    if qe is not None and le is not None and len(qe) >= 1440:
        le = le[(le.experiment == "load") & le.sources.isin([2, 5, 10])
                & le.variant.isin(["laqr_e", "laqr_e_n", "laqr_pm2_n"])]
        if le.groupby("variant").size().min() >= 60:
            le = le.assign(fadingK=np.where(le.seedset == "kmeas9_ext", 9, -1),
                           variant=le.variant.map({"laqr_e": "e", "laqr_e_n": "e_n1c_126", "laqr_pm2_n": "pm2_n1c_126"}))
            q, laqr, seeds = pd.concat([q, qe]), pd.concat([laqr, le]), "0-19"
    return q, laqr, seeds


def upper_hull(e, p):
    """Upper concave hull of (energy, delivery) points, rising part only (as report_notice_frontier.hull)."""
    pts = sorted(zip(e, p))
    h = []
    for x, y in pts:
        while len(h) >= 2 and (h[-1][0] - h[-2][0]) * (y - h[-2][1]) - (h[-1][1] - h[-2][1]) * (x - h[-2][0]) >= 0:
            h.pop()
        h.append((x, y))
    out = [h[0]]
    for x, y in h[1:]:
        if y > out[-1][1]:
            out.append((x, y))
    return np.array(out)


def fig_notice_frontier():
    """Main result: delivery against sensor energy. Grey: QLFR with every fixed list length (L = 1-8, with and
    without one retry, beacons every round and every second round); line: the best mix of them (upper concave
    hull of the per-configuration means). Coloured: LAQR-E, with delivery notices, and with progress memory,
    two retries and notices; mean and 95% interval over the held-out seeds."""
    q, laqr, seeds = notice_frontier_data()
    ours = [("e", "LAQR-E", "#257de0", "o"), ("e_n1c_126", "LAQR-E + notice", "#f47230", "s"),
            ("pm2_n1c_126", "LAQR-E + memory + 2 retries + notice", "#00b894", "^")]
    chans = [(9, "Measured fading (K = 9)"), (-1, "No fading")]
    fig, axes = plt.subplots(2, 3, figsize=(2 * COL_W + 0.2, 3.9))
    for r, (k, kl) in enumerate(chans):
        for c, src in enumerate((2, 5, 10)):
            ax = axes[r, c]
            g = q[(q.fadingK == k) & (q.sources == src)].groupby("variant")[["energy_used", "pdr"]].mean()
            ax.scatter(g.energy_used / 1e3, g.pdr, s=7, color="#b4b4b4", zorder=2, linewidths=0,
                       label="QLFR, one fixed list length")
            h = upper_hull(g.energy_used.to_numpy(), g.pdr.to_numpy())
            ax.plot(h[:, 0] / 1e3, h[:, 1], color="#444444", lw=1.2, zorder=3,
                    label="QLFR, best mix of list lengths")
            for v, lab, col, m in ours:
                x = laqr[(laqr.variant == v) & (laqr.fadingK == k) & (laqr.sources == src)]
                ax.errorbar(x.energy_used.mean() / 1e3, x.pdr.mean(), xerr=ci95(x.energy_used) / 1e3,
                            yerr=ci95(x.pdr), fmt=m, ms=5, color=col, mec="white", mew=0.6, elinewidth=0.9,
                            capsize=0, zorder=4, label=lab)
            # zoom on delivery above 0.5, where the protocols differ; the hull continues below
            vis = g[g.pdr >= 0.45]
            lo = min(vis.energy_used.min(), laqr[(laqr.fadingK == k) & (laqr.sources == src)].energy_used.min())
            ax.set_xlim(0.95 * lo / 1e3, 1.03 * g.energy_used.max() / 1e3)
            ax.set_ylim(0.5, 1.01)
            ax.set_title(f"{kl}, {src} sources")
            if c == 0:
                ax.set_ylabel("Delivery ratio")
            if r == 1:
                ax.set_xlabel("Sensor energy (kJ)")
    h, l = axes[0, 0].get_legend_handles_labels()
    fig.legend(h, l, loc="upper center", ncol=5, frameon=False, bbox_to_anchor=(0.5, 1.035), handletextpad=0.3,
               columnspacing=1.0)
    fig.text(0.995, 0.005, f"held-out seeds {seeds}", ha="right", va="bottom", fontsize=6, color="#666666")
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(OUT / "notice_frontier.pdf")
    fig.savefig(OUT.parent / "previews" / "notice_frontier.png", dpi=200)
    plt.close(fig)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT.parent / "previews").mkdir(exist_ok=True)
    fig_delivery_energy()
    fig_estimator()
    fig_load()
    fig_mobility()
    fig_python()
    fig_frontier()
    fig_eval_e()
    fig_eval_er()
    fig_notice_frontier()
    shutil.copy2(ROOT / "qlfr_repro" / "figures" / "paper_fig6_delay.png", OUT / "reproduction_delay.png")
    shutil.copy2(ROOT / "ns3_port" / "gui" / "viewer_screenshot.png", OUT / "snapshot.png")
    print("figures:", ", ".join(sorted(p.name for p in OUT.iterdir())))


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:  # one figure, e.g. python3 make_figures.py notice_frontier
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT.parent / "previews").mkdir(exist_ok=True)
        globals()[f"fig_{sys.argv[1]}"]()
    else:
        main()
