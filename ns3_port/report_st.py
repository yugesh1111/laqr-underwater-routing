"""Duplicate filters for holding-time anypath: held-out evaluation reports.

Usage: python3 report_st.py [st|pm]
  st (default): audibility gating with retry release. Reads results/ns3_eval_st.csv (run_eval_st.sh:
      laqr_st, laqr_st2, laqr_r3s, q97_sr, q97_r3s, q97_st); writes results/ns3_summary_st.md and
      results/ns3_st_frontier.png.
  pm: progress memory. Also reads results/ns3_eval_pm.csv (SET=pm: laqr_pm3, q97_pm3, laqr_pm2); writes
      results/ns3_summary_pm.md and results/ns3_pm_frontier.png.
Both reuse the unchanged earlier rows for the same seeds and scenarios:
  - eval (no fading): laqr_e, qlfr_sr, qlar from ns3_eval_v2.csv; qlfr (as published) from ns3_eval_er.csv;
  - kmeas9_eval (Rician K = 9, the lowest fading measured at sea): ns3_eval_measured.csv.
QLFR-SR is stored as qlfr_h2r (beacons every second round, one retry) in those files.

Statistics as in the rest of the paper: per seed, a scenario's metrics are averaged over its densities;
differences and ratios are taken per seed; mean and 95% CI (t, 9 d.o.f.). Delivery verdicts are
Holm-corrected within each (seed set, comparison) family of 8 scenarios.

Frontier test: for every scenario, each protocol family (LAQR, QLFR) gives a set of (energy, delivery)
operating points. The LAQR frontier "covers" a QLFR point if linear interpolation between LAQR points
gives at least the QLFR point's delivery at its energy (and vice versa). Points outside the other
family's energy range are reported as not comparable rather than extrapolated.
"""

import sys
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd
from scipy import stats

import report_er as r

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402  (backend must be set first)

R = Path(__file__).resolve().parent / "results"
ROUNDS = 50
SETS = [("kmeas9_eval", "Measured fading (Rician K = 9), seeds 0–9"), ("eval", "No fading, seeds 0–9")]
NAMES = {
    "laqr_st": "LAQR-ST (gating + 3 retries)",
    "laqr_st2": "LAQR-ST2 (gating + 2 retries)",
    "laqr_r3s": "LAQR + 3 retries, no gating",
    "laqr_e": "LAQR-E (1 retry)",
    "q97_st": "QLFR-97 + gating + 3 retries",
    "q97_r3s": "QLFR-97 + 3 retries, no gating",
    "q97_sr": "QLFR-97-SR (1 retry)",
    "qlfr_sr": "QLFR-SR (1 retry)",
    "qlfr": "QLFR as published",
    "qlar": "QLAR (2025)",
    "laqr_pm3": "LAQR + 3 retries + progress memory",
    "laqr_pm2": "LAQR + 2 retries + progress memory",
    "q97_pm3": "QLFR-97 + 3 retries + progress memory",
    "lqt2or": "LQ-T2OR (2026)",
    "lqt2or_r": "LQ-T2OR + 1 retry",
    "lqarp": "LQARP (2026)",
    "lqarp_r": "LQARP + 1 retry",
}
METRICS = ["pdr", "delay", "energy_used", "lifetime", "jpp", "fwdpp"]
# Per report: protocol families (for the frontier), (ours, baseline) pairs with paired CIs, outputs.
REPORTS = {
    "st": dict(
        laqr=["laqr_st2", "laqr_st", "laqr_e", "laqr_r3s"],
        qlfr=["qlfr", "qlfr_sr", "q97_sr", "q97_st", "q97_r3s"],
        # the last two isolate gating within each family
        pairs=[("laqr_st", "laqr_e"), ("laqr_st", "qlfr_sr"), ("laqr_st", "q97_sr"), ("laqr_st", "q97_r3s"),
               ("laqr_st", "q97_st"), ("laqr_st", "qlfr"), ("laqr_st", "qlar"), ("laqr_st", "laqr_r3s"),
               ("q97_st", "q97_r3s")],
        filled=("laqr_st", "laqr_st2", "q97_st"),
        bars=["q97_r3s", "q97_st", "laqr_r3s", "laqr_st", "laqr_st2"],
        title="Space-time anypath (audibility gating with retry release)",
        md="ns3_summary_st.md",
        png="ns3_st_frontier.png",
    ),
    "pm": dict(
        laqr=["laqr_st2", "laqr_st", "laqr_e", "laqr_pm2", "laqr_pm3", "laqr_r3s"],
        qlfr=["qlfr", "qlfr_sr", "q97_sr", "q97_st", "q97_pm3", "q97_r3s"],
        # the first two isolate progress memory within each family (same retries, same suppression)
        pairs=[("laqr_pm3", "laqr_r3s"), ("q97_pm3", "q97_r3s"), ("laqr_pm3", "laqr_e"), ("laqr_pm3", "q97_sr"),
               ("laqr_pm3", "q97_pm3"), ("laqr_pm3", "qlfr"), ("laqr_pm3", "qlar"), ("laqr_pm2", "laqr_e"),
               ("laqr_pm2", "q97_sr"), ("laqr_pm2", "laqr_st")],
        filled=("laqr_pm3", "laqr_pm2", "q97_pm3", "laqr_st", "laqr_st2", "q97_st"),
        bars=["q97_r3s", "q97_pm3", "q97_st", "laqr_r3s", "laqr_pm3", "laqr_pm2", "laqr_st"],
        title="Progress memory (and audibility gating)",
        md="ns3_summary_pm.md",
        png="ns3_pm_frontier.png",
        files=["ns3_eval_pm.csv"],
    ),
    "y2026": dict(
        laqr=["laqr_e", "laqr_st", "laqr_pm2", "laqr_pm3"],
        qlfr=["qlfr", "qlfr_sr", "lqt2or", "lqt2or_r", "lqarp", "lqarp_r"],
        fam_labels=("LAQR family", "Baselines (QLFR, 2026 protocols)"),
        # our recommended configuration and plain LAQR-E against both 2026 protocols, with and without a retry
        pairs=[("laqr_pm2", "lqt2or_r"), ("laqr_pm2", "lqt2or"), ("laqr_pm2", "lqarp_r"), ("laqr_pm2", "lqarp"),
               ("laqr_e", "lqt2or_r"), ("laqr_e", "lqt2or"), ("laqr_e", "lqarp_r"), ("laqr_e", "lqarp")],
        filled=("laqr_pm2", "laqr_pm3", "laqr_st"),
        bars=["lqt2or_r", "lqarp_r", "laqr_pm3", "laqr_pm2", "laqr_st"],
        title="2026 baselines (LQ-T2OR, LQARP)",
        md="ns3_summary_2026.md",
        png="ns3_2026_frontier.png",
        files=["ns3_eval_pm.csv", "ns3_eval_2026_heldout.csv"],
    ),
}
CFG = REPORTS["st"]
LAQR, QLFR = CFG["laqr"], CFG["qlfr"]
ORDER = LAQR + QLFR + ["qlar"]
PAIRS = CFG["pairs"]


def load(with_pm=False, extra=()):
    """Held-out rows of ns3_eval_st.csv plus any extra 24-column result files (with_pm adds ns3_eval_pm.csv)."""
    st = pd.read_csv(R / "ns3_eval_st.csv")
    st = st[st.columns[:24]]
    files = list(extra) + (["ns3_eval_pm.csv"] if with_pm and "ns3_eval_pm.csv" not in extra else [])
    for f in files:
        if (R / f).exists():
            x = pd.read_csv(R / f)
            st = pd.concat([st, x[x.columns[:24]]], ignore_index=True)
    v2 = pd.read_csv(R / "ns3_eval_v2.csv")
    er = pd.read_csv(R / "ns3_eval_er.csv")
    me = pd.read_csv(R / "ns3_eval_measured.csv")
    parts = [
        st,
        v2[(v2.seedset == "eval") & v2.variant.isin(["laqr_e", "qlfr_h2r", "qlar"])],
        er[(er.seedset == "eval") & (er.variant == "qlfr")],
        me[(me.seedset == "kmeas9_eval") & me.variant.isin(["laqr_e", "qlfr_h2r", "qlfr", "qlar"])],
    ]
    d = pd.concat(parts, ignore_index=True).dropna(subset=["pdr"])
    d["variant"] = d.variant.replace({"qlfr_h2r": "qlfr_sr"})
    d["jpp"] = d.energy_used / (d.sources * ROUNDS * d.pdr.clip(lower=1e-3))
    # distinct forwarders per generated packet (only the new runs record it)
    d["fwdpp"] = d.fwdNodes / d.gen if "fwdNodes" in d else np.nan
    return d


def per_seed(g, v):
    return g[g.variant == v].groupby("seed")[METRICS].mean()


def holm(p):
    """Holm step-down adjusted p-values."""
    p = np.asarray(p, float)
    order = np.argsort(p)
    m = len(p)
    adj = np.empty(m)
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (m - rank) * p[i]))
        adj[i] = running
    return adj


def interp_cover(front, e, pdr):
    """Delivery of the interpolated frontier `front` (list of (energy, pdr)) at energy e, minus pdr.
    None if e is outside the frontier's energy range."""
    pts = sorted(front)
    es = [x for x, _ in pts]
    if e < es[0] or e > es[-1]:
        return None
    # upper envelope: best delivery reachable at or below this energy, interpolated between points
    best = max(np.interp(e, es, [y for _, y in pts]), max(y for x, y in pts if x <= e))
    return best - pdr


def absolute_table(dd):
    out = ["| Scenario | " + " | ".join(NAMES[v] for v in ORDER) + " |", "|---|" + "---|" * len(ORDER)]
    for lab, g in r.scenarios(dd):
        cells = []
        for v in ORDER:
            q = g[g.variant == v]
            cells.append(f"{q.pdr.mean():.3f} / {q.energy_used.mean():.0f}" if len(q) else "–")
        out.append(f"| {lab} | " + " | ".join(cells) + " |")
    return out


def pooled_table(dd):
    out = [
        "| Protocol | PDR | Energy (J) | J / delivered packet | First-node lifetime (s) | Forwarders / packet | Delay (s) |",
        "|---|---|---|---|---|---|---|",
    ]
    for v in ORDER:
        q = dd[dd.variant == v]
        if not len(q):
            continue
        f = f"{q.fwdpp.mean():.1f}" if q.fwdpp.notna().any() else "–"
        out.append(
            f"| {NAMES[v]} | {q.pdr.mean():.3f} | {q.energy_used.mean():.0f} | {q.jpp.mean():.2f} | "
            f"{q.lifetime.mean():.0f} | {f} | {q.delay.mean():.2f} |"
        )
    return out


def paired_tables(dd):
    out = []
    for o, b in PAIRS:
        rows, ps = [], []
        for lab, g in r.scenarios(dd):
            e, q = per_seed(g, o), per_seed(g, b)
            k = e.index.intersection(q.index)
            if len(k) < 5:
                continue
            dp = e.pdr[k] - q.pdr[k]
            er_, jr = e.energy_used[k] / q.energy_used[k], e.jpp[k] / q.jpp[k]
            lr, dl = e.lifetime[k] / q.lifetime[k], e.delay[k] - q.delay[k]
            p = stats.ttest_1samp(dp, 0.0).pvalue if dp.std() > 0 else 1.0
            rows.append((lab, dp, er_, jr, lr, dl))
            ps.append(p)
        if not rows:
            continue
        adj = holm(ps)
        out += [
            f"### {NAMES[o]} vs {NAMES[b]}",
            "",
            "| Scenario | ΔPDR (points) | Holm p | Energy ratio | J/pkt ratio | Lifetime ratio | Δdelay (s) | Verdict |",
            "|---|---|---|---|---|---|---|---|",
        ]
        for (lab, dp, er_, jr, lr, dl), pa in zip(rows, adj, strict=True):
            v = r.verdict(dp, er_, jr)
            if pa >= 0.05 and ("PDR" in v and "same PDR" not in v):
                v += " (not significant after Holm)"
            out.append(
                f"| {lab} | {100 * dp.mean():+.1f} ± {100 * r.ci95(dp):.1f} | {pa:.3f} | "
                f"{er_.mean():.2f} ± {r.ci95(er_):.2f} | {jr.mean():.2f} | {lr.mean():.2f} ± {r.ci95(lr):.2f} | "
                f"{dl.mean():+.2f} | {v} |"
            )
        out.append("")
    return out


def frontier_table(dd):
    out = [
        "| Scenario | QLFR points covered by the LAQR frontier | LAQR points covered by the QLFR frontier | "
        "Largest LAQR margin at equal energy (points) |",
        "|---|---|---|---|",
    ]
    for lab, g in r.scenarios(dd):
        pts = {v: (g[g.variant == v].energy_used.mean(), g[g.variant == v].pdr.mean()) for v in ORDER}
        lf = [pts[v] for v in LAQR if not np.isnan(pts[v][0])]
        qf = [pts[v] for v in QLFR if not np.isnan(pts[v][0])]
        cov_q = [interp_cover(lf, e, p) for e, p in qf]
        cov_l = [interp_cover(qf, e, p) for e, p in lf]
        nq = sum(c is not None and c >= 0 for c in cov_q)
        cq = sum(c is not None for c in cov_q)
        nl = sum(c is not None and c >= 0 for c in cov_l)
        cl = sum(c is not None for c in cov_l)
        margin = max([c for c in cov_q if c is not None], default=float("nan"))
        out.append(f"| {lab} | {nq} of {cq} comparable | {nl} of {cl} comparable | {100 * margin:+.1f} |")
    return out


def figure(d):
    """(a, b) delivery-energy operating points of both families per seed set; (c) distinct
    forwarders per packet at K = 9, the direct measure of forking."""
    fig = plt.figure(figsize=(15, 4))
    ax = [fig.add_subplot(1, 3, 1)]
    ax.append(fig.add_subplot(1, 3, 2, sharey=ax[0]))
    bx = fig.add_subplot(1, 3, 3)
    style = {v: ("#1f4e9e", "o") for v in LAQR} | {v: ("#888888", "s") for v in QLFR} | {"qlar": ("#2a9d8f", "x")}
    for a, (ss, title) in zip(ax, SETS, strict=True):
        dd = d[d.seedset == ss]
        fl = CFG.get("fam_labels", ("LAQR family", "QLFR family"))
        for fam, col, lab in [(LAQR, "#1f4e9e", fl[0]), (QLFR, "#888888", fl[1])]:
            pts = sorted(
                (dd[dd.variant == v].energy_used.mean(), dd[dd.variant == v].pdr.mean(), v)
                for v in fam
                if (dd.variant == v).any()
            )
            a.plot([p[0] for p in pts], [p[1] for p in pts], color=col, lw=1, alpha=0.5, label=lab)
            for e, p, v in pts:
                c, m = style[v]
                filled = v in CFG["filled"]
                a.plot(e, p, marker=m, color=c, ms=7, mfc=c if filled else "white", ls="")
                a.annotate(v, (e, p), fontsize=7, xytext=(4, -9), textcoords="offset points")
        q = dd[dd.variant == "qlar"]
        if len(q):
            a.plot(q.energy_used.mean(), q.pdr.mean(), "x", color="#2a9d8f", ms=8)
            a.annotate("qlar", (q.energy_used.mean(), q.pdr.mean()), fontsize=7, xytext=(4, 4), textcoords="offset points")
        a.set_title(title, fontsize=10)
        a.set_xlabel("Network energy (J), mean over all scenarios")
        a.grid(alpha=0.3)
    ax[0].set_ylabel("Delivery ratio")
    ax[0].plot([], [], "o", color="#1f4e9e", mfc="#1f4e9e", label="with a duplicate filter (filled)")
    ax[0].plot([], [], "o", color="#1f4e9e", mfc="white", label="without (open)")
    ax[0].legend(fontsize=7, loc="lower right")
    dd = d[d.seedset == SETS[0][0]]
    bars = [v for v in CFG["bars"] if dd[dd.variant == v].fwdpp.notna().any()]
    vals = [dd[dd.variant == v].fwdpp.mean() for v in bars]
    for i, (v, y) in enumerate(zip(bars, vals, strict=True)):
        # family colour; solid = with a duplicate filter, faded = without
        bx.bar(i, y, color="#888888" if v.startswith("q97") else "#1f4e9e", alpha=1.0 if v in CFG["filled"] else 0.45)
        bx.annotate(f"{y:.1f}", (i, y), ha="center", va="bottom", fontsize=8)
    bx.set_xticks(range(len(bars)))
    bx.set_xticklabels(bars, fontsize=8, rotation=20)
    bx.set_ylabel("Distinct forwarders per packet")
    bx.set_title(f"Forking, {SETS[0][1].split(',')[0]}", fontsize=10)
    bx.grid(alpha=0.3, axis="y")
    plt.tight_layout()
    plt.savefig(R / CFG["png"], dpi=150)


def main():
    global CFG, LAQR, QLFR, ORDER, PAIRS
    which = sys.argv[1] if len(sys.argv) > 1 else "st"
    CFG = REPORTS[which]
    LAQR, QLFR, PAIRS = CFG["laqr"], CFG["qlfr"], CFG["pairs"]
    ORDER = LAQR + QLFR + ["qlar"]
    d = load(extra=CFG.get("files", []))
    out = [
        f"# {CFG['title']}: held-out evaluation",
        "",
        "Gating = audibility-gated forwarding with retry release (`--gate=3 --gateRelease=1`), with retry "
        "suppression (`--retxSuppress=1`). Progress memory (`--progressMemory=1`): a candidate ignores a copy "
        "of a packet it has already heard from a node shallower than the copy's sender. QLFR-97 = QLFR with "
        "delivery target 0.97 and sparse beacons. Designs frozen on development seeds 101–103 "
        "(`ns3_gate_dev.csv`, `ns3_st_dev*.csv`, `ns3_pm_dev.csv`).",
        "Absolute table: PDR / network energy (J). Ratios are ours / baseline. Mean ± 95% CI over 10 seeds.",
        "",
    ]
    for ss, title in SETS:
        dd = d[d.seedset == ss]
        if dd.empty:
            continue
        out += [f"## {title}", "", "### All scenarios pooled", ""] + pooled_table(dd) + [""]
        out += ["### Per scenario", ""] + absolute_table(dd) + [""]
        out += ["### Frontier", ""] + frontier_table(dd) + [""]
        out += paired_tables(dd)
    (R / CFG["md"]).write_text("\n".join(out) + "\n")
    figure(d)
    print("wrote", R / CFG["md"], "and", R / CFG["png"])


if __name__ == "__main__":
    main()
