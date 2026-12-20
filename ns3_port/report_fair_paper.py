"""The paper's main protocol, LAQR-E + notice, against QLFR with the same add-ons, held-out seeds 0-9, 16 cases.

Data: results/ns3_eval_fair_paper.csv (run_eval_st.sh SET=fair_paper) and the QLFR rows of ns3_eval_delay.csv, all run on
one platform. Same method as report_fair.py; written before the runs finished. Writes results/ns3_summary_fair_paper.md.
"""
from report_fair import report

LABEL = {"qlfr": "QLFR", "laqr_e_n": "LAQR-E + notice", "qlfr_sr_n": "QLFR-SR + notice",
         "qlfr_sr_n_max": "QLFR-SR + notice, no cap"}
PAIRS = [("laqr_e_n", "qlfr_sr_n_max"), ("laqr_e_n", "qlfr_sr_n"), ("qlfr_sr_n_max", "qlfr"), ("laqr_e_n", "qlfr")]
HEAD = ["# LAQR-E + notice against QLFR with the same add-ons (held-out seeds 0-9)", "",
        "**QLFR-SR + notice:** QLFR with one retry, sparse beacons and delivery notices, as in LAQR-E + notice, so what remains "
        "different is the learned link quality and the per-hop list length. **No cap:** the same with QLFR's delivery target "
        "raised from 0.90 to 1.01, so its list can grow to L_max = 8 (the target chosen in report_fair.py)."]

if __name__ == "__main__":
    report(("fair_paper", "delay"), LABEL, PAIRS, HEAD, "ns3_summary_fair_paper.md")
