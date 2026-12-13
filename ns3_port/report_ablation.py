"""Ablation of LAQR-E's parts at K = 9 (run_ablation_final.sh). Standard library only.

Usage: python3 report_ablation.py   (reads results/ns3_ablation_final.csv, writes results/ns3_summary_ablation.md)

Per seed, metrics are averaged over each scenario's densities (as in report_er.py); differences and ratios are paired
by seed; mean +/- 95% CI (t, 9 d.o.f.). Delivery verdicts: two-sided paired t-test, Holm-corrected within each table.
"""
import csv
import os
import math
import statistics as st
from pathlib import Path
import importlib.util
import sys

HERE = Path(__file__).resolve().parent
R = Path(os.environ.get("LAQR_RESULTS", HERE / "results"))  # LAQR_RESULTS=results/macos reads the earlier macOS runs
PLAT = "macOS" if "macos" in R.parts else "Linux"
spec = importlib.util.spec_from_file_location("res", HERE / "report_eval_suppress.py")
res = importlib.util.module_from_spec(spec)
sys.argv = [sys.argv[0], str(R / "ns3_eval_suppress.csv")]
spec.loader.exec_module(res)

rows = [r for r in csv.DictReader(open(R / "ns3_ablation_final.csv")) if r["pdr"]]
SCEN = res.SCEN
M = ["pdr", "energy_used", "jpp", "lifetime", "lifeP50", "delayP50", "delayP99", "energyJain"]
NAMES = {"c0_qlfr": "QLFR as published", "c1_lists": "+ per-hop lists (beacon estimates)", "c2_est": "+ rank-attributed estimator",
         "c3_sparse": "+ beacons every 2nd round", "c4_age": "+ link-survival model", "c5_retry": "+ one retry (fixed timeout)",
         "c6_jitter": "+ random retry delay (= LAQR-E)", "c7_suppress": "+ spurious-retry suppression",
         "l_est": "LAQR-E without the estimator", "l_lists": "LAQR-E without per-hop lists (= QLFR-SR)",
         "l_beacons": "LAQR-E without sparse beacons", "l_retry": "LAQR-E without the retry", "l_age": "LAQR-E without the survival model",
         "qlfr_r": "QLFR + retry + random delay (QLFR+R)"}


def per_seed(pred, v):
    acc = {}
    for r in rows:
        if r["variant"] == v and pred(r):
            pdr = float(r["pdr"])
            x = dict(pdr=pdr, energy_used=float(r["energy_used"]), jpp=float(r["energy_used"]) / (int(r["sources"]) * 50 * max(pdr, 1e-3)),
                     lifetime=float(r["lifetime"]), lifeP50=float(r["lifeP50"] or "nan"), delayP50=float(r["delayP50"] or "nan"),
                     delayP99=float(r["delayP99"] or "nan"), energyJain=float(r["energyJain"] or "nan"))
            acc.setdefault(r["seed"], []).append(x)
    return {s: {k: st.mean(d[k] for d in xs) for k in M} for s, xs in acc.items()}


def ci(x):
    return st.mean(x), (2.262 * st.stdev(x) / math.sqrt(len(x)) if len(x) > 1 else float("nan"))


def cmp(pred, a, b):
    A, B = per_seed(pred, a), per_seed(pred, b)
    k = sorted(set(A) & set(B))
    if len(k) < 5:
        return None
    dp = [100 * (A[s]["pdr"] - B[s]["pdr"]) for s in k]
    out = dict(dp=ci(dp), p=res.p_two_sided(dp), n=len(k))
    for m in ["energy_used", "jpp", "lifetime", "lifeP50", "delayP99"]:
        out[m] = ci([A[s][m] / B[s][m] for s in k])
    return out


def family(pairs):
    items = []
    for lab, pred in SCEN:
        for a, b in pairs:
            c = cmp(pred, a, b)
            if c:
                c.update(lab=lab, a=a, b=b)
                items.append(c)
    res.holm(items)
    return items


def fmt(c, k, pts=False):
    m, h = c[k]
    return f"{m:+.1f} ± {h:.1f}" if pts else f"{m:.2f} ± {h:.2f}"


def summarise(items, pairs, title, out):
    out += [f"## {title}", "", f"Holm correction over {len(items)} delivery comparisons. Per step: mean over the 8 scenarios, and the number of scenarios where the difference is significant.", "",
            "| Step | Δ delivery (points), mean | higher / lower (Holm) | Energy ratio, mean | Energy lower / higher | J per delivered packet | First-node lifetime | Half-node lifetime | Delay p99 |",
            "|---|---|---|---|---|---|---|---|---|"]
    for a, b in pairs:
        g = [c for c in items if c["a"] == a and c["b"] == b]
        if not g:
            continue
        hi = sum(c["p_holm"] < 0.05 and c["dp"][0] > 0 for c in g)
        lo = sum(c["p_holm"] < 0.05 and c["dp"][0] < 0 for c in g)
        el = sum(c["energy_used"][0] + c["energy_used"][1] < 1 for c in g)
        eh = sum(c["energy_used"][0] - c["energy_used"][1] > 1 for c in g)
        mean = lambda k, i=0: st.mean(c[k][i] for c in g)
        out.append(f"| {NAMES[a]} vs {NAMES[b]} | {mean('dp'):+.1f} | {hi} / {lo} | {mean('energy_used'):.2f}× | {el} / {eh} | "
                   f"{mean('jpp'):.2f}× | {mean('lifetime'):.2f}× | {mean('lifeP50'):.2f}× | {mean('delayP99'):.2f}× |")
    out += ["", "Per scenario (Δ delivery in points, paired 95% CI; energy ratio):", "", "| Step | " + " | ".join(l for l, _ in SCEN) + " |", "|---|" + "---|" * len(SCEN)]
    for a, b in pairs:
        cells = []
        for lab, _ in SCEN:
            c = next((x for x in items if x["a"] == a and x["b"] == b and x["lab"] == lab), None)
            if c:
                star = "**" if c["p_holm"] < 0.05 else ""
                cells.append(f"{star}{c['dp'][0]:+.1f}{star} ({c['energy_used'][0]:.2f}×)")
            else:
                cells.append("–")
        out.append(f"| {NAMES[a]} | " + " | ".join(cells) + " |")
    out.append("")


def main():
    out = ["# Ablation of LAQR-E at the measured fading level (Rician K = 9)", "",
           f"Evaluation seeds 0–9, 8 scenarios, ALOHA, {PLAT} build (all variants on one platform). Ratios are the later step / the earlier "
           "(cumulative) or the variant / full LAQR-E (leave-one-out). Bold Δ = significant after Holm.", ""]
    out += ["## Absolute means (all 8 scenarios pooled)", "", "| Variant | PDR | Energy (J) | J per packet | First-node life (s) | Half-node life (s) | Delay p50 (s) | Delay p99 (s) | Energy fairness (Jain) |", "|---|---|---|---|---|---|---|---|---|"]
    for v in NAMES:
        allp = []
        for lab, pred in SCEN:
            allp += list(per_seed(pred, v).values())
        if allp:
            g = lambda k: st.mean(x[k] for x in allp)
            out.append(f"| {NAMES[v]} | {g('pdr'):.3f} | {g('energy_used'):.0f} | {g('jpp'):.1f} | {g('lifetime'):.0f} | {g('lifeP50'):.0f} | {g('delayP50'):.2f} | {g('delayP99'):.2f} | {g('energyJain'):.3f} |")
    out.append("")
    cum = [("c1_lists", "c0_qlfr"), ("c2_est", "c1_lists"), ("c3_sparse", "c2_est"), ("c4_age", "c3_sparse"),
           ("c5_retry", "c4_age"), ("c6_jitter", "c5_retry"), ("c7_suppress", "c6_jitter"), ("c2_est", "c0_qlfr"), ("c6_jitter", "c0_qlfr")]
    loo = [("l_est", "c6_jitter"), ("l_lists", "c6_jitter"), ("l_beacons", "c6_jitter"), ("l_retry", "c6_jitter"), ("l_age", "c6_jitter"),
           ("qlfr_r", "c6_jitter")]
    summarise(family(cum), cum, "A. Cumulative: what each part adds", out)
    summarise(family(loo), loo, "B. Leave one out: what LAQR-E loses without each part", out)
    (R / "ns3_summary_ablation.md").write_text("\n".join(out) + "\n")
    print("\n".join(out[:40]))


if __name__ == "__main__":
    main()
