"""Frozen evaluation of spurious-retry suppression (docs/16). Standard library only.

Usage: python3 report_eval_suppress.py [results/ns3_eval_suppress.csv]   (writes results/ns3_summary_suppress.md)

Definitions follow report_er.py / report_v2.py: the 8 scenarios (density 100-500 spread-out / simultaneous,
averaged over densities per seed; 1/2/5/10 sources; 1 and 5 m/s), paired by seed, mean +/- 95% CI (t, 9 d.o.f.),
energy per delivered packet = energy / (sources x 50 x PDR). A delivery verdict uses a two-sided paired t-test,
Holm-corrected over every delivery comparison in its family; energy and lifetime verdicts use the paired ratio's
95% CI against one.
Families: (A) each protocol with vs without suppression; (B) LAQR-E (with and without suppression) against
QLFR+R and QLFR-SR, both with and without suppression.
"""
import csv
import math
import statistics as st
import sys
from pathlib import Path

path = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parent / "results/ns3_eval_suppress.csv")
rows = [r for r in csv.DictReader(open(path)) if r["pdr"]]
T = 2.262
NAMES = {"laqr_e": "LAQR-E", "laqr_e_s": "LAQR-E + suppression", "qlfr_r": "QLFR+R", "qlfr_r_s": "QLFR+R + suppression",
         "qlfr_h2r": "QLFR-SR", "qlfr_h2r_s": "QLFR-SR + suppression"}
SETS = [("eval", "No fading, evaluation seeds 0–9"), ("fresh", "No fading, fresh seeds 200–209"),
        ("k5_eval", "Rician K = 5, seeds 0–9")]
SCEN = [("Density, spread-out", lambda r: r["experiment"] == "density" and r["scenario"] == "desync"),
        ("Density, simultaneous", lambda r: r["experiment"] == "density" and r["scenario"] == "sync")]
SCEN += [(f"{s} source{'s' if s > 1 else ''}", lambda r, s=s: r["experiment"] == "load" and int(r["sources"]) == s)
         for s in (1, 2, 5, 10)]
SCEN += [(f"{v} m/s", lambda r, v=v: r["experiment"] == "speed" and int(r["speed"]) == v) for v in (1, 5)]


def betacf(a, b, x):
    qab, qap, qam = a + b, a + 1, a - 1
    c, d = 1.0, 1 - qab * x / qap
    d = 1 / (d if abs(d) > 1e-30 else 1e-30)
    h = d
    for m in range(1, 300):
        m2 = 2 * m
        for aa in (m * (b - m) * x / ((qam + m2) * (a + m2)), -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))):
            d = 1 + aa * d
            d = 1 / (d if abs(d) > 1e-30 else 1e-30)
            c = 1 + aa / c
            c = c if abs(c) > 1e-30 else 1e-30
            h *= d * c
    return h


def ibeta(a, b, x):
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    bt = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1 - x))
    return bt * betacf(a, b, x) / a if x < (a + 1) / (a + b + 2) else 1 - bt * betacf(b, a, 1 - x) / b


def p_two_sided(x):
    n = len(x)
    m, s = st.mean(x), st.stdev(x)
    if s == 0:
        return 0.0 if m != 0 else 1.0
    t = m / (s / math.sqrt(n))
    df = n - 1
    return ibeta(df / 2, 0.5, df / (df + t * t))


def per_seed(ss, pred, v):
    acc = {}
    for r in rows:
        if r["seedset"] == ss and r["variant"] == v and pred(r):
            a = acc.setdefault(r["seed"], [])
            pdr = float(r["pdr"])
            a.append((pdr, float(r["energy_used"]), float(r["delay"]), float(r["lifetime"]),
                      float(r["energy_used"]) / (int(r["sources"]) * 50 * max(pdr, 1e-3)), float(r.get("retrySent") or 0)))
    return {s: [st.mean(c) for c in zip(*v_)] for s, v_ in acc.items()}


def ci(x):
    return st.mean(x), (T * st.stdev(x) / math.sqrt(len(x)) if len(x) > 1 else float("nan"))


def compare(ss, pred, a, b):
    A, B = per_seed(ss, pred, a), per_seed(ss, pred, b)
    k = sorted(set(A) & set(B))
    if len(k) < 5:
        return None
    dp = [100 * (A[s][0] - B[s][0]) for s in k]
    return dict(dp=ci(dp), p=p_two_sided(dp), er=ci([A[s][1] / B[s][1] for s in k]),
                jr=ci([A[s][4] / B[s][4] for s in k]), lr=ci([A[s][3] / B[s][3] for s in k]),
                dd=ci([A[s][2] - B[s][2] for s in k]), n=len(k))


def holm(items):
    m = len(items)
    order = sorted(range(m), key=lambda i: items[i]["p"])
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (m - rank) * items[i]["p"]))
        items[i]["p_holm"] = running


def fmt(c, ratio=False, pts=False):
    m, h = c
    return f"{m:.3f} ± {h:.3f}" if ratio else (f"{m:+.1f} ± {h:.1f}" if pts else f"{m:+.2f} ± {h:.2f}")


def verdict(c):
    sig = c["p_holm"] < 0.05
    d = c["dp"][0]
    pdr = ("**higher PDR**" if d > 0 else "**lower PDR**") if sig else "same PDR"
    e_lo, e_hi = c["er"][0] - c["er"][1], c["er"][0] + c["er"][1]
    en = "less energy" if e_hi < 1 else ("more energy" if e_lo > 1 else "same energy")
    return f"{pdr}, {en}"


def family(pairs):
    items = []
    for ss, _ in SETS:
        for lab, pred in SCEN:
            for a, b in pairs:
                c = compare(ss, pred, a, b)
                if c:
                    c.update(ss=ss, lab=lab, a=a, b=b)
                    items.append(c)
    holm(items)
    return items


def table(items, title, out):
    out += [f"## {title}", "", f"Holm correction over all {len(items)} delivery comparisons in this family.", ""]
    for ss, stitle in SETS:
        sub = [c for c in items if c["ss"] == ss]
        if not sub:
            continue
        out += [f"### {stitle}", "", "| Scenario | Ours | Against | ΔPDR (points) | Energy | J/pkt | Lifetime | Δdelay (s) | Holm p | Verdict |",
                "|---|---|---|---|---|---|---|---|---|---|"]
        for c in sub:
            out.append(f"| {c['lab']} | {NAMES[c['a']]} | {NAMES[c['b']]} | {fmt(c['dp'], pts=True)} | {fmt(c['er'], True)} | "
                       f"{fmt(c['jr'], True)} | {fmt(c['lr'], True)} | {fmt(c['dd'])} | {c['p_holm']:.3f} | {verdict(c)} |")
        out.append("")
    tally = {}
    for c in items:
        t = tally.setdefault((c["a"], c["b"]), [0, 0, 0, 0, 0])
        sig = c["p_holm"] < 0.05
        t[0] += 1
        t[1] += sig and c["dp"][0] > 0
        t[2] += sig and c["dp"][0] < 0
        t[3] += c["er"][0] + c["er"][1] < 1
        t[4] += c["er"][0] - c["er"][1] > 1
    out += ["**Tally (all seed sets):**", "", "| Ours | Against | Comparisons | Higher PDR | Lower PDR | Less energy | More energy |",
            "|---|---|---|---|---|---|---|"]
    for (a, b), t in tally.items():
        out.append(f"| {NAMES[a]} | {NAMES[b]} | {t[0]} | {t[1]} | {t[2]} | {t[3]} | {t[4]} |")
    out.append("")


def main():
    out = ["# Frozen evaluation: spurious-retry suppression (--retxSuppress=2 --suppressWait=0.5)", "",
           "Setting frozen on development seeds 101–110. All rows from one binary on one platform "
           f"({'Linux, libstdc++' if 'linux' in path.parts else 'macOS, libc++'}). "
           "Ratios are ours / against; mean ± 95% CI over 10 paired seeds.", ""]
    retries = []
    for v in ["laqr_e", "qlfr_r", "qlfr_h2r"]:
        sent = [float(r["retrySent"]) for r in rows if r["variant"] == v]
        sent_s = [float(r["retrySent"]) for r in rows if r["variant"] == v + "_s"]
        sup_s = [float(r["retrySuppressed"]) for r in rows if r["variant"] == v + "_s"]
        if sent and sent_s:
            retries.append(f"| {NAMES[v]} | {sum(sent):.0f} | {sum(sent_s):.0f} | {sum(sent_s) / sum(sent):.2f}× | {sum(sup_s):.0f} |")
    out += ["| Protocol | Retries sent, without | with suppression | Ratio | Retries cancelled |", "|---|---|---|---|---|"] + retries + [""]
    table(family([("laqr_e_s", "laqr_e"), ("qlfr_r_s", "qlfr_r"), ("qlfr_h2r_s", "qlfr_h2r")]),
          "A. Effect of suppression on each protocol", out)
    table(family([(o, b) for o in ("laqr_e_s", "laqr_e") for b in ("qlfr_r", "qlfr_h2r", "qlfr_r_s", "qlfr_h2r_s")]),
          "B. LAQR-E against the strongest baselines", out)
    dst = path.parent / "ns3_summary_suppress.md"
    dst.write_text("\n".join(out) + "\n")
    print(f"wrote {dst}")


if __name__ == "__main__":
    main()
