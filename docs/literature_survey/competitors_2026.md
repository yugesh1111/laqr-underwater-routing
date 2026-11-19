# Who we compete with: underwater learning-based routing, July 2025 – November 2026

Scan date: 19 Nov 2026. Method:
1. **Crossref**, journal articles published from 1 Jul 2025, 12 queries on underwater, UASN, UWSN and IoUT routing: reinforcement learning, Q-learning, opportunistic and anypath routing, link quality, mobility, void handling, ns-3. That gave 124 records with "routing/forwarding/relay" in the title.
2. **Semantic Scholar**: every paper that **cites QLFR** (Zhou, Cao, Xiang, IEEE IoTJ 2021, doi:10.1109/JIOT.2020.3042901). There are 75 citing papers, 24 of them from 2025 or later. A paper that cites QLFR is the most likely to compare against it, so these are our direct competitors.
3. Abstracts of the 31 closest papers were read, from Semantic Scholar's batch API.

Raw data: `sota_search/crossref_2025H2_2026.json`, `sota_search/qlfr_citers_2025on.json`, `sota_search/competitor_abstracts_2026.json`. The earlier verified scan (`scan_verified.md`, 125 entries) still holds for older work.

## Tier A: the protocols we must beat (implement in our ns-3, same scenarios and seeds)

| # | Protocol | Venue, date | Why it is a direct competitor | Get the PDF |
|---|---|---|---|---|
| A1 | **LQ-T2OR**: "Efficient Opportunistic Routing in UASNs Using Dual-Time-Scale Learning: Fast LNB-2 and Slow Q-Learning" | IEEE Trans. Green Communications and Networking, 2026 (early access) | **Proposed new base paper.** It is QLFR's own family: Q-learning, opportunistic candidate sets, distributed holding times. It adds a fast learner (LNB-2) that uses **two-hop common-neighbour evidence**, which is the "information beyond one hop" idea on our roadmap. It is the most recent protocol of this kind in a top venue (IEEE). | [doi.org/10.1109/TGCN.2026.3707821](https://doi.org/10.1109/TGCN.2026.3707821) · [NWPU record](https://pure.nwpu.edu.cn/en/publications/efficient-opportunistic-routing-in-uasns-using-dual-time-scale-le/) |
| A2 | **LQARP**: "Link Quality-Aware Routing Protocol for UWSNs: A Reinforcement Learning Approach" | IEEE Internet of Things Journal, Sep 2026 | The same claim as ours, link-quality estimation driving Q-learning routing under multipath loss, in QLFR's own journal. Our novelty claim has to be stated against it. It uses Aqua-Sim and five baselines. | [doi.org/10.1109/JIOT.2026.3706332](https://doi.org/10.1109/JIOT.2026.3706332) |
| A3 | **QLAR**: "A Q-Learning-Based Link-Aware Routing Protocol for UWSNs" | J. Marine Science and Engineering 13(12) 2374, Dec 2025 | It compares directly against QLFR in ns-3 and claims to beat it. It is mobility-aware, using link expiration time and adaptive hellos. **PDF already received.** | [doi.org/10.3390/jmse13122374](https://doi.org/10.3390/jmse13122374) (open access) |
| A0 | **QLFR** (existing base paper) | IEEE IoTJ 8(10), 2021 | Kept as the reference everyone compares against. | [arXiv:2002.09623](https://arxiv.org/abs/2002.09623) |

## Tier B: recent and relevant (related work; implement one more only if a reviewer asks)

| # | Protocol | Venue, date | One line | Link |
|---|---|---|---|---|
| B1 | IR2P: RL routing with integrated power control | IEEE IoTJ, Apr 2026 | Reward from energy, sink distance and link quality, plus convex power allocation across bands. Cited 3 times already. | [doi](https://doi.org/10.1109/JIOT.2026.3661284) |
| B2 | Pareto-Constrained Q-Learning Routing for UWSNs | IEEE IoTJ, 2026 (early access) | Multi-objective Q-learning. No abstract indexed yet. | [doi](https://doi.org/10.1109/JIOT.2026.3746298) |
| B3 | DVHVOR: dynamic virtual heat fields, void-avoidance opportunistic routing | IEEE IoTJ, Jun 2026 | Sink-driven heat field from hop count, energy and depth, with concurrent forwarding. | [doi](https://doi.org/10.1109/JIOT.2026.3677469) |
| B4 | HRT-TCOR: time-reversal cross-layer opportunistic routing | IEEE IoTJ, Mar 2026 | Cross-layer OR with reservation MAC and two-tier suppression. | [doi](https://doi.org/10.1109/JIOT.2025.3646705) |
| B5 | LQSLR: link quality and stability layered routing | Computer Networks, Aug 2026 | Link quality plus stability. | [doi](https://doi.org/10.1016/j.comnet.2026.112717) |
| B6 | Bargaining-game opportunistic routing | IEEE Trans. Communications, Nov 2025 | Game-theoretic relay set, with energy balance and void recovery. | [doi](https://doi.org/10.1109/TCOMM.2025.3571905) |
| B7 | Environment-tolerant trust opportunistic routing (RL) | IEEE Trans. Mobile Computing, Jul 2025 | RL candidate-set sizing ("too many forwarders waste energy and delay"), with trust. | [doi](https://doi.org/10.1109/TMC.2025.3540774) |
| B8 | QDER: Q-learning distributed energy-efficient routing | Entropy 28(3) 346, Mar 2026 | Energy, depth and link-quality reward. | [open PDF](https://www.mdpi.com/1099-4300/28/3/346/pdf) |
| B9 | LARP: link-awareness-based routing | J. Phys.: Conf. Ser. 3265, 2026 | Q-learning; reward from energy, progress and link quality. | [open PDF](https://iopscience.iop.org/article/10.1088/1742-6596/3265/1/012025/pdf) |
| B10 | QMIX-driven routing for dynamic UASNs | Scientific Reports, Oct 2026 | Multi-agent RL (CTDE). | [doi](https://doi.org/10.1038/s41598-026-74771-2) |
| B11 | D2PG-RP: DDPG routing | Scientific Reports, Apr 2026 | Deep RL; void and mobility terms. | [doi](https://doi.org/10.1038/s41598-026-49338-w) |
| B12 | IR2P-DLMH: Q-learning with incremental topology maintenance under ocean-current mobility | IEEE ICSPCC, Jul 2026 | Drift-projected link stability. | [doi](https://doi.org/10.1109/ICSPCC70129.2026.11754341) |
| B13 | ORENC: network coding plus distributed opportunistic routing | IEEE Sensors J. 26, Jan 2026 | From the same group as QLAR; uses a listening mechanism with no extra control packets. | [doi](https://doi.org/10.1109/JSEN.2025.3633275) |
| B14 | n-step DDQN with small-world routing | AEU Int. J. Electron. Commun., 2026 | Deep RL. | [doi](https://doi.org/10.1016/j.aeue.2026.156665) |
| B15 | Spatio-temporal graph prediction routing for mobile UANs | IEICE Trans. Commun., Nov 2026 | Mobility prediction. | [doi](https://doi.org/10.23919/transcom.2025ebp3155) |
| B16 | Temporal GNN + RL energy-aware routing | Ocean Engineering, Nov 2026 | GNN plus RL. | [doi](https://doi.org/10.1016/j.oceaneng.2026.128200) |

Surveys to cite for positioning:
- [npj Wireless Technology, Nov 2026](https://www.nature.com/articles/s44459-026-00091-6.pdf) (open access; performance-evaluation perspective).
- [Informatics, Oct 2026](https://doi.org/10.3390/informatics13100168).
- [ITC, void detection and repair survey, Jul 2026](https://doi.org/10.5755/j01.itc.55.2.43971).

Out of scope, so not compared:
- clustering and AUV-assisted collection (TGRAR, MO-CRP, CLARE);
- acoustic-optical hybrids (MAQ-OR);
- linear-chain topologies (QULR);
- security and trust-only schemes;
- metaheuristic clustering.

## What the field does, and where our gap is

1. **Everyone puts "link quality" into a Q-learning reward**: LQARP, IR2P, QDER, LARP, QMIX and D2PG-RP. None of these abstracts says how link quality is measured *on the data plane under anypath forwarding*. Typically it comes from beacon SNR, from received hello counts, or from a channel model. Our core contribution is rank-attributed, censored implicit-ACK estimation, and it addresses exactly this. Under anypath forwarding, an overheard forward from a lower-ranked candidate says nothing about whether the higher-ranked ones received the packet. That is the claim to make against Tier A.
2. **Candidate-set sizing is still a global or heuristic rule** (QLFR's P_th, B7's RL sizing, LQ-T2OR's holding-time suppression). Per-hop list sizing from learned per-link probabilities, which we have, is the second contribution.
3. **Two-hop evidence (LQ-T2OR)** is the newest idea in this family. If we beat LQ-T2OR with one-hop information, that is a strong result. If we do not, then combining our estimator with two-hop evidence is the natural next improvement, and we would credit them.
4. **Evaluation weaknesses common in this literature**:
   - binary range channels (QLAR: "binary range-based model", links assumed "symmetrical and reliable");
   - no fading;
   - 20–60 nodes;
   - no fresh-seed or held-out evaluation;
   - no lifetime/energy-per-delivered-packet split.

   Our ns-3 setup already has Thorp loss, ALOHA collisions and Rician/Rayleigh fading (validated 54/54), 100–500 nodes, paired confidence intervals on held-out seeds, and honest lifetime reporting. That is a methodological advantage reviewers will notice.

## Decision

- **New primary competitor: LQ-T2OR (IEEE TGCN 2026).** It is the most recent protocol in QLFR's exact family, from a top IEEE venue.
- **Secondary competitors: LQARP (IEEE IoTJ 2026) and QLAR (JMSE 2025).**
- **QLFR stays** as the reference.
- All three are re-implemented in our ns-3 from their papers. Every parameter a paper leaves unspecified is chosen once, in their favour where possible, and stated in our paper. They are evaluated on the same scenarios, seeds, channel (with and without fading) and statistics as LAQR-E.

**Target journals, in order:**
1. IEEE Internet of Things Journal (QLFR and LQARP were published there).
2. IEEE Transactions on Green Communications and Networking (LQ-T2OR).
3. Computer Networks / Ad Hoc Networks (Elsevier).
4. IEEE Sensors Journal / Ocean Engineering.

The first two need us to beat LQ-T2OR or LQARP with honest statistics. The others are realistic with the current results plus at least one 2026 baseline.

## PDFs needed from you

IEEE papers need your college's IEEE Xplore login: open the link on campus or through the library proxy, then click "PDF".
1. LQ-T2OR: https://doi.org/10.1109/TGCN.2026.3707821
2. LQARP: https://doi.org/10.1109/JIOT.2026.3706332
3. IR2P (optional): https://doi.org/10.1109/JIOT.2026.3661284
4. Pareto-constrained Q-learning (optional): https://doi.org/10.1109/JIOT.2026.3746298

Open access (no login):
- QDER: https://www.mdpi.com/1099-4300/28/3/346/pdf
- LARP: https://iopscience.iop.org/article/10.1088/1742-6596/3265/1/012025/pdf
- npj survey: https://www.nature.com/articles/s44459-026-00091-6.pdf
