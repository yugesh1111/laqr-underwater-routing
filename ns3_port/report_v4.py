"""LAQR-E v4: final tests, realistic deployments, harder conditions and the removal of single parts (docs/36). v4 was chosen on
development seeds 101-110 and frozen on 20 Dec 2026 before any run on seeds 340-359; the comparisons below were fixed then too.

Data (all written by batch.py with --strictRetx=1 --sharedWorld=1):
  results/ns3_eval_v4.csv       the 16 main cases, seeds 350-359, and LQ-T2OR + 1 retry at 1 and 2 sources
  results/ns3_v4_real.csv       10 deployments x 300 and 100 nodes, 5 sources, seeds 340-349
  results/ns3_v4_shortlist.csv  lists of 2, 3, 4 and 6 candidates, seeds 350-359
  results/ns3_v4_payload.csv    32 bytes of sensor data in every packet, lists of 2, 3, 4 and 8, seeds 350-359
  results/ns3_v4_ablation.csv   v4 without one part, 5 general cases and 4 realistic deployments, seeds 350-359
  results/ns3_v3_cw.csv, ns3_v4_cw.csv        the main cases with carrier sensing (UanMacCw) instead of ALOHA, seeds 330-339
  results/ns3_v3_trace.csv, ns3_v4_trace.csv  fading replayed from recordings at 7 sea sites, seeds 330-339
  results/ns3_v3_scale.csv, ns3_v4_scale.csv  1,000 nodes in a 750 m cube with 11 buoys; 300 nodes with 1, 3, 10 buoys, seeds 330-339
  results/ns3_v4_buoys.csv      1 to 3 buoys, 7 cases, seeds 360-369. This test was added after v4 had stood out with 1 buoy on
                                seeds 330-339; its own seeds had never been used
The ns3_v3_* files hold the older versions and QLFR, the ns3_v4_* files v4 on the same seeds.
Differences are paired by seed. A case counts as higher or lower only if its paired t-test survives Holm's correction over the
cases of that comparison. "Mean" is the average over cases for each seed, with a 95% t interval over the seeds.

Usage: python3 ns3_port/report_v4.py [--partial]   -> results/ns3_summary_v4.md
"""
import numpy as np
import pandas as pd

import report_v2design as rep

DEPLOY = {
    "fixed": "all nodes fixed", "moored": "relays on cables, 0.3 m/s current", "moored_auv1": "cables, 3 source vehicles at 1 m/s",
    "moored_auv2": "cables, 3 source vehicles at 2 m/s", "moored_auv3": "cables, 3 source vehicles at 3 m/s",
    "moored_strong": "cables tilt up to 30 degrees in a 1 m/s current, 3 source vehicles at 2 m/s",
    "moored_auvrelay": "cables, 3 relay vehicles at 2 m/s", "floating": "relays float in a 0.3 m/s current",
    "floating_auv2": "floating relays, 3 source vehicles at 2 m/s", "walk": "every sensor wanders at 3 m/s (the base paper's model)",
}
MAIN = ("laqr_v4", "laqr_v3", "qlfr_v2", "laqr_full_long", "qlfr")
PAIRS = [("laqr_v4", "qlfr"), ("laqr_v4", "qlfr_v2"), ("laqr_v4", "laqr_v3"), ("laqr_v3", "qlfr_v2"), ("qlfr_v2", "qlfr")]


def load(*files):
    parts = [d for d in (rep.load(f, n) for f, n in files) if d is not None and len(d)]
    if not parts:
        return None
    d = pd.concat(parts, ignore_index=True)
    kind = files[0][0]
    if "_cw" in kind:
        d["name"] = rep.case_names(d.assign(experiment=d.experiment.str.removeprefix("cw_")))
    elif "_trace" in kind:
        d["name"] = d.experiment.str.removeprefix("trace_") + ", " + d.sources.astype(str) + " sources"
    elif "_scale" in kind:
        buoys = d.extra.str.extract(r"nSinks=(\d+)", expand=False)
        d["name"] = d.nodes.astype(str) + " nodes, " + buoys + np.where(buoys == "1", " buoy, ", " buoys, ") + np.where(d.fadingK < 0, "no fading", "K = 9")
    elif "_buoys" in kind:
        b = d.extra.str.extract(r"nSinks=(\d+)", expand=False)
        d["name"] = (d.nodes.astype(str) + " nodes, " + b + np.where(b == "1", " buoy", " buoys") + np.where(d.fadingK < 0, ", no fading", "")
                     + np.where(d.scenario == "moored_auv2", ", cables, 3 source vehicles", ""))
    elif "_payload" in kind:
        d["name"] = d.nodes.astype(str) + " nodes, list of " + d.extra.str.extract(r"listMax=(\d+)", expand=False)
    elif "_real" in kind:
        d["name"] = d.nodes.astype(str) + " nodes: " + d.scenario.map(DEPLOY)
    elif "_ablation" in kind:
        d["name"] = np.where(d.experiment == "real", d.nodes.astype(str) + " nodes: " + d.scenario.map(DEPLOY).fillna(""), rep.case_names(d))
    if "name" in d:
        assert d["name"].notna().all() and (d["name"] != "").all(), f"{kind}: unknown case"
    return d


def present(d, variants):
    return [v for v in variants if v in set(d.variant)]


def vehicles(d, out):
    m = d[d.pdrMobile.notna()]
    out += ["### Packets of the vehicles and of the fixed floor sensors", "",
            "| Deployment | Protocol | Delivery, vehicles | Delivery, floor sensors | Delay, vehicles (s) | Delay, floor sensors (s) |", "|---|---|---|---|---|---|"]
    g = m.groupby(["name", "variant"], sort=False)[["pdrMobile", "pdrAnchored", "delayMobile", "delayAnchored"]].mean()
    for c in dict.fromkeys(m["name"]):
        for v in present(m, ("laqr_v4", "qlfr_v2", "qlfr")):
            x = g.loc[(c, v)]
            out.append(f"| {c} | {rep.LABEL[v]} | {100 * x.pdrMobile:.1f}% | {100 * x.pdrAnchored:.1f}% | {x.delayMobile:.2f} | {x.delayAnchored:.2f} |")
    out.append("")


def main():
    out = ["# LAQR-E v4: final tests, realistic deployments, harder conditions, single parts (20 Dec 2026)", "", *__doc__.split("\n")[:20], ""]
    d = load(("ns3_eval_v4.csv", 1320))
    if d is not None:
        out += ["## 1. Main cases on unused seeds (350-359)", ""]
        rep.summary(d, PAIRS, out)
        rep.means(d, present(d, MAIN), out)
        for b in ("qlfr", "qlfr_v2", "laqr_v3"):
            rep.detail(d, "laqr_v4", b, out)
        light = d[(d.experiment == "load") & (d.sources < 5)]
        out += ["### 1 and 2 sources against LQ-T2OR + 1 retry", ""]
        rep.summary(light, [("laqr_v4", "lqt2or_r")], out)
        rep.detail(light, "laqr_v4", "lqt2or_r", out)
    d = load(("ns3_v4_real.csv", 1400))
    if d is not None:
        out += ["## 2. Node types as in real deployments (seeds 340-349)", ""]
        rep.summary(d, [*PAIRS, ("laqr_v4", "laqr_full_long"), ("laqr_v4", "qlfr_r"), ("laqr_v4", "lqt2or_r")], out)
        rep.means(d, present(d, (*MAIN, "qlfr_r", "lqt2or_r")), out)
        rep.detail(d, "laqr_v4", "qlfr", out)
        rep.detail(d, "laqr_v4", "qlfr_v2", out)
        vehicles(d, out)
    d = load(("ns3_v4_shortlist.csv", 480))
    if d is not None:
        out += ["## 3. Short candidate lists (10 sources, K = 9, seeds 350-359)", ""]
        rep.summary(d, [("laqr_v4", "qlfr_v2"), ("laqr_v4", "laqr_v3"), ("laqr_v4", "v4_beacons_only"), ("laqr_v4", "v4_no_age_model"),
                        ("laqr_v4", "v4_links_in_q")], out)
        rep.means(d, present(d, ("laqr_v4", "laqr_v3", "qlfr_v2", "v4_beacons_only", "v4_no_age_model", "v4_links_in_q")), out)
        rep.detail(d, "laqr_v4", "qlfr_v2", out)
    d = load(("ns3_v4_payload.csv", 240))
    if d is not None:
        out += ["### 32 bytes of sensor data in every packet: does a short list pay?", ""]
        rep.summary(d, [("laqr_v4", "qlfr_v2"), ("laqr_v4", "depth_only")], out)
        rep.means(d, present(d, ("laqr_v4", "depth_only", "qlfr_v2")), out)
        g = d.groupby(["name", "variant"], sort=False)[["energy_used", "e_del"]].mean()
        out += ["| Case | Protocol | Energy (kJ) | Energy per delivered packet (J) |", "|---|---|---|---|"]
        out += [f"| {c} | {rep.LABEL[v]} | {x.energy_used / 1000:.2f} | {x.e_del:.1f} |" for (c, v), x in g.iterrows()] + [""]
    d = load(("ns3_v4_ablation.csv", 1620))
    if d is not None:
        parts = [v for v in rep.LABEL if v in set(d.variant) and v != "laqr_v4"]
        out += ["## 4. v4 without one part (seeds 350-359)", "", "Each row is the version without the part, compared with the complete v4.", ""]
        for title, x in (("All 9 cases", d), ("The 5 general cases", d[d.experiment == "ablation"]), ("The 4 realistic deployments", d[d.experiment == "real"])):
            out += [f"### {title}", ""]
            rep.summary(x, [(v, "laqr_v4") for v in parts], out)
        rep.means(d, ["laqr_v4", *parts], out)
    for title, kind, n3, n4 in (("5. Second MAC: carrier sensing", "cw", 1280, 320), ("6. Fading recorded at sea", "trace", 840, 210),
                                ("7. 1,000 nodes, and 1 to 10 buoys", "scale", 320, 80)):
        d = load((f"ns3_v3_{kind}.csv", n3), (f"ns3_v4_{kind}.csv", n4))
        if d is not None:
            out += [f"## {title} (seeds 330-339)", ""]
            rep.summary(d, [*PAIRS, ("laqr_v4", "laqr_full_long")], out)
            rep.means(d, present(d, MAIN), out)
            rep.detail(d, "laqr_v4", "qlfr_v2", out)
    d = load(("ns3_v4_buoys.csv", 630))
    if d is not None:
        parts = [v for v in rep.LABEL if v in set(d.variant) and (v.startswith("v4_") or v == "depth_only")]
        out += ["## 8. Few buoys: where the Q-learning pays (seeds 360-369)", ""]
        rep.summary(d, [("laqr_v4", v) for v in ("qlfr", "qlfr_v2", "laqr_v3", *parts)], out)
        rep.means(d, ["laqr_v4", *parts, "laqr_v3", "qlfr_v2", "qlfr"], out)
        rep.detail(d, "laqr_v4", "v4_fixed_rule", out)
        rep.detail(d, "laqr_v4", "qlfr_v2", out)
    # QLFR's PDR threshold P_th: the paper sets 0.95 (Sec. IV-D); every QLFR run above used 0.90 by mistake (22 Dec 2026).
    rep.LABEL["qlfr95"] = "QLFR (published, P_th 0.95)"
    sets = [("Main cases (seeds 350-359)", (("ns3_eval_v4.csv", 1320), ("ns3_qlfr95_main.csv", 320))),
            ("Carrier sensing (seeds 330-339)", (("ns3_v3_cw.csv", 1280), ("ns3_v4_cw.csv", 320), ("ns3_qlfr95_cw.csv", 320))),
            ("Fading recorded at sea (seeds 330-339)", (("ns3_v3_trace.csv", 840), ("ns3_v4_trace.csv", 210), ("ns3_qlfr95_trace.csv", 210))),
            ("1,000 nodes, and 1 to 10 buoys (seeds 330-339)", (("ns3_v3_scale.csv", 320), ("ns3_v4_scale.csv", 80), ("ns3_qlfr95_scale.csv", 80))),
            ("1 to 3 buoys (seeds 360-369)", (("ns3_v4_buoys.csv", 630), ("ns3_qlfr95_buoys.csv", 70)))]
    first = True
    for title, files in sets:
        d = load(*files)
        if d is None or "qlfr95" not in set(d.variant):
            continue
        if first:
            out += ["## 9. QLFR with the paper's own P_th = 0.95", "",
                    "QLFR shortens its candidate list when the delivery ratio is above a threshold P_th and lengthens it below. The paper "
                    "sets P_th = 0.95 (Sec. IV-D); every QLFR run in sections 1-8 used 0.90, taken by mistake from our earlier "
                    "reproduction. QLFR was rerun with 0.95 on the same seeds and cases (files ns3_qlfr95_*.csv, variant qlfr95). "
                    "Nothing else changed.", ""]
            first = False
        out += [f"### {title}", ""]
        rep.summary(d, [("laqr_v4", "qlfr95"), ("qlfr_v2", "qlfr95"), ("qlfr95", "qlfr"), ("laqr_v4", "qlfr")], out)
        rep.means(d, present(d, ("laqr_v4", "qlfr_v2", "qlfr95", "qlfr")), out)
    if rep.PARTIAL:
        print("\n".join(out))
        return
    (rep.R / "ns3_summary_v4.md").write_text("\n".join(out) + "\n")
    print("wrote results/ns3_summary_v4.md")


if __name__ == "__main__":
    main()
