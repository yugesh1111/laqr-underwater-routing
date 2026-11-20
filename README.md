# LAQR-E: Link-Aware Q-Learning Anypath Routing for Underwater Acoustic Sensor Networks

**Author:** Amritha S ([@Amritha902](https://github.com/Amritha902)). Final-year capstone project, being prepared for journal submission.

## What this project is

Sensors on the seabed must send their readings to buoys at the surface. Underwater, radio does not work, so they use sound, and acoustic links are slow, lossy and collision-prone. Nodes also drift with currents, and batteries cannot be replaced. Packets therefore hop sensor to sensor, and each sensor must decide **which neighbours should forward each packet**.

- **Base paper:** QLFR (Zhou, Cao, Xiang, *IEEE Internet of Things Journal* 2021, doi:[10.1109/JIOT.2020.3042901](https://doi.org/10.1109/JIOT.2020.3042901)). It does Q-learning anypath routing with one global forwarder-list length.
- **Our protocol: LAQR-E.**
  1. A **rank-attributed, censored implicit-ACK link estimator**: each node learns per-neighbour link reliability by overhearing forwards, with no extra packets. **Theorem 1** proves its bias is never positive.
  2. **Per-hop forwarder lists**, sized to a reliability target ρ.
  3. Routing state carried in data headers, sparse beacons, and one retransmission.
  4. Two operating points: **ρ = 0.95** (energy and lifetime) and **ρ = 0.995** (reliability).
- **Competitors:**
  - QLFR as published;
  - QLFR+R (QLFR plus our retransmission);
  - QLFR-SR (QLFR plus our sparse beacons and retransmission);
  - **QLAR** (*J. Mar. Sci. Eng.*, Dec 2025), re-implemented from its paper;
  - DBR, plus Python baselines (EEDBR, DVOR, QELAR).

  **LQ-T2OR** (IEEE TGCN 2026) and **LQARP** (IEEE IoTJ 2026) come next ([survey](docs/literature_survey/competitors_2026.md)).
- **Simulation:** ns-3.44 UAN module with Thorp path loss, ambient noise, ALOHA / UanMacCw collisions, Rician/Rayleigh fading (validated 54/54 against Monte-Carlo) and mobility (random walk or Gauss–Markov). Networks have 100–500 nodes. Every result uses held-out seeds 0–9 and fresh seeds 200–209, with paired 95% confidence intervals.
- **Real-channel calibration:** measured sea-trial channels from the **Underwater Acoustic Channel Library**. See the dataset section below.

## Dataset: Underwater Acoustic Channel Library (measured channels)

- **Source:** Zenodo doi:[10.5281/zenodo.21287414](https://doi.org/10.5281/zenodo.21287414), CC BY 4.0; paper [arXiv:2609.03207](https://arxiv.org/abs/2609.03207); toolbox [github.com/uwa-channels](https://github.com/uwa-channels) (`pip install uwa-channels`).
- **What it is:** measured, time-varying channel impulse responses and noise statistics from sea trials around the world, about 30 GB.
- **What we used:** three recordings, from the Mariana Trench (8.7 km), Singapore (0.1–0.4 km) and the North Atlantic (3–7 km).
- **What we found:** real fading is mild. Rician K is 9–75 at every hydrophone, and the deepest 1% fades are 2–3 dB, against 20 dB under Rayleigh fading. Our Rayleigh scenario is therefore a stress test, and we also run every protocol at the measured K = 9.
- **Sample in this repository:** [`data/uwa_channels_sample/`](data/uwa_channels_sample/README.md) holds:
  - per-hydrophone gain-over-time CSVs for the three recordings;
  - 2 s of raw impulse response;
  - the measured noise files;
  - a description of each.

  Analysis: [`scripts/uwa_channel_stats.py`](scripts/uwa_channel_stats.py), [`docs/13_measured_channels.md`](docs/13_measured_channels.md).

## Key results (ns-3, final evaluation; [doc 14](docs/14_final_evaluation.md), [full tables](ns3_port/results/ns3_summary_v2.md))

| LAQR-E against | Result |
|---|---|
| **At fading measured on real ocean channels (K = 9)** | **Never worse than any baseline in any scenario** (QLFR, QLFR+R, QLFR-SR, QLAR), with either setting. ρ = 0.995 has the highest delivery of all protocols in every scenario (0.81–0.99). |
| QLFR (base paper) | **Never worse in 64 comparisons** (8 scenarios × no fading / fresh seeds / K = 5 / Rayleigh × 2 settings). Without fading: +7 to +20 delivery points, 3–28% less energy per delivered packet. |
| QLAR (2025) | **Delivers more in all 64 comparisons**, by 15–51 points. |
| QLFR+R | ρ = 0.995 is never worse except in 2 Rayleigh scenarios, where QLFR+R spends 1.4× the energy. |
| QLFR-SR (strongest) | ρ = 0.995 is **never worse in any channel**, at up to 44% more energy. ρ = 0.95 delivers 3–7 points more without fading, at 4–30% more energy in 5 scenarios. |
| Costs (stated in the paper) | +0.1 to +2 s delay; shorter first-node lifetime under heavy load; loses to QLFR+R under Rayleigh fading. |

Delivery without fading:

| Protocol | Delivery |
|---|---|
| LAQR-E ρ = 0.995 | 0.83–0.99 (best in every scenario) |
| QLFR | 0.62–0.95 |
| QLAR | 0.36–0.82 |

## Start here

| Item | Link |
|---|---|
| Paper draft (PDF) | [`docs/paper/laqr_paper.pdf`](docs/paper/laqr_paper.pdf) (LaTeX in [`docs/paper/overleaf/`](docs/paper/overleaf/)) |
| Literature survey master workbook | [`literature_survey_IF5plus.xlsx`](docs/literature_survey/literature_survey_IF5plus.xlsx) (sheet "PDFs to download" lists every paper we need, with DOI links) |
| Competitor survey 2025–26 | [`competitors_2026.md`](docs/literature_survey/competitors_2026.md) |
| Vision board, dossier, runbook | [vision board](docs/00_vision_board.md), [research dossier](docs/09_research_dossier.md), [runbook](docs/10_runbook.md) |
| Live simulation GUI | `python3 ns3_port/gui/live.py --ns3 /path/to/ns-3`. Video: [`ns3_simulation.mp4`](ns3_port/gui/ns3_simulation.mp4); replay: [`viewer.html`](ns3_port/gui/viewer.html) |

## Earlier milestones

| Setting | Result |
|---|---|
| Base paper reproduction (Python) | QLFR end-to-end delay within 0.005–0.022 s of the paper at all 9 densities ([doc 01](docs/01_base_paper_reimplementation.md)) |
| LAQR, Python (fading, no MAC) | +6.9 PDR points and 1.47× lifetime on fresh seeds ([doc 05](docs/05_final_protocol_LAQR.md)) |
| Collision-aware estimator, ns-3 | Beacon-based estimates miss data-time collisions; overhearing-based estimation fixes it ([doc 06](docs/06_ns3_port.md), [doc 08](docs/08_collision_aware_estimator.md)) |
| QLAR baseline | Implementation and diagnosis ([doc 11](docs/11_qlar_baseline.md)) |
| Fading | [doc 12](docs/12_fading_results.md) |

## Repository layout

| Folder | Contents |
|---|---|
| [`docs/literature_survey/`](docs/literature_survey/) | **[`literature_survey_IF5plus.xlsx`](docs/literature_survey/literature_survey_IF5plus.xlsx)**: 50 papers from IF ≥ 5 journals, colour-graded by relevance, every row verified against Crossref ([report](docs/literature_survey/verification_report.md)). [`scan_verified.md`](docs/literature_survey/scan_verified.md): 125 of 155 broad-scan papers verified. [`sota_search/`](docs/literature_survey/sota_search/): reproducible state-of-the-art and patent searches. |
| [`docs/`](docs/) | Vision board, numbered technical reports 01–10, from base-paper reproduction to the runbook |
| [`docs/reviews/`](docs/reviews/README.md) | Week-by-week progress posts and the seven-review plan |
| [`docs/paper/`](docs/paper/) | Paper outline (source of every number) and related-work draft |
| [`qlfr_repro/`](qlfr_repro/) | Python simulator: faithful QLFR, baselines (DBR, EEDBR, DVOR, QELAR), LAQR, all ablations, tests ([README](qlfr_repro/README.md)) |
| [`ns3_port/`](ns3_port/) | ns-3.44 program running QLFR, LAQR and LAQR-CA over the UAN stack (ALOHA / UanMacCw), evaluation scripts, results and the [GUI](ns3_port/gui/README.md) |
| [`data/uwa_channels_sample/`](data/uwa_channels_sample/README.md) | Sample of the measured Underwater Acoustic Channel Library (CC BY 4.0): gain series, raw impulse response excerpt, noise files |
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
