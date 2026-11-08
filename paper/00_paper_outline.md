# Paper outline: sources of every claim, and what is still missing

**Working title:** *Collision-Aware Candidate Sets for Q-Learning Anypath Routing in Underwater Acoustic Sensor Networks*

**Target:** IEEE Internet of Things Journal (QLFR's venue), IEEE TMC or IEEE TWC after the Review 5 items. *Computer Networks* or *Ad Hoc Networks* otherwise.

Status markers: ✅ exists in the repository · 🟡 partly exists · ❌ to do.

## Abstract (draft, to be revised once the Review 5 items are in)

Q-learning anypath routing lets underwater sensor nodes forward packets through a ranked list of candidate neighbours coordinated by holding times. How many candidates each hop needs governs both reliability and energy, yet existing routers size the list globally from end-to-end feedback, or from link estimates that assume independent losses.

We show, in ns-3 with real acoustic MAC layers, that link estimates learned from beacons miss data-time collisions. A reliability-targeted router built on them delivers 23–45 points fewer packets than the base protocol.

We propose a zero-overhead, rank-attributed implicit-acknowledgement estimator. It exploits the ordering that holding times impose: the first overheard forwarder succeeded, higher-ranked candidates failed, and lower-ranked ones are censored. This lets every hop learn its candidates' data-time reception and size its list to a target reliability.

Across 100–500 nodes, two MAC protocols, two traffic patterns and mobility of 1–5 m/s, the estimator closes the gap entirely. It matches QLFR when collisions dominate, and with one implicit-ACK retransmission it exceeds QLFR with the same retransmission by 2–3 points. In a fading-dominated channel the same list rule improves QLFR's delivery by 5–7 points and its lifetime by 1.5–1.7×. *(The fading result is currently for LAQR v1; replace it with LAQR-CA.)*

## Sections

| § | Content | Source | Status |
|---|---|---|---|
| I | Introduction: UASN routing constraints; anypath and Q-learning; the list-size question; contributions | `reviews/week01`, `docs/09` §1 | 🟡 write |
| II | Related work: RL routing for UASNs; candidate-set selection; link estimation and correlated loss; evaluation practice | `paper/02_related_work.md`, `docs/09` §2–3 | 🟡 fill the [TBC] items from full texts |
| III | System model: network, channel, MAC, energy; QLFR recap | `docs/01`, `docs/06` §1 | 🟡 write |
| IV-A | LAQR list rule and link-quality reward | `docs/05` §1 | ✅ |
| IV-B | Rank-attributed implicit-ACK estimator (algorithm, overhead) | `docs/08` §2, `CheckList` in `laqr-sim.cc` | ✅ |
| IV-C | **Analysis of the estimator:** an observation model (reception p, suppression, overhearing q); which quantities can be identified; bias of the naive estimator; a corrected estimator | ns-3 ground truth: `results/ns3_estimator_truth.csv`, `ns3_summary_sweeps.md` | ❌ **Review 5: the core of the contribution** |
| V-A | Setup: ns-3.44 UAN, calibration, seeds protocol (tuning / evaluation / confirmation) | `docs/06` §1–2, `docs/10` | ✅ |
| V-B | Main comparison: QLFR, LAQR v1, LAQR-CA, ±R, DBR; ALOHA and UanMacCw | `ns3_summary_ca.md`, `ns3_summary_ca_cw.md`, `ns3_summary_sweeps.md` | ✅ |
| V-C | Density, mobility and offered-load sweeps | `ns3_summary_sweeps.md` | ✅ (week 8) |
| V-D | Estimator accuracy against ground truth | `ns3_summary_sweeps.md` | ✅ data; ❌ corrected estimator |
| V-E | Fading-dominated regime (Python): LAQR-CA vs QLFR | — | ❌ Review 5 |
| V-F | Ablation, and the Double Q negative result | `docs/03`, `docs/04` | ✅ |
| V-G | A strong 2024–2026 RL baseline re-implemented | — | ❌ Review 5 |
| VI | Discussion: when per-hop sizing helps (light vs heavy collision regimes); limitations (simulation only, no small-scale fading in ns-3 UAN, ALOHA/CW only) | `docs/06` §4–5, `docs/08` §5 | 🟡 |
| VII | Conclusion | — | ❌ |

## Figures and tables

| # | Content | File |
|---|---|---|
| Fig. 1 | Holding-time anypath and the rank-attribution rule (diagram) | ❌ draw; reuse the idea from `vision_board.html` |
| Fig. 2 | Delivery vs energy, all protocols, ALOHA and CW | `ns3_port/results/ns3_eval_ca.png`, `ns3_eval_ca_cw.png` |
| Fig. 3 | PDR / delay / lifetime vs density | `ns3_port/results/ns3_eval.png` (add LAQR-CA) |
| Fig. 4 | Mobility, load, estimator accuracy | `ns3_port/results/ns3_sweeps.png` |
| Fig. 5 | Simulation snapshot | `ns3_port/gui/viewer_screenshot.png` |
| Table I | Related work comparison | `paper/02_related_work.md` |
| Table II | Simulation parameters | `docs/06` §1–2 |
| Table III | Paired results with 95% CIs | `docs/08` §4, §4b |

## Rules for writing it

1. Every number in the paper must come from a committed CSV through a committed script. `docs/10_runbook.md` §4 lists them.
2. State the negative results. They are part of the contribution, and reviewers trust them:
   - beacon-based LAQR fails under collisions;
   - Double Q-learning does not reduce bias;
   - LAQR-CA only ties QLFR in collision-dominated regimes.
3. Cite prior art for each component (`docs/09` §3), and claim only the estimator and the cross-MAC evidence as new.
