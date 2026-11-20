"""Final comparison after the randomised implicit-ACK timeout was given to every retransmitting protocol.

Reads ns3_eval_v2.csv, ns3_eval_v2b.csv (QLFR+R, QLFR-SR, LAQR-E rho 0.95 and 0.995, QLAR; --retxJitter=1) and the
unchanged QLFR-as-published rows (no retransmission) from ns3_eval_er.csv (eval, fresh) and ns3_eval_fading.csv
(k5_eval, k0_eval). Paired by seed; mean +/- 95% CI (t, 9 d.o.f.). Writes results/ns3_summary_v2.md.
"""

import pandas as pd
import report_er as r

OURS = ["laqr_e", "laqr_e995"]
BASES = ["qlfr", "qlfr_r", "qlfr_h2r", "qlar"]
NAMES = dict(r.NAMES, laqr_e="LAQR-E (ρ 0.95)", laqr_e995="LAQR-E fading profile (ρ 0.995)",
             qlfr_r="QLFR+R", qlfr_h2r="QLFR-SR (sparse beacons + retx)", qlar="QLAR (JMSE 2025)",
             qlfr="QLFR as published")
SETS = [("eval", "No fading, evaluation seeds 0–9"), ("fresh", "No fading, fresh seeds 200–209"),
        ("k5_eval", "Rician K = 5, seeds 0–9"), ("kmeas9_eval", "Measured-channel fading, Rician K = 9 (lowest measured), seeds 0–9"), ("k0_eval", "Rayleigh, seeds 0–9")]


def load():
    parts = []
    for f in ["ns3_eval_v2.csv", "ns3_eval_v2b.csv", "ns3_eval_measured.csv"]:
        p = r.R / f
        if p.exists():
            parts.append(pd.read_csv(p))
    er = pd.read_csv(r.R / "ns3_eval_er.csv")
    parts.append(er[(er.variant == "qlfr") & er.seedset.isin(["eval", "fresh"])])
    fa = pd.read_csv(r.R / "ns3_eval_fading.csv")
    parts.append(fa[(fa.variant == "qlfr") & fa.seedset.isin(["k5_eval", "k0_eval"])])
    d = pd.concat(parts, ignore_index=True).dropna(subset=["pdr"])
    d["jpp"] = d.energy_used / (d.sources * r.ROUNDS * d.pdr.clip(lower=1e-3))
    return d


def main():
    d = load()
    out = ["# Final comparison (randomised implicit-ACK timeout for every retransmitting protocol)", "",
           "Ratios are ours / baseline; ΔPDR in points; lifetime = projected time until the most-drained node fails. "
           "Mean ± 95% CI over 10 seeds. Absolute table: PDR / energy (J) / delay (s).", ""]
    tally = {}
    for ss, title in SETS:
        dd = d[d.seedset == ss]
        if dd.empty:
            continue
        vs = [v for v in OURS + BASES if (dd.variant == v).any()]
        out += [f"## {title}", "", "| Scenario | " + " | ".join(NAMES[v] for v in vs) + " |", "|---|" + "---|" * len(vs)]
        for lab, g in r.scenarios(dd):
            out.append(f"| {lab} | " + " | ".join(
                (lambda q: f"{q.pdr.mean():.3f} / {q.energy_used.mean():.0f} / {q.delay.mean():.2f}" if len(q) else "–")(g[g.variant == v])
                for v in vs) + " |")
        out += ["", "| Scenario | Ours | Against | ΔPDR | Energy | J/pkt | Lifetime | Δdelay (s) | Verdict |",
                "|---|---|---|---|---|---|---|---|---|"]
        for lab, g in r.scenarios(dd):
            for o in OURS:
                e = r.per_seed(g, o)
                for b in BASES:
                    q = r.per_seed(g, b)
                    k = e.index.intersection(q.index)
                    if len(k) < 5:
                        continue
                    dp = e.pdr[k] - q.pdr[k]
                    er_, jr = e.energy_used[k] / q.energy_used[k], e.jpp[k] / q.jpp[k]
                    lr, dl = e.lifetime[k] / q.lifetime[k], e.delay[k] - q.delay[k]
                    v = r.verdict(dp, er_, jr)
                    tally.setdefault((ss, o, b), []).append(v)
                    out.append(f"| {lab} | {NAMES[o]} | {NAMES[b]} | {100 * dp.mean():+.1f} ± {100 * r.ci95(dp):.1f} | "
                               f"{er_.mean():.2f} ± {r.ci95(er_):.2f} | {jr.mean():.2f} | {lr.mean():.2f} ± {r.ci95(lr):.2f} | "
                               f"{dl.mean():+.2f} | {v} |")
        out.append("")
    out += ["## Verdict counts", "", "| Seed set | Ours | Against | Verdicts |", "|---|---|---|---|"]
    for (ss, o, b), v in tally.items():
        c = pd.Series(v).value_counts()
        out.append(f"| {ss} | {NAMES[o]} | {NAMES[b]} | " + "; ".join(f"{n}× {k}" for k, n in c.items()) + " |")
    (r.R / "ns3_summary_v2.md").write_text("\n".join(out) + "\n")
    print("wrote", r.R / "ns3_summary_v2.md")


if __name__ == "__main__":
    main()
