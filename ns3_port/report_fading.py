"""LAQR-E under fading AND collisions (ns-3, ALOHA) against every QLFR baseline.

Reads results/ns3_eval_fading.csv (run_eval_fading.sh). Seed sets: Rician K=5 on evaluation seeds 0-9
(k5_eval) and fresh seeds 200-209 (k5_fresh); Rayleigh (K=0) on evaluation seeds 0-9 (k0_eval).
LAQR-E rho=0.95 is the setting frozen without fading; rho=0.99 was chosen for fading on development
seeds 101-103. Paired by seed; mean +/- 95% CI (t, 9 d.o.f.). Writes results/ns3_summary_fading.md.
"""

import pandas as pd
import report_er as r

BASES = ["qlfr", "qlfr_r", "qlfr_h2r"]
OURS = ["laqr_e", "laqr_e99"]
NAMES = dict(r.NAMES, laqr_e="LAQR-E (ρ 0.95)", laqr_e99="LAQR-E (ρ 0.99)")


def main():
    d = pd.read_csv(r.R / "ns3_eval_fading.csv").dropna(subset=["pdr"])
    d["jpp"] = d.energy_used / (d.sources * r.ROUNDS * d.pdr.clip(lower=1e-3))
    out = [
        "# LAQR-E under fading and collisions (ns-3)",
        "",
        "Per-packet, per-receiver Rician block fading on top of Thorp loss and ALOHA collisions "
        "(validated against Monte-Carlo link probabilities, `validate_ns3.py`). ρ = 0.95 is LAQR-E as frozen "
        "without fading; ρ = 0.99 was chosen for fading on development seeds 101–103 only.",
        "",
        "Ratios are ours / baseline; ΔPDR in points; lifetime = projected time until the most-drained node "
        "fails. Mean ± 95% CI over 10 seeds.",
    ]
    tally = {}
    for ss, title in [
        ("k5_eval", "Rician K = 5, evaluation seeds 0–9"),
        ("k5_fresh", "Rician K = 5, fresh seeds 200–209"),
        ("k0_eval", "Rayleigh (K = 0), evaluation seeds 0–9"),
    ]:
        dd = d[d.seedset == ss]
        if dd.empty:
            continue
        out += ["", f"## {title}", "", "Absolute means (PDR, energy J, delay s):", "",
                "| Scenario | " + " | ".join(NAMES[v] for v in BASES + OURS) + " |",
                "|---|" + "---|" * len(BASES + OURS)]
        for lab, g in r.scenarios(dd):
            cells = []
            for v in BASES + OURS:
                q = g[g.variant == v]
                cells.append(f"{q.pdr.mean():.3f} / {q.energy_used.mean():.0f} / {q.delay.mean():.2f}" if len(q) else "–")
            out.append(f"| {lab} | " + " | ".join(cells) + " |")
        out += ["", "| Scenario | Ours | Against | ΔPDR | Energy | J/pkt | Lifetime | Δdelay (s) | Verdict |",
                "|---|---|---|---|---|---|---|---|---|"]
        for lab, g in r.scenarios(dd):
            for o in OURS:
                e = r.per_seed(g, o)
                for b in BASES:
                    q = r.per_seed(g, b)
                    k = e.index.intersection(q.index)
                    if len(k) < 2:
                        continue
                    dp = e.pdr[k] - q.pdr[k]
                    er, jr = e.energy_used[k] / q.energy_used[k], e.jpp[k] / q.jpp[k]
                    lr, dd_ = e.lifetime[k] / q.lifetime[k], e.delay[k] - q.delay[k]
                    v = r.verdict(dp, er, jr)
                    tally.setdefault((ss, o, b), []).append(v)
                    out.append(
                        f"| {lab} | {NAMES[o]} | {NAMES[b]} | {100 * dp.mean():+.1f} ± {100 * r.ci95(dp):.1f} | "
                        f"{er.mean():.2f} ± {r.ci95(er):.2f} | {jr.mean():.2f} | {lr.mean():.2f} ± {r.ci95(lr):.2f} | "
                        f"{dd_.mean():+.2f} | {v} |"
                    )
    out += ["", "## Verdict counts", "", "| Seed set | Ours | Against | Verdicts |", "|---|---|---|---|"]
    for (ss, o, b), vs in tally.items():
        c = pd.Series(vs).value_counts()
        out.append(f"| {ss} | {NAMES[o]} | {NAMES[b]} | " + "; ".join(f"{n}× {k}" for k, n in c.items()) + " |")
    (r.R / "ns3_summary_fading.md").write_text("\n".join(out) + "\n")
    print("wrote", r.R / "ns3_summary_fading.md")


if __name__ == "__main__":
    main()
