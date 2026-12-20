# 34. LAQR-E full on the 100–500 node demo setting, and where the delay goes (16 Dec 2026)

**LAQR-E full** = LAQR-E + delivery notices + progress memory + a second retry with retry suppression (`laqr_pm2_n` in the scripts). It was the strongest configuration in [doc 25](25_space_time_anypath.md); with longer lists (section 8) it delivers 1.6 points more. Its settings were fixed there on development seeds. Nothing was tuned for this document.

> **Newer:** [doc 35](35_v3_strict_light_shortlists.md) replaces this version with LAQR-E v3 (1.1 points more delivery and 0.21 s less delay than "longer lists" on unused seeds) and repeats the main tests with the strict retry limit of section 10.

**Setting:** 10 sources, 5 buoys, a 500 m cube, sea-measured fading K = 9, 3 m/s random walk, ALOHA, 50 rounds of 20 s. Runs are on macOS, with the ns-3.44 build of 16 Dec 2026.

## 1. Held-out result: seeds 0–9, 100–500 nodes

Raw data: `ns3_port/gui/traces/demo_scale.csv` (250 runs of 19 Dec 2026; `ns3_port/gui/run_demo_scale.sh`). Full report with the Holm correction: `ns3_port/results/ns3_summary_demo_scale.md`.

**Same start, drift and packets.** Until 19 Dec the two protocols shared only their starting positions on a seed: drift and packet times came from random streams that also served the protocols, so they differed. The option `--sharedWorld=1` gives drift and packet times their own streams. These runs use it; the 16 Dec numbers they replace did not, and differ by at most 3 points. Fading draws still differ, because the protocols send different packets.

| Nodes | QLFR | LAQR-E + notices | **LAQR-E full** | LAQR-E full, longer lists | QLFR + every add-on, no cap | Full − QLFR, points (95%) | Sensor energy, full ÷ QLFR | Energy per delivered packet, full ÷ QLFR | Mean delay (s): QLFR / +notices / full |
|---|---|---|---|---|---|---|---|---|---|
| 100 | 34.7% | 66.1% | **76.5%** | 77.8% | 77.6% | +41.8 ± 1.3 | 1.62× | 0.74× | 1.95 / 3.93 / 4.57 |
| 200 | 56.7% | 85.1% | **92.8%** | 94.3% | 93.4% | +36.0 ± 0.8 | 1.18× | 0.72× | 2.72 / 4.04 / 4.43 |
| 300 | 60.6% | 86.9% | **93.9%** | 95.7% | 94.5% | +33.3 ± 1.5 | 1.04× | 0.67× | 2.96 / 3.93 / 4.22 |
| 400 | 64.0% | 86.3% | **94.8%** | 96.3% | 95.1% | +30.8 ± 1.8 | 0.99× | 0.67× | 3.19 / 3.93 / 4.22 |
| 500 | 62.9% | 85.6% | **94.3%** | 95.4% | 95.2% | +31.4 ± 2.4 | 1.00× | 0.67× | 3.33 / 4.08 / 4.39 |

- LAQR-E full delivers more than QLFR in 50 of 50 paired runs, and more than LAQR-E + notices in 50 of 50.
- **Against QLFR with every add-on and no cap (section 6)** LAQR-E full is level: 0.3–1.2 points lower, not significant at any size after Holm. With longer lists (rho 0.9999) it is 0.1–1.2 points higher, significantly at 300 and 400 nodes.
- **Costs:**
  - Total sensor energy is higher than QLFR's at 100–300 nodes (1.62×, 1.18× and 1.04×), because far more packets travel all the way. Per delivered packet it is 0.67–0.74× QLFR's at every size.
  - Mean delay is 4.2–4.6 s, against QLFR's 2.0–3.3 s.

This agrees with the earlier held-out results for the same configuration at 300 nodes: `results/ns3_eval_notice.csv` gives 93.8% against 86.5% for LAQR-E + notices at 10 sources.

## 2. Development screen: seeds 101–105 (`run_full_dev.sh`, `results/ns3_full_dev_screen.csv`)

| Nodes | QLFR | QLFR + 1 retry | LAQR-E + notices | LAQR-E full | Delay (s), same order |
|---|---|---|---|---|---|
| 100 | 33.8% | 55.6% | 67.2% | 76.3% | 1.83 / 3.41 / 3.89 / 4.59 |
| 300 | 65.0% | 80.8% | 87.6% | 95.2% | 2.97 / 4.87 / 3.78 / 4.13 |

At 300 nodes, QLFR with the same retry is slower than both of ours: 4.87 s, against 3.78 and 4.13 s.

## 3. Where the delay goes (`report_delay_anatomy.py` on the screen's traces)

**Method.** Each delivered packet's path is rebuilt backwards from the sink. Its delay then splits into three parts:
- the wait at the source;
- the hold at each relay: from the first copy the relay received to the send the next hop decoded, which includes holding time and retries;
- the flight: sound and airtime.

| 300 nodes | Hops | Source wait | Relay holds | Flight | Hold per relay hop |
|---|---|---|---|---|---|
| QLFR | 6.5 | 0.00 s | 2.29 s | 0.69 s | 0.41 s |
| QLFR + 1 retry | 6.9 | 0.19 s | 3.98 s | 0.70 s | 0.68 s |
| LAQR-E + notices | 5.7 | 0.21 s | 2.93 s | 0.64 s | 0.62 s |
| LAQR-E full | 5.7 | 0.33 s | 3.16 s | 0.64 s | 0.67 s |

- **Not a selection effect.** On the packets both delivered, QLFR takes 2.99 s and LAQR-E + notices 3.78 s at 300 nodes. At 100 nodes the figures are 1.83 s and 3.87 s.
- **About one relay hop in five is held for 0.9 s or more, and those hops carry 58–68% of all relay hold time** in every retrying protocol (QLFR + retry 59–64%). These are the hops where the first copy was missed and the sender waited for its retry timer: last candidate's holding time + 0.5 s + U(0, 1) s.

## 4. A shorter retry timer does not help (`results/ns3_full_dev_timer.csv`)

LAQR-E full, development seeds 101–105:

| Listen time + random extra | Delivery, 100 nodes | Delay, 100 nodes | Delivery, 300 nodes | Delay, 300 nodes |
|---|---|---|---|---|
| 0.5 s + U(0, 1) s (frozen setting) | **76.3%** | 4.59 s | **95.2%** | 4.13 s |
| 0.5 s + U(0, 0.25) s | 73.8% | 4.42 s | 93.4% | 4.04 s |
| 0.25 s + U(0, 0.5) s | 70.9% | 4.21 s | 92.0% | 4.07 s |
| 0.25 s + U(0, 0.25) s | 67.8% | 4.17 s | 92.2% | 4.02 s |
| 0.15 s + U(0, 0.25) s | 65.7% | 4.07 s | 90.9% | 3.98 s |

Cutting the timer saves at most 0.5 s and costs 2 to 11 points of delivery: retries fire before the forward could be heard, and they collide. The frozen timer stays. The extra delay is the price of the retries that recover packets.

## 5. What this changes

1. For the demo and the GUI, "ours" is now LAQR-E full: `live.py --protocols qlfr laqr_pm2_n` is the default, the replays show all three, and the video shows QLFR against LAQR-E full.
2. **Decision for the authors and the guide:** the journal draft's main claim is LAQR-E + notices ([doc 33](33_journal_plan.md), step 1).
   - LAQR-E full is 7–9 points better on held-out seeds at the same energy per delivered packet.
   - Its main-table runs on seeds 0–19 (Linux) already exist (`ns3_eval_notice.csv`, `ns3_eval_ext.csv`), so no rerun is needed. [`ns3_summary_headline20.md`](../ns3_port/results/ns3_summary_headline20.md), as LAQR-E+M2+N: 15 / 0 of 16 cases against QLFR after Holm, 15 / 0 against QLFR + R, 16 / 0 against QLFR-SR, 12 / 3 against LQ-T2OR + R, and 13 / 0 against LAQR-E + notices. (An earlier version of this page said a rerun was needed; that was wrong.)
3. **Delay is the remaining cost.** It comes from retry waits, not from the learning or the lists. A next experiment should go on development seeds first: a retry timer that starts when the best-ranked candidate's forward is overdue, rather than after the last candidate's slot.

## 6. QLFR given the same add-ons (19 Dec 2026): the learned lists do not explain the gain

The QLFR baselines above have at most one retry, while LAQR-E full has two, plus progress memory, notices and sparse beacons. This test gives QLFR all of them. 16 cases, held-out seeds 0–9, paired, Holm over the 16 cases, macOS build. Data: `results/ns3_eval_fair.csv`, `ns3_eval_fair_max.csv`; report: `results/ns3_summary_fair.md`.

| LAQR-E full against | Higher / lower (Holm) | ΔPDR range (points) | Mean | Energy per delivered packet | Mean delay difference |
|---|---|---|---|---|---|
| QLFR as published | 15 / 0 | +2.0 to +34.2 | +15.9 | 0.57–0.72× | +0.52 s |
| QLFR + 2 retries + memory | 15 / 0 | +1.0 to +9.4 | +6.2 | 0.59–0.85× | +0.06 s |
| QLFR + every add-on | 16 / 0 | +4.1 to +9.3 | +6.8 | 0.91–1.10× | +0.31 s |
| **QLFR + every add-on, no cap** | **0 / 6** | −3.4 to −0.1 | **−1.5** | 0.93–1.02× | +0.26 s |

- **The third row is not a fair win.** QLFR shortens its list once delivery passes its target of 0.90, so it stops near 0.90 in every case. Raising the target to 1.01 removes this cap and lets the list grow to L_max = 8. That value had the highest mean delivery of five targets on development seeds 101–105 (`run_fair_dev.sh`, `results/ns3_fair_dev.csv`; rule fixed before the runs).
- **Without the cap, QLFR with the add-ons delivers slightly more than LAQR-E full:** LAQR-E full is lower in 6 cases after Holm (15 before it) and higher in none.
- **Source of the gain over published QLFR:** the add-ons alone lift QLFR by 9.1 points on average, and the add-ons without the cap by 17.4. The learned links and per-hop lists (N1) add no delivery on top. [Doc 25](25_space_time_anypath.md) had found the same for its gating bundle.

## 7. The paper's version against QLFR with the same add-ons (19 Dec 2026): it loses

LAQR-E + notice (one retry) is the main protocol of the paper draft. Here QLFR gets the same retry, sparse beacons and notices (QLFR-SR + notice), with and without its 0.90 cap. 960 runs, 16 cases, held-out seeds 0–9, Holm. Report: `results/ns3_summary_fair_paper.md`.

| Comparison | Higher / lower (Holm) | ΔPDR range (points) | Mean | Energy | Energy per delivered packet | Mean delay difference |
|---|---|---|---|---|---|---|
| LAQR-E + notice vs QLFR | 15 / 0 | +0.8 to +27.8 | +13.4 | 0.61–1.04× | 0.58–0.72× | +0.40 s |
| LAQR-E + notice vs QLFR-SR + notice (capped) | 14 / 1 | −2.1 to +8.9 | +4.7 | 0.96–1.20× | 0.90–1.09× | +0.23 s |
| **LAQR-E + notice vs QLFR-SR + notice, no cap** | **0 / 16** | −6.6 to −1.0 | **−2.5** | 0.86–0.98× | 0.88–1.00× | +0.15 s |

- **LAQR-E + notice delivers less in every one of the 16 cases.** It uses 2–14% less energy in all of them, and 0–12% less per delivered packet.
- So the paper cannot claim that learned per-hop lists deliver more than QLFR once QLFR has the same add-ons and no cap. What holds is the combined gain of the add-ons (one retry, sparse beacons, notice) and of removing the cap: QLFR with them beats published QLFR in 16 of 16 cases, by 16.0 points on average.

## 8. Longer lists close the gap (19 Dec 2026)

**LAQR-E full, longer lists** (`laqr_full_long`) raises the per-hop target rho from 0.95 to 0.9999; nothing else changes. The value was chosen on development seeds and then run once on fresh seeds 300–309, 16 cases. Report: `results/ns3_summary_longlist.md`.

| Comparison | Higher / lower (Holm) | ΔPDR range (points) | Mean | Energy | Mean delay difference |
|---|---|---|---|---|---|
| Longer lists vs QLFR + every add-on, no cap | 0 / 0 | −0.5 to +1.0 | +0.2 | 0.97–1.03× | +0.03 s |
| Longer lists vs LAQR-E full | 10 / 0 | +0.4 to +3.4 | +1.6 | 1.01–1.09× | −0.22 s |
| Longer lists vs QLFR | 16 / 0 | +5.2 to +36.8 | +17.9 | 0.60–1.20× | +0.31 s |

So LAQR-E full with longer lists is **level** with QLFR given every add-on, not better. Both list almost every useful neighbour, and then it hardly matters how the neighbours' links were estimated.

## 9. The same comparison under harder conditions and in the second simulator (19 Dec 2026)

Held-out seeds 0–9, 1,830 ns-3 runs. Report: `results/ns3_summary_fair_hard.md`. Higher / lower after Holm, with the mean difference in points, against **QLFR + every add-on, no cap**:

| Condition | LAQR-E full | LAQR-E full, longer lists |
|---|---|---|
| Carrier sensing (UanMacCw), 16 cases | 0 / 5, −1.4 | 0 / 0, +0.4 |
| Up to 1,000 nodes, fewer or more sinks, 8 cases | 0 / 1, −1.1 | 1 / 0, +0.7 |
| Channels recorded at sea, 7 sites, 21 cases | 0 / 3, −1.4 | 0 / 0, +0.4 |
| Second simulator (no shared code), 6 cases | 0 / 1, −1.3 | 1 / 0, +0.4 |

The result of sections 6 and 8 holds everywhere. In the second simulator LAQR-E full also beats published QLFR in 6 of 6 cases (+16.2 points; ns-3 in the same cases +18.6).

## 10. The retry limit at round ends: a fault in our simulator, and its effect (19 Dec 2026)

A node's retry count for a packet was reset when a round ended. A packet that was still on its way then could get up to `--retx` more retries from the same node, so "at most 2 retries" was not strictly true. At 100 nodes this happened to 48 of 5,117 pairs of node and packet, at 500 nodes to 187 of 7,930 (seed 0). It affects every variant with retries, QLFR with add-ons included. Published QLFR has none.

`--strictRetx=1` keeps the count. 200 paired runs (100–500 nodes, 10 sources, K = 9, seeds 0–9), report `results/ns3_summary_strict_retx.md`:

| Version | Mean change in delivery (points) | By size | Sensor energy |
|---|---|---|---|
| LAQR-E + notice | −0.16 | −0.7 to +0.6 | 0.98–1.00× |
| LAQR-E full | −0.32 | −0.5 to −0.2 | 0.97–0.98× |
| LAQR-E full, longer lists | 0.00 | −1.0 to +1.0 | 0.96–0.99× |
| QLFR + every add-on, no cap | −0.32 | −0.8 to +0.2 | 0.97–0.98× |

- For LAQR-E full no size changes significantly. It still beats published QLFR in 50 of 50 pairs, by 31 to 41 points.
- The default stays 0, so that every number in this repository can be reproduced. Text that says "at most 2 retries" means 2 per round; the paper must say so, or its runs must be repeated with `--strictRetx=1`.
- This section covers the demo setting only. The 16 cases were repeated on 20 Dec 2026 with the same conclusions ([doc 35](35_v3_strict_light_shortlists.md), section 8). The second MAC and the sea recordings were not.

## 11. The nodes move, and what speed does (19 Dec 2026)

All sensors move, the sinks do not. Measured in ns-3's logs at 3 m/s: relays walk 60 m per round in a random 3-D direction, sources move along the sea floor only. Positions change once per round. At 0, 1, 3 and 5 m/s (100 and 300 nodes, 10 seeds each) LAQR-E full beats QLFR in 80 of 80 pairs. Report: `results/ns3_summary_movement.md`, written by `report_movement.py`.
