# Research Dossier: State of the Art, Novelty, Evidence, Publication and Patent Plan

**Date:** 7 Nov 2026.
- **Owner:** Amritha S (GitHub `Amritha902`).
- **Repository:** `Amritha902/underwater` (public).
- **Scope:** this document ties together everything built in the repository, says honestly where the work stands against the 2024–2026 literature, and sets out what is needed for a top-tier journal and what remains possible for a patent.

All citations below were retrieved from Crossref, the arXiv API or the verified survey files in this repository (`literature_survey/`), and carry their DOI or arXiv identifier. Raw search outputs are in `literature_survey/sota_search/`.

---

## 1. One-page summary

| Question | Answer |
|---|---|
| **Problem** | Underwater acoustic sensor networks (UASNs) route packets over slow, lossy, collision-prone acoustic links on batteries that cannot be recharged. Q-learning *anypath* routing, where several ranked forwarders coordinate by holding times (base paper QLFR, IEEE IoTJ 2021), is a strong recent approach. How many forwarders to use per hop decides both reliability and energy. |
| **Gap** | QLFR sizes its forwarder list globally from end-to-end PDR feedback. In ns-3 with a real MAC that feedback never reaches its threshold, so the list sits at its cap. Beacon-based link estimates (ETX-style) miss correlated data-time collisions, so reliability-targeted list sizing under-provisions badly (−23 to −45 PDR points in our ns-3 runs). |
| **Our proposal** | **LAQR-CA**: QLFR's Q-learning and holding time, plus (i) a link-quality term in the reward, (ii) per-hop candidate lists sized to a reliability target ρ, and (iii) a **rank-attributed implicit-ACK estimator**. It learns each candidate's *data-time* reception probability from which candidate is heard forwarding first, with no extra packets. Optional: one implicit-ACK retransmission. |
| **Evidence** | Python (no MAC, fading): beacon-LAQR beats QLFR on PDR (+5–7 points) and lifetime (1.5–1.7×) at P_th = 0.90. ns-3 (ALOHA and UanMacCw, collisions): the new estimator closes LAQR's gap (+22 to +45 points) and **matches** QLFR. With retransmission it beats QLFR + R by +2.2 to +3.2 points under carrier sensing. |
| **Honest novelty level** | Incremental but real. The estimator's rank-censoring idea was not found in the literature or in patents searched. Candidate-set sizing, ETX, implicit ACKs and link-correlation-aware opportunistic routing all have prior art (Section 3). |
| **Publication readiness** | Not yet ready for IEEE IoTJ / TMC / TWC. It needs the items in Section 6 (about 4–6 weeks of work). Mid-tier venues (*Computer Networks*, *Ad Hoc Networks*, *IEEE Sensors J.*, *JMSE*) are realistic after Section 6.1. |
| **Patent** | The repository is public, and the user chose to publish everything, including the estimator. Outside the US, novelty is very likely lost. In the US, the inventor's own disclosure starts a 12-month grace period (35 U.S.C. §102(b)(1)(A)). Section 7 has the details; **consult a patent attorney before relying on this.** |

---

## 2. Where the field is (2024–2026)

### 2.1 Reinforcement-learning routing for UASNs (very active)

| Work | Venue / year | What it does | Identifier |
|---|---|---|---|
| QLFR (Zhou, Cao, Xiang), **our base** | IEEE IoTJ 2021 | Q-learning anypath, holding time, global multipath suppression | doi:10.1109/JIOT.2020.3042901 |
| Service-aware Q-learning routing (Zhang, Chen, Xie) | *Computer Networks* 2025 | Service-differentiated Q-routing | doi:10.1016/j.comnet.2024.110986 |
| Q-learning link-aware routing (Li, Wu, Zhu, Ren) | *JMSE* 2025 | Link-expiry prediction drives neighbour maintenance | doi:10.3390/jmse13122374 |
| Lightweight energy- and link-aware Q-routing (Zradgui et al.) | CommNet 2025 | Link term in the reward | Crossref (see `sota_search/digest.md`) |
| SQMCR, Stackelberg Q-learning cooperative routing | IEEE Access 2024 | Game + Q-learning, multi-hop cooperation | doi:10.1109/access.2024.3391386 |
| Bargaining-game opportunistic routing (Wang et al.) | IEEE Trans. Commun. 2025 | Game-theoretic forwarder selection | doi:10.1109/tcomm.2025.3571905 |
| Reliable cluster-based opportunistic routing (Zhu, Boukerche et al.) | *Computer Networks* 2024 | Cluster-based opportunistic routing reliability | doi:10.1016/j.comnet.2024.110622 |
| EVAOR (Mai, Zhu, Boukerche, Yang) | IEEE ISCC 2025 | Void-avoidable opportunistic routing | Crossref (`sota_search/`) |
| LQSLR (Du et al.) | *Computer Networks* 2026 | Link-quality and stability-based layered routing | doi:10.1016/j.comnet.2026.112717 |
| EFRL (Fazli, Ji) | IEEE INFOCOM 2026 | RL dynamic range allocation for acoustic routing | Crossref (`sota_search/`) |
| QTRU (Khoshvaght et al.) | *Eng. Appl. AI* 2025 | Q-learning tree routing | doi:10.1016/j.engappai.2025.110753 |

**Trend.** Almost every new protocol adds terms to a Q-learning reward (energy, depth, link, void, service), and evaluation is mostly in custom MATLAB or Python simulators without a real MAC. Few papers ask how many forwarders to use per hop, and almost none check results under MAC collisions.

### 2.2 Candidate-set selection and sizing in opportunistic routing

| Work | Venue / year | Relevance | Identifier |
|---|---|---|---|
| ExOR (Biswas, Morris) | SIGCOMM 2005 | Origin of opportunistic routing | doi:10.1145/1080091.1080108 |
| Optimal constrained candidate selection (Cacciapuoti et al.) | GLOBECOM 2010 | Candidate-set optimisation | doi:10.1109/glocom.2010.5683490 |
| Candidate selection algorithms (Darehshoorzadeh et al.) | *Computer Networks* 2011 | Candidate-set models | doi:10.1016/j.comnet.2011.06.009 |
| PRO (Li et al.) | IEEE/ACM ToN 2018 | **Minimum candidate count meeting a delivery requirement** (VANET) | doi:10.1109/TNET.2018.2852220 |
| Path-diversity opportunistic routing for UWSN | *Sensors* 2018 | Candidate-set size vs path reliability (underwater) | doi:10.3390/s18041293 |
| **Adaptive candidate-set size via extended Q-learning** (Naderi, Ghanbari, Arghavani) | *Computer Networks* 2026 | **Q-learning tunes the candidate-set size** (VANET) | doi:10.1016/j.comnet.2026.112123 |
| RLFS-OR (Lata, Kang) | *Electronics* 2026 | RL forwarder selection (WSN) | doi:10.3390/electronics15050910 |
| Redundancy-aware candidate coordination | IEEE WCNC 2026 | Redundancy vs delay in candidate coordination | Crossref (`sota_search/`) |

### 2.3 Link estimation and correlated losses

| Work | Venue / year | Relevance | Identifier |
|---|---|---|---|
| ETX (De Couto, Aguayo, Bicket, Morris) | MobiCom 2003 | Beacon-based delivery estimation (LAQR v1 uses this) | classic |
| Biased link sampling in data-driven link estimation (Zhang, Sang, Arora) | WICON 2008 | Data-traffic estimators are biased | doi:10.4108/icst.wicon2008.4882 |
| **Link-correlation-aware opportunistic routing** (Basalamah, Kim, Guo) | IEEE INFOCOM 2012 | **Correlated losses break the independence assumption in candidate selection** | doi:10.1109/infcom.2012.6195754 |
| Optimised link-correlation model for OR (Kamari, Bag-Mohammadi) | IEEE Commun. Lett. 2018 | Same issue | doi:10.1109/lcomm.2018.2875085 |
| DSEE-based anypath routing with precise link estimation (Nourzad, Krishnamachari) | IEEE ICMLCN 2024 | Bandit link estimation inside anypath | Crossref (`sota_search/`) |

### 2.4 MAC and collision handling underwater (relevant to Section 5)

UPNC-MAC (IEEE IoTJ 2025, doi:10.1109/jiot.2025.3611652); interference-aware collision-free MAC (ACM TOSN 2025, doi:10.1145/3724121); delay-aware MARL MAC (IEEE IoTJ 2025, doi:10.1109/jiot.2025.3595133); RACA-MAC, routing-aware collision avoidance (*Applied Sciences* 2026, doi:10.3390/app162010033). The MAC community is moving toward routing-aware MACs; our estimator is the mirror image, a *MAC-aware routing* metric.

### 2.5 Simulators

Aqua-Sim FG (IEEE IoTJ 2025; arXiv:2410.20698) and DESERT are the main research simulators; ns-3's UAN module is the standard open baseline. Our ns-3 port (`ns3_port/`) is open and fully scripted.

---

## 3. Novelty: what is ours and what is not

| Element | Prior art | Our status |
|---|---|---|
| Q-learning anypath with holding times | QLFR 2021, QELAR 2010 | **Not ours** (base) |
| Link term in the Q-reward | Several 2025–2026 UASN papers | **Not new** |
| Per-hop list sized to a reliability target 1 − Π(1 − p) ≥ ρ | PRO 2018 (VANET); EPA-based UASN schemes; Naderi 2026 (Q-learned size, VANET) | **Not new as an idea.** New only in its *combination* with Q-learning anypath UASN routing |
| **Rank-attributed (censored) implicit-ACK estimation of each candidate's data-time reception from the order of overheard forwards, used to size the list** | Not found in the Crossref and patent searches (Section 2, `sota_search/targeted_prior_art.json`); nearest are passive/overhearing link estimation and data-driven estimation bias (Zhang 2008) | **Plausibly new: the core technical contribution** |
| Evidence that beacon estimates under-provision reliability-targeted lists under MAC collisions, quantified (−23 to −45 points), and closed by the estimator | Link correlation is known (Basalamah 2012); not quantified for UASN anypath in ns-3 | **New empirical finding** |
| Negative result: Double Q-learning's gain under noisy links equals estimator smoothing | Not found | **New, modest** |
| Methodological finding: round-boundary truncation biased ns-3 results by about 30 points | Not found | **Useful note** |

**One-sentence contribution:** *a zero-overhead, collision-aware link estimator for holding-time anypath routing, which infers each forwarder's data-time reception from the order of overheard forwards and lets reliability-targeted per-hop candidate sets work under real MAC collisions, where beacon-based estimates fail.*

---

## 4. Everything that was built, and how it fits together

```
literature_survey/  ── 50-paper IF≥5 sheet (Crossref-verified 50/50) + 155-entry scan (125 verified)
        │                + reproducible SOTA/patent searches
        ▼
qlfr_repro/ (Python, no MAC, Rayleigh/BPSK + shadowing)
   ├─ faithful QLFR (paper Figs 6–15 reproduced; delay within 0.005–0.022 s)    docs/01
   ├─ DQ-EVDR v2 ablation → adaptive lists carry the gain, Double Q does not   docs/03
   ├─ shadowing ablation → DQ gain = smoothing                                  docs/04
   └─ LAQR final (tuned seeds 100–104, eval 0–9, confirm 200–209)              docs/05
        ▼
ns3_port/ (ns-3.44 UAN: Thorp, BPSK PER, ALOHA / UanMacCw, energy model)
   ├─ calibrated 150 m range; round-boundary bias found and fixed               docs/06, 07
   ├─ LAQR loses 23–45 PDR points under collisions (beacon estimator)           docs/06
   ├─ UanMacRc shown unusable (single-gateway MAC)                              docs/06
   └─ LAQR-CA estimator closes the gap; LAQR-CA+R ≥ QLFR+R                       docs/08
        ▼
paper/02_related_work.md (draft) · docs/09 (this dossier)
```

**Reproducibility:**
- Every result has a script, fixed seeds and a CSV.
- Tuning seeds (100–104 Python; 101–103 ns-3) are always separate from evaluation seeds (0–9) and confirmation seeds (200–209).
- Default ns-3 runs reproduce the committed CSV rows exactly.

---

## 5. Key results to put in a paper

| Setting | Comparison | ΔPDR | Lifetime | Source |
|---|---|---|---|---|
| Python, paper channel | LAQR vs QLFR (P_th = 0.90) | +0.069 ± 0.009 | 1.47× | docs/05 (fresh seeds) |
| Python, σ = 8 dB shadowing | LAQR vs QLFR (P_th = 0.90) | +0.009 ± 0.016 | 2.19× | docs/05 |
| ns-3 ALOHA, spread-out traffic | LAQR (beacon) vs QLFR | −0.228 ± 0.014 | 1.85× | docs/06 |
| ns-3 ALOHA, spread-out traffic | **LAQR-CA vs QLFR** | −0.007 ± 0.009 (n.s.) | 1.00× | docs/08 |
| ns-3 ALOHA, spread-out traffic | **LAQR-CA+R vs QLFR + R** | **+0.025 ± 0.007** | 0.94× | docs/08 |
| ns-3 ALOHA, simultaneous traffic | LAQR-CA vs LAQR (beacon) | **+0.454 ± 0.008** | 0.53× | docs/08 |
| ns-3 UanMacCw, spread-out traffic | **LAQR-CA+R vs QLFR + R** | **+0.032 ± 0.004** | 0.88× | docs/08 §4b |
| ns-3 UanMacCw, simultaneous traffic | **LAQR-CA+R vs QLFR + R** | **+0.022 ± 0.008** | 0.95× | docs/08 §4b |

---

## 6. Plan for a top-tier journal (IEEE IoTJ / IEEE TMC / IEEE TWC)

Reviewers at these venues will ask for the items below. The estimates assume one person.

### 6.0 What week 8 established (`reviews/week08_…`, `ns3_port/results/ns3_summary_sweeps.md`)

- **The estimator is biased low by 0.17–0.22** (2.6 million samples against ns-3 ground truth). The main cause is forwards that happened but that the sender did not hear (16–23% of samples).
- **Consequence:** at light load (1–2 sources), LAQR-CA keeps lists long. It delivers more than QLFR (+7.0 points at 2 sources) but uses about 20% more energy. At heavy load the two are equal.
- **So the first required item is a bias-corrected estimator:** model the sender's overhearing probability and divide it out, then validate against the existing ground-truth logging. That is the step from "more reliable" to "more reliable *and* cheaper".

### 6.1 Required (about 3–4 weeks)

1. **LAQR-CA in the Python fading channel** (σ = 0/4/8 dB). This shows the estimator keeps LAQR's Python-sim advantage where links fade rather than collide. That is the key claim: *one mechanism, best or equal in both regimes*.
2. ~~LAQR-CA under `UanMacCw`~~ (done, `08_…` §4b). Still to do: a slotted or TDMA-like MAC, if feasible.
3. **More baselines in ns-3:** DBR, EEDBR, VBF and QELAR, plus at least one 2024–2026 RL opportunistic router re-implemented from its paper.
4. **Ablation of the estimator:** per-link only vs node-level calibration only vs both; sensitivity to β_d, W and minDataSamples.
5. **Analysis:** a short proposition that the rank-censored estimator is unbiased when overhearing is reliable, and conservatively biased otherwise, with the bias expression; then validate the bias numerically with the simulator's ground truth.
6. **Mobility and density sweeps** (v = 1–5 m/s; 100–500 nodes) and void-prone sparse layouts.

### 6.2 Strongly recommended (about 2 weeks)

7. A realistic channel: a Bellhop-derived range-dependent loss in ns-3, or the Aqua-Sim FG channel.
8. Release the code with a DOI (Zenodo) for the reproducibility badge.
9. Fill the related-work **[TBC]** items by reading each full text.

### 6.3 Venue ladder

| Tier | Venue | Fit |
|---|---|---|
| Top | IEEE IoTJ (QLFR's venue), IEEE TMC, IEEE TWC | After 6.1 + 6.2 |
| Strong | *Computer Networks*, *Ad Hoc Networks*, IEEE Sensors J. | After 6.1 |
| Domain | *JMSE*, *Ocean Engineering* | After 6.1 items 1–3 |

---

## 7. Patent position (not legal advice)

- **Status:** the repository is public. LAQR v1 (beacon-based ETX link term with reliability-targeted per-hop lists) has been public since 1–3 Nov 2026. The collision-aware estimator became public when this commit was pushed (7 Nov 2026), by the owner's explicit choice.
- **Outside the US** (India, Europe, China): a patent needs *absolute novelty* at the filing date. Public disclosure before filing will very likely bar a patent on the disclosed method. India's grace provisions (Patents Act §§29–32) cover narrow cases, such as disclosure to a learned society or a government-notified exhibition, which a GitHub repository is unlikely to fit.
- **United States:** the inventor's own public disclosure starts a 12-month grace period (35 U.S.C. §102(b)(1)(A)). A US application for the estimator would need to be filed by about **7 Nov 2027**, and for LAQR v1 by about **1 Nov 2027**.
- **Draft claim idea for an attorney to assess:** *a method in which a node broadcasting a packet to an ordered set of candidate forwarders, coordinated by rank-dependent holding times, (a) determines the first candidate whose forwarding of the packet it overhears, (b) records a reception failure for each higher-ranked candidate and a reception success for that candidate, leaving lower-ranked candidates unrecorded, (c) maintains per-candidate reception estimates from those records, and (d) selects the number of candidates for later packets so that the estimated probability that at least one receives exceeds a target, optionally re-broadcasting when no forward is overheard.*
- **Obviousness risk:** an examiner could combine overhearing-based acknowledgement, ExOR-style ordered forwarding and PRO-style candidate counts. The non-obvious argument is the censoring logic that makes the estimate unbiased under suppression. Earlier implicit-ACK estimators were biased by suppression, as our own first attempt showed (`03_…`, bug 1).
- **Recommendation:** see a registered patent agent this month if a patent matters. Bring this dossier, `08_…` and the commit history as the disclosure record.

---

## 8. Limitations to state openly

- Simulation only; no sea trial.
- ns-3 UAN has no small-scale fading.
- Absolute ns-3 delivery (0.7–0.9) reflects a single collision domain with an ALOHA MAC.
- Several QLFR constants absent from the paper were assumed or calibrated (`01_…`, Section 4).
- EEDBR, DVOR and QELAR in Python are approximations.
- Survey impact factors were not re-verified in this pass: Clarivate JCR is paywalled and has no open API. Titles, authors, years, journals and links were all verified against Crossref (50/50). Check the impact factors against the current JCR release before citing them in a submission.
