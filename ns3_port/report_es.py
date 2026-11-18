"""Lifetime-oriented LAQR-E+S (LAQR-E + data-driven beacon suppression) against every baseline and against LAQR-E.

Reads ns3_eval_es.csv plus the files report_er.load() reads (LAQR-E, QLFR, QLFR+R, QLFR + sparse beacons +
retransmission). Writes results/ns3_summary_es.md. Paired by seed; mean ± 95% CI (t, 9 d.o.f.).
"""

import pandas as pd
import report_er as r

COMP = ["qlfr", "qlfr_r", "qlfr_h2r", "laqr_e"]
NAMES = dict(r.NAMES, laqr_e="LAQR-E (delivery-first)")


def main():
    d = r.load()
    s = pd.read_csv(r.R / "ns3_eval_es.csv").dropna(subset=["pdr"])
    s["jpp"] = s.energy_used / (s.sources * r.ROUNDS * s.pdr.clip(lower=1e-3))
    d = pd.concat([d, s], ignore_index=True)
    out = [
        "# LAQR-E+S: lifetime-oriented LAQR-E (ns-3)",
        "",
        "LAQR-E+S = final LAQR-E + `--suppressHello=2`: a node skips a scheduled beacon if it sent a data packet in "
        "this or the previous round, because that packet already refreshed its neighbours. Chosen on development "
        "seeds 101–103 (`ns3_supp_dev.csv`), after drain-aware ranking (`ns3_drain_dev.csv`) and longer beacon "
        "intervals (`ns3_life_dev.csv`) were screened.",
        "",
        "Lifetime = projected time until the most-drained node fails. Ratios are LAQR-E+S / baseline; "
        "ΔPDR in points. Mean ± 95% CI over 10 seeds.",
    ]
    for ss, title in [
        ("eval", "Evaluation seeds 0–9"),
        ("fresh", "Fresh seeds 200–209"),
        ("cw", "UanMacCw, seeds 0–9"),
    ]:
        dd = d[d.seedset == ss]
        sc = r.scenarios(dd) if ss != "cw" else [(f"Density, {x}", dd[dd.scenario == x]) for x in ["desync", "sync"]]
        out += [
            "",
            f"## {title}",
            "",
            "| Scenario | Against | ΔPDR | Energy | J/pkt | Lifetime | Verdict |",
            "|---|---|---|---|---|---|---|",
        ]
        for lab, g in sc:
            e = r.per_seed(g, "laqr_es")
            for b in COMP:
                q = r.per_seed(g, b)
                k = e.index.intersection(q.index)
                if len(k) < 2:
                    continue
                dp = e.pdr[k] - q.pdr[k]
                er, jr, lr = e.energy_used[k] / q.energy_used[k], e.jpp[k] / q.jpp[k], e.lifetime[k] / q.lifetime[k]
                out.append(
                    f"| {lab} | {NAMES[b]} | {100 * dp.mean():+.1f} ± {100 * r.ci95(dp):.1f} | "
                    f"{er.mean():.2f} ± {r.ci95(er):.2f} | {jr.mean():.2f} | {lr.mean():.2f} ± {r.ci95(lr):.2f} | "
                    f"{r.verdict(dp, er, jr)} |"
                )
    (r.R / "ns3_summary_es.md").write_text("\n".join(out) + "\n")
    print("wrote", r.R / "ns3_summary_es.md")


if __name__ == "__main__":
    main()
