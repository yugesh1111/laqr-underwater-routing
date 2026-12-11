# Dead copies and delivery notices (Dec 2026)

**Short version.** We traced every transmission in ns-3 and asked a plain question: *when a whole candidate list misses a packet, what destroyed it?* The answer was not what we expected:
- **Most of the network's data transmissions carry packets that have already arrived.** In LAQR-E, 59–71% of all data transmissions start after the packet has reached a sink (2–10 sources, development seeds).
- **These dead copies cause most of the collisions.** They are 52–78% of the transmissions that interfered with a hop where every candidate missed.
- **They are late.** A dead copy is sent a median 1.6–2.7 s after the delivery, because every hop adds a holding time, an ACK wait or a retry back-off. Even the first copy needs 1.1–4.5 s on average to climb the 500 m to the surface: an effective vertical speed of 110–460 m/s, a third to a thirteenth of the speed of sound.

That makes possible a fix that only an underwater network with surface sinks has. The sink that receives a packet is a powered buoy, so it can broadcast a short **delivery notice** with the packet's id. Sound crosses the 500 m network in a third of a second, so the notice reaches the copies that are still waiting long before they are due. A node that hears the notice never sends that packet again.

**Held-out result (seeds 0–9, configuration frozen beforehand; [summary](../ns3_port/results/ns3_summary_notice.md), Section 4.3).** LAQR-E with the receiving sink's notice at +12 dB, against LAQR-E, over 8 scenarios × 2 channels:
- **less sensor energy in 16 of 16 cases** (0.70–0.93×), and a longer time to the first sensor death in 16 of 16 (1.14–1.66×), every interval excluding no change;
- **delivery higher in 12 of 16 and lower in none**: +6.1 points (K = 9) and +7.6 points (no fading) at 10 sources;
- with memory and 2 retries, +13.4 and +14.5 points at 10 sources at 0.88–0.89× LAQR-E's energy.

**Held-out equal-energy test (seeds 0–9, 1440 QLFR runs; [report](../ns3_port/results/ns3_notice_frontier_eval.md), Section 4.4).** Against the strongest frontier list sizing can give (per seed, the hull of 24 QLFR configurations):
- plain LAQR-E lies on it (−2.2 to +0.4 points), as in the paper;
- **LAQR-E + notice lies above it in all 6 load and channel settings, by +6.2 to +13.3 points at equal energy**, with the same one-retry budget as the hull's best configurations; every interval excludes zero;
- with memory and 2 retries, +6.5 to +18.6 points;
- read the other way, it needs 0.61–0.86× the energy of the hull for the same delivery; at 10 sources no mix of QLFR list lengths reaches its delivery at any energy.

**Result on development seeds 101–103**:
- LAQR-E with a notice from the receiving sink at +12 dB:
  - uses less sensor energy in every one of 24 seed, load and channel cases (0.74–0.95× per run, 0.77–0.91× on average per setting);
  - lives 1.22–1.51× longer on average;
  - delivers 7–10 points more at 10 sources, on every seed.
- **This is the first configuration in this project that beats the delivery–energy frontier of list sizing.** Our paper reports that no protocol, ours included, beats QLFR's best fixed list length at equal energy (Sec. *Equal-energy comparison*). LAQR-E with memory, 2 retries and notices beats the strongest version of that frontier by **+7.7 to +17.6 points at equal energy, in all 6 load and channel settings** (held out: +6.5 to +18.6; LAQR-E + notice alone +6.2 to +13.3).
- Notices do this because they act *after* the outcome is known, where a list length must be chosen before.

## 1. The measurement

**Tools** (both read the `L` candidate-list and `R` decoded-copy trace events added to `laqr-sim`):
- `scripts/anatomy_common_mode.py` looks at every hop where all listed candidates missed. Under UanPhyGen's reception rules it classifies the cause at each candidate:
  - deaf (it was transmitting);
  - locked (it was already receiving);
  - interference at the start or end of the packet;
  - out of range.

  It also records what the interfering transmissions were.
- `scripts/dead_copies.py` measures:
  - the dead copies;
  - how late they are;
  - where they come from;
  - how many of them a notice could have reached in time (a counterfactual).

**LAQR-E, 300 nodes, no fading, development seeds 101–103** (ranges over the three seeds):

| Sources | Data transmissions after delivery | Interferers that were dead copies | Hops where every candidate missed | Delay after delivery (median) | Nodes that send each packet (median) |
|---|---|---|---|---|---|
| 2 | 69–71% | 75–78% | 13–14% | 1.6–1.7 s | 25–28 |
| 5 | 64–70% | 63–69% | 21–23% | 2.2–2.4 s | 35–42 |
| 10 | 59–62% | 52–55% | 30–31% | 2.4–2.7 s | 32–35 |

The same measurement on seeds 0–2, where the effect was first seen, gives 53–69% and 45–72%. With sea-measured fading (K = 9, 10 sources) it gives 57% and 49%.

**What a dead copy is made of** (development seeds):

| Origin of the dead transmission | 2 sources | 5 sources | 10 sources |
|---|---|---|---|
| A retry by a node that had already sent the packet | 16–18% | 22–26% | 31–33% |
| The first send of a copy the node already held when the packet arrived | 33–36% | 30–31% | 22–25% |
| The first send of a copy the node received only after the delivery (from another dead copy) | 47–50% | 43–48% | 44–46% |

Nearly half of the dead copies are bred by other dead copies. The "about 33 forwarders per packet" we had reported as a side observation ([doc 26](26_novelty_verification.md)) is mostly this tail.

## 2. Why it happens, and what it means for N2

**Why the flood outlives the delivery.** Holding-time anypath suppresses a candidate only when it overhears a better-ranked forward. Candidates that cannot hear the forwarder forward too (82–88% of interferers are hidden from the sender), and each of their copies starts a new list. The fastest branch reaches a sink first; that is the delivery. Every other branch keeps going, and each hop adds:
- propagation;
- a holding time of 0.15 s per rank;
- with a retry, a 0.5 s ACK wait plus up to 1 s of jitter.

**The race.** The usual argument against end-to-end feedback underwater is that sound is too slow. Here it is the other way round. The packets move towards the surface at 110–460 m/s (500 m over the measured end-to-end delays), while the notice moves at 1500 m/s, and the copies it has to stop are seconds behind. The trace counterfactual says a notice from the receiving sink at +12 dB (506 m range in this channel) reaches 92–95% of the dead copies before they are sent.

**Link to N2: tested, and only partly true.** N2 measured that a hop fails up to 2.4 times more often than independent losses predict. If the dead copies caused that floor, notices should remove it. `run_notice_corr_dev.sh` repeats the paper's correlation diagnostic (LAQR-CB, lists without a sink, ground-truth receptions) with and without notices:

| Sources | Hop failure, without → with notices | Independent prediction, without → with | Observed / independent | Excess failure (observed − independent) |
|---|---|---|---|---|
| 2 | 0.105 → 0.073 | 0.077 → 0.069 | 1.37 → **1.06** | 0.028 → **0.004** |
| 5 | 0.156 → 0.119 | 0.079 → 0.058 | 1.96 → 2.07 | 0.076 → 0.062 |
| 10 | 0.206 → 0.183 | 0.088 → 0.069 | 2.33 → 2.66 | 0.117 → 0.114 |

- At light load the floor was almost entirely self-inflicted: with notices, the excess falls from 0.028 to 0.004 on all three seeds.
- Under load, hop failure still falls, but the correlation stays. It comes from concurrent *live* traffic, which no notice can remove.
- So N2 stands as a real effect under load. Dead copies explain the light-load part of it.

## 3. Delivery notices

**Mechanism** (`--notice`, `--noticeDb`, `--noticeRepeat`, `--noticeCensor` in `laqr-sim`; all off by default, and output with them off is bit-identical to before).
- When a sink first receives a packet, it broadcasts a header-only notice (30 bytes, type 3) with the packet's id.
  - `--notice=1`: only the receiving sink sends it.
  - `--notice=2`: every sink sends it, after the buoys' radio link.
- A node that decodes the notice marks the packet as delivered. Then:
  - it cancels any held copy;
  - it drops later copies on arrival;
  - it does not retry the packet;
  - a copy still queued for the MAC is not sent.
- `--noticeDb` is the notice's source level. The sensors transmit at 114 dB (about 150 m in this channel). A powered buoy can afford more: +6 dB gives about 300 m, and +12 dB gives about 500 m, the depth of the network.
- `--noticeCensor=1` covers a hop with no forward heard whose packet a notice reported as delivered before the ACK deadline. Such a hop gives the link estimator **no samples**: a candidate may have decoded the copy and dropped it because of the notice, so silence says nothing about the link. This is N1's censoring logic applied to a new source of silence. Without it, every notice-silenced hop would be read as a failure of every listed candidate.

**Accounting.**
- Sensor energy includes every notice the sensors receive.
- Sink energy is excluded, as in every other table: the sinks are powered surface buoys.
- Notices take channel time and can collide with data or with each other. The simulation includes both effects.

**Why this is specific to underwater networks with surface sinks.**
1. **The sinks are not energy-limited**, so a loud broadcast costs the sensors nothing to send.
2. **The sinks share a radio link.**
3. **The copy flood is slower than sound**: seconds of holding and back-off per branch, against a third of a second for the notice to cross the network.

## 4. Results on development seeds 101–103

### 4.1 Screen (192 + 72 runs; [summary](../ns3_port/results/ns3_notice_dev_summary.md))

**LAQR-E + notice (receiving sink, +12 dB) against LAQR-E**, paired by seed, mean (range over the 3 seeds):

| Channel | Sources | ΔPDR (points) | Energy | Lifetime | Δdelay (s) | Data transmissions per packet |
|---|---|---|---|---|---|---|
| No fading | 1 | −0.7 (−4 to +2) | 0.91 | 1.23 | −0.06 | 0.49× |
| | 2 | +0.3 (−3 to +4) | 0.78 | 1.47 | −0.19 | 0.39× |
| | 5 | +2.8 (+1.6 to +4.8) | 0.78 | 1.51 | −0.66 | 0.52× |
| | 10 | **+9.0 (+8.4 to +10.0)** | 0.84 | 1.33 | −0.80 | 0.61× |
| K = 9 | 1 | 0.0 (−2 to +4) | 0.88 | 1.22 | +0.06 | 0.45× |
| | 2 | +0.7 (−1 to +2) | 0.80 | 1.37 | −0.14 | 0.46× |
| | 5 | 0.0 (−2.4 to +1.6) | 0.77 | 1.49 | −0.59 | 0.51× |
| | 10 | **+8.4 (+7.2 to +9.6)** | 0.82 | 1.39 | −0.72 | 0.58× |

- With 1–2 sources a run has 50–100 packets: one packet is 2 points at 1 source and 1 point at 2 sources.
- **More redundancy, recalled.** LAQR-E + memory + 2 retries + notice, against plain LAQR-E:
  - at 10 sources: +13.9 to +14.1 points (every seed +12.8 to +15.6) at 0.87–0.92× the energy;
  - at 5 sources: +2.9 to +3.6 points at 0.71–0.74× the energy, with 1.62–1.73× lifetime.

  Without notices, the same two retries cost 1.12–1.15× LAQR-E's energy at 10 sources.
- **What did not help:**
  - a notice at the sensors' own level (114 dB) changes nothing (its range is too short);
  - notices from every sink do worse than from the receiving sink alone, because the five notices collide with each other at the receivers;
  - repeating the notice adds a little lifetime under load (1.46–1.71× vs 1.33–1.51×), with delivery within noise;
  - censoring has no measurable effect on outcomes; it is kept because it is the correct estimator, not for performance.

**The saving is predictable from a trace without notices.** `dead_copies.py` predicts the data transmissions per packet that would remain if the receiving sink's notice stopped every copy it reaches in time:

| Sources | Predicted remaining transmissions (seeds 101–103) | Measured remaining transmissions (same seeds) |
|---|---|---|
| 2 | 0.34–0.36× | 0.39× |
| 5 | 0.35–0.39× | 0.52× |
| 10 | 0.42–0.45× | 0.61× |

The prediction holds at light load. Under load the measured cut is smaller, because notices are lost in the same collisions: each notice reaches 217 sensors on average at 1 source but 135 at 10.

### 4.2 Equal energy against QLFR's best list length ([report](../ns3_port/results/ns3_notice_frontier_dev.md))

**The baseline is the strongest that list sizing alone can give.** For every seed, load and channel, it is the upper concave hull of 24 QLFR configurations:
- fixed list length L = 1, 2, 3, 4, 6, 8;
- without and with one retry;
- with beacons every round (as published) and every second round (as LAQR-E sends them).

A point on the hull is reachable by alternating two list lengths. Each run is compared with the hull of its own seed.

| Protocol | No fading, 2 / 5 / 10 sources | K = 9, 2 / 5 / 10 sources |
|---|---|---|
| LAQR-E | −0.9 ± 5.7 / +1.0 ± 6.4 / −0.9 ± 1.3 | −1.9 ± 5.0 / +1.7 ± 4.1 / −2.1 ± 3.2 |
| LAQR-E + notice | +10.2 ± 2.0 / +8.5 ± 5.7 / +12.7 ± 1.2 | +6.8 ± 15.8 / +9.8 ± 6.9 / +14.2 ± 6.2 |
| LAQR-E + memory + 2 retries + notice | **+9.9 ± 5.5 / +11.2 ± 4.0 / +15.3 ± 2.9** | **+7.7 ± 6.9 / +15.1 ± 3.1 / +17.6 ± 4.0** |

Values are the delivery difference to the hull at equal energy (points, mean ± 95% t interval over 3 seeds).
- **Plain LAQR-E lies on the hull.** This reproduces the paper's frontier result. An earlier version of this test, with only the published beacon schedule in the hull, showed LAQR-E 4–16 points above it; that gap was the beacon schedule, not routing.
- **With notices it lies above the hull.** At 10 sources every notice run delivers more than *any* mix of QLFR list lengths reaches at any energy.

**The notice is what moves the curve, and it needs redundancy to recall.** QLFR with notices, paired with the same QLFR without (same beacons):

| QLFR list length | Data transmissions per packet | Energy | ΔPDR (points) |
|---|---|---|---|
| L = 2 | 0.87–0.97× | 1.02–1.05× | −2.7 to +2.3 |
| L = 4 | 0.60–0.82× | 0.94–1.02× | +2.7 to +7.3 |
| L = 8 | 0.47–0.73× | 0.83–0.94× | 0 to +10.0 |

Against QLFR's own same-beacon hull, QLFR L = 8 + notice sits +1.7 to +9.3 points above it. With short lists there is little to recall, and the notices' receive energy is not paid back.

### 4.3 Held-out evaluation, seeds 0–9 ([summary](../ns3_port/results/ns3_summary_notice.md))

The configuration was frozen on the development seeds before any held-out run: receiving sink, +12 dB, one notice, censoring on (`run_eval_st.sh` with `SET=notice`, 640 runs). The controls are the stored held-out runs of the same variants without notices. Every comparison pairs runs one to one (same seed, nodes, sources, speed), averages per seed, and gives a 95% t interval over the 10 seeds (9 degrees of freedom).

**LAQR-E + notice against LAQR-E** (energy and lifetime are ratios; bold: the interval excludes zero or one):

| Scenario | Energy, K = 9 | Energy, no fading | Lifetime, K = 9 | Lifetime, no fading | ΔPDR, K = 9 (pts) | ΔPDR, no fading (pts) |
|---|---|---|---|---|---|---|
| Density, desynced | **0.77** | **0.74** | **1.42** | **1.46** | **+2.2 ± 0.7** | **+2.6 ± 0.5** |
| Density, synced | **0.80** | **0.79** | **1.32** | **1.30** | **+1.7 ± 1.0** | **+3.5 ± 0.8** |
| 1 source | **0.87** | **0.93** | **1.21** | **1.14** | +0.2 ± 2.0 | +0.2 ± 2.5 |
| 2 sources | **0.79** | **0.80** | **1.40** | **1.41** | −0.3 ± 1.7 | +0.7 ± 1.3 |
| 5 sources | **0.74** | **0.72** | **1.52** | **1.57** | **+2.2 ± 1.2** | **+2.9 ± 1.2** |
| 10 sources | **0.83** | **0.83** | **1.31** | **1.34** | **+6.1 ± 1.1** | **+7.6 ± 1.3** |
| 1 m/s | **0.76** | **0.70** | **1.50** | **1.66** | **+1.9 ± 1.2** | **+1.6 ± 1.1** |
| 5 m/s | **0.76** | **0.73** | **1.42** | **1.52** | **+3.5 ± 2.1** | **+2.4 ± 1.1** |

- **It held.** Energy is lower and lifetime longer in all 16 cases; delivery is higher in 12 and lower in none. The development screen's pattern (largest delivery gain under load, energy saving everywhere) repeats on unseen seeds. The 10-source gain is slightly smaller than on the development seeds (+6.1 and +7.6 against +8.4 and +9.0).
- **With memory and 2 retries**, against plain LAQR-E: delivery +0.4 to +13.4 points (K = 9) and +0.4 to +14.5 (no fading), higher in 12 of 16 and lower in none, at 0.66–0.93× the energy. Against the same variant without notices: energy 0.67–0.96× in all 16 cases, delivery +3.5 and +4.7 points at 10 sources, and one significant loss (−1.7 ± 0.9 points at 2 sources without fading).
- **Against QLFR**, LAQR-E + notice delivers +5.6 to +27.4 points more in 15 of 16 cases (1 source without fading: +0.4 ± 2.8), using less energy in 14. At 10 sources it uses 0.99× (K = 9) and 1.07× (no fading) QLFR's energy for +25 and +27 points.
- **Against LQ-T2OR (2026) with our retry**, the notice variant with memory and 2 retries uses 0.22–0.61× the energy, with 1.7–4.9× the lifetime. It delivers more in 12 of 16 cases and less in 3: −4.0 at 1 source in both channels and −2.8 at 2 sources (K = 9).

### 4.4 Held out: equal energy against QLFR's best list length ([report](../ns3_port/results/ns3_notice_frontier_eval.md))

The same test as Section 4.2, on seeds 0–9: 1440 new QLFR runs (24 configurations × 2/5/10 sources × 2 channels × 10 seeds), and the held-out LAQR runs of Section 4.3 (load scenario). Each run is compared with the hull of its own seed.

| Protocol | No fading, 2 / 5 / 10 sources | K = 9, 2 / 5 / 10 sources |
|---|---|---|
| LAQR-E | −1.3 ± 1.5 / −0.2 ± 0.8 / +0.4 ± 1.1 | **−2.2 ± 1.8** / −0.5 ± 1.5 / −0.2 ± 1.7 |
| LAQR-E + memory + 2 retries | **+2.8 ± 1.3 / +4.1 ± 0.8** / +9.5 (1 run in range) | **+2.4 ± 2.0 / +5.1 ± 1.1 / +8.3 ± 4.1** (4 runs) |
| LAQR-E + notice | **+6.2 ± 2.0 / +9.1 ± 1.5 / +11.4 ± 0.9** | **+6.6 ± 2.1 / +10.9 ± 1.0 / +13.3 ± 1.0** |
| LAQR-E + memory + 2 retries + notice | **+6.5 ± 2.2 / +11.0 ± 1.9 / +16.9 ± 1.2** | **+10.3 ± 2.2 / +14.4 ± 0.9 / +18.6 ± 1.5** |

Values are the delivery difference to the hull at equal energy (points, mean ± 95% t interval over 10 seeds, 9 degrees of freedom); **bold**: the interval excludes zero. Where a variant's runs fall outside the hull's energy range, the number of runs inside it is given.

- **It held, with tighter intervals.** Every notice cell is above the hull, and the smallest gain (+6.2 ± 2.0) is three interval half-widths from zero. The development estimates (+6.8 to +14.2 for LAQR-E + notice) were close.
- **Plain LAQR-E lies on the hull**, as in the paper; at K = 9 with 2 sources it is slightly below (−2.2 ± 1.8).
- **The cleanest comparison is LAQR-E + notice.** It uses one retry, the same budget as the hull's best configurations (QLFR L = 6 or 8 with one retry). The variants with 2 retries have one retry more than any hull point; part of their gain is that retry, since memory + 2 retries without notices is also above the hull (+2.4 to +5.1 points at 2 and 5 sources).
- **At equal delivery**, LAQR-E + notice needs 0.83–0.86× the hull's energy at 2 sources and 0.65–0.67× at 5. At 10 sources no mix of QLFR list lengths reaches its delivery (0.865–0.889) at any energy.
- **At 2 sources QLFR still reaches the highest delivery** (0.996–0.998 with L = 6–8 and a retry), at 1.7–2.1× the notice variant's energy. The notice moves the curve up; it does not extend it past QLFR's top point at light load.

### 4.5 Held out: QLFR with notices ([report](../ns3_port/results/ns3_notice_frontier_eval.md), last table)

The development test of Section 4.2 on seeds 0–9: QLFR with L = 2, 4, 8 plus notices (receiving sink, +12 dB, beacons every round as published), 180 runs, each paired with the same QLFR without notices.

| QLFR list length | Data transmissions per packet | Energy | ΔPDR vs same QLFR (points) | vs QLFR's same-beacon hull (points) |
|---|---|---|---|---|
| L = 2 | 0.83–0.95× | 1.01–1.06× | −0.8 to +1.2, never significant | −3.7 to −16.4, all below |
| L = 4 | 0.61–0.82× | 0.95–1.02× | +2.6 to +8.4, significant in 5 of 6 | −1.8 to +6.1 |
| L = 8 | 0.44–0.72× | 0.80–0.93× | +0.2 to +9.5, significant in 5 of 6 | **+3.2 to +9.9 in 5 of 6** (2 sources, no fading: −0.3 ± 1.0) |

Ranges are over 2/5/10 sources and both channels.

- **The development result held.** Notices pay off only with long lists: with L = 2 there is almost nothing to recall, and the notices' receive energy is not paid back.
- **Against QLFR's own hull** (same beacons, L = 1–8, without and with a retry), QLFR L = 8 + notice sits above it in 5 of 6 cells, as on development seeds (+1.7 to +9.3).
- **Against the full hull**, which also contains the cheaper every-second-round beacons that LAQR-E uses, QLFR + notice is at best on it (L = 8: −1.9 to −0.3 points, not significant). LAQR-E + notice is above that same hull by +6.2 to +13.3 points (Section 4.4). So the notice alone does not explain LAQR-E + notice's gain: per-hop lists and the cheaper beacons are needed too.

## 5. Prior art: what is known and what is not

**Known, and cited as such:**
- **Stopping forwarders once the destination has the data**, in terrestrial opportunistic routing. ExOR's batch map and MORE's batch acknowledgement (Chachulski et al., SIGCOMM 2007, [10.1145/1282380.1282400](https://doi.org/10.1145/1282380.1282400)) end a batch once the destination has it.
- **Anti-packets / immunity in delay-tolerant networks.** "Epidemic routing with immunity" (Mundur, Seligman, Lee, IEEE MILCOM 2008, [10.1109/MILCOM.2008.4753334](https://doi.org/10.1109/MILCOM.2008.4753334)) and similar schemes spread a "delivered" record to purge buffered copies.
- **Surface buoys as a radio-linked, multi-sink receive tier.** SurOpp (Liu, Ji, Guan, Yu, Chen, ACM WUWNet 2016, [10.1145/2999504.3001102](https://doi.org/10.1145/2999504.3001102)) makes all buoys forwarding candidates and moves forwarding coordination onto the buoys' radio interface.
- **Duplicate suppression by overhearing:**
  - in holding-time and pressure routing: DBR, HydroCast, VAPR;
  - from a forwarder's acknowledgement: OVAR and LQ-T2OR's FIB.
- **Sinks sending at high power for set-up beacons**, for example APCDBRP (JMSE 2023).

**Not found** (web search, OpenAlex; read the SurOpp full text and the COMST 2021 survey *Reliable Data Collection Techniques in UWSNs* before claiming):
1. A measurement showing that in underwater anypath routing most data transmissions, and most of the collisions behind whole-list misses, are copies of already-delivered packets.
2. A per-packet acoustic delivery notice sent down from the surface sinks to cancel those copies, using the fact that the copy flood is slower than sound.
3. Its interaction with link learning: a notice silences candidates, so an implicit-ACK estimator must treat a notice-silenced hop as unobserved.
4. Evidence that it beats the delivery–energy frontier of list sizing, which list-sizing rules alone do not.

**So the honest claim** is not "cancelling redundant copies is new". It is:
- **(a)** the measurement and its diagnosis, including the partial link to N2;
- **(b)** the surface-sink notice that exploits two underwater facts;
- **(c)** the estimator censoring that keeps N1 consistent with it;
- **(d)** the frontier result, held out on seeds 0–9 (Section 4.4).

## 6. Risks and open checks

- **Held out: all three tests.** Section 4.3 repeats the protocol comparison, Section 4.4 the equal-energy test and Section 4.5 QLFR with notices on seeds 0–9. All three held.
- **Two papers still unread in full:** SurOpp (WUWNet 2016) and the 2021 COMST survey on reliable data collection (open access on IEEE Xplore, which is blocked from the simulation machine). Read both before claiming novelty.
- **Source level, held out ([summary](../ns3_port/results/ns3_summary_notice_db.md)).** Frozen configuration at +0 and +6 dB on seeds 0–9, all 8 scenarios, K = 9 and no fading (1,280 runs), Holm over the 16 cases:
  - +0 dB (sensors' level, about 150 m): no case differs from LAQR-E; energy 0.98–1.00×.
  - +6 dB (about 300 m): LAQR-E + notice delivers more in 6 of 16 cases and keeps 46% of the +12 dB gain; energy 0.89–0.97×. With memory + 2 retries: no case.
  - +12 dB (about 500 m): 11 of 16 cases; energy 0.70–0.93×.
  - So the notice needs a sink about 12 dB louder than a sensor. Not yet tied to a named modem: check a datasheet (source level at the buoy's power setting) before the paper names one.
- **Notice loss.** Notices are best effort. A node that misses one behaves exactly as without notices, so a lost notice cannot cause a loss; it only wastes the saving.
- **MAC.** The implementation raises the PHY level only for ALOHA, where the packet goes to the PHY at once. A CSMA-style MAC needs a per-packet power field.
- **Packet size.** We used the 30-byte protocol header. A real notice needs only the source and packet id (about 6 bytes), so our notice cost is an over-estimate.
- **Single delivery check.** The trace shows that sinks keep receiving copies after the first delivery; with notices the duplicate deliveries fall too. This could be reported as a side benefit, but it has not been measured.

## 7. Plan

1. ~~**Freeze the configuration before touching held-out seeds:** receiving sink, +12 dB, one notice, censoring on. Run it on LAQR-E and on LAQR-E + memory + 2 retries.~~ Done.
2. **Held-out evaluation on seeds 0–9:**
   - ~~all 8 scenarios, both channel settings, against the existing LAQR-E, QLFR and 2026 baselines;~~ done, Section 4.3: it held;
   - ~~the equal-energy test, with the full QLFR hull, on 2/5/10 sources;~~ done, Section 4.4: it held.
3. **Now that both held:** a paper section and a slide (the README row is done). Before calling it new, read SurOpp, the COMST 2021 survey and TSOR in full.
4. ~~**Optional, for reviewers:** QLFR + notice on the held-out seeds (180 runs).~~ Done, Section 4.5: it held.
5. ~~**Fades that last:** check the notice result when fades last 1–5 s, as at sea.~~ Done ([doc 32](32_measured_channel_replay.md)): LAQR-E + notice beats QLFR + 1 retry at all seven replayed sea sites and with K = 9 fades lasting 1 s and 5 s.
