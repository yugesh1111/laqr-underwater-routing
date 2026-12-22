"""Figures and tables of the base paper's own tests, rerun in ns-3 (paper_tests.py -> results/ns3_paper_tests.csv).

Writes results/paper_tests/fig06.png ... fig15.png (the paper's figures, same axes), throughput.png and computer_time.png,
and results/ns3_summary_paper_tests.md. Each point is the mean of 10 seeds (370-379) with a 95% confidence interval.
Where the paper's own QLFR curve is in the same unit (delivery and delay), it is drawn in grey: values read by eye from the
paper's figures (qlfr_repro/paper_digitized.py), simulated by the authors in MATLAB without a MAC.
Usage: python3 ns3_port/report_paper_tests.py
"""

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy import stats  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "qlfr_repro"))
import paper_digitized as P  # noqa: E402

Q, O, B = "QLFR (base paper)", "LAQR-E v4 (ours)", "DBR"
# QLFR's PDR threshold P_th: the paper sets 0.95 (Sec. IV-D). ns3_paper_tests.csv ran QLFR with 0.90, taken by mistake from our
# earlier reproduction; its QLFR rows are replaced here by the rerun with 0.95 (same seeds and settings, ns3_paper_tests_qlfr_pth095.csv).
D090 = pd.read_csv(HERE / "results/ns3_paper_tests.csv")
D095 = pd.read_csv(HERE / "results/ns3_paper_tests_qlfr_pth095.csv")
assert len(D095) == (D090.protocol == Q).sum() == 450, "the QLFR rerun with P_th 0.95 is not complete"
D = pd.concat([D090[D090.protocol != Q], D095], ignore_index=True)
# The same tests with packets 100 times shorter on air (same signal-to-noise ratio), so collisions are rare as in the paper's model.
SHORT = HERE / "results/ns3_paper_tests_short_airtime.csv"
DS = pd.read_csv(SHORT) if SHORT.exists() else None
OUT = HERE / "results/paper_tests"
OUT.mkdir(exist_ok=True)
COLOR = {Q: "#d62728", O: "#1f77b4", B: "#7f7f7f"}
METRIC = {
    "pdr": ("Packet delivery ratio", 1),
    "delay_s": ("Average end-to-end delay (s)", 1),
    "lifetime_s": ("Network lifetime (h)", 1 / 3600),
    "energy_J": ("Total energy consumption (kJ)", 1 / 1000),
    "throughput_bps": ("Throughput (bit/s)", 1),
    "wall_s": ("Computer time per run (s)", 1),
}


def ci(x):
    x = np.asarray(x, float)
    return stats.t.ppf(0.975, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x)) if len(x) > 1 else np.nan


def curve(d, protocol, metric):
    g = d[d.protocol == protocol].groupby("nodes")[metric]
    s = METRIC[metric][1]
    return g.mean() * s, g.apply(ci) * s, g.size()


def sel(k=0.05, v=3):
    return D[(np.isclose(D.k_s, k)) & (np.isclose(D.speed_mps, v))]


def plot(name, title, metric, lines, paper=None):
    fig, ax = plt.subplots(figsize=(8.6, 4.4))
    for label, d, protocol, style in lines:
        m, c, _ = curve(d, Q if protocol == "rare" else protocol, metric)
        ax.errorbar(m.index, m.values, yerr=c.values, label=label, color="#E8A33C" if protocol == "rare" else COLOR[protocol],
                    ls=style, marker="o", ms=4, capsize=3)
    for label, ys, style in paper or []:
        ax.plot(P.N, ys, color="0.55", ls=style, marker="s", ms=3, label=label)
    ax.set_xlabel("Number of nodes")
    ax.set_ylabel(METRIC[metric][0])
    ax.set_title(title, fontsize=10)
    ax.grid(alpha=0.3)
    ax.legend(fontsize=7.5, loc="upper left", bbox_to_anchor=(1.01, 1), frameon=False)
    fig.tight_layout()
    fig.savefig(OUT / f"{name}.png", dpi=150)
    plt.close(fig)


def rare(k=0.05, v=3):
    """QLFR's collisions-rare runs at (k, v), when all 90 are there (else nothing to draw)."""
    if DS is None:
        return []
    x = DS[(np.isclose(DS.k_s, k)) & (np.isclose(DS.speed_mps, v))]
    return [x] if (x.protocol == Q).sum() == 90 else []


def main_figures():
    m = sel()
    three = [(f"{p}, 20 kbit/s modem", m, p, "-") for p in (Q, O, B)]
    r = [("QLFR in ns-3, collisions rare (as the paper's model)", x, Q, "--") for x in rare()]
    plot("fig06", "Fig. 6: delay, k = 0.05 s, v = 3 m/s", "delay_s", three + r, [("QLFR in the paper (MATLAB, no MAC)", P.FIG6_DELAY["qlfr"], ":")])
    plot("fig07", "Fig. 7: network lifetime, k = 0.05 s, v = 3 m/s", "lifetime_s", three)
    plot("fig08", "Fig. 8: delivery, k = 0.05 s, v = 3 m/s", "pdr", three + r, [("QLFR in the paper (MATLAB, no MAC)", P.FIG8_PDR["qlfr"], ":")])
    style = {0.01: ":", 0.05: "-", 0.1: "--", 1: ":", 3: "-", 5: "--"}
    for fig, metric, paper in (("fig10", "delay_s", P.FIG10_DELAY_K), ("fig11", "pdr", P.FIG11_PDR_K), ("fig12", "energy_J", None)):
        lines = [(f"{p.split(' (')[0]}, k = {k} s", sel(k=k), p, style[k]) for p in (Q, O) for k in (0.01, 0.05, 0.1)]
        pl = [(f"QLFR in the paper, k = {k} s", paper[k], style[k]) for k in (0.01, 0.05, 0.1)] if paper else None
        if paper:
            lines += [(f"QLFR, collisions rare, k = {k} s", x, "rare", style[k]) for k in (0.01, 0.05, 0.1) for x in rare(k=k)]
        plot(fig, f"Fig. {fig[3:]}: {METRIC[metric][0].lower()} for k = 0.01, 0.05, 0.1 s; v = 3 m/s", metric, lines, pl)
    for fig, metric, paper in (("fig13", "pdr", P.FIG13_PDR_V), ("fig14", "delay_s", P.FIG14_DELAY_V), ("fig15", "energy_J", None)):
        lines = [(f"{p.split(' (')[0]}, v = {v} m/s", sel(v=v), p, style[v]) for p in (Q, O) for v in (1, 3, 5)]
        pl = [(f"QLFR in the paper, v = {v} m/s", paper[float(v)], style[v]) for v in (1, 3, 5)] if paper else None
        if paper:
            lines += [(f"QLFR, collisions rare, v = {v} m/s", x, "rare", style[v]) for v in (1, 3, 5) for x in rare(v=v)]
        plot(fig, f"Fig. {fig[3:]}: {METRIC[metric][0].lower()} for v = 1, 3, 5 m/s; k = 0.05 s", metric, lines, pl)
    plot("throughput", "Throughput (delivered packets x 63 bytes / 1000 s), k = 0.05 s, v = 3 m/s", "throughput_bps", three)
    plot("computer_time", "Computer time of one run (50 rounds = 1000 s of sea time), k = 0.05 s, v = 3 m/s", "wall_s", three)


def holm(p):
    p = np.asarray(p, float)
    o = np.argsort(p)
    adj = np.empty_like(p)
    run = 0
    for i, j in enumerate(o):
        run = max(run, (len(p) - i) * p[j])
        adj[j] = min(1, run)
    return adj


def paired(d, metric, a=O, b=Q):
    """Per node count: mean of a, mean of b, mean paired difference a - b, 95% CI, Holm-corrected p over the 9 node counts."""
    rows = []
    for n, g in d.groupby("nodes"):
        x = g[g.protocol == a].set_index("seed")[metric]
        y = g[g.protocol == b].set_index("seed")[metric]
        x, y = x.align(y, join="inner")
        diff = x - y
        p = stats.ttest_rel(x, y).pvalue if diff.std() > 0 else (1.0 if diff.mean() == 0 else 0.0)
        rows.append([n, x.mean(), y.mean(), diff.mean(), ci(diff), p, len(diff)])
    r = pd.DataFrame(rows, columns=["nodes", "a", "b", "diff", "ci", "p", "n"])
    r["p_holm"] = holm(r.p)
    return r


def fmt(metric, v):
    s = METRIC[metric][1]
    if metric == "pdr":
        return f"{100 * v:.1f}%"
    return f"{v * s:.2f}" if metric in ("delay_s", "throughput_bps") else f"{v * s:.1f}"


def tables():
    out = ["# The base paper's own tests, rerun in ns-3 (21 Dec 2026)", "",
           "The tests of Sec. VIII of the base paper (QLFR, Zhou, Cao and Xiang, IEEE Internet of Things Journal 8(10), 2021), "
           "with its own settings, run in ns-3.44 with QLFR, our LAQR-E v4 and DBR. Made by `paper_tests.py` (runs) and "
           "`report_paper_tests.py` (this file and the figures in `results/paper_tests/`). Each value is the mean of 10 seeds "
           "(370-379); ± is the 95% confidence interval. In the figures, the grey curves are the paper's own QLFR values, read by eye "
           "from its figures (simulated in MATLAB without a MAC), drawn only for delivery and delay, the two metrics in the same "
           "units; next to them, where run, is our QLFR with collisions made rare (last section), which matches them.", "",
           "QLFR's PDR threshold P_th is the paper's 0.95 (Sec. IV-D). The first run of these tests used 0.90 by mistake; QLFR was "
           "rerun with 0.95 on the same seeds (ns3_paper_tests_qlfr_pth095.csv) and those rows are used here. "
           f"Of the 450 QLFR runs, {int((D095.sort_values(['nodes', 'k_s', 'speed_mps', 'seed']).pdr.values == D090[D090.protocol == Q].sort_values(['nodes', 'k_s', 'speed_mps', 'seed']).pdr.values).sum())} "
           "give exactly the same delivery with either threshold: with collisions, QLFR's delivery stays below both, so its list "
           "grows to the longest allowed either way.", "",
           f"Runs: {len(D)} ({D.protocol.value_counts().to_dict()}), seeds {D.seed.min()}-{D.seed.max()}, "
           f"computer time {D.wall_s.sum() / 3600:.2f} h in total.", "",
           "## Settings", "", "| Setting | Value | From |", "|---|---|---|"]
    sys.path.insert(0, str(HERE))
    import paper_tests as T  # noqa: E402
    for key, (v, src) in T.FIXED.items():
        out.append(f"| {key} | {v} | {'the paper (Table II, Sec. VIII-A)' if src == 'paper' else 'ours, not given in the paper'} |")
    out += ["| nodes | 100, 150, ..., 500 | the paper |", "| k_s (holding-time step) | 0.01, 0.05, 0.1 | the paper |",
            "| speed_mps | 1, 3, 5 | the paper |", "",
            "Not rerun: Fig. 9 (QLFR against QELAR), because QELAR is not in our ns-3 program; EEDBR and DVOR of Figs. 6-8 for the "
            "same reason. Each run's full command is in the column `command` of the CSV file.", ""]
    tests = [("Figs. 6-8 (k = 0.05 s, v = 3 m/s)", sel())]
    tests += [(f"Figs. 10-12, k = {k} s (v = 3 m/s)", sel(k=k)) for k in (0.01, 0.1)]
    tests += [(f"Figs. 13-15, v = {v} m/s (k = 0.05 s)", sel(v=v)) for v in (1, 5)]
    out += ["## Ours against QLFR, every setting of the paper's tests", "",
            "Higher / lower: node counts (of 9) where the paired difference over 10 seeds is significant after Holm correction.", "",
            "| Test | Delivery higher / lower | Mean delivery change | Delay shorter / longer | Mean delay change (s) | "
            "Throughput change (bit/s) | Energy ratio | Lifetime ratio |", "|---|---|---|---|---|---|---|---|"]
    for name, d in tests:
        a, b, t = paired(d, "pdr"), paired(d, "delay_s"), paired(d, "throughput_bps")
        e, li = paired(d, "energy_J"), paired(d, "lifetime_s")
        sig = lambda r, s: int(((r.p_holm < 0.05) & (np.sign(r["diff"]) == s)).sum())  # noqa: E731
        out.append(f"| {name} | **{sig(a, 1)} / {sig(a, -1)}** | {100 * a['diff'].mean():+.1f} points | {sig(b, -1)} / {sig(b, 1)} | "
                   f"{b['diff'].mean():+.2f} | {t['diff'].mean():+.1f} | {(e.a / e.b).min():.2f}-{(e.a / e.b).max():.2f}x | "
                   f"{(li.a / li.b).min():.2f}-{(li.a / li.b).max():.2f}x |")
    out += [""]
    for name, d in tests[:1]:
        for metric in ("pdr", "throughput_bps", "delay_s", "lifetime_s", "energy_J", "wall_s"):
            out += [f"### {METRIC[metric][0]}, {name}", "", "| Nodes | QLFR (base paper) | LAQR-E v4 (ours) | DBR | Ours - QLFR | Holm p |",
                    "|---|---|---|---|---|---|"]
            r = paired(d, metric).set_index("nodes")
            mb, _, _ = curve(d, B, metric)
            for n in r.index:
                x = r.loc[n]
                dd = f"{100 * x['diff']:+.1f} ± {100 * x.ci:.1f} points" if metric == "pdr" else f"{x['diff'] * METRIC[metric][1]:+.2f} ± {x.ci * METRIC[metric][1]:.2f}"
                out.append(f"| {n} | {fmt(metric, x.b)} | {fmt(metric, x.a)} | {mb[n] if metric != 'pdr' else 100 * mb[n]:.2f}"
                           f"{'%' if metric == 'pdr' else ''} | {dd} | {'< 0.001' if x.p_holm < 0.001 else f'{x.p_holm:.3f}'} |")
            out.append("")
    for name, d in tests[1:]:
        out += [f"### {name}", "", "| Nodes | Delivery QLFR | Delivery ours | Delay QLFR (s) | Delay ours (s) | Throughput QLFR | "
                "Throughput ours | Energy QLFR (kJ) | Energy ours (kJ) |", "|---|---|---|---|---|---|---|---|---|"]
        g = d.groupby(["nodes", "protocol"])[["pdr", "delay_s", "throughput_bps", "energy_J"]].mean()
        for n in sorted(d.nodes.unique()):
            q, o = g.loc[(n, Q)], g.loc[(n, O)]
            out.append(f"| {n} | {100 * q.pdr:.1f}% | {100 * o.pdr:.1f}% | {q.delay_s:.2f} | {o.delay_s:.2f} | {q.throughput_bps:.1f} | "
                       f"{o.throughput_bps:.1f} | {q.energy_J / 1000:.1f} | {o.energy_J / 1000:.1f} |")
        out.append("")
    if DS is not None:
        out += short_airtime()
    out += ["Figures: `results/paper_tests/`.", ""]
    (HERE / "results/ns3_summary_paper_tests.md").write_text("\n".join(out))
    print("wrote results/ns3_summary_paper_tests.md and", len(list(OUT.glob("*.png"))), "figures")


def short_airtime():
    """The paper's tests with collisions made rare: is our QLFR the paper's QLFR?"""
    d = DS
    out = ["## Collisions made rare: our QLFR against the paper's own figures", "",
           "Same program, settings and seeds, with `--rateBps=2000000 --bwHz=2000000 --txPowerDb=143`: each packet is 100 times "
           "shorter on air (0.25 ms instead of 25 ms), and the band 100 times wider, which adds 20 dB of noise "
           "(ns-3 integrates the noise over the band), offset by 20 dB more power. The signal-to-noise ratio, and so every link's "
           "quality, stay the same; only overlaps between packets become 100 times rarer. This is the closest ns-3 comes to the "
           "paper's MATLAB model, which has no MAC.", "",
           f"Runs: {len(d)} ({d.protocol.value_counts().to_dict()}).", ""]
    paper = {(0.05, 3): (P.FIG8_PDR["qlfr"], P.FIG6_DELAY["qlfr"]), (0.01, 3): (P.FIG11_PDR_K[0.01], P.FIG10_DELAY_K[0.01]),
             (0.1, 3): (P.FIG11_PDR_K[0.1], P.FIG10_DELAY_K[0.1]), (0.05, 1): (P.FIG13_PDR_V[1], P.FIG14_DELAY_V[1]),
             (0.05, 5): (P.FIG13_PDR_V[5], P.FIG14_DELAY_V[5])}
    nodes = sorted(D.nodes.unique())
    for (k, v), (ppdr, pdel) in paper.items():
        x = d[(d.k_s == k) & (d.speed_mps == v)]
        if not len(x):
            continue
        g = x.groupby(["protocol", "nodes"])[["pdr", "delay_s"]].mean()
        w = D[(D.k_s == k) & (D.speed_mps == v)].groupby(["protocol", "nodes"])[["pdr", "delay_s"]].mean()
        out += [f"### k = {k} s, v = {v} m/s", "",
                "| Nodes | QLFR, paper | QLFR, collisions rare | QLFR, 20 kbit/s modem | Ours, collisions rare | DBR, collisions rare "
                "| Delay QLFR, paper (s) | Delay QLFR, collisions rare (s) | Delay ours, collisions rare (s) |",
                "|---|---|---|---|---|---|---|---|---|"]
        for i, n in enumerate(nodes):
            cell = lambda p, m, f: f(g.loc[(p, n), m]) if (p, n) in g.index else "-"  # noqa: E731
            out.append(f"| {n} | {100 * ppdr[i]:.1f}% | {cell(Q, 'pdr', lambda z: f'{100 * z:.1f}%')} | {100 * w.loc[(Q, n), 'pdr']:.1f}% "
                       f"| {cell(O, 'pdr', lambda z: f'{100 * z:.1f}%')} | {cell(B, 'pdr', lambda z: f'{100 * z:.1f}%')} | {pdel[i]:.3f} "
                       f"| {cell(Q, 'delay_s', lambda z: f'{z:.3f}')} | {cell(O, 'delay_s', lambda z: f'{z:.3f}')} |")
        full = lambda p_: all((p_, n) in g.index for n in nodes) and len(x[x.protocol == p_]) == 10 * len(nodes)  # noqa: E731
        if full(Q):
            qp = np.array([g.loc[(Q, n), "pdr"] for n in nodes]) - np.array(ppdr)
            qd = np.array([g.loc[(Q, n), "delay_s"] for n in nodes]) - np.array(pdel)
            out += ["", f"QLFR, collisions rare, minus the paper: delivery {100 * qp.min():+.1f} to {100 * qp.max():+.1f} points "
                        f"(mean {100 * qp.mean():+.1f}); delay {qd.min():+.3f} to {qd.max():+.3f} s (mean {qd.mean():+.3f})."]
        if (k, v) == (0.05, 3) and full(B):
            bp = np.array([g.loc[(B, n), "pdr"] for n in nodes]) - np.array(P.FIG8_PDR["dbr"])
            bd = np.array([g.loc[(B, n), "delay_s"] for n in nodes]) - np.array(P.FIG6_DELAY["dbr"])
            out += ["", "DBR, the paper's own baseline, collisions rare, minus the paper's DBR (Figs. 8 and 6): delivery "
                        f"{100 * bp.min():+.1f} to {100 * bp.max():+.1f} points (mean {100 * bp.mean():+.1f}); delay "
                        f"{bd.min():+.3f} to {bd.max():+.3f} s (mean {bd.mean():+.3f}). Paper's DBR delivery: "
                        + ", ".join(f"{100 * z:.1f}%" for z in P.FIG8_PDR["dbr"]) + "; delay: "
                        + ", ".join(f"{z:.2f}" for z in P.FIG6_DELAY["dbr"]) + " s."]
        if full(O) and full(Q):
            a = paired(x, "pdr")
            sig = lambda r, s_: int(((r.p_holm < 0.05) & (np.sign(r["diff"]) == s_)).sum())  # noqa: E731
            b = paired(x, "delay_s")
            out += ["", f"Ours against QLFR, collisions rare: delivery higher / lower at {sig(a, 1)} / {sig(a, -1)} of 9 node counts "
                        f"(Holm), mean {100 * a['diff'].mean():+.1f} points; delay {b['diff'].mean():+.2f} s on average."]
        out.append("")
    return out


if __name__ == "__main__":
    main_figures()
    tables()
