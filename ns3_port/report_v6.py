"""LAQR-E v6: the summary tables that the slides, the guide and the paper use (docs/39, docs/41). v6 was chosen on development seeds
101-120 and frozen on 24 Dec 2026 before any run on seeds 410 and above.

Data (written by batch.py and paper_tests.py):
  results/ns3_v6_main.csv       32 main cases, seeds 440-449 (440-469 with 100 nodes)
  results/ns3_v6_cw.csv         the same cases with carrier sensing (UanMacCw) instead of ALOHA, seeds 440-444
  results/ns3_v6_trace.csv      fading replayed from recordings at 7 sea sites, seeds 440-444
  results/ns3_v6_scale.csv      1,000 nodes in a 750 m cube with 11 buoys; 300 nodes with 1, 3 or 10 buoys, seeds 440-444
  results/ns3_v6_buoys.csv      1 to 3 buoys, seeds 440-449; the case with 3 vehicles is left out here (it is in docs/39, section 8)
  results/ns3_v6_shortlist.csv  lists of 2, 3, 4 and 6 candidates, seeds 440-449 (440-469 with 100 nodes)
  results/ns3_v6_harsh.csv      failing nodes and buoys, empty regions, rough sea, wrong gauges and clocks, seeds 470-479 (470-499 with 150 nodes)
  results/ns3_v6_heavy.csv      10 to 50 sources, seeds 470-479 (470-499 with 100 nodes)
  results/ns3_v6_ablation.csv   v6 without one part, seeds 480-489 (480-509 with 100 nodes)
  results/ns3_v6_share.csv      v6 when the buoys do not tell each other about deliveries, cases and seeds of the ablation (docs/41, section 6)
  results/ns3_v6_qlfr_retries.csv, results/paper_tests/v6_loud/retries.csv, retries_rare.csv   QLFR with up to 3 plain retries (docs/41, section 5)
  results/ns3_v6_qlfr99_retries.csv, retries99.csv, qlfr99_rare.csv   the same and QLFR without retries, delivery target P_th = 0.99 (docs/41, section 5b)
  results/paper_tests/v6_loud/  the base paper's own tests, seeds 510-519 (510-539 with 100 and 150 nodes); buoy notices 12 dB louder than the sensors
Differences are paired by seed. A case counts as higher or lower only if its paired t-test survives Holm's correction over the
cases of that comparison. "Mean" is the average over cases for each seed, with a 95% t interval over the seeds that every case has.

Usage: python3 ns3_port/report_v6.py [--partial]   -> results/ns3_summary_v6.md
"""
import sys

import numpy as np
import pandas as pd

import report_v2design as rep
from holm import holm, paired_p, t95

O, QL, QP, V4, QR, QR9, QL9 = "laqr_v6", "qlfr95", "qlfr_v6", "laqr_v4", "qlfr_retry3", "qlfr99_retry3", "qlfr99"
rep.LABEL = {O: "LAQR-E v6", QL: "QLFR", QP: "QLFR + the same parts", V4: "LAQR-E v4", QR: "QLFR + 3 retries", QR9: "QLFR + 3 retries, target 99%", QL9: "QLFR, target 99%", "laqr_v5": "LAQR-E v5", "lqt2or": "LQ-T2OR", "lqt2or_v6": "LQ-T2OR + the same parts",
             "v6_no_retry": "no retries", "v6_no_open": "no open retries, no thin-area rule", "v6_no_notice": "no delivery notices",
             "v6_no_step_limit": "no one-retry limit for nodes that step in", "v6_fixed_rule": "no Q-learning: depth and link quality", "v6_no_thin": "no thin-area rule", "v6_own_sinks": "buoys without a radio link between them",
             "v6_no_gone_ids": "delivered packets not named in data", "v6_no_answer": "no delivered answers", "v6_no_buoy_repeat": "buoys do not repeat a notice for late copies",
             "v6_short_waits": "shorter waits before a retry", "v6_discount": "discount 0.8", "v6_with_gate": "gate of v5 added", "v6_data_links": "links learned from data added"}
HARSH = {"fail_nodes20": "20% of the nodes fail", "fail_nodes40": "40% of the nodes fail", "fail_buoys3": "3 of 5 buoys fail", "hole100": "empty region, radius 100 m",
         "hole150": "empty region, radius 150 m", "shadow6": "rough sea, 6 dB", "shadow10": "rough sea, 10 dB", "depth2": "depth error 2 m", "depth10": "depth error 10 m",
         "clock2": "beacon times off by 2 s", "clock10": "beacon times off by 10 s"}
KV = ((.05, 3), (.01, 3), (.1, 3), (.05, 1), (.05, 5))
NODES = range(100, 501, 50)
PAPER = {"QLFR (base paper)": QL, "LAQR-E v4 (ours)": V4, "LAQR-E v6 (ours)": O, "QLFR + recovery parts of v6": QP, "DBR": "dbr", "LAQR-E v6 without Q-learning": "v6_fixed_rule",
         "QLFR + 3 retries": QR}


def load(kind, want):
    d = rep.load(f"ns3_v6_{kind}.csv", want)
    if kind == "buoys":
        d = d[d.scenario != "moored_auv2"].copy()
    if kind == "harsh":
        d = d[d.experiment == "harsh"].copy()
    b = d.extra.str.extract(r"nSinks=(\d+)", expand=False)
    fade = np.where(d.fadingK < 0, "no fading", "K = 9")
    if kind in ("main", "cw"):
        d["name"] = rep.case_names(d.assign(experiment=d.experiment.str.removeprefix("cw_")))
        dens = d.experiment.str.endswith("density")
        d.loc[dens, "name"] = d.nodes.astype(str) + " nodes, " + np.where(d.scenario == "sync", "simultaneous, ", "spread, ") + fade
    elif kind == "trace":
        d["name"] = d.experiment.str.removeprefix("trace_") + ", " + d.sources.astype(str) + " sources"
    elif kind == "scale":
        d["name"] = d.nodes.astype(str) + " nodes, " + b + np.where(b == "1", " buoy, ", " buoys, ") + fade
    elif kind == "buoys":
        d["name"] = d.nodes.astype(str) + " nodes, " + b + np.where(b == "1", " buoy", " buoys") + np.where(d.fadingK < 0, ", no fading", "")
    elif kind == "shortlist":
        d["name"] = d.nodes.astype(str) + " nodes, list of " + d.extra.str.extract(r"listMax=(\d+)", expand=False)
    elif kind == "harsh":
        d["name"] = d.nodes.astype(str) + " nodes: " + d.scenario.map(HARSH)
    elif kind == "heavy":
        d["name"] = d.nodes.astype(str) + " nodes, " + d.sources.astype(str) + " sources, " + fade
    elif kind == "ablation":
        d["name"] = d.nodes.astype(str) + " nodes, " + d.sources.astype(str) + " sources" + np.where(b == "1", ", 1 buoy", "")
    assert d["name"].notna().all() and (d["name"] != "").all(), f"{kind}: unknown case"
    return d


def paper(name):
    """One row per run of the base paper's tests, with the column names of the other files."""
    d = pd.read_csv(rep.R / "paper_tests" / "v6_loud" / f"{name}.csv")
    assert not d.duplicated(["protocol", "nodes", "k_s", "speed_mps", "seed"]).any()
    return d.assign(variant=d.protocol.map(PAPER), e_del=d.energy_J / d.delivered.clip(lower=1))


def paper_pairs(d, a, b):
    """{(k, v): one row per node count}, means and paired differences a - b; Holm over the 9 node counts of a setting."""
    out = {}
    g = d.set_index(["k_s", "speed_mps", "nodes", "variant", "seed"]).sort_index()
    for k, v in KV:
        rows = []
        for n in NODES:
            try:
                x, y = g.loc[(k, v, n, a)].align(g.loc[(k, v, n, b)], join="inner", axis=0)
            except KeyError:
                continue
            dp, dd = 100 * (x.pdr - y.pdr), x.delay_s - y.delay_s
            rows.append(dict(nodes=n, n=len(x), a=100 * x.pdr.mean(), b=100 * y.pdr.mean(), dp=dp.mean(), ci=t95(len(x)) * dp.std(ddof=1) / len(x) ** .5, p=paired_p(dp),
                             da=x.delay_s.mean(), db=y.delay_s.mean(), dd=dd.mean(), pd=paired_p(dd), thr=(x.throughput_bps - y.throughput_bps).mean(),
                             e=x.energy_J.mean() / y.energy_J.mean(), life=x.lifetime_s.mean() / y.lifetime_s.mean(), ed=x.e_del.mean() / y.e_del.mean(),
                             tx=x.tx_per_packet.mean() / y.tx_per_packet.mean(), ea=x.energy_J.mean(), eb=y.energy_J.mean(), la=x.lifetime_s.mean(), lb=y.lifetime_s.mean()))
        if rows:
            t = pd.DataFrame(rows)
            t["hp"], t["hd"] = holm(t.p), holm(t.pd)
            out[k, v] = t
    return out


def paper_table(d, a, b, out):
    P = paper_pairs(d, a, b)
    out += [f"### {rep.LABEL[a]} vs {rep.LABEL.get(b, 'DBR')}", "",
            "| Setting | Node counts | Delivery higher / lower (Holm) | Delivery change (points) | Delay shorter / longer (Holm) | Delay change (s) | Delay ratio | Energy ratio "
            "| Lifetime ratio | Energy per delivered packet | Data transmissions per packet |", "|---" * 11 + "|"]
    for (k, v), t in P.items():
        r = lambda c: f"{t[c].min():.2f}-{t[c].max():.2f}× (mean {t[c].mean():.2f})"  # noqa: E731
        dr = t.da / t.db
        out.append(f"| k = {k:g} s, v = {v:g} m/s | {len(t)} | **{rep.count(t, 'dp', 'hp', 1)} / {rep.count(t, 'dp', 'hp', -1)}** | {t.dp.mean():+.2f} ({t.dp.min():+.1f} to {t.dp.max():+.1f}) "
                   f"| {rep.count(t, 'dd', 'hd', -1)} / {rep.count(t, 'dd', 'hd', 1)} | {t.dd.mean():+.2f} ({t.dd.min():+.2f} to {t.dd.max():+.2f}) | {dr.min():.2f}-{dr.max():.2f}× (mean {dr.mean():.2f}) "
                   f"| {r('e')} | {r('life')} | {r('ed')} | {r('tx')} |")
    out.append("")


def main_with_retries():
    """The 32 main cases of v6 and QLFR, and QLFR with plain retries on the same seeds."""
    r = pd.concat([rep.load("ns3_v6_qlfr_retries.csv", 400), rep.load("ns3_v6_qlfr99_retries.csv", 400)], ignore_index=True)
    r["name"] = r.nodes.astype(str)      # renamed below with the other rows
    d = load("main", 2560)
    key = ["experiment", "scenario", "nodes", "sources", "speed", "jitter", "fadingK"]
    names = d.drop_duplicates(key).set_index(key)["name"]
    r["name"] = names.loc[list(map(tuple, r[key].values))].values
    return pd.concat([d[d.variant.isin([O, QL])], r], ignore_index=True)


def main():
    out = ["# LAQR-E v6: summary tables (25 Dec 2026)", "", *__doc__.split("\n")[:22], ""]
    pairs = [(O, QL), (O, QP), (O, V4), (QP, QL)]
    for title, kind, want, extra in (("1. Main cases", "main", 2560, [(O, "v6_fixed_rule"), (O, "lqt2or_v6"), ("lqt2or_v6", "lqt2or"), (O, "lqt2or")]),
                                     ("2. Carrier sensing", "cw", 640, []), ("3. Fading recorded at sea", "trace", 420, []),
                                     ("4. 1,000 nodes, and 1 to 10 buoys", "scale", 160, []), ("5. 1 to 3 buoys", "buoys", 490, [(O, "v6_fixed_rule"), (O, "lqt2or_v6")]),
                                     ("6. Short candidate lists", "shortlist", 560, []), ("7. Failures and errors", "harsh", 2380, [(O, "lqt2or_v6")]),
                                     ("8. Heavy traffic", "heavy", 640, [(O, "laqr_v5"), (O, "v6_fixed_rule")])):
        d = load(kind, want)
        out += [f"## {title}", ""]
        rep.summary(d, pairs + extra, out)
        rep.means(d, [v for v in rep.LABEL if v in set(d.variant)], out)
    d = load("ablation", 1400)
    if not rep.PARTIAL:  # added check (docs/41, section 6): the same cases and seeds
        x = rep.load("ns3_v6_share.csv", 100)
        b = x.extra.str.extract(r"nSinks=(\d+)", expand=False)
        x["name"] = x.nodes.astype(str) + " nodes, " + x.sources.astype(str) + " sources" + np.where(b == "1", ", 1 buoy", "")
        d = pd.concat([d, x], ignore_index=True)
    out += ["## 9. v6 without one part", "", "Each row is the version without the part, compared with the complete v6.", ""]
    parts = [v for v in rep.LABEL if v in set(d.variant) and v != O]
    for title, x in (("All 6 cases", d), ("5 buoys, 5 and 10 sources", d[(d.sources <= 10) & ~d["name"].str.contains("1 buoy")]), ("1 buoy", d[d["name"].str.contains("1 buoy")]),
                     ("500 nodes, 20 sources", d[d.sources == 20]), ("100 nodes", d[d.nodes == 100])):
        out += [f"### {title}", ""]
        rep.summary(x, [(v, O) for v in parts], out)
    for title, name in (("10. The base paper's own tests", "loud"), ("11. The base paper's own tests, collisions made rare", "loud_rare")):
        if rep.PARTIAL and not (rep.R / "paper_tests" / "v6_loud" / f"{name}.csv").exists():
            continue
        d = paper(name)
        out += [f"## {title}", ""]
        for b in (QL, QP, V4, "dbr", "v6_fixed_rule"):
            paper_table(d, O, b, out)
    if not rep.PARTIAL:
        out += ["## 12. Added baseline: QLFR with up to 3 plain retries (docs/41, section 5)", "", "### Main cases, plain retries", ""]
        rep.summary(main_with_retries(), [(O, QR), (QR, QL), (O, QR9), (QR9, QR)], out)
        for title, a, b in (("Base paper's setting", "loud", "retries"), ("Base paper's setting, collisions made rare", "loud_rare", "retries_rare")):
            d = pd.concat([paper(a), paper(b)], ignore_index=True)
            out += [f"### {title}", ""]
            paper_table(d, O, QR, out)
            paper_table(d, QR, QL, out)
        out += ["## 13. QLFR with the delivery target 99% instead of 95% (docs/41, section 5b)", ""]
        for title, a, b, old, new in (("Base paper's setting, QLFR + 3 retries", "loud", "retries", "retries99", QR9), ("Base paper's setting, collisions made rare, no retries", "loud_rare", None, "qlfr99_rare", QL9)):
            d = pd.concat([paper(a)] + ([paper(b)] if b else []) + [paper(old).assign(variant=new)], ignore_index=True)
            out += [f"### {title}", ""]
            paper_table(d, O, new, out)
            paper_table(d, new, QR if b else QL, out)
    if rep.PARTIAL:
        print("\n".join(out))
        return
    (rep.R / "ns3_summary_v6.md").write_text("\n".join(out) + "\n")
    print("wrote results/ns3_summary_v6.md")


if __name__ == "__main__":
    main()
