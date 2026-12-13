"""Conditional-estimator test (run_conditional.sh): the results table of docs/16. Standard library only.

Usage: python3 report_conditional.py [results/ns3_conditional_dev.csv]   (prints a markdown table)

Per estimator (ackMode 3 = LAQR-CA, 4 = LAQR-CB) and load: means over the 5 development seeds of delivery, observed
hop failure and the four product-rule predictions; the observed / predicted ratios and the marginal - conditional gap
at rank >= 1 are averaged per seed, with 95% t-intervals.
"""
import csv
import math
import statistics as st
import sys

path = sys.argv[1] if len(sys.argv) > 1 else "results/ns3_conditional_dev.csv"
rows = [r for r in csv.DictReader(open(path)) if r["pdr"]]
T = {2: 12.706, 3: 4.303, 4: 3.182, 5: 2.776, 6: 2.571, 7: 2.447, 8: 2.365, 9: 2.306, 10: 2.262}


def ci(x):
    return T.get(len(x), 1.96) * st.stdev(x) / math.sqrt(len(x)) if len(x) > 1 else float("nan")


print("| Est. | Sources | PDR | Hop failure observed | Pred. marg | Pred. cond | Pred. raw | Pred. CB "
      "| Observed / marg | Observed / cond | Marg − cond at rank ≥ 1 |")
print("|---|---|---|---|---|---|---|---|---|---|---|")
for a, name in (("3", "CA"), ("4", "CB")):
    for s in ("1", "2", "5", "10"):
        g = [r for r in rows if r["ackMode"] == a and r["sources"] == s]
        if not g:
            continue
        f = lambda k: [float(r[k]) for r in g]
        om = [float(r["hopMiss"]) / float(r["hopPredTrue"]) for r in g]
        oc = [float(r["hopMiss"]) / float(r["hopPredCond"]) for r in g]
        gap = [float(r["cMarg"]) - float(r["cTrue"]) for r in g]
        print(f"| {name} | {s} | {st.mean(f('pdr')):.3f} | {st.mean(f('hopMiss')):.3f} | {st.mean(f('hopPredTrue')):.3f} "
              f"| {st.mean(f('hopPredCond')):.3f} | {st.mean(f('hopPredRaw')):.3f} | {st.mean(f('hopPredCB')):.3f} "
              f"| {st.mean(om):.2f} ± {ci(om):.2f} | {st.mean(oc):.2f} ± {ci(oc):.2f} | {st.mean(gap):.3f} ± {ci(gap):.3f} |")
