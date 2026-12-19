# 34. LAQR-E full on the 100–500 node demo setting, and where the delay goes (16 Dec 2026)

**LAQR-E full** = LAQR-E + delivery notices + progress memory + a second retry with retry suppression (`laqr_pm2_n` in the scripts). It is the strongest configuration found in [doc 25](25_space_time_anypath.md). Its settings were fixed there on development seeds. Nothing was tuned for this document.

**Setting:** 10 sources, 5 buoys, a 500 m cube, sea-measured fading K = 9, 3 m/s random walk, ALOHA, 50 rounds of 20 s. Runs are on macOS, with the ns-3.44 build of 16 Dec 2026.

## 1. Held-out result: seeds 0–9, 100–500 nodes

Raw data: `ns3_port/gui/traces/demo_scale.csv` (150 runs; `ns3_port/gui/run_demo_scale.sh`). The 100 QLFR and LAQR-E + notices rows were regenerated, and all of them reproduce the earlier file exactly.

| Nodes | QLFR | LAQR-E + notices | **LAQR-E full** | Full − QLFR, points [95% CI] | Full − LAQR-E + notices [95% CI] | Sensor energy, full ÷ QLFR | Energy per delivered packet, full ÷ QLFR | Mean delay (s): QLFR / +notices / full |
|---|---|---|---|---|---|---|---|---|
| 100 | 35.4% | 69.0% | **78.5%** | +43.1 [40.6, 45.6] | +9.4 [7.3, 11.6] | 1.61× | 0.73× | 1.9 / 3.9 / 4.4 |
| 200 | 57.6% | 85.4% | **92.5%** | +34.8 [33.0, 36.7] | +7.0 [5.6, 8.4] | 1.18× | 0.73× | 2.7 / 4.0 / 4.3 |
| 300 | 61.0% | 86.2% | **94.0%** | +33.0 [31.8, 34.3] | +7.8 [6.6, 9.0] | 1.04× | 0.67× | 3.0 / 4.0 / 4.3 |
| 400 | 64.0% | 86.2% | **95.2%** | +31.2 [29.5, 32.8] | +8.9 [7.9, 9.9] | 1.00× | 0.67× | 3.2 / 3.9 / 4.3 |
| 500 | 63.2% | 85.3% | **94.3%** | +31.0 [29.5, 32.5] | +9.0 [8.0, 10.0] | 0.99× | 0.67× | 3.4 / 4.0 / 4.3 |

- LAQR-E full delivers more than QLFR in 50 of 50 paired runs, and more than LAQR-E + notices in 50 of 50.
- **Costs:**
  - Total sensor energy is higher than QLFR's at 100–300 nodes (1.61×, 1.18× and 1.04×), because far more packets travel all the way. Per delivered packet it is 0.67–0.73× QLFR's at every size.
  - Mean delay is 4.3–4.4 s, against QLFR's 1.9–3.4 s.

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
