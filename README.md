# LAQR: Link-Aware, Collision-Aware Q-Learning Anypath Routing for Underwater Acoustic Sensor Networks

**Author:** Amritha S ([@Amritha902](https://github.com/Amritha902))

This is a research project on routing in underwater acoustic sensor networks (UASNs). It contains:
- a faithful re-implementation of the QLFR base paper;
- a new protocol (LAQR / LAQR-CA);
- evaluation in a Python simulator and in **ns-3** (UAN module);
- a literature survey verified against publisher metadata.

**The idea in two lines.** Every underwater node forwards packets toward the surface through a ranked list of neighbours (Q-learning, from the base paper QLFR). Our protocol, **LAQR-CA**, decides how many neighbours each hop needs. Each node learns how often each neighbour really receives data, by noticing which neighbour it hears re-forwarding first, so lists are just long enough even when packets collide.

**Start here:**
- [Vision board](docs/00_vision_board.md) ([illustrated version](docs/vision_board.html)): the project on one page.
- [Week-by-week review posts](docs/reviews/README.md): what was built and run, in order.
- [Research dossier](docs/09_research_dossier.md): state of the art, honest novelty, publication and patent plan.
- [Runbook](docs/10_runbook.md): set up, verify, reproduce, demo.

**Watch the simulation:**
- Live: `python3 ns3_port/gui/live.py --ns3 /path/to/ns-3`
- Video: [`ns3_port/gui/ns3_simulation.mp4`](ns3_port/gui/ns3_simulation.mp4)
- Replay: [`viewer.html`](ns3_port/gui/viewer.html)
- Details: [`ns3_port/gui/`](ns3_port/gui/README.md)

## Key results

| Setting | Result |
|---|---|
| Base paper reproduction (Python) | QLFR end-to-end delay within 0.005–0.022 s of the paper at all 9 densities ([doc 01](docs/01_base_paper_reimplementation.md)) |
| LAQR vs QLFR, Python (fading, no MAC) | +6.9 PDR points and 1.47× lifetime on fresh seeds ([doc 05](docs/05_final_protocol_LAQR.md)) |
| LAQR vs QLFR, ns-3 (ALOHA, collisions) | Beacon-based link estimates miss data-time collisions: −23 to −45 PDR points ([doc 06](docs/06_ns3_port.md)) |
| **LAQR-CA** (collision-aware estimator), ns-3 | Closes the gap (+22 to +45 points over LAQR) and matches QLFR under both ALOHA and UanMacCw. LAQR-CA+R beats QLFR + R by +2.2 to +3.2 points under carrier sensing ([doc 08](docs/08_collision_aware_estimator.md)) |
| **LAQR-E (final protocol) vs QLFR, ns-3** | Never worse in delivery or energy in 32 comparisons (8 scenarios × 2 baselines × held-out and fresh seeds); cost: more delay and 18–20% shorter first-node lifetime under heavy load. +5 to +16 PDR points over QLFR as published except at light load (same PDR, 28% less energy); 7–32% less energy per delivered packet in every comparison, including against QLFR given the same retransmission ([doc 08e](docs/08e_final_laqr_e.md)) |
| **GUI** | Live view of ns-3 running in real time, a video, an interactive replay and NetAnim output ([`ns3_port/gui/`](ns3_port/gui/README.md)) |
| Robustness | DBR baseline, mobility (1–5 m/s), offered load (1–10 sources) and estimator ground truth ([`ns3_summary_sweeps.md`](ns3_port/results/ns3_summary_sweeps.md)) |
| Ablation | Adaptive candidate lists carry the gain; Double Q-learning's benefit equals estimator smoothing ([docs 03](docs/03_dqevdr_v2_ablation.md), [04](docs/04_harsh_channel_ablation.md)) |

## Repository layout

| Folder | Contents |
|---|---|
| [`docs/literature_survey/`](docs/literature_survey/) | **[`literature_survey_IF5plus.xlsx`](docs/literature_survey/literature_survey_IF5plus.xlsx)**: 50 papers from IF ≥ 5 journals, colour-graded by relevance, every row verified against Crossref ([report](docs/literature_survey/verification_report.md)). [`scan_verified.md`](docs/literature_survey/scan_verified.md): 125 of 155 broad-scan papers verified. [`sota_search/`](docs/literature_survey/sota_search/): reproducible state-of-the-art and patent searches. |
| [`docs/`](docs/) | Vision board, numbered technical reports 01–10, from base-paper reproduction to the runbook |
| [`docs/reviews/`](docs/reviews/README.md) | Week-by-week progress posts and the seven-review plan |
| [`docs/paper/`](docs/paper/) | Paper outline (source of every number) and related-work draft |
| [`qlfr_repro/`](qlfr_repro/) | Python simulator: faithful QLFR, baselines (DBR, EEDBR, DVOR, QELAR), LAQR, all ablations, tests ([README](qlfr_repro/README.md)) |
| [`ns3_port/`](ns3_port/) | ns-3.44 program running QLFR, LAQR and LAQR-CA over the UAN stack (ALOHA / UanMacCw), evaluation scripts, results and the [GUI](ns3_port/gui/README.md) |
| [`scripts/`](scripts/) | Survey builder and verifiers (`build_lit_xlsx.py`, `verify_survey.py`, `verify_scan.py`, `sota_search.py`) |

## Reports

1. [Base paper re-implementation (QLFR, paper vs ours)](docs/01_base_paper_reimplementation.md)
2. [Brainstorming (historical)](docs/02_brainstorming.md)
3. [DQ-EVDR v2 ablation](docs/03_dqevdr_v2_ablation.md)
4. [Harsh-channel ablation](docs/04_harsh_channel_ablation.md)
5. [Final protocol LAQR (Python)](docs/05_final_protocol_LAQR.md)
6. [ns-3 port](docs/06_ns3_port.md)
7. [Audit](docs/07_audit_and_novelty.md)
8. [Collision-aware estimator (LAQR-CA)](docs/08_collision_aware_estimator.md)
9. [**Research dossier**](docs/09_research_dossier.md)
10. [Runbook](docs/10_runbook.md)

## Reproduce

Full instructions, timings and troubleshooting: [`docs/10_runbook.md`](docs/10_runbook.md). Quick check that everything still matches the committed results:

```bash
pip install -r requirements.txt
python3 -m pytest -q qlfr_repro/tests        # 11 tests
ns3_port/regression_test.sh /path/to/ns-3    # 13 ns-3 configurations reproduce the result CSVs exactly
ruff check .
```

Full reproduction:

```bash
# Python simulator (no extra build)
cd qlfr_repro && python3 -m pytest -q tests && python3 final_eval.py && python3 final_report.py

# ns-3 (clones and builds ns-3.44, about 10 min)
bash ns3_port/build_ns3.sh /path/to/ns-3
ns3_port/run_eval.sh /path/to/ns-3 4                                            # QLFR vs LAQR, ALOHA
ns3_port/run_eval.sh /path/to/ns-3 4 cw --mac=cw --maxAttempts=400              # UanMacCw
PROTOS_FILE=ns3_port/variants_ca.txt ns3_port/run_eval.sh /path/to/ns-3 4 ca   # LAQR-CA
PROTOS_FILE=ns3_port/variants_ca.txt ns3_port/run_eval.sh /path/to/ns-3 4 ca_cw --mac=cw --maxAttempts=400
python3 ns3_port/report.py && python3 ns3_port/report.py cw && python3 ns3_port/report_ca.py && python3 ns3_port/report_ca.py cw
ns3_port/run_eval_er.sh /path/to/ns-3 4 && ns3_port/run_eval_er_cw.sh /path/to/ns-3 4 && ns3_port/run_stress_er.sh /path/to/ns-3 4   # final LAQR-E
python3 ns3_port/report_er.py && ns3_port/check_mechanisms.sh /path/to/ns-3

# Literature survey
python3 scripts/build_lit_xlsx.py && python3 scripts/verify_survey.py
```

All experiments use fixed seeds. Tuning seeds are kept separate from evaluation seeds.

## Base paper

Y. Zhou, T. Cao, W. Xiang, "Anypath Routing Protocol Design via Q-Learning for Underwater Sensor Networks," *IEEE Internet of Things Journal*, 8(10), 8173–8190, 2021. doi:[10.1109/JIOT.2020.3042901](https://doi.org/10.1109/JIOT.2020.3042901)
