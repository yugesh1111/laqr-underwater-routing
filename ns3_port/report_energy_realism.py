"""Realistic modem energy and payload (run_energy_realism.sh), against the paper's power model (ablation rows).
Standard library only. Usage: python3 report_energy_realism.py  (writes results/ns3_summary_energy_realism.md)

For each profile, LAQR-E (and LAQR-E + suppression) against QLFR, QLFR+R and QLFR-SR: paired by seed, per seed averaged over
each scenario's densities, mean over the 8 scenarios, with the number of scenarios where the difference is significant
(delivery: Holm within the profile; ratios: 95% CI excludes 1).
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

rows = []
ref = {"c0_qlfr": "qlfr", "qlfr_r": "qlfr_r", "l_lists": "qlfr_h2r", "c6_jitter": "laqr_e", "c7_suppress": "laqr_e_s"}
for r in csv.DictReader(open(R / "ns3_ablation_final.csv")):
    if r["pdr"] and r["variant"] in ref:
        r = dict(r, profile="p_paper", variant=ref[r["variant"]])
        rows.append(r)
for r in csv.DictReader(open(R / "ns3_energy_realism.csv")):
    if r["pdr"]:
        rows.append(r)
PROFILES = [("p_paper", "QLFR's model (2 W / 0.5 W / idle 0), 63-byte total"), ("p_payload", "QLFR's model, 64-byte payload + header"),
            ("p_awake", "S2CM-HS awake (3.5 W / 0.8 W / idle 0.8 W), 64-byte payload"),
            ("p_standby", "S2CM-HS stand-by between packets (3.5 W / 0.8 W / idle 0.5 mW), 64-byte payload")]
NAMES = {"qlfr": "QLFR", "qlfr_r": "QLFR+R", "qlfr_h2r": "QLFR-SR", "laqr_e": "LAQR-E", "laqr_e_s": "LAQR-E + suppression"}
K = ["pdr", "energy_used", "jpp", "lifetime", "lifeP50"]


def per_seed(pr, pred, v):
    acc = {}
    for r in rows:
        if r["profile"] == pr and r["variant"] == v and pred(r):
            pdr = float(r["pdr"])
            acc.setdefault(r["seed"], []).append(dict(pdr=pdr, energy_used=float(r["energy_used"]),
                                                      jpp=float(r["energy_used"]) / (int(r["sources"]) * 50 * max(pdr, 1e-3)),
                                                      lifetime=float(r["lifetime"]), lifeP50=float(r["lifeP50"])))
    return {s: {k: st.mean(d[k] for d in xs) for k in K} for s, xs in acc.items()}


def ci(x):
    return st.mean(x), (2.262 * st.stdev(x) / math.sqrt(len(x)) if len(x) > 1 else float("nan"))


out = ["# Realistic modem energy and payload: does the ranking hold?", "",
       f"K = 9, seeds 0–9, 8 scenarios, {PLAT}. Power: EvoLogics S2CM-HS product information (Dec 2016). Ratios are LAQR-E / baseline.", ""]
for pr, title in PROFILES:
    items = []
    for lab, pred in res.SCEN:
        for a in ("laqr_e", "laqr_e_s"):
            for b in ("qlfr", "qlfr_r", "qlfr_h2r"):
                A, B = per_seed(pr, pred, a), per_seed(pr, pred, b)
                k = sorted(set(A) & set(B))
                if len(k) < 5:
                    continue
                dp = [100 * (A[s]["pdr"] - B[s]["pdr"]) for s in k]
                c = dict(a=a, b=b, lab=lab, dp=ci(dp), p=res.p_two_sided(dp))
                for m in ("jpp", "lifetime", "lifeP50"):
                    c[m] = ci([A[s][m] / B[s][m] for s in k])
                items.append(c)
    if not items:
        continue
    res.holm(items)
    out += [f"## {title}", "", "| LAQR variant | Against | Δ delivery (points) | higher / lower | J per delivered packet | lower / higher | First-node lifetime | Half-node lifetime |",
            "|---|---|---|---|---|---|---|---|"]
    for a in ("laqr_e", "laqr_e_s"):
        for b in ("qlfr", "qlfr_r", "qlfr_h2r"):
            g = [c for c in items if c["a"] == a and c["b"] == b]
            if not g:
                continue
            hi = sum(c["p_holm"] < 0.05 and c["dp"][0] > 0 for c in g)
            lo = sum(c["p_holm"] < 0.05 and c["dp"][0] < 0 for c in g)
            jl = sum(c["jpp"][0] + c["jpp"][1] < 1 for c in g)
            jh = sum(c["jpp"][0] - c["jpp"][1] > 1 for c in g)
            m = lambda k: st.mean(c[k][0] for c in g)
            out.append(f"| {NAMES[a]} | {NAMES[b]} | {m('dp'):+.1f} | {hi} / {lo} | {m('jpp'):.2f}× | {jl} / {jh} | {m('lifetime'):.2f}× | {m('lifeP50'):.2f}× |")
    out.append("")
(R / "ns3_summary_energy_realism.md").write_text("\n".join(out) + "\n")
print("\n".join(out))
