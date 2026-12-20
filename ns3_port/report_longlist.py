"""LAQR-E full with longer lists (rho 0.9999) on seeds 300-309, never used before, 16 cases.

Data: results/ns3_eval_longlist.csv (run_eval_st.sh SET=longlist). The version was chosen on development seeds 101-105
(ns3_longlist_dev.csv, ns3_linkrank_dev.csv) and this report written before any of these runs was seen. Same method as
report_fair.py. Writes results/ns3_summary_longlist.md.
"""
from report_fair import report

LABEL = {"qlfr": "QLFR", "laqr_pm2_n": "LAQR-E full (rho 0.95)", "laqr_full_long": "LAQR-E full, longer lists",
         "qlfr_all_max": "QLFR + every add-on, no cap"}
PAIRS = [("laqr_full_long", "qlfr_all_max"), ("laqr_full_long", "laqr_pm2_n"), ("laqr_full_long", "qlfr"),
         ("laqr_pm2_n", "qlfr_all_max"), ("laqr_pm2_n", "qlfr")]
HEAD = ["# LAQR-E full with longer lists (fresh seeds 300-309)", "",
        "**Longer lists:** the per-hop target rho is 0.9999 instead of 0.95; nothing else changes. **QLFR + every add-on, no cap:** "
        "QLFR with 2 retries, retry suppression, progress memory, notices and sparse beacons, and no 0.90 delivery cap."]

if __name__ == "__main__":
    report(("longlist",), LABEL, PAIRS, HEAD, "ns3_summary_longlist.md", {"kmeas9_fresh300": "kmeas9_eval", "fresh300": "eval"})
