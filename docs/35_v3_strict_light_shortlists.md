# 35. Steps 1 to 5: strict retry limit, LAQR-E v2 and v3, light traffic, short lists (20 Dec 2026)

**In short** (full tables: [`ns3_summary_v2design.md`](../ns3_port/results/ns3_summary_v2design.md), written by `ns3_port/report_v2design.py`):

1. **Strict retry limit:** no conclusion changes. The paper can say "at most N retries" if it uses these runs (section 8).
2. **Parts:** after the retries, the delivery notices matter most. The dead-end flag and the progress memory show no gain in delivery (section 7).
3. **Learned links:** they raise delivery only when the candidate list is short, 2 to 4 entries (section 7.1).
4. **Light traffic:** v3 is level with LQ-T2OR + 1 retry at 1 source and higher at 2, at a quarter of the energy (section 6).
5. **Delay:** 0.21 s less than the previous version on average, 0.37 s for the slowest 10% of packets; still 0.11 s more than published QLFR (section 5).

**Not done with v3 or the strict limit:** the second MAC, the sea recordings, networks above 500 nodes, the second simulator.

**Setting of every run here:** `--strictRetx=1 --sharedWorld=1`, 5 buoys, 500 m cube, ALOHA, 50 rounds of 20 s. Runner: `ns3_port/batch.py`.

| Seeds | Use |
|---|---|
| 0–9 | repeat of the main tests with the strict retry limit |
| 101–112 | development: every choice below was made here |
| 310–319 | first test of v2 |
| 320–329 | first test of v3, short lists, removal of single parts |

## 1. Where retries and time go (seeds 101–105)

- About 77% of the retries are unnecessary.
- 44–88% of all retries are for packets that a buoy already has: the sender missed the delivery notice.
- At 300 nodes, 41–43% of the data transmissions are copies of delivered packets.

## 2. LAQR-E v2: what changed, and what was rejected

v2 = LAQR-E full with longer lists, plus:

1. **Notices repeat the last 3 deliveries** (`--noticeLast=3`, 4 bytes each). A missed notice is repaired by the next one.
2. **Retry on the last hop** (`--sinkRetry=1`): a sender that listed a buoy retries if neither a forward nor a notice comes back.
3. **Candidates ordered by expected time** (`--rankTime=250`): depth / (250 m/s) + k / p, with the learned link quality p. For independent links this order has the smallest expected delay of all orders; `scripts/check_order_rule.py` confirms it by brute force on 3,000 random lists.
4. **3 retries instead of 2.** Part of v2's gain is simply this.

Rejected on the development seeds (`results/ns3_v2_dev.csv`, `run_v2_dev.sh`):

| Idea | Effect against the previous version |
|---|---|
| Retry earlier, from a learned deadline | −3.2 to −3.4 points, no time saved |
| Candidates answer "already delivered" | −2.7 points, or no gain |
| All buoys send notices | 1.39× energy |
| Shorter or load-based random delay before a retry | −1.2 to −1.8 points |
| Lists of at most 5 or 6 | −0.7 to −1.7 points for 5–9% less energy |
| 4 retries | +1.5 points, but the time saved is lost |

## 3. v2 on seeds 310–319: the gain is smaller than in development, and light traffic is weak

| v2 against | Cases higher / lower (Holm, of 16) | Mean change in delivery | Mean change in delay | Slowest 10% of packets |
|---|---|---|---|---|
| LAQR-E full, longer lists | 5 / 0 | +0.64 ± 0.31 points | −0.14 ± 0.03 s | −0.21 ± 0.07 s |
| QLFR (published) | 16 / 0 | +18.5 ± 0.5 points | +0.20 ± 0.06 s | +0.48 ± 0.13 s |
| QLFR + the same add-ons | 1 / 0 | −0.23 ± 0.33 points | −0.09 ± 0.02 s | −0.03 ± 0.07 s |

- The development screens showed +2.4 to +2.7 points over the previous version. They use harder settings (10 sources, 100 nodes), where v2 does gain 2.5–3.0 points. Over all 16 cases the gain is 0.64 points.
- **With 1 source and no fading v2 delivered 97.0%**, below LQ-T2OR + 1 retry (99.8%) and below our previous version. It is not significant (seed 313 alone lost 8 of 50 packets), but the cause is real, so v2 was not accepted.

**Cause.** Ordering by depth hides dead ends: a shallow node without a shallower neighbour looks like the best next hop, while its Q-value is low. Without fading the learned links are near 1, so the list also stopped after 4–5 candidates. On development seeds, v2 dropped 12.8 packet copies per run at dead ends, against 7.7 with Q-ordering.

## 4. LAQR-E v3 (chosen on seeds 101–112, frozen before any run on 320–329)

v3 = v2 plus:

1. **A dead-end flag in beacons** (`--voidLast=1`): one spare bit, no extra bytes. It says "every shallower neighbour I hear is itself a dead end, or I hear none". Flagged candidates go to the end of the list.
2. **Lists are always filled** up to 8 candidates (`--rho=1.01`).

Development results, 300 nodes, 12 seeds, delivery and mean delay:

| Sources, fading | LAQR-E full, longer lists | v2 | **v3** | QLFR + the same add-ons |
|---|---|---|---|---|
| 1, none | 99.50%, 0.97 s | 98.50%, 0.92 s | **100.00%, 0.86 s** | 100.00%, 0.95 s |
| 2, none | 99.58%, 1.20 s | 99.17%, 1.05 s | **99.58%, 1.00 s** | 99.58%, 1.16 s |
| 1, K = 9 | 99.33%, 1.59 s | 99.50%, 1.55 s | **100.00%, 1.41 s** | 99.50%, 1.54 s |
| 2, K = 9 | 98.67%, 1.83 s | 99.00%, 1.73 s | **99.33%, 1.65 s** | 99.58%, 1.80 s |

- The flag lowers the dead-end drops in 52 of 60 paired runs.
- Under heavy traffic v3 is level with v2 (0.00 ± 0.24 points, −0.02 ± 0.02 s).
- Ordering by Q with a penalty for weak links delivered as much, but took 0.16 s longer and 10% more energy under heavy traffic.
- With lists of 2 to 4 candidates v3 delivered 11.4 ± 1.3 points (standard error) more than QLFR with the same add-ons.

## 5. Final test of v3 (seeds 320–329)

1,320 runs, none failed. The comparisons were fixed before the runs. "Mean" averages the 16 cases for each seed and gives the 95% interval over the 10 seeds.

| v3 against | Delivery higher / lower (Holm, of 16) | Mean change in delivery | Range over cases | Delay shorter / longer (Holm) | Mean change in delay | Slowest 10% of packets | Energy |
|---|---|---|---|---|---|---|---|
| LAQR-E full, longer lists | **7 / 0** | +1.06 ± 0.20 points | −0.2 to +3.4 | 14 / 1 | −0.21 ± 0.02 s | −0.37 ± 0.04 s | 0.94–1.10×, mean 1.00 |
| QLFR (published) | **16 / 0** | +18.8 ± 0.8 points | +6.4 to +37.5 | 4 / 8 | +0.11 ± 0.06 s | +0.26 ± 0.15 s | 0.64–1.10×, mean 0.78 |
| **QLFR + the same add-ons** | **0 / 0** | +0.27 ± 0.10 points | −0.3 to +0.8 | 12 / 1 | −0.15 ± 0.02 s | −0.20 ± 0.04 s | 0.95–1.15×, mean 1.01 |

- **v3 delivers 96.6–99.9% in the 16 cases.** Published QLFR delivers 61.7–93.4%.
- **With full lists, v3 does not deliver more than QLFR with the same add-ons in any single case.** The difference in the mean is 0.27 points. What v3 gains there is time: 0.15 s on average, 0.40–0.44 s at 5 m/s.
- **v3 loses at 1 m/s without fading:** 0.23 s slower than the previous version, 0.26 s slower than QLFR with the add-ons, at 10–15% more energy and equal delivery. With fading the delay is level, the energy is still 10–12% higher.
- **Against published QLFR, v3 is still 0.7–0.8 s slower at 10 sources.** QLFR's delay counts only the 62% of packets it delivers there.

## 6. Light traffic against LQ-T2OR + 1 retry (seeds 320–329)

| Sources, fading | v3 | LQ-T2OR + 1 retry | Change in delivery | Change in delay | Energy |
|---|---|---|---|---|---|
| 1, K = 9 | 99.8%, 1.45 s | 100.0%, 1.97 s | −0.2 ± 0.5 | **−0.52 ± 0.09 s** | 0.24× |
| 1, none | 99.8%, 0.85 s | 99.8%, 2.31 s | 0.0 ± 0.7 | **−1.47 ± 0.06 s** | 0.25× |
| 2, K = 9 | 99.9%, 1.70 s | 98.3%, 2.97 s | **+1.6 ± 1.0** | **−1.27 ± 0.11 s** | 0.25× |
| 2, none | 99.8%, 1.02 s | 97.4%, 3.42 s | **+2.4 ± 1.4** | **−2.40 ± 0.11 s** | 0.26× |

Bold: significant after Holm. v3 is level at 1 source and higher at 2 sources, faster in all four cases and at a quarter of the energy. The weakness of LAQR-E in light traffic is gone in this test; section 7.3 shows that the full lists repair it.

## 7. What each part does (seeds 320–329)

### 7.1 Short lists: here the learned links raise delivery

10 sources, K = 9. Every version has the same add-ons and the same list length.

| Nodes, list length | QLFR + the same add-ons | v3, links from beacons only | v3, ordered by Q | v3, learned links without entry age | **v3** |
|---|---|---|---|---|---|
| 100, 2 | 39.2% | 40.1% | 39.2% | 49.6% | **53.6%** |
| 100, 3 | 61.2% | 60.9% | 61.6% | 67.1% | **68.4%** |
| 100, 4 | 72.7% | 72.6% | 74.1% | 75.7% | **76.1%** |
| 300, 2 | 44.4% | 44.1% | 46.6% | 60.1% | **66.6%** |
| 300, 3 | 71.5% | 70.5% | 72.6% | 81.0% | **85.0%** |
| 300, 4 | 86.5% | 85.5% | 87.3% | 90.7% | **92.5%** |
| 300, 6 | 96.3% | 96.8% | 97.3% | 97.2% | **97.7%** |
| 500, 3 | 71.8% | 68.0% | 72.3% | 80.1% | **83.4%** |

| Comparison | Higher / lower (Holm, of 8) | Mean change in delivery | Mean change in delay | Energy, mean |
|---|---|---|---|---|
| v3 vs QLFR + the same add-ons | **8 / 0** | +9.95 ± 0.77 points | −0.03 ± 0.04 s | 1.08× |
| v3 vs links from beacons only | **7 / 0** | +10.61 ± 0.57 points | +0.28 ± 0.04 s | 1.16× |
| – of this, learning the links from overheard forwards | **7 / 0** | +7.88 ± 0.68 points | +0.40 ± 0.05 s | 1.12× |
| – of this, learning how fast entries go stale | **5 / 0** | +2.73 ± 0.52 points | −0.12 ± 0.05 s | 1.04× |
| v3 vs ordering by Q | **7 / 0** | +9.05 ± 0.69 points | −0.02 ± 0.06 s | 1.07× |
| Ordering by Q vs QLFR + the same add-ons | 1 / 0 | +0.91 ± 0.65 points | −0.01 ± 0.06 s | 1.01× |

- **With 6 candidates the part due to learning is not significant** (+1.0 ± 1.0 points, Holm p = 0.050).
- **Learned links and the ordering by expected time work only together.** Either one alone stays within about 1 point of QLFR with the same add-ons, on average.
- **The gain shrinks as the list grows:** 14–22 points with 2 candidates, 3–6 with 4, 1.4 with 6, none with 8 (section 5).
- **Why a short list can matter:** each candidate costs 4 bytes in our header. With the base paper's 63-byte packet, 8 candidates leave 1 byte for data, 4 leave 17 and 3 leave 21. Our runs keep the packet at 63 bytes, so they do not show a throughput gain from shorter lists. That comparison (same data bytes, different list lengths) is not done.
- The price is delivery itself: at 300 nodes v3 delivers 92.5% with 4 candidates and 99.2% with 8.

### 7.2 One part removed, full lists (5 cases)

Cases: 100 and 300 nodes with 10 sources, 300 with 2, 500 with 5 (all K = 9), 300 with 5 without fading. Each row is compared with the complete v3.

| Removed | Higher / lower (Holm, of 5) | Delivery, mean (range) | Delay, mean | Energy, mean |
|---|---|---|---|---|
| All retries | **0 / 5** | −17.8 (−44.9 to −3.0) | −0.91 s | 0.75× |
| **Delivery notices** | **0 / 2** | −2.35 (−5.3 to −0.3) | **+0.98 s** | **1.46×** |
| Random retry delay | 0 / 2 | −1.72 (−4.7 to −0.1) | −0.04 s | 1.03× |
| Third retry | 0 / 3 | −1.62 (−5.6 to −0.1) | −0.13 s | 0.95× |
| Sparse beacons (beacon every round instead) | 0 / 1 | −1.25 (−5.5 to 0.0) | −0.08 s | 1.31× |
| Full lists (stop at 95% instead) | 0 / 1 | −0.72 (−1.9 to +0.2) | +0.32 s | 0.96× |
| Retry on the last hop | 0 / 1 | −0.64 (−2.2 to 0.0) | +0.01 s | 1.00× |
| Earlier deliveries in the notices | 0 / 1 | −0.20 (−0.9 to +0.5) | +0.20 s | 1.15× |
| Retry suppression | 0 / 1 | −0.10 (−0.6 to +0.3) | +0.08 s | 1.05× |
| Learning (links from beacons only) | 0 / 0 | −0.10 (−1.4 to +1.3) | −0.01 s | **0.92×** |
| Dead-end flag | 0 / 0 | +0.16 (−0.2 to +1.4) | +0.02 s | 1.00× |
| Progress memory | 0 / 0 | +0.24 (−0.2 to +1.5) | +0.11 s | 1.11× |
| Ordering by expected time (by Q instead) | **1 / 0** | +0.40 (−0.4 to +2.3) | +0.17 s | 1.02× |

- **The notices matter most after the retries.** They save a third of the energy and about 1 s, and they add delivery under heavy traffic.
- **With full lists the learning adds no delivery and costs about 8% more energy.**
- **The ordering by expected time costs 2.3 points at 100 nodes with 10 sources** (84.4% against 82.2%, significant). It saves 0.17 s on average.

### 7.3 One part removed, 1 and 2 sources (4 cases)

| Removed | Higher / lower (Holm, of 4) | Delivery, mean (range) | Delay, mean |
|---|---|---|---|
| **Full lists (stop at 95% instead)** | **0 / 3** | −2.08 ± 0.92 (−4.1 to −0.2) | **+0.49 ± 0.05 s** |
| Learning (links from beacons only) | 0 / 0 | −0.23 ± 0.20 (−0.4 to 0.0) | +0.10 ± 0.04 s |
| Dead-end flag | 0 / 0 | −0.20 ± 0.30 (−0.5 to 0.0) | +0.02 ± 0.04 s |
| Ordering by expected time (by Q instead) | 0 / 0 | +0.05 ± 0.16 (−0.4 to +0.2) | +0.13 ± 0.04 s |

- **The always-full lists repair light traffic, not the dead-end flag.** The flag lowered dead-end drops in development, but no case here shows a significant gain in delivery from it. It costs nothing, so it stays in v3; the paper must not claim it as a contribution.
- These four removals, and the split of the learning in 7.1, were added after the v3 results were known. v3 was already frozen, and nothing was chosen from them.

## 8. The main tests with the strict retry limit (seeds 0–9)

2,560 runs, none failed. With `--strictRetx=1` a node never sends a packet more than 1 + `--retx` times, also across rounds (checked by `check_mechanisms.sh`). Higher / lower counts cases after Holm, of 16, with the mean difference in points:

| | QLFR (published) | QLFR + 1 retry | QLFR-SR | LQ-T2OR + 1 retry | QLFR + old add-ons, no cap |
|---|---|---|---|---|---|
| LAQR-E + notice (the paper's version, 1 retry) | **15 / 0**, +13.5 | **15 / 0**, +5.7 | **16 / 0**, +5.8 | **12 / 3**, +6.5 | **0 / 16**, −3.8 |
| LAQR-E full (2 retries) | **15 / 0**, +15.6 | **15 / 0**, +7.9 | **16 / 0**, +7.9 | **12 / 1**, +8.6 | **0 / 5**, −1.7 |
| LAQR-E full, longer lists (2 retries) | **16 / 0**, +17.6 | **16 / 0**, +9.9 | **16 / 0**, +9.9 | **12 / 0**, +10.6 | 1 / 0, +0.3 |

- **The last column is not an equal comparison for the first row:** LAQR-E + notice has 1 retry and no progress memory, the add-ons have 2 retries and memory. [Doc 34](34_full_variant_and_delay.md), section 7 has the equal one (also 0 / 16).
- **Same conclusions as before.** LAQR-E + notice had 15 / 0, 15 / 0, 16 / 0 and 12 / 3 against the first four on seeds 0–19 with the old rule.
- Against the old runs on the same seeds, delivery changes by −0.1 to +0.3 points on average and in no case significantly; delay by at most 0.03 s, energy by about 1%. The new runs also give all protocols the same drift and packet times, so this difference covers both changes.
