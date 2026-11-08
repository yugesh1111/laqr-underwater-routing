"""Control experiment: is Double Q-learning's PDR gain under harsh channels just smoother link estimates?

Compares +LQ+AL with slower EWMA rates (lq_beta 0.1, 0.05) against +LQ+DQ+AL at sigma = 8 dB, w_lq = 0.25.

Usage: python3 harsh_control.py            (runs 250 simulations, writes results/harsh_control.csv and appends the
                                           table to results/harsh_summary.md)
       python3 harsh_control.py --summary  (rebuilds the table from the existing CSV only)
"""

import csv
import math
import statistics as st
import sys
from multiprocessing import Pool

from uwsim.paper_sim import PaperConfig, Sim

NODES = [100, 200, 300, 400, 500]
SEEDS = range(10)
CONFIGS = [
    ("+LQ+AL beta=0.2", "lq_al", 0.2),
    ("+LQ+AL beta=0.1", "lq_al", 0.1),
    ("+LQ+AL beta=0.05", "lq_al", 0.05),
    ("+LQ+DQ+AL beta=0.2", "lq_dq_al", 0.2),
    ("+LQ+DQ+AL beta=0.1", "lq_dq_al", 0.1),
]
CSV_PATH = "results/harsh_control.csv"


def job(args):
    label, protocol, beta, nodes, seed = args
    result = Sim(PaperConfig(n_sensors=nodes, shadow_db=8.0, w_lq=0.25, lq_beta=beta), protocol, seed).run()
    return {"variant": label, "nodes": nodes, "seed": seed, **result}


def ci95(xs):
    """Half-width of the 95% t-interval for 10 seeds."""
    return 2.262 * st.stdev(xs) / math.sqrt(len(xs))


def summarize(rows):
    def per_seed(label, key):
        """For each seed, the mean over densities of one metric."""
        return [st.mean(float(r[key]) for r in rows if r["variant"] == label and int(r["seed"]) == s) for s in SEEDS]

    out = [
        "\n## Control (σ = 8 dB, w_lq = 0.25): smoothing vs Double Q\n",
        "| Variant | PDR | Delay (s) | Lifetime (s) | Tx/packet |",
        "|---|---|---|---|---|",
    ]
    for label, _, _ in CONFIGS:
        pdr, life = per_seed(label, "pdr"), per_seed(label, "lifetime_s")
        out.append(
            f"| {label} | {st.mean(pdr):.3f} ± {ci95(pdr):.3f} | {st.mean(per_seed(label, 'delay_s')):.3f} | "
            f"{st.mean(life):.0f} ± {ci95(life):.0f} | {st.mean(per_seed(label, 'tx_per_pkt')):.1f} |"
        )
    return "\n".join(out) + "\n"


def main():
    if "--summary" in sys.argv:
        with open(CSV_PATH, newline="") as f:
            print(summarize(list(csv.DictReader(f))))
        return
    jobs = [(lab, p, b, n, s) for lab, p, b in CONFIGS for n in NODES for s in SEEDS]
    with Pool() as pool:
        rows = pool.map(job, jobs, chunksize=2)
    with open(CSV_PATH, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    text = summarize(rows)
    with open("results/harsh_summary.md", "a") as f:
        f.write(text)
    print(text)


if __name__ == "__main__":
    main()
