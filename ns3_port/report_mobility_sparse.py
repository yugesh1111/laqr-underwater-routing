"""Ocean-current mobility (run_mobility.sh) and sparse networks, holes and heavy failures (run_sparse.sh).
Standard library only. Usage: python3 report_mobility_sparse.py
Writes results/ns3_summary_mobility.md and results/ns3_summary_sparse.md.

Each configuration ("event" column): mean delivery, J per delivered packet and first-node lifetime per protocol, and
LAQR-E (and LAQR-E + suppression) minus each baseline, paired by seed, mean +/- 95% CI (t); a * marks a CI that
excludes 0 (delivery) or 1 (ratios). Failure events: loss = event minus no event over rounds 25-49, paired by seed.
"""
import csv
import os
import math
import statistics as st
from pathlib import Path

R = Path(os.environ.get("LAQR_RESULTS", Path(__file__).resolve().parent / "results"))  # LAQR_RESULTS=results/macos reads the earlier macOS runs
PLAT = "macOS" if "macos" in R.parts else "Linux"
NAMES = {"qlfr": "QLFR", "qlfr_r": "QLFR+R", "qlfr_h2r": "QLFR-SR", "qlar": "QLAR", "laqr_e": "LAQR-E", "laqr_e_s": "LAQR-E + supp."}
TT = {9: 2.262, 19: 2.093}


def load(name):
    p = R / name
    return [r for r in csv.DictReader(open(p)) if r["pdr"]] if p.exists() else []


def by(rows):
    d = {}
    for r in rows:
        pdr = float(r["pdr"])
        d.setdefault((r["event"], r["variant"]), {})[r["seed"]] = dict(
            pdr=pdr, jpp=float(r["energy_used"]) / (5 * 50 * max(pdr, 1e-3)), life=float(r["lifetime"]),
            curve=[float(x) if x not in ("nan", "") else float("nan") for x in r["curve"].split(";")] if r.get("curve") else [])
    return d


def ci(x):
    if len(x) < 2:
        return float("nan"), float("nan")
    return st.mean(x), TT.get(len(x) - 1, 2.0) * st.stdev(x) / math.sqrt(len(x))


def fmt(m, h, ref=0.0, pct=False):
    star = "*" if abs(m - ref) > h else ""
    return f"{m:+.1f} ± {h:.1f}{star}" if not pct else f"{m:.2f}× ± {h:.2f}{star}"


def nanmean(xs):
    xs = [x for x in xs if not math.isnan(x)]
    return st.mean(xs) if xs else float("nan")


def config_tables(d, events, title):
    out = [f"## {title}", "", "| Configuration | " + " | ".join(NAMES.values()) + " |", "|---|" + "---|" * len(NAMES)]
    for e in events:
        cells = []
        for v in NAMES:
            x = d.get((e, v), {})
            cells.append(f"{st.mean(s['pdr'] for s in x.values()):.3f}" if x else "—")
        out.append(f"| {e} | " + " | ".join(cells) + " |")
    out += ["", "Delivery (points), J per delivered packet and first-node lifetime, LAQR-E variant minus / over baseline:", "",
            "| Configuration | LAQR variant | vs | Δ delivery | J / packet | First-node life |", "|---|---|---|---|---|---|"]
    for e in events:
        for a in ("laqr_e", "laqr_e_s"):
            for b in ("qlfr", "qlfr_h2r", "qlar"):
                A, B = d.get((e, a), {}), d.get((e, b), {})
                k = sorted(set(A) & set(B))
                if len(k) < 2:
                    continue
                dp = ci([100 * (A[s]["pdr"] - B[s]["pdr"]) for s in k])
                jr = ci([A[s]["jpp"] / B[s]["jpp"] for s in k])
                lr = ci([A[s]["life"] / B[s]["life"] for s in k])
                out.append(f"| {e} | {NAMES[a]} | {NAMES[b]} | {fmt(*dp)} | {fmt(*jr, ref=1, pct=True)} | {fmt(*lr, ref=1, pct=True)} |")
    return out + [""]


mob = by(load("ns3_mobility.csv"))
if mob:
    ev = sorted({e for e, _ in mob})
    out = ["# Ocean-current mobility", "",
           "5 sources, ALOHA, Rician K = 9, 50 rounds of 20 s, seeds 0–9. rw = random walk, gm = Gauss-Markov (0.85), "
           "mcm = meandering current (Caruso et al. 2008); n = nodes, v = speed (m/s). * = 95% CI excludes no difference.", ""]
    out += config_tables(mob, ev, "Mean delivery and paired comparisons")
    (R / "ns3_summary_mobility.md").write_text("\n".join(out) + "\n")
    print("\n".join(out))

sp = by(load("ns3_sparse.csv"))
if sp:
    dens = [f"d{n}_h{h}" for n in (60, 100, 150) for h in (0, 200)]
    out = ["# Sparse networks, routing holes and heavy failures", "",
           "5 sources, 3 m/s, ALOHA, Rician K = 9, 50 rounds of 20 s. d<N>_h<R>: N nodes, node-free sphere of radius R m "
           "at the centre (seeds 0–9). s_*: 100 nodes, failures at round 25 (seeds 0–19). * = 95% CI excludes no difference.", ""]
    out += config_tables(sp, [e for e in dens if any((e, v) in sp for v in NAMES)], "Density and holes")
    out += ["## Cost of the hole (delivery with the hole minus without, points, paired by seed)", "",
            "| Nodes | " + " | ".join(NAMES.values()) + " |", "|---|" + "---|" * len(NAMES)]
    for n in (60, 100, 150):
        cells = []
        for v in NAMES:
            A, B = sp.get((f"d{n}_h200", v), {}), sp.get((f"d{n}_h0", v), {})
            k = sorted(set(A) & set(B))
            cells.append(fmt(*ci([100 * (A[s]["pdr"] - B[s]["pdr"]) for s in k])) if len(k) > 1 else "—")
        out.append(f"| {n} | " + " | ".join(cells) + " |")
    out += [""]
    out += config_tables(sp, ["s_none", "s_kill30", "s_kill50", "s_sinks3"], "Heavy failures, 100 nodes (whole run)")
    out += ["## Heavy failures: delivery in rounds 25–49, and loss against no event (points, paired by seed)", "",
            "| Event | " + " | ".join(NAMES.values()) + " |", "|---|" + "---|" * len(NAMES)]
    for e in ("s_kill30", "s_kill50", "s_sinks3"):
        cells = []
        for v in NAMES:
            A, B = sp.get((e, v), {}), sp.get(("s_none", v), {})
            k = sorted(set(A) & set(B))
            if len(k) < 2:
                cells.append("—")
                continue
            after = st.mean(nanmean(A[s]["curve"][25:50]) for s in k)
            m, h = ci([100 * (nanmean(A[s]["curve"][25:50]) - nanmean(B[s]["curve"][25:50])) for s in k])
            cells.append(f"{after:.3f} ({fmt(m, h)})")
        out.append(f"| {e} | " + " | ".join(cells) + " |")
    out += ["", "## Heavy failures: LAQR-E variant minus baseline, rounds 25–49 (points)", "",
            "| Event | LAQR variant | vs QLFR | vs QLFR-SR | vs QLAR |", "|---|---|---|---|---|"]
    for e in ("s_kill30", "s_kill50", "s_sinks3"):
        for a in ("laqr_e", "laqr_e_s"):
            cells = []
            for b in ("qlfr", "qlfr_h2r", "qlar"):
                A, B = sp.get((e, a), {}), sp.get((e, b), {})
                k = sorted(set(A) & set(B))
                cells.append(fmt(*ci([100 * (nanmean(A[s]["curve"][25:50]) - nanmean(B[s]["curve"][25:50])) for s in k])) if len(k) > 1 else "—")
            out.append(f"| {e} | {NAMES[a]} | " + " | ".join(cells) + " |")
    (R / "ns3_summary_sparse.md").write_text("\n".join(out) + "\n")
    print("\n".join(out))
