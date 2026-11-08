"""Confirm the final LAQR setting on fresh seeds 200-209, which no tuning or evaluation step used.

rho = 0.99 was chosen after the pre-registered rho = 0.98 violated the PDR rule on the evaluation seeds, so it is
re-tested here against QLFR at P_th = 0.90 and 0.97 on the paper channel and under 4 / 8 dB shadowing.

Usage: python3 confirm_final.py            (runs 450 simulations, writes results/confirm_final.csv and appends the
                                           paired table to results/final_summary.md)
       python3 confirm_final.py --summary  (rebuilds the table from the existing CSV only)
"""

import csv
import math
import statistics as st
import sys
from multiprocessing import Pool

from uwsim.paper_sim import PaperConfig, Sim

SEEDS = range(200, 210)
NODES = [100, 200, 300, 400, 500]
SIGMAS = [0.0, 4.0, 8.0]
LAQR = "LAQR (rho=0.99)"
BASELINES = ("QLFR (P_th=0.90)", "QLFR (P_th=0.97)")
PROTOCOLS = [
    ("QLFR (P_th=0.90)", "qlfr", {}),
    ("QLFR (P_th=0.97)", "qlfr", {"pdr_th": 0.97}),
    (LAQR, "lq_al", {"lq_beta": 0.05, "rho": 0.99}),
]
CSV_PATH = "results/confirm_final.csv"


def job(args):
    label, protocol, kwargs, sigma, nodes, seed = args
    result = Sim(PaperConfig(n_sensors=nodes, shadow_db=sigma, **kwargs), protocol, seed).run()
    return {"protocol": label, "sigma": sigma, "nodes": nodes, "seed": seed, **result}


def ci95(xs):
    """Half-width of the 95% t-interval for 10 seeds."""
    return 2.262 * st.stdev(xs) / math.sqrt(len(xs))


def summarize(rows):
    table = {(r["protocol"], float(r["sigma"]), int(r["nodes"]), int(r["seed"])): r for r in rows}

    def per_seed(sigma, base, key, combine):
        """For each seed, the mean over densities of combine(LAQR value, baseline value)."""
        return [
            st.mean(
                combine(float(table[(LAQR, sigma, n, s)][key]), float(table[(base, sigma, n, s)][key])) for n in NODES
            )
            for s in SEEDS
        ]

    def diff(a, b):
        return a - b

    def ratio(a, b):
        return a / b

    out = [
        "\n## Confirmation on fresh seeds 200-209: LAQR (ρ = 0.99) paired vs QLFR\n",
        "| σ (dB) | Baseline | ΔPDR | ΔDelay (s) | Lifetime ratio | Energy ratio |",
        "|---|---|---|---|---|---|",
    ]
    for sigma in SIGMAS:
        for base in BASELINES:
            dp = per_seed(sigma, base, "pdr", diff)
            dd = per_seed(sigma, base, "delay_s", diff)
            lr = per_seed(sigma, base, "lifetime_s", ratio)
            er = per_seed(sigma, base, "energy_j", ratio)
            out.append(
                f"| {sigma:g} | {base} | {st.mean(dp):+.3f} ± {ci95(dp):.3f} | {st.mean(dd):+.3f} ± {ci95(dd):.3f} | "
                f"{st.mean(lr):.2f} ± {ci95(lr):.2f} | {st.mean(er):.2f} ± {ci95(er):.2f} |"
            )
    return "\n".join(out) + "\n"


def main():
    if "--summary" in sys.argv:
        with open(CSV_PATH, newline="") as f:
            print(summarize(list(csv.DictReader(f))))
        return
    jobs = [(lab, p, kw, sd, n, s) for lab, p, kw in PROTOCOLS for sd in SIGMAS for n in NODES for s in SEEDS]
    with Pool() as pool:
        rows = pool.map(job, jobs, chunksize=2)
    with open(CSV_PATH, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    text = summarize(rows)
    with open("results/final_summary.md", "a") as f:
        f.write(text)
    print(text)


if __name__ == "__main__":
    main()
