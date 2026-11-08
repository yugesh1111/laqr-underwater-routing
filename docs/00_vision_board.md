# Vision board

The illustrated version is [`vision_board.html`](vision_board.html): download it and open it in a browser. This page has the same content as text.

## The idea in two lines

Every underwater node forwards packets toward the surface through a **ranked list of neighbours** (Q-learning, from the base paper QLFR). **Ours (LAQR-CA)** decides **how many neighbours each hop needs**. Each node learns how often every neighbour *really* receives data, by noticing which neighbour it hears re-forwarding first, so lists are just long enough even when packets collide.

## Concepts

| Term | Meaning |
|---|---|
| UASN | Sensors in a 3-D underwater volume sending data to surface sinks. Sound travels at about 1,500 m/s, bandwidth is a few kbit/s, and batteries are hard to replace |
| Anypath / opportunistic routing | A packet names several candidate forwarders. The best-ranked one that receives it forwards first; the others overhear and stay quiet (holding time) |
| Q-learning routing | Nodes learn a value per neighbour from rewards (depth progress, residual energy) and rank candidates by it |
| Candidate-list size | Too few candidates and packets are lost; too many and energy is wasted. **This is the knob we work on** |

## What the literature says

- Q-learning and deep-RL routing for UASNs is the most active line (2024–2026). Most papers add terms to a reward.
- Base paper **QLFR** (IEEE IoTJ 2021) sets its list length **globally** from end-to-end feedback.
- Sizing a candidate set to a reliability target exists in vehicular networks (PRO 2018; Naderi et al. 2026).
- Correlated losses break the independence assumption (Basalamah et al., INFOCOM 2012).
- Most RL routers are evaluated **without a MAC layer**.

## Our novelty (honest)

| Element | Status |
|---|---|
| Q-learning anypath + holding time | Base paper, not ours |
| Link term in the reward; reliability-target list size | Prior art exists; ours is the combination for UASNs |
| **Rank-attributed implicit-ACK estimator** (data-time reception from the order of overheard forwards, zero overhead) | Not found in the literature or patents searched |
| Quantified failure of beacon estimates under MAC collisions | New empirical finding |
| Double Q-learning's gain equals estimator smoothing | Negative result |

## Software (no hardware)

ns-3.44 (C++, UAN module) · Python 3 with NumPy, pandas and matplotlib · a browser for the GUI · NetAnim (optional) · Crossref and arXiv APIs · Git and GitHub.

## Where to see ns-3

- **Live:** `python3 ns3_port/gui/live.py --ns3 /path/to/ns-3`
- **Video:** `ns3_port/gui/ns3_simulation.mp4`
- **Replay:** `ns3_port/gui/viewer.html`
- **NetAnim:** `ns3_port/gui/laqr_ca_netanim.xml`

## Evidence so far

| Setting | Result |
|---|---|
| QLFR reproduction | Delay within 0.005–0.022 s of the paper |
| Python (no MAC): LAQR v1 vs QLFR | +6.9 PDR points, 1.47× lifetime |
| ns-3 (collisions): LAQR v1 vs QLFR | −23 to −45 PDR points |
| ns-3: LAQR-CA vs LAQR v1 | +22 to +45 PDR points |
| ns-3: LAQR-CA vs QLFR | Equal (ALOHA and UanMacCw) |
| ns-3 UanMacCw: LAQR-CA+R vs QLFR+R | +3.2 / +2.2 PDR points |
| Mobility 1–5 m/s: LAQR-CA+R vs QLFR+R | +3.1 to +4.0 PDR points |
| Light load (2 sources): LAQR-CA vs QLFR | +7.0 PDR points, but 1.21× energy |
| Estimator vs ns-3 ground truth | Biased low by 0.17–0.22, mainly from forwards the sender fails to hear |

## Seven reviews

1. **Review 1 (done):** domain, survey, gap, base paper (weeks 1–2).
2. **Review 2 (done):** QLFR reproduced; first design and ablation (weeks 3–4).
3. **Review 3 (ready):** LAQR v1; ns-3 port and audit (weeks 5–6).
4. **Review 4 (ready):** LAQR-CA; baselines and sweeps (weeks 7–8).
5. **Review 5 (month 4):** bias-corrected estimator (theory and ns-3 validation), a strong 2024–26 baseline, the Python fading run, live demo.
6. **Review 6 (month 5):** paper submitted; patent decision.
7. **Review 7 (month 6):** final report, demo, reproducibility package.

Details: [`../reviews/`](../reviews/README.md) · [`10_runbook.md`](10_runbook.md) · [`09_research_dossier.md`](09_research_dossier.md)
