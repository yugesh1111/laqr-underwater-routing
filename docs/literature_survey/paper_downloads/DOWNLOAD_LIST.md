# PDFs needed for the LAQR-E paper

This list is also in the survey workbook: `literature_survey_IF5plus.xlsx`, sheet **"PDFs to download"**.

- IEEE links need the college IEEE Xplore login: open the link on campus or through the library proxy, then click "PDF".
- Save each file under the name given, in `docs/literature_survey/paper_downloads/pdfs/`. That folder is not tracked in git, because of publisher copyright.


## 1 - Required

| # | Paper | Venue | DOI link | Free link | Access | Save as | Why |
|---|---|---|---|---|---|---|---|
| 1 | Efficient Opportunistic Routing in UASNs Using Dual-Time-Scale Learning: Fast LNB-2 and Slow Q-Learning (LQ-T2OR) (2026) | IEEE Trans. Green Commun. Netw., vol. 10, pp. 3527-3540 | https://doi.org/10.1109/TGCN.2026.3707821 | - | IEEE Xplore (college login) | `LQT2OR_TGCN2026.pdf` | New primary competitor; we must re-implement it in ns-3 |
| 2 | Link Quality-Aware Routing Protocol for Underwater Wireless Sensor Networks: A Reinforcement Learning Approach (LQARP) (2026) | IEEE Internet Things J., vol. 13, pp. 39561-39576 | https://doi.org/10.1109/JIOT.2026.3706332 | - | IEEE Xplore (college login) | `LQARP_JIOT2026.pdf` | Same claim as ours (link-quality RL routing) in QLFR's own journal; novelty must be stated against it |
| 3 | Anypath Routing Protocol Design via Q-Learning for Underwater Sensor Networks (QLFR) (2021) | IEEE Internet Things J., vol. 8, no. 10 | https://doi.org/10.1109/JIOT.2020.3042901 | https://arxiv.org/pdf/2002.09623 | IEEE Xplore (college login); arXiv free | `QLFR_IEEE_JIOT2020.3042901.pdf` | Base paper, final IEEE version (we have the arXiv copy) |

## 2 - Recommended

| # | Paper | Venue | DOI link | Free link | Access | Save as | Why |
|---|---|---|---|---|---|---|---|
| 4 | IR2P: RL routing with integrated power control for UWSNs (2026) | IEEE Internet Things J., 2026 | https://doi.org/10.1109/JIOT.2026.3661284 | - | IEEE Xplore (college login) | `IR2P_JIOT2026.pdf` | Recent RL routing with power control in IoTJ; related work and possible extra baseline |
| 5 | Pareto-Constrained Q-Learning Routing for UWSNs (2026) | IEEE Internet Things J., 2026 (early access) | https://doi.org/10.1109/JIOT.2026.3746298 | - | IEEE Xplore (college login) | `ParetoQ_JIOT2026.pdf` | Multi-objective Q-learning routing, IoTJ 2026; related work |
| 6 | DVHVOR: Dynamic virtual heat fields based void-avoidance opportunistic routing (2026) | IEEE Internet Things J., 2026 | https://doi.org/10.1109/JIOT.2026.3677469 | - | IEEE Xplore (college login) | `DVHVOR_JIOT2026.pdf` | Void-avoidance opportunistic routing, IoTJ 2026; related work |
| 7 | HRT-TCOR: time-reversal cross-layer opportunistic routing (2026) | IEEE Internet Things J., 2026 | https://doi.org/10.1109/JIOT.2025.3646705 | - | IEEE Xplore (college login) | `HRTTCOR_JIOT2026.pdf` | Cross-layer opportunistic routing with suppression, IoTJ 2026; related work |
| 8 | LQSLR: link quality and stability layered routing for UWSNs (2026) | Computer Networks, 2026 | https://doi.org/10.1016/j.comnet.2026.112717 | - | ScienceDirect (college login) | `LQSLR_ComNet2026.pdf` | Link quality + stability routing, Computer Networks 2026 (target journal) |
| 9 | Bargaining-game opportunistic routing for UASNs (2025) | IEEE Trans. Commun., 2025 | https://doi.org/10.1109/TCOMM.2025.3571905 | - | IEEE Xplore (college login) | `BargainOR_TCOM2025.pdf` | Game-theoretic relay-set selection, IEEE TCOM; related work on candidate sets |
| 10 | Environment-tolerant trust opportunistic routing based on RL for UASNs (2025) | IEEE Trans. Mobile Comput., 2025 | https://doi.org/10.1109/TMC.2025.3540774 | - | IEEE Xplore (college login) | `TrustOR_TMC2025.pdf` | RL candidate-set sizing (closest idea to our per-hop list sizing), IEEE TMC |
| 11 | ORENC: network coding plus distributed opportunistic routing (2026) | IEEE Sensors J., vol. 26, 2026 | https://doi.org/10.1109/JSEN.2025.3633275 | - | IEEE Xplore (college login) | `ORENC_JSEN2026.pdf` | Same group as QLAR; listening mechanism without control packets |

## 3 - From IEEE ComSoc digest Aug 2026

| # | Paper | Venue | DOI link | Free link | Access | Save as | Why |
|---|---|---|---|---|---|---|---|
| 12 | Underwater Acoustic Channel Simulator Based on Transferable Generative Adversarial Network (2026) | IEEE Trans. Cogn. Commun. Netw., vol. 12, pp. 9367-9382 | https://doi.org/10.1109/TCCN.2026.3705810 | - | IEEE Xplore (college login) | `UWAChannelGAN_TCCN2026.pdf` | Data-driven acoustic channel simulator; cite next to our measured-channel section |
| 13 | Explainable AI-Driven Intrusion Detection and Blockchain-Based Trust Evolution for Secure Routing in Underwater Sensor Networks (2026) | IEEE Open J. Commun. Soc., vol. 7, pp. 9352-9374 | https://doi.org/10.1109/OJCOMS.2026.3717107 | https://doi.org/10.1109/OJCOMS.2026.3717107 | Open access | `XAITrust_OJCOMS2026.pdf` | Secure/trust routing in UWSNs; related work (out of scope for comparison) |
| 14 | Multi-Agent Deep Contrastive Reinforcement Learning-Based Energy-Efficient Routing for Internet of Things (2026) | IEEE Trans. Green Commun. Netw., vol. 10, pp. 3298-3311 | https://doi.org/10.1109/TGCN.2026.3700255 | - | IEEE Xplore (college login) | `MADCRL_TGCN2026.pdf` | Multi-agent RL energy-efficient routing (IoT), same journal as LQ-T2OR; related work |

## 4 - Already have / open access

| # | Paper | Venue | DOI link | Free link | Access | Save as | Why |
|---|---|---|---|---|---|---|---|
| 15 | A Q-Learning-Based Link-Aware Routing Protocol for UWSNs (QLAR) (2025) | J. Mar. Sci. Eng., 13(12), 2374 | https://doi.org/10.3390/jmse13122374 | https://www.mdpi.com/2077-1312/13/12/2374/pdf | Open access (received) | `QLAR_JMSE2025.pdf` | 2025 competitor; implemented as baseline (PDF received) |
| 16 | Underwater Acoustic Channel Library (2026) | arXiv:2609.03207; data Zenodo | https://doi.org/10.5281/zenodo.21287414 | https://arxiv.org/pdf/2609.03207 | Open access | `UWAChannelLibrary_arXiv2026.pdf` | Measured channel dataset used in our paper |
| 17 | QDER: Q-learning distributed energy-efficient routing (2026) | Entropy 28(3) 346 | https://doi.org/10.3390/e28030346 | https://www.mdpi.com/1099-4300/28/3/346/pdf | Open access | `QDER_Entropy2026.pdf` | Q-learning energy/depth/link-quality reward; related work |
| 18 | Survey of underwater networking performance evaluation (npj Wireless Technology) (2026) | npj Wireless Technology, Nov 2026 | - | https://www.nature.com/articles/s44459-026-00091-6.pdf | Open access | `npj_survey2026.pdf` | Survey with performance-evaluation perspective; cite for positioning |

## 5 - Classic baselines

| # | Paper | Venue | DOI link | Free link | Access | Save as | Why |
|---|---|---|---|---|---|---|---|
| 19 | DBR: Depth-Based Routing for Underwater Sensor Networks (2008) | NETWORKING 2008, LNCS | https://doi.org/10.1007/978-3-540-79549-0_7 | - | Springer (college login) | `DBR_Yan2008.pdf` | Depth-based routing baseline (implemented) |
| 20 | QELAR: A Machine-Learning-Based Adaptive Routing Protocol for UWSNs (2010) | IEEE Trans. Mobile Comput., 2010 | https://doi.org/10.1109/TMC.2010.28 | - | IEEE Xplore (college login) | `QELAR_Hu2010.pdf` | First Q-learning UASN routing (implemented in Python) |
| 21 | CARMA: Channel-Aware RL-Based Multi-Path Adaptive Routing for UWSNs (2019) | IEEE J. Sel. Areas Commun., 2019 | https://doi.org/10.1109/JSAC.2019.2933968 | https://ece.northeastern.edu/fac-ece/basagni/papers/DiValerioLPPSB19.pdf | Free copy | `CARMA_JSAC2019.pdf` | RL multi-path routing with channel awareness |
