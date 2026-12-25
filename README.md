# LAQR-E: Link-Aware Q-Learning Anypath Routing for Underwater Acoustic Sensor Networks

**Authors:** Amritha S ([@Amritha902](https://github.com/Amritha902), 23BEC1368) and Yugeshwaran P (23BEC1404). Guide: Dr. Sivakumar S, SENSE, VIT Chennai. Final-year capstone project (Project-II, 2026–27), being prepared for journal submission.

**Title:** Rank-Attributed Link Learning and Delivery Notices: Collision-Aware Candidate Sets for Q-Learning Anypath Routing in Underwater Acoustic Sensor Networks

## What this project is

Sensors on the seabed must send their readings to buoys at the surface. Underwater, radio does not work, so they use sound, and acoustic links are slow, lossy and collision-prone. Nodes also drift with currents, and batteries cannot be replaced. Packets therefore hop sensor to sensor, and each sensor must decide **which neighbours should forward each packet**.

- **Base paper:** QLFR (Zhou, Cao, Xiang, *IEEE Internet of Things Journal* 2021, doi:[10.1109/JIOT.2020.3042901](https://doi.org/10.1109/JIOT.2020.3042901)). It does Q-learning anypath routing with one global forwarder-list length.
- **Our protocol: LAQR-E, current version v6.** It keeps the anypath forwarding of QLFR and adds a recovery method (delivery notices from the buoys, open retries) and one Q-learning rule for the time to a buoy. See the next section.
- **Competitors:**
  - QLFR as published;
  - QLFR given the same recovery parts as ours;
  - QLFR+R (QLFR plus our retransmission);
  - QLFR-SR (QLFR plus our sparse beacons and retransmission);
  - **QLAR** (*J. Mar. Sci. Eng.*, Dec 2025), re-implemented from its paper;
  - DBR, plus Python baselines (EEDBR, DVOR, QELAR).

  - **LQ-T2OR** (IEEE TGCN 2026) and **LQARP** (IEEE IoTJ 2026), re-implemented from their full texts ([notes](docs/baselines/lqarp_lqt2or_notes.md)). On the density sweep without fading (10 unseen seeds, [results](ns3_port/results/ns3_eval_2026_heldout.csv)) the first LAQR-E delivers 0.95 at 300 and 500 nodes against 0.87 and 0.82 for LQ-T2OR with the same retry. At 100 nodes LQ-T2OR with the retry delivers most (0.83 against 0.79). Over all 8 scenarios with sea-measured fading ([summary](ns3_port/results/ns3_summary_2026.md)), LAQR-E delivers 0.90 against 0.71 for LQ-T2OR and 0.15 for LQARP. Given our retry, LQ-T2OR reaches 0.88, but at 2.2 times LAQR-E's energy and 0.42 times its first-node lifetime; with one or two sources it delivers up to 4.4 points more than LAQR-E.
- **Simulation:** ns-3.44 UAN module with Thorp path loss, ambient noise, ALOHA / UanMacCw collisions, Rician/Rayleigh fading (validated 54/54 against Monte-Carlo) and mobility (random walk or Gauss–Markov). Networks have 100–500 nodes. Every result uses seeds that were not used in development, with paired 95% confidence intervals.
- **Real-channel calibration:** measured sea-trial channels from the **Underwater Acoustic Channel Library**. See the dataset section below.

<!-- v6:start (written by a script from docs/reviews/review1/deck_facts.json) -->
## Current version: LAQR-E v6 (frozen 24 Dec 2026; [design and tests](docs/39_v6_design_and_tests.md), [base paper's settings](docs/41_notice_level_retest.md), [full tables](ns3_port/results/ns3_summary_v6.md))

**How it works.** The sender lists up to 6 shallower neighbours, ordered by their learned time to a buoy. They wait in turn, and the first that has the packet forwards it. The rest is recovery:

1. **Delivery notices:** a buoy announces every packet it receives, 12 dB louder than a sensor sends, so nodes drop copies that are no longer needed.
2. **Open retries:** up to 3 retries after a random wait. From the third copy on, or where neighbours are few, any shallower node may forward, not only the listed ones. A node that steps in this way retries once.
3. **One Q-learning rule:** each node learns the time a packet still needs from it to a buoy. Link quality is counted from the packets heard and missed: every packet carries a counter.

v6 does not use the rank-attributed link estimator (N1 below): added to v6 it changed delivery by −0.6 points on average.

**Against QLFR (base paper, P_th 0.95), on seeds never used in development.** Higher / lower: cases significant after Holm correction, paired by seed. Last column: v6 against QLFR given the same recovery parts.

| Test | Cases | Higher / lower | Delivery (points) | Delay | Energy, ours ÷ QLFR | Against QLFR + our parts |
|---|---|---|---|---|---|---|
| Main cases: 1–10 sources, 100–500 nodes, 1–5 m/s | 32 | **32 / 0** | +21.6 | +0.24 s | 0.63–1.46× (mean 0.82) | 0 / 0, +0.2 |
| Carrier sensing instead of ALOHA | 32 | **32 / 0** | +19.1 | −0.04 s | 0.59–1.45× (mean 0.78) | 0 / 0, +0.2 |
| Fading recorded at 7 sea sites | 21 | **21 / 0** | +19.1 | +0.17 s | 0.60–0.96× (mean 0.76) | 0 / 0, +0.3 |
| 1,000 nodes; 1, 3 and 10 buoys | 8 | **8 / 0** | +23.0 | +0.10 s | 0.69–1.07× (mean 0.81) | 0 / 0, +1.1 |
| 1 to 3 buoys | 6 | **6 / 0** | +31.5 | +0.19 s | 0.73–0.91× (mean 0.79) | 1 / 0, +3.3 |
| Failures, empty regions, rough sea, wrong gauges | 22 | **22 / 0** | +24.7 | +0.41 s | 0.68–1.53× (mean 0.87) | 0 / 0, +0.1 |
| Heavy traffic: 10–50 sources | 9 | **9 / 0** | +47.8 | +5.94 s | 0.99–2.83× (mean 1.71) | 4 / 1, +1.3 |

**The base paper's own tests** (its Table II; k = 0.01–0.1 s, 1–5 m/s, 100–500 nodes: 45 settings, seeds 510–539):

| | v6 against QLFR |
|---|---|
| Delivery, 20 kbit/s modem | higher in **45 / 45**, lower in 0; +22.5 to +55.9 points on average per test |
| Delay | 0.93–3.29×, mean 1.65× |
| Energy | 200–500 nodes 0.71–1.26×, mean 0.91×; 100 and 150 nodes 0.93–1.60×, mean 1.23× |
| Lifetime (first node) | 200–500 nodes 0.80–1.41×, mean 1.11×; 100 and 150 nodes 0.62–1.08×, mean 0.83× |
| Collisions made rare, as in the paper's model | higher in 44 / 45, lower in none; +4.4 points on average. Our QLFR is within −2.5 to −0.8 points of the paper's figures |

**What the gain is, and what it costs**

- **The gain over QLFR is the recovery method, not the learning.** Given all the same parts, QLFR is on average within 0.3 points of v6 with 5 buoys. The parts also lift LQ-T2OR (2026) by 30.5 points.
- **Most of the extra delivery comes from retrying at all.** The base paper mentions retransmission in one sentence (Sec. II), but its Algorithm 1 has no step for it, so QLFR runs without. QLFR with up to 3 plain retries delivers 15.1 points more than without in the main cases, for 1.49× the energy; v6 delivers +6.6 points more than that at 0.55× its energy. In the base paper's setting (k = 0.05 s, 3 m/s): +4.6 to +9.5 points more at 0.56× the energy and 0.64× the delay. The notices and open retries make the retries cheap and close the rest of the gap.
- **QLFR aims at 95%.** It shortens its list above that target (P_th = 0.95). With 99% and 3 retries it delivers 81.1–97.8% in the same setting; v6 delivers 2.1 to 9.5 points more at 0.52× its energy.
- **The Q-learning pays when buoys are few:** +6.2 points and −1.2 s with 1 to 3 buoys. With 5 buoys it adds 0.5 points for 1.05× the energy, and in heavy traffic it costs 2.0 points.
- **Delay is the main cost**, above all in the base paper's setting; networks of 100 and 150 nodes also use more energy there. DBR uses less energy than both.
- **Louder buoys are an assumption.** With buoys no louder than the sensors, v6 uses 1.93×, 1.33× and 1.29× QLFR's energy with 100, 300 and 500 nodes of the base paper's setting, instead of 1.34×, 0.88× and 0.88×; delivery is 88.4%, 99.6% and 100.0%.
- **Buoys share deliveries by radio, also an assumption.** Without that link delivery changes by −0.8 points on average over 6 cases; the worst case is 500 nodes with 20 sources, −4.1 points.
- **Hard cases ([docs/42](docs/42_stress_tests.md)):** the base paper's setting pushed past its limits, 20 cases, 920 runs. v6 delivers more than QLFR, QLFR with 3 plain retries and DBR in all of them, but breaks at least one limit set beforehand in 15: under 80% delivered in 9, more than 2× QLFR's delay in 15, more than 1.5× its energy in 11. Weak spots: few nodes (50 nodes: 36%) and a full channel (50 sources: 50%). Within 1 s QLFR delivers more than v6 in 11 of the 20 cases.
- Simulation only: ns-3, and a second simulator written separately. No sea trial.

The [Review 1 slides](docs/reviews/review1/) describe v6. A first paper draft for v6 is in [`docs/paper/v6/`](docs/paper/v6/main.pdf); text in red still waits for two related papers to be read in full. The other paper drafts describe an earlier version (LAQR-E + notice).
<!-- v6:end -->

## What is new, and what is not

The table was written for the versions before v6. v6 uses the delivery notices (N4), but not N1.

This was checked against the 64-paper survey (62 read in full; [Review 0 report](docs/reviews/review0/Review0_Literature_Survey_Report.pdf)) and against terrestrial opportunistic-routing and link-estimation work outside it ([doc 26](docs/26_novelty_verification.md)).

| Contribution | Status |
|---|---|
| **N1. Rank-attributed, censored implicit-ACK link estimator** (Theorem 1) | **New in its anypath form: main contribution.** The rank attribution is the cascade model of learning-to-rank bandits (Kveton et al. 2015, cited). Ours: holding-time anypath gives this feedback for free, plus the bias analysis and correction when a forward is missed after it has suppressed the lower candidates. |
| **N2. Correlated candidate losses measured in underwater anypath, with Theorem 2** | **New for underwater anypath** (the effect is known in terrestrial networks: κ/β factors, link-correlation-aware OR) |
| Per-hop forwarder count, implicit-ACK retry, sparse beacons | Components; prior art BGOR, CARMA, CAMP, QELAR |
| Duplicate suppression (retry suppression, audibility gating, progress memory) | Components adapted from DBR, HydroCast, VAPR, ORDT, LQ-T2OR |
| Candidate N3 (in progress) | Anypath routing as a cascading bandit with a common shock, suppression-coupled missed observations and correlated retries. Not found anywhere ([doc 28](docs/28_cascading_bandit_direction.md)). |
| Candidate N4 (held out on seeds 0–9, headline on 0–19) | **Dead copies and delivery notices.** 59–71% of LAQR-E's data transmissions carry packets that have already reached a sink, and they cause 52–78% of the collisions behind whole-list misses. A delivery notice from the receiving surface sink (+12 dB) cancels them. Frozen on development seeds, then run once on held-out seeds 0–9 ([summary](ns3_port/results/ns3_summary_notice.md)): less sensor energy in all 16 scenario × channel cases (0.70–0.93×), first-sensor lifetime 1.14–1.66×, delivery higher in 12 and lower in none (+6.1 and +7.6 points at 10 sources). On 20 held-out seeds (0–19) with Holm correction over the 16 cases, LAQR-E + notice delivers more than QLFR, QLFR + retry and QLFR-SR in 15, 15 and 16 cases and less in none, at 0.61–1.08×, 0.58–0.74× and 0.73–0.91× their sensor energy ([20-seed summary](ns3_port/results/ns3_summary_headline20.md)). Against LQ-T2OR + retry it delivers more in 12 cases and less in 3 (one or two sources, 3.7–5.2 points), at 0.23–0.58× its energy, and more than LQARP + retry and QLAR in all 16. It is the first configuration in this project to beat QLFR's best list length at equal energy: on held-out seeds 0–19, against the hull of 24 QLFR configurations, LAQR-E + notice is +6.9 to +13.2 points above it in all 6 load and channel settings after Holm correction, with the same one-retry budget, and +8.0 to +18.1 with memory and 2 retries ([report](ns3_port/results/ns3_notice_frontier_eval20.md); seeds 0–9 alone: [report](ns3_port/results/ns3_notice_frontier_eval.md)); plain LAQR-E lies on it, or 1.9 points below it in one setting. Cancelling copies once the destination has them is known on land (MORE, DTN immunity); the measurement, the surface-sink mechanism and the frontier result are ours ([doc 29](docs/29_dead_copies_and_delivery_notices.md)). |
| Candidate N5 (held out on seeds 0–9) | **Free sonar: ranges from the routing traffic.** A listed candidate forwards after a wait fixed by its rank, so the forward the sender already waits for is a two-way range on the sender's own clock, with no extra packet or byte; the delivery notice gives a range to a GPS buoy the same way. Per run about 1,700 ranges (moored), median error 1.6 m with timing errors measured on sea recordings; 178 of 300 moored sensors placed, median 6.2 m ([doc 31](docs/31_free_sonar.md), paper Sec. VI-P). Simulation only. |
| Check: a second simulator (held out on seeds 0–9) | **The key comparison in an independent simulator.** [`second_sim/uwsim2.cc`](second_sim/README.md) re-implements QLFR, QLFR + retry, LAQR-E and LAQR-E + notice with no code shared with the ns-3 port: interference counted per packet segment (ns-3: worst SINR for every bit), queueing ALOHA, its own topologies. 240 runs: LAQR-E + notice delivers more than QLFR and QLFR + retry in 6 of 6 cases each after Holm, +5.0 to +23.9 and +4.4 to +8.3 points (ns-3: +6.3 to +27.4, +3.7 to +9.8). One case differs: 2 sources without fading, where the notice costs 1.5 points. With ns-3's worst-SINR rule the margins come within 1 point of ns-3's ([summary](second_sim/results/sim2_summary_eval.md)). Our own code, not DESERT or Aqua-Sim. |
| Check: carrier sensing (held out on seeds 0–9) | **The same comparison with ns-3's `UanMacCw` MAC** (carrier sense, backoff, one-packet buffer), frozen configurations unchanged, 2,240 runs. LAQR-E + notice delivers more than QLFR, QLFR + retry and QLFR-SR in 15, 15 and 16 of 16 cases after Holm and less in none, at 0.60–1.02×, 0.57–0.73× and 0.71–0.93× their sensor energy. Against LAQR-E the notice delivers more in 7 cases (11 with ALOHA on the same seeds) and less in none, at 0.68–0.95× the energy ([summary](ns3_port/results/ns3_summary_cw.md)). |
| Check: larger networks, other sink counts (held out on seeds 0–9) | **1,000 nodes in a 750 m cube with 11 sinks, and 300 nodes with 1, 3 or 10 sinks**, frozen settings, 480 runs. LAQR-E + notice delivers more than QLFR in all 10 network × channel cells (+10.3 to +20.4 points) and more than QLFR + retry and QLFR-SR in 8 each, with no significant loss; the exceptions are the single-sink network. With 1,000 nodes it uses 1.09–1.16× QLFR's energy (QLFR delivers 19–20 points less), because the notice reaches only the upper two thirds of the deeper network ([summary](ns3_port/results/ns3_summary_scale.md)). |
| Check: fades that last (held out on seeds 0–9) | **Seven measured sea channels replayed in time, and K = 9 fades lasting 1 s and 5 s.** Replay (1,050 runs, 7 sites × 2/5/10 sources): our protocols deliver significantly more in 82 of 84 site × load × comparison cells and less in none; LAQR-E + notice beats QLFR + 1 retry at every site and load, +4.1 to +11.0 points at 0.56–0.72× sensor energy. Lasting fades (300 runs) move delivery by at most 2 points and leave the ranking unchanged. Per-packet independent fading did not flatter any protocol ([doc 32](docs/32_measured_channel_replay.md), paper Sec. VI-Q). |
| Open check | Read TSOR (IEEE TWC 2021) in full to confirm it does not infer receptions from forward order; read SurOpp (WUWNet 2016) and the 2021 COMST survey on reliable data collection before claiming N4 |

**Explainer:** an animated, step-by-step page of the whole project is in [`docs/explainer/laqr_explained.html`](docs/explainer/laqr_explained.html) (open it in a browser).

## Dataset: Underwater Acoustic Channel Library (measured channels)

- **Source:** Zenodo doi:[10.5281/zenodo.21287414](https://doi.org/10.5281/zenodo.21287414), CC BY 4.0; paper [arXiv:2609.03207](https://arxiv.org/abs/2609.03207); toolbox [github.com/uwa-channels](https://github.com/uwa-channels) (`pip install uwa-channels`).
- **What it is:** measured, time-varying channel impulse responses and noise statistics from sea trials around the world, about 30 GB.
- **What we used:** seven recordings: Mariana Trench (8.7 km), Singapore (0.1–0.4 km), Norway (0.27 km), Hawaii (7 km), Japan (14 km) and two North Atlantic sites (1 km, 3–7 km).
- **What we found:** real fading is mild but slow. Median Rician K is 33–3,800 across sites (lowest single hydrophone: 9), the deepest 1% fades are 0.2–2.3 dB, against 20 dB under Rayleigh fading, and a fade lasts 0.65–11.6 s (1/e decorrelation time). Our Rayleigh scenario is therefore a stress test, and we also run every protocol at the measured K = 9.
- **Replayed in ns-3:** `laqr-sim --fadeTrace` makes each link replay a recorded gain series, so fades last as long as they did at sea; `--fadeCorrS` gives K = 9 fades that last Tc seconds ([doc 32](docs/32_measured_channel_replay.md)).
- **Sample in this repository:** [`data/uwa_channels_sample/`](data/uwa_channels_sample/README.md) holds:
  - per-hydrophone gain-over-time CSVs for the seven recordings;
  - 2 s of raw impulse response;
  - the measured noise files;
  - a description of each.

  Analysis: [`scripts/uwa_channel_stats.py`](scripts/uwa_channel_stats.py), [`scripts/uwa_gain_stats.py`](scripts/uwa_gain_stats.py), [`docs/13_measured_channels.md`](docs/13_measured_channels.md), [`docs/32_measured_channel_replay.md`](docs/32_measured_channel_replay.md).

## Earlier version: first LAQR-E (ns-3; [doc 14](docs/14_final_evaluation.md), [full tables](ns3_port/results/ns3_summary_v2.md))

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

## Earlier version: v4 in the base paper's own tests (21–22 Dec 2026; [doc 37](docs/37_base_paper_tests.md), [full tables](ns3_port/results/ns3_summary_paper_tests.md))

The tests of Sec. VIII of the base paper, with the settings of its Table II (500 m cube, 100-500 nodes, 5 sources, 5 sinks, R = 150 m,
Rayleigh fading, k = 0.01 / 0.05 / 0.1 s, 1 / 3 / 5 m/s), rerun in ns-3: 990 runs, 10 seeds per point, figures as in the paper
([`results/paper_tests/`](ns3_port/results/paper_tests/)).

| | LAQR-E v4 (ours) against QLFR (base paper), 45 settings |
|---|---|
| Delivery | higher in **45 / 45**, +19.4 to +51.6 points on average per test |
| Throughput | +24.4 to +65.1 bit/s on average per test (ours averages up to 125.8 bit/s; 126 is the most possible) |
| Delay | longer in 45 / 45, +0.98 to +1.86 s on average |
| Energy / lifetime | 1.37-2.08 times the energy, 0.47-0.70 times the lifetime |
| Collisions made rare, as in the paper's model | our QLFR within −2.3 to −0.7 points of the paper's figures on average (5 settings); ours higher at 39 / 45, lower at 4, all at 100 nodes, where beacons every round put it above QLFR too (a check run after the result) |

QLFR runs with the paper's P_th = 0.95 (Sec. IV-D); 0.90 was used by mistake before 22 Dec 2026 and every QLFR result was rerun.

## Earlier version: LAQR-E v4 (20 Dec 2026; [doc 36](docs/36_deployment_and_reframing.md), [full tables](ns3_port/results/ns3_summary_v4.md))

v4 = LAQR-E with delivery notices, at most 3 retries per node and packet, full candidate lists, and candidates ordered by one Q-learning rule: the learned time a packet still needs to reach a buoy. It replaces the fixed depth rule and the dead-end flag of [v3](docs/35_v3_strict_light_shortlists.md). Frozen before the final tests. Higher / lower = cases significant after Holm correction, 10 seeds per case.

| Test | Cases | v4 against QLFR (base paper, P_th 0.95) | v4 against QLFR with the same add-ons |
|---|---|---|---|
| Main cases | 16 | **16 / 0**, +18.3 points | 4 / 0, +0.7 points, −0.12 s |
| Carrier sensing instead of ALOHA | 16 | **16 / 0**, +16.1 points | 1 / 0, +0.5 points, −0.07 s |
| Fading recorded at 7 sea sites | 21 | **21 / 0**, +19.7 points | 0 / 0, +0.6 points, −0.07 s |
| 1,000 nodes; 1, 3 and 10 buoys | 8 | **8 / 0**, +21.8 points | 2 / 0, +2.0 points, −0.28 s |
| 1 to 3 buoys (new seeds) | 7 | **7 / 0**, +29.3 points | **7 / 0, +5.0 points, −0.62 s** |

Every sensor moves in a random walk, as in the base paper. An extra test with moored relays and 3 vehicles (20 cases, QLFR at P_th 0.90) answered a different question and is not part of this evaluation ([doc 36](docs/36_deployment_and_reframing.md)).

- **Most of the gain over QLFR comes from the recovery part** (retries, delivery notices, sparse beacons, full lists), not from learning. QLFR given the same add-ons comes close when there are 3 or more buoys.
- **The Q-learning pays with few buoys**, where depth alone is a poor guide: +6.3 points over the fixed depth rule with 1 to 3 buoys.
- **Links learned from data pay with short lists** (2 to 6 candidates): +11.6 points over QLFR with the same add-ons, higher in 8 of 8 cases. With full lists they give nothing and cost about 5% energy.

## Duplicate forwarding: measured, and two filters as components ([doc 25](docs/25_space_time_anypath.md))

**The finding.** Every packet of a 5–6-hop path is forwarded by about 33 distinct nodes, in QLFR, QLFR-SR and LAQR-E alike.
- **Why:** 38% of a candidate's better-ranked peers cannot hear each other, as geometry predicts (0.38 for candidates shallower than the sender). A candidate that cannot hear the forward it should yield to forwards a duplicate, and the copies fork again downstream.
- **The fix:** two candidate-side rules, adapted from known duplicate suppression (DBR, HydroCast, VAPR, ORDT, LQ-T2OR) and **not claimed as new**. They add no byte and work in any holding-time protocol, QLFR included.

| Rule | What it does |
|---|---|
| **Audibility gating with retry release** (`--gate=3 --gateRelease=1`) | A candidate that cannot hear 2 or more better-ranked candidates declines the packet. The sender's own retry releases it. At most 2 candidates then forward an attempt (proved under perfect overhearing). |
| **Progress memory** (`--progressMemory=1`) | A candidate ignores a copy of a packet it has already heard from a node shallower than the copy's sender (a stale retry or a lagging fork). |

**Held-out results:** evaluation seeds 0–9, 8 scenarios, the measured channel (Rician K = 9) and no fading. That is 2,880 new runs, with designs frozen on development seeds first. Full tables: [gating](ns3_port/results/ns3_summary_st.md), [progress memory](ns3_port/results/ns3_summary_pm.md).

| Comparison (K = 9 / no fading; paired means) | Delivery | Energy | First-node lifetime | Delay (pooled) |
|---|---|---|---|---|
| **LAQR-E + progress memory + 2nd retry** vs LAQR-E | **+4.4 / +3.9 points** (less in no scenario) | **0.97× / 0.97×** | **1.10× / 1.09×** | same (3.33 vs 3.23 s; 2.83 vs 2.88 s) |
| same vs QLFR-SR | **+5.8 to +9.7 points in every scenario** | 0.98× / 1.03× | 1.11× / 1.06× | – |
| LAQR + gating + 3 retries vs QLFR-SR | +3.0 to +9.5 points, higher in 8 / 7 of 8 scenarios | 0.93× / 0.90× | 1.07× / 1.12× | +1.3 s / +0.2 s |
| Progress memory, any protocol with 3 retries | unchanged on average (−0.2 to +0.1) | 0.91–0.96× | 1.11–1.21× | −0.1 to −0.3 s |
| Gating, same protocol and retries | 0 to −2.5 points | 0.72–0.80× | 1.25–1.44× | −0.6 to +0.5 s |

The gain belongs to the rules, not to LAQR. QLFR given the same rule comes within 1.5 points of LAQR.

## Start here

| Item | Link |
|---|---|
| Paper draft (PDF) | [`docs/paper/laqr_paper.pdf`](docs/paper/laqr_paper.pdf) (Overleaf zip: [`laqr_paper_overleaf.zip`](docs/paper/laqr_paper_overleaf.zip)) |
| Journal version (draft, 10 pages) | [`docs/paper/journal/main.pdf`](docs/paper/journal/main.pdf): LAQR-E with delivery notices as the protocol; numbers still waiting on runs are in red. Plan and status: [doc 33](docs/33_journal_plan.md) |
| Review 1 deck (v6) | [`Review1_LAQR-E.pptx`](docs/reviews/review1/Review1_LAQR-E.pptx) |
| Review 0 deck and report | [`Review0_LAQR-E.pptx`](docs/reviews/review0/Review0_LAQR-E.pptx), [`Review0_Literature_Survey_Report.pdf`](docs/reviews/review0/Review0_Literature_Survey_Report.pdf) (Overleaf zip: [`Review0_Report_overleaf.zip`](docs/reviews/review0/Review0_Report_overleaf.zip)) |
| Literature survey master workbook | [`literature_survey_IF5plus.xlsx`](docs/literature_survey/literature_survey_IF5plus.xlsx) (sheet "PDFs to download" lists every paper we need, with DOI links) |
| Competitor survey 2025–26 | [`competitors_2026.md`](docs/literature_survey/competitors_2026.md) |
| Vision board, dossier, runbook | [vision board](docs/00_vision_board.md), [research dossier](docs/09_research_dossier.md), [runbook](docs/10_runbook.md) |
| ns-3 GUI (start ns-3 from the browser, watch it run, live delivery ratio and checks against ns-3's printout) | `python3 ns3_port/gui/live.py --ns3 /path/to/ns-3` or double-click `ns3_port/gui/run_live_demo.command`; see [`ns3_port/gui/README.md`](ns3_port/gui/README.md). Replays: `ns3_port/gui/viewers/`. Videos: [`laqr_demo_100-500_nodes.mp4`](docs/demo/laqr_demo_100-500_nodes.mp4), [`laqr_demo.mp4`](docs/demo/laqr_demo.mp4), [`laqr_simulation.mp4`](docs/demo/laqr_simulation.mp4) |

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
