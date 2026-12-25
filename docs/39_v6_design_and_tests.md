# LAQR-E v6: stopping the overload of v5

Status on 25 Dec 2026: frozen, all planned tests finished with no failed run. All seven rules passed (section 5). Section 17 sums up what can be claimed and at what
cost. v6 replaces v4 as the reported version (agreed on 25 Dec 2026); the slides, the guide and the paper draft still show v4. The tables from section 6 on, and the heavy-traffic table, are written by
`scripts/report_final.py v6 --fill docs/39_v6_design_and_tests.md`.

## 1. The problem

v5 (docs/38) breaks down in heavy traffic: with 500 nodes and 20 sources it delivers 72.9% where v4 delivers 92.8%, and sends each packet
about 100 times (docs/38, section 13). Its development runs had at most 10 sources, so this showed only in the final tests.

Development runs, 500 nodes, 20 sources, seeds 101-103 (`v5_work/load20.csv`):

| Version | Delivery | Delay | Energy | Transmissions per packet |
|---|---|---|---|---|
| v4 | 92.9% | 7.0 s | 13.7 kJ | 30 |
| v5 | 73.0% | 17.9 s | 15.2 kJ | 101 |
| v5, open copies only in thin areas | 79.2% | 5.6 s | 11.6 kJ | 16 |
| v5, open copies only in thin areas, v4's longer waits | 87.6% | 5.8 s | 12.0 kJ | 15 |
| v5, v4's longer waits | 76.4% | 21.1 s | 15.2 kJ | 97 |

A copy that is open may be forwarded by any shallower node that hears it. Several nodes far apart then step in, each of them with up to 3
retries of its own, and these retries are open again. With few packets in the air this rescues packets. With many, the extra copies collide,
collisions cause retries, and retries bring in more nodes.

## 2. What was tried

Development seeds 101-102 or 101-103, 300 and 500 nodes with 20 sources, difference to v4 in points of delivery:

| Idea | Result |
|---|---|
| Close the copies while a node hears many other packets (`--calm`) | no help (-12 to -14 points, as v5) |
| Waits that grow with the traffic heard (`--loadBack`) or double with every retry (`--expBack`) | no help (-8 to -14 points) |
| No retry once 2 or 3 nodes were heard sending the packet (`--retryHeard`) | small help (-8 to -13 points) |
| Open copies only in thin areas | -3.5 points with v4's waits; gives up part of v5's gain in other cases |
| **A node that stepped in retries at most once (`--stepRetx=1`), with v4's waits** | **+2.4 to +3.5 points (3 seeds)** |

The last rule cuts the chain where it starts: a node that was not asked to forward gets one retry instead of three. It uses only what the node
itself knows.

Also tried on development seeds and left out:

| Idea | Why not |
|---|---|
| Gate of v5 (a listed node leaves the first copy to better ones) | Saves about 3% energy, but costs delivery with fast nodes (-1.1 points against v4 at 5 m/s, without the gate -0.1) and adds three settings |
| One-sender rule of v5 | Without it delivery is 0.4 points higher at the same energy |
| Open copies from the second copy on | Breaks down again with 20 sources (-8 to -10 points) |
| Links learned from data packets, as in v4 | Removes the extra delay with fast nodes, but costs 6% more energy in our 9 cases and delivery with 20 sources |
| Waits that depend on the traffic heard | 1 to 2 points less delivery, no clear gain in delay |

## 3. LAQR-E v6

v6 is v5 with one new rule and three parts fewer:

| Change against v5 | Option |
|---|---|
| New: a node that stepped in on an open copy sends the packet at most twice (once and one retry) | `--stepRetx=1` |
| The waits before a retry are v4's again: 0.5 s plus up to 1 s at random | `--ackWait=0.5 --retxJitter=1` |
| Gone: the gate and its two release rules | |
| Gone: the rule that a node steps in only if it heard one sender | |

Everything else is as in docs/38, section 2. `laqr_v6` in `ns3_port/batch.py`, frozen on 24 Dec 2026, binary `v5_work/laqr-sim-v6`, before any run
on seeds 410 and above. Link quality in v5 and v6 is counted from the packets heard and missed. (Wording corrected on 25 Dec 2026: every packet a node hears from a neighbour, hello or data, carries a counter, and a gap counts as missed packets. Earlier texts said "from beacons only", which was wrong; the program and all results are unchanged.) v4, v5, QLFR, DBR and LQ-T2OR give the same output on this build as before (11 of 11 comparisons).
A sample of 51 reported runs of v3, v4, QLFR and DBR (`scripts/check_reported_results.py`) is also reproduced exactly by this build.

Check on six development seeds that were not used for these choices (105-110; `v5_work/val6.csv`), v6 against v4:

| Case | Delivery v4 -> v6 | Delay | Energy |
|---|---|---|---|
| Ours, 500 nodes, 20 sources | 91.8 -> 92.9% | x1.22 | x1.10 |
| Ours, 300 nodes, 50 sources | 31.9 -> 40.2% | x1.12 | x1.05 |
| Ours, 300 nodes, 1 / 2 sources | 99.7 -> 100% / 99.5 -> 99.8% | x1.04 / x1.04 | x1.01 / x1.02 |
| Ours, 300 nodes, 5 m/s | 99.3 -> 99.1% | x1.16 | x1.04 |
| Ours, 100 nodes, 10 sources | 87.0 -> 95.9% | x0.97 | x1.04 |
| Ours, 300 nodes, 1 buoy | 95.5 -> 98.4% | x0.95 | x0.89 |
| Paper, 100 nodes | 73.9 -> 87.8% | x1.04 | x1.13 |
| Paper, 200 nodes | 97.1 -> 99.1% | x0.96 | x0.87 |
| Paper, 500 nodes (5 seeds) | 99.4 -> 99.8% | x0.92 | x0.86 |
| Rare collisions, 100 nodes | 84.2 -> 93.3% | x1.06 | x1.08 |
| Rare collisions, 300 nodes, 5 m/s | 99.5 -> 99.5% | x1.34 | x0.73 |

Costs known before the final runs: more delay with fast nodes and with 20 sources or more, and more energy in thin networks.

## 4. Rules set before the final runs

Written on 24 Dec 2026 before any run on seeds 410 and above. v6 replaces v4 only if all of these hold; otherwise the result is reported as it is.
"Clearly lower" means: the mean difference in delivery is below -0.5 points and its 95% interval over the runs (paired by seed) does not
include 0. v5's rule 4 had no interval; its two misses were 3 packets of 500 and 6 of 1,000. The result under that stricter rule is reported too.

| No. | Setting | Rule |
|---|---|---|
| 1 | Paper, k = 0.05 s, 3 m/s, 100-500 nodes | Delivery at 100 nodes higher than v4's, at no node count more than 0.5 points lower |
| 2 | same | Energy at least 10% lower than v4's at every node count from 200 up |
| 3 | same | Mean delay at most 5% longer than v4's at every node count from 200 up |
| 4 | Ours, 32 main cases | Delivery in no case clearly lower than v4's |
| 5 | same | On average energy at most 5% higher and delay at most 0.3 s longer than v4's |
| 6 | Heavy traffic, 9 cases with 10 to 50 sources | Delivery in no case clearly lower than v4's and on average higher; on average energy at most 10% higher and delay at most 25% longer |
| 7 | Paper with rare collisions, k = 0.05 s, 3 m/s | Delivery at no node count clearly lower than v4's; on average less energy and at most 0.3 s more delay |

Runs: 10 per case, 30 per case with 100 or 150 nodes in the paper's settings and with 100 nodes in ours (docs/38, section 19).

Seeds: 410-419 paper (420-439 more for 100 and 150 nodes), 440-449 ours (450-469 more for 100 nodes), 470-479 heavy traffic and harsh
conditions (480-499 more for 150 nodes), 480-489 v6 without each part. Queue: `v5_work/final6.sh`.
Every table shows delivery with delay, energy and lifetime for QLFR, v4, v6 and QLFR with the recovery parts of v6 (`qlfr_v6`).

## 5. Results of the seven rules

`python3 scripts/check_rules.py v6` prints every case with its 95% interval. The script gives the known verdicts for v5 (docs/38, section 5).

| No. | Result |
|---|---|
| 1. Delivery, paper | Passed: +11.0 +- 1.0 points at 100 nodes (30 runs), +0.2 to +3.8 elsewhere |
| 2. Energy, paper | Passed: 12-16% lower from 200 nodes up |
| 3. Delay, paper | Passed: 5-11% shorter from 200 nodes up |
| 4. Delivery, ours | Passed: no case clearly lower, worst -0.2 points; v5's stricter rule would be met too |
| 5. Averages, ours | Passed: energy x0.99, delay +0.09 s, delivery +1.0 points |
| 6. Heavy traffic | Passed: no case clearly lower, on average +4.8 points, energy x1.04, delay x1.08 |
| 7. Rare collisions | Passed: no node count clearly lower, on average +0.8 points, energy x0.78, delay +0.07 s |

Base paper's setting, k = 0.05 s, 3 m/s, seeds 410-419 (410-439 for 100 and 150 nodes). Q = QLFR, Q+ = QLFR with the recovery parts of v6.
Energy in kJ, lifetime (first node empty) in hours.

| Nodes | Delivery Q | v4 | v6 | Q+ | Delay Q | v4 | v6 | Q+ | Energy Q | v4 | v6 | Q+ | Lifetime Q | v4 | v6 | Q+ |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 100 | 44.4% | 77.9% | **88.9%** | 88.5% | 0.99 s | 2.64 s | 2.77 s | 2.76 s | 3.3 | 5.5 | 6.0 | 6.0 | 6.9 | 4.0 | 3.7 | 3.7 |
| 150 | 59.2% | 93.8% | **97.6%** | 97.7% | 1.11 s | 2.60 s | 2.54 s | 2.58 s | 6.4 | 11.3 | 10.5 | 10.5 | 5.2 | 2.9 | 3.2 | 3.2 |
| 200 | 66.4% | 96.8% | **99.1%** | 99.0% | 1.24 s | 2.57 s | 2.44 s | 2.47 s | 10.1 | 17.1 | 15.0 | 14.9 | 4.4 | 2.5 | 2.9 | 3.0 |
| 250 | 69.2% | 98.6% | **99.4%** | 99.3% | 1.32 s | 2.57 s | 2.36 s | 2.57 s | 14.0 | 22.7 | 19.3 | 19.7 | 4.0 | 2.4 | 2.9 | 2.8 |
| 300 | 72.5% | 99.2% | **99.7%** | 99.8% | 1.34 s | 2.48 s | 2.22 s | 2.44 s | 17.8 | 28.0 | 23.5 | 24.2 | 3.8 | 2.3 | 2.8 | 2.7 |
| 350 | 70.9% | 99.2% | **99.8%** | 99.4% | 1.40 s | 2.52 s | 2.25 s | 2.49 s | 21.9 | 33.7 | 28.5 | 29.8 | 3.6 | 2.2 | 2.7 | 2.6 |
| 400 | 75.0% | 99.5% | **99.8%** | 99.7% | 1.41 s | 2.34 s | 2.12 s | 2.34 s | 25.4 | 38.3 | 32.5 | 34.0 | 3.6 | 2.3 | 2.7 | 2.6 |
| 450 | 74.8% | 99.5% | **99.7%** | 99.6% | 1.45 s | 2.43 s | 2.18 s | 2.46 s | 29.3 | 44.1 | 37.7 | 39.8 | 3.5 | 2.2 | 2.6 | 2.5 |
| 500 | 74.1% | 99.3% | **99.8%** | 99.7% | 1.48 s | 2.37 s | 2.14 s | 2.47 s | 33.2 | 49.7 | 42.8 | 45.3 | 3.4 | 2.2 | 2.6 | 2.5 |

Heavy traffic (ours, 3 m/s, seeds 470-479, 470-499 with 100 nodes), delivery and mean delay, differences with 95% intervals:

<!-- table:heavy -->
| Case | QLFR | v4 | v5 | v6 | Q+ | v6 against v4, points | Delay | Energy | Lifetime |
|---|---|---|---|---|---|---|---|---|---|
| 100 nodes, 20 sources | 17.3%, 1.9 s | 66.1%, 7.8 s | 75.9%, 7.8 s | 81.3%, 7.9 s | 81.3%, 7.8 s | +15.2 +- 1.0 | x1.01 | x1.07 | x1.00 |
| 300 nodes, 15 sources | 47.2%, 3.2 s | 97.3%, 5.4 s | 98.9%, 6.1 s | 99.0%, 5.4 s | 98.3%, 5.7 s | +1.7 +- 0.4 | x1.01 | x1.02 | x1.01 |
| 300 nodes, 20 sources, no fading | 38.0%, 3.2 s | 85.8%, 8.8 s | 82.1%, 11.9 s | 92.6%, 8.4 s | 91.4%, 8.6 s | +6.9 +- 0.8 | x0.96 | x1.01 | x1.02 |
| 300 nodes, 20 sources | 38.7%, 3.4 s | 92.4%, 7.2 s | 89.1%, 11.4 s | 95.3%, 7.5 s | 94.0%, 7.7 s | +2.9 +- 0.7 | x1.04 | x1.05 | x0.98 |
| 300 nodes, 30 sources | 26.8%, 3.5 s | 66.7%, 11.4 s | 59.7%, 16.3 s | 70.1%, 13.3 s | 69.8%, 13.1 s | +3.4 +- 1.0 | x1.16 | x1.06 | x0.99 |
| 300 nodes, 50 sources | 15.9%, 3.6 s | 30.5%, 14.9 s | 35.3%, 17.7 s | 39.2%, 16.9 s | 40.6%, 16.5 s | +8.7 +- 1.0 | x1.14 | x1.05 | x1.04 |
| 500 nodes, 10 sources | 61.3%, 3.3 s | 99.5%, 3.6 s | 99.7%, 4.0 s | 99.8%, 3.8 s | 99.5%, 4.3 s | +0.3 +- 0.2 | x1.05 | x1.03 | x0.98 |
| 500 nodes, 20 sources, no fading | 39.4%, 3.7 s | 82.3%, 9.7 s | 64.5%, 18.2 s | 85.0%, 11.3 s | 80.5%, 12.6 s | +2.7 +- 3.9 | x1.16 | x1.01 | x1.04 |
| 500 nodes, 20 sources | 40.1%, 3.8 s | 91.4%, 7.1 s | 72.4%, 17.7 s | 93.2%, 8.7 s | 88.7%, 10.4 s | +1.8 +- 1.9 | x1.22 | x1.08 | x0.92 |

Transmissions per packet, v4 -> v6: 100/20: 22 -> 22; 300/15: 26 -> 21; 300/20 no fading: 40 -> 36; 300/20: 29 -> 28; 300/30: 33 -> 40; 300/50: 26 -> 32; 500/10: 23 -> 18; 500/20 no fading: 47 -> 54; 500/20: 31 -> 40
<!-- end -->

What this says, costs included:
- The breakdown is gone. With 500 nodes and 20 sources v6 is at least as good as v4; its lead there (+1.8 +- 1.9 and +2.7 +- 3.9 points) is within the
  spread between runs, and it takes 16-22% more time. With 30 or 50 sources no protocol works well.
- Against v4 the gain in delivery is large only in thin networks: +11.0 points at 100 nodes in the paper's setting for 8% more energy, 5% more
  delay and 6% less lifetime; +5 to +8 points in ours for 8-10% more energy, +15 with 20 sources. From 200 nodes up both deliver nearly everything; there the
  gain is 12-16% less energy, 5-11% less delay and 16-22% more lifetime in the paper's setting. In ours, energy is about equal.
- With fast nodes (5 m/s, ours) v6 takes 12-16% more time than v4 at the same delivery.
- Against QLFR as published, v6 delivers 25 to 45 points more in the paper's setting, but takes 1.44 to 2.79 times as long and uses 1.28 to
  1.85 times the energy; the first node is empty after 0.54 to 0.77 of QLFR's time. Per delivered packet v6 uses 0.92 to 0.99 of QLFR's energy.
- QLFR with the same recovery parts delivers within 0.4 points of v6 in the paper's setting. So the gain in delivery comes from the recovery
  parts, not from our choice of forwarders. That choice (link quality counted from packets heard and missed, together with our Q-learning, instead of
  QLFR's Q-learning) saves 8-14% of the delay and 2-6% of the energy from 250 nodes up, and brings 4.5
  points with 500 nodes and 20 sources.

## 6. All 45 settings of the base paper

9 node counts (100-500) x 5 pairs of the movement factor k and the speed, seeds 410-419 (410-439 for 100 and 150 nodes). Ranges are over the 9 node
counts. In the lines below each table, "+-" is the 95% interval over the runs and the brackets give the range over the settings. "Beyond the interval" means
that the 95% interval of the paired difference leaves out 0; it is not corrected for testing 45 settings, so one or two cases on each side may be chance.

Normal packets, 20 kbit/s (`results/paper_tests/v6/paper_v6.csv`):

<!-- table:paper45 -->
| k, speed | Delivery QLFR | v4 | v6 | Q+ | v6 against v4, points | Delay v6/v4 | Energy v6/v4 | Delay v6/QLFR | Energy v6/QLFR | Delay v6/Q+ | Energy v6/Q+ |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.01 s, 3 m/s | 25.9-51.9% | 76.3-98.7% | 88.0-99.9% | 87.8-99.6% | +0.8 to +11.7 | x0.91-1.03 | x0.92-1.10 | x2.54-3.61 | x1.61-2.21 | x0.91-1.01 | x0.97-1.02 |
| 0.05 s, 1 m/s | 47.0-75.8% | 87.8-99.8% | 92.3-100.0% | 91.7-99.8% | +0.2 to +4.5 | x0.73-1.01 | x0.78-1.00 | x1.12-2.61 | x1.21-1.94 | x0.84-1.01 | x0.95-1.02 |
| 0.05 s, 3 m/s | 44.4-75.0% | 77.9-99.5% | 88.9-99.8% | 88.5-99.8% | +0.2 to +11.0 | x0.89-1.05 | x0.84-1.08 | x1.44-2.79 | x1.28-1.85 | x0.86-1.00 | x0.94-1.01 |
| 0.05 s, 5 m/s | 43.3-73.9% | 66.6-98.8% | 86.5-99.4% | 86.3-99.5% | +0.2 to +19.9 | x1.01-1.08 | x0.89-1.18 | x1.91-3.04 | x1.33-1.79 | x1.00-1.09 | x0.97-1.01 |
| 0.1 s, 3 m/s | 53.6-84.9% | 78.9-99.7% | 89.3-100.0% | 88.9-99.8% | +0.0 to +10.4 | x0.86-1.06 | x0.76-1.07 | x1.15-2.49 | x1.08-1.68 | x0.89-1.00 | x0.94-1.01 |

- v6 against v4: +2.4 +- 0.2 (+0.0 to +19.9), 45 cases, delay x0.94, energy x0.89. Delivery is higher beyond the interval in 35 and lower in 0; clearly lower (section 4) in 0.
- v6 against QLFR: +33.3 +- 0.6 (+14.8 to +62.1), 45 cases, delay x2.00, energy x1.46. Delivery is higher beyond the interval in 45 and lower in 0; clearly lower (section 4) in 0.
- v6 against Q+: +0.2 +- 0.1 (-0.4 to +0.8), 45 cases, delay x0.95, energy x0.98. Delivery is higher beyond the interval in 7 and lower in 1; clearly lower (section 4) in 0.
- Lifetime against v4 by node count: 100: x0.93, 150: x1.08, 200: x1.16, 250: x1.21, 300: x1.23, 350: x1.21, 400: x1.22, 450: x1.21, 500: x1.20
- v6 against DBR: +33.0 +- 0.7 (+30.4 to +38.3), 9 cases, delay x1.56, energy x3.08. Delivery is higher beyond the interval in 9 and lower in 0; clearly lower (section 4) in 0.
- DBR delivers 50.6-69.4%.
<!-- end -->

- **Against v4:** delivery is higher in 35 of 45 settings and lower in none, by 4.5-19.9 points at 100 nodes and at most 1.8 from 300 nodes up. From 200 nodes up v6
  uses 4-24% less energy in every setting. The costs: at 100 nodes 7-19% more energy, except at 1 m/s, and at 5 m/s 1-9% more delay at every node count.
- **Against QLFR as published:** 14.8-62.1 points more, at 1.12-3.61 times the delay and 1.08-2.21 times the energy.
- **Against QLFR with the recovery parts of v6:** the same delivery (+0.2 points on average, -0.4 to +0.8). Our choice of forwarders saves 5% of the delay and 2% of the energy on
  average, most at 1 m/s with many nodes (up to 16% delay, 5% energy) and nothing at 5 m/s, where it is up to 9% slower.
- **Against DBR** (k = 0.05 s, 3 m/s only): 30-38 points more, but DBR is faster and uses a third of the energy, because it neither retries nor sends beacons.

Rare collisions, 2 Mbit/s (`paper_v6_rare.csv`):

<!-- table:rare45 -->
| k, speed | Delivery QLFR | v4 | v6 | Q+ | v6 against v4, points | Delay v6/v4 | Energy v6/v4 | Delay v6/QLFR | Energy v6/QLFR | Delay v6/Q+ | Energy v6/Q+ |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.01 s, 3 m/s | 92.0-95.2% | 89.9-100.0% | 94.3-100.0% | 94.2-100.0% | -0.1 to +4.5 | x1.02-1.10 | x0.69-0.99 | x1.08-1.20 | x0.51-0.84 | x0.99-1.02 | x0.88-1.02 |
| 0.05 s, 1 m/s | 92.5-95.1% | 94.1-100.0% | 95.9-100.0% | 95.3-100.0% | +0.0 to +1.8 | x0.99-1.01 | x0.69-0.95 | x1.06-1.15 | x0.61-0.96 | x0.93-0.97 | x0.93-1.03 |
| 0.05 s, 3 m/s | 91.5-95.2% | 87.3-100.0% | 93.3-100.0% | 92.3-100.0% | -0.1 to +6.0 | x1.01-1.29 | x0.71-1.02 | x1.36-1.49 | x0.60-0.87 | x0.99-1.12 | x0.91-1.03 |
| 0.05 s, 5 m/s | 91.2-95.0% | 78.8-99.8% | 91.4-99.6% | 91.1-99.7% | -0.4 to +12.6 | x1.04-1.66 | x0.72-1.11 | x1.76-2.22 | x0.61-0.82 | x1.04-1.50 | x0.93-1.02 |
| 0.1 s, 3 m/s | 90.4-95.3% | 85.5-100.0% | 92.5-100.0% | 91.6-99.8% | -0.1 to +7.0 | x1.03-1.31 | x0.68-1.03 | x1.63-1.74 | x0.63-0.92 | x1.00-1.14 | x0.92-1.03 |

- v6 against v4: +0.8 +- 0.2 (-0.4 to +12.6), 45 cases, delay x1.14, energy x0.77. Delivery is higher beyond the interval in 12 and lower in 0; clearly lower (section 4) in 0.
- v6 against QLFR: +4.5 +- 0.1 (+0.3 to +5.3), 45 cases, delay x1.45, energy x0.69. Delivery is higher beyond the interval in 44 and lower in 0; clearly lower (section 4) in 0.
- v6 against Q+: +0.2 +- 0.1 (-0.4 to +1.0), 45 cases, delay x1.08, energy x0.95. Delivery is higher beyond the interval in 4 and lower in 0; clearly lower (section 4) in 0.
- Lifetime against v4 by node count: 100: x0.99, 150: x1.21, 200: x1.35, 250: x1.42, 300: x1.45, 350: x1.45, 400: x1.45, 450: x1.43, 500: x1.38
- v6 against DBR: -0.0 +- 0.1 (-0.1 to +0.2), 9 cases, delay x1.18, energy x0.39. Delivery is higher beyond the interval in 0 and lower in 0; clearly lower (section 4) in 0.
- DBR delivers 93.1-100.0%.
<!-- end -->

- **Against v4:** delivery is higher in 12 of 45 settings and lower in none (v5: lower in 6). v6 uses 23% less energy on average but takes 14% more time.
- **Weak point: movement of 5 m/s.** The delay grows with the number of nodes, from x1.04 at 100 to x1.66 at 450 and 500 nodes (0.64 -> 1.06 s). QLFR with the recovery parts
  takes 0.71 s there, so the cause is our choice of forwarders. The reason is known from development (section 2): v6 counts links from the packets it hears of a neighbour,
  (without Q-learning the delay is the same, section 13),
  and these are out of date when nodes move fast. Learning links from the forwards of its own packets as well removes the extra delay, but costs energy and, with 20 sources, delivery.
- **Against QLFR as published:** 4.5 points more on average and 31% less energy, at 1.06-2.22 times the delay. With 100 nodes and 5 m/s both deliver about 91%.
- **Against DBR** (k = 0.05 s, 3 m/s only): DBR delivers the same, and v6 takes 18% longer on average. Where collisions are rare, plain flooding is enough for delivery; what v6 brings
  is 61% less energy.

## 7. Delay on the same packets

A protocol's mean delay counts only the packets it delivered, and QLFR delivers the easier ones. Here only packets count that both delivered in the same run (paper's
setting, k = 0.05 s, 3 m/s, seeds 410-419, `same_packets.csv`):

<!-- table:same -->
| Nodes | Compared with | Common packets | Its delay | v6 | Difference |
|---|---|---|---|---|---|
| 100 | v4 | 180 | 2.66 s | 2.74 s | +0.08 +- 0.10 s |
| 300 | v4 | 248 | 2.48 s | 2.22 s | -0.26 +- 0.07 s |
| 500 | v4 | 248 | 2.37 s | 2.13 s | -0.23 +- 0.07 s |
| 100 | Q+ | 205 | 2.85 s | 2.80 s | -0.05 +- 0.11 s |
| 300 | Q+ | 249 | 2.44 s | 2.22 s | -0.22 +- 0.08 s |
| 500 | Q+ | 249 | 2.47 s | 2.13 s | -0.34 +- 0.10 s |
| 100 | QLFR | 103 | 1.00 s | 2.49 s | +1.50 +- 0.11 s |
| 300 | QLFR | 181 | 1.34 s | 2.07 s | +0.73 +- 0.08 s |
| 500 | QLFR | 185 | 1.48 s | 2.02 s | +0.53 +- 0.10 s |
<!-- end -->

- The longer delay against QLFR is real: on the packets both deliver, v6 still takes 1.36-2.5 times as long. Only a small part of the gap comes from the extra packets.
- Against v4, v6 is 0.23-0.26 s faster at 300 and 500 nodes; at 100 nodes the difference is within the spread between runs. The same holds against QLFR with the
  recovery parts (0.22-0.34 s faster at 300 and 500 nodes).

## 8. Fewer buoys

Our setting, seeds 440-449 (`results/ns3_v6_buoys.csv`):

<!-- table:buoys -->
| Case | QLFR | v4 | v6 | Q+ | v6 against v4, points | Delay | Energy | Lifetime |
|---|---|---|---|---|---|---|---|---|
| 300 nodes, 1 buoy, 3 vehicles | 60.1%, 2.2 s | 89.4%, 2.1 s | 94.1%, 2.0 s | 87.3%, 2.8 s | +4.8 +- 6.0 | x0.94 | x0.90 | x1.10 |
| 300 nodes, 1 buoy, no fading | 66.2%, 2.9 s | 94.2%, 3.1 s | 97.6%, 2.7 s | 92.6%, 4.0 s | +3.3 +- 3.3 | x0.87 | x0.82 | x1.13 |
| 300 nodes, 1 buoy | 62.3%, 3.2 s | 93.8%, 3.5 s | 97.6%, 3.4 s | 92.6%, 5.0 s | +3.8 +- 3.0 | x0.97 | x0.90 | x1.03 |
| 300 nodes, 2 buoys | 76.0%, 2.8 s | 98.7%, 2.9 s | 99.5%, 2.8 s | 98.0%, 3.5 s | +0.8 +- 0.9 | x0.99 | x0.93 | x1.03 |
| 300 nodes, 3 buoys | 79.2%, 2.7 s | 99.0%, 2.6 s | 99.6%, 2.7 s | 99.0%, 3.1 s | +0.6 +- 0.9 | x1.03 | x0.94 | x1.05 |
| 500 nodes, 600 m cube, 1 buoy | 53.0%, 3.9 s | 92.2%, 5.0 s | 97.9%, 4.6 s | 93.0%, 6.5 s | +5.7 +- 3.2 | x0.92 | x0.88 | x1.15 |
| 500 nodes, 600 m cube, 2 buoys | 65.8%, 3.5 s | 95.8%, 4.2 s | 99.4%, 3.9 s | 96.6%, 5.1 s | +3.6 +- 3.4 | x0.92 | x0.88 | x1.14 |
<!-- end -->

- With 1 buoy v6 delivers 3.3-5.7 points more than v4 with 10-18% less energy and 3-13% less delay. With 2 or 3 buoys in the normal cube the gain is within the spread between runs.
- **Here our choice of forwarders matters:** with 1 buoy v6 delivers 4.9-6.8 points more than QLFR with the same recovery parts, is 0.8-1.9 s faster and uses 2-14% less energy. With few buoys there are fewer ways to the
  surface, so choosing the right nodes counts for more.
- The spread between runs is larger here than elsewhere (+-3 points and more), because everything depends on where the single buoy is. The case
  with 3 vehicles (+4.8 +- 6.0 against v4) proves nothing by itself.

## 9. Short candidate lists

Our setting, all protocols limited to the same list length, seeds 440-449 (440-469 with 100 nodes; `results/ns3_v6_shortlist.csv`):

<!-- table:short -->
| Case | QLFR | v4 | v6 | Q+ | v6 against v4, points | Delay | Energy | Lifetime |
|---|---|---|---|---|---|---|---|---|
| 100 nodes, 10 sources, list of 2 | 13.8%, 1.0 s | 56.2%, 4.9 s | 78.3%, 5.2 s | 76.1%, 5.3 s | +22.2 +- 1.3 | x1.06 | x1.28 | x0.83 |
| 100 nodes, 10 sources, list of 3 | 24.2%, 1.2 s | 72.4%, 4.7 s | 89.8%, 5.0 s | 88.9%, 5.1 s | +17.4 +- 1.1 | x1.08 | x1.21 | x0.88 |
| 100 nodes, 10 sources, list of 4 | 30.0%, 1.5 s | 80.4%, 4.6 s | 94.2%, 4.8 s | 93.0%, 4.8 s | +13.8 +- 1.1 | x1.03 | x1.14 | x0.92 |
| 300 nodes, 10 sources, list of 2 | 18.3%, 1.0 s | 67.2%, 4.5 s | 80.3%, 5.7 s | 77.6%, 6.0 s | +13.1 +- 2.0 | x1.25 | x1.36 | x0.75 |
| 300 nodes, 10 sources, list of 3 | 33.3%, 1.3 s | 85.8%, 4.1 s | 94.3%, 5.1 s | 92.5%, 5.4 s | +8.5 +- 1.2 | x1.24 | x1.28 | x0.77 |
| 300 nodes, 10 sources, list of 4 | 42.6%, 1.7 s | 93.1%, 3.8 s | 98.2%, 4.4 s | 97.5%, 4.8 s | +5.1 +- 1.7 | x1.15 | x1.18 | x0.84 |
| 300 nodes, 10 sources, list of 6 | 55.0%, 2.4 s | 98.4%, 3.7 s | 99.7%, 3.9 s | 99.3%, 4.2 s | +1.3 +- 0.5 | x1.03 | x1.07 | x0.95 |
| 500 nodes, 10 sources, list of 3 | 35.0%, 1.3 s | 87.3%, 3.9 s | 94.4%, 5.1 s | 92.3%, 5.4 s | +7.1 +- 0.7 | x1.31 | x1.32 | x0.74 |
<!-- end -->

- With lists of 2 to 4 nodes v6 delivers 5-22 points more than v4, but this costs 14-36% more energy, 3-31% more time and 8-26% of the lifetime.
- **Price of the overload fix:** with short lists v5 delivered clearly more than v6 does (300 nodes, list of 2: 95.9% against 80.3%; other seeds, docs/38 section 11), because its open copies were
  not limited. It used 1.95 times v4's energy for that, v6 uses 1.36 times.
- Our choice of forwarders brings 0.7-2.6 points against QLFR with the same recovery parts with lists of 2 to 4: with few nodes on the list, it matters which ones.

## 10. Real node types

Our setting, 5 sources, 5 buoys, seeds 440-449 (440-469 with 100 nodes; `results/ns3_v6_real.csv`):

<!-- table:real -->
| Case | QLFR | v4 | v6 | Q+ | v6 against v4, points | Delay | Energy | Lifetime |
|---|---|---|---|---|---|---|---|---|
| fixed sensors, 100 nodes | 54.4%, 1.7 s | 93.5%, 2.4 s | 99.2%, 2.4 s | 99.0%, 2.5 s | +5.7 +- 1.8 | x0.99 | x1.06 | x1.00 |
| floating sensors, 0.3 m/s current, 100 nodes | 52.8%, 1.7 s | 94.1%, 2.5 s | 99.4%, 2.4 s | 99.4%, 2.5 s | +5.3 +- 1.3 | x0.98 | x1.06 | x1.00 |
| moored sensors, 0.3 m/s current, 100 nodes | 53.1%, 1.7 s | 93.6%, 2.4 s | 99.3%, 2.4 s | 99.2%, 2.5 s | +5.8 +- 1.6 | x0.99 | x1.06 | x1.01 |
| random movement, 100 nodes | 54.6%, 1.7 s | 91.6%, 3.0 s | 98.4%, 2.9 s | 98.2%, 2.9 s | +6.8 +- 1.0 | x0.96 | x1.08 | x0.95 |
| fixed sensors, 300 nodes | 84.5%, 2.3 s | 99.8%, 2.1 s | 100.0%, 2.0 s | 99.8%, 2.2 s | +0.2 +- 0.3 | x0.97 | x0.93 | x1.13 |
| floating sensors, 0.3 m/s current, 300 nodes | 83.5%, 2.4 s | 99.8%, 2.0 s | 100.0%, 2.0 s | 99.9%, 2.3 s | +0.2 +- 0.2 | x0.96 | x0.93 | x1.10 |
| moored sensors, 0.3 m/s current, 300 nodes | 84.1%, 2.4 s | 99.9%, 2.0 s | 99.9%, 2.0 s | 99.6%, 2.2 s | +0.0 +- 0.1 | x0.97 | x0.93 | x1.13 |
| random movement, 300 nodes | 84.8%, 2.4 s | 99.8%, 2.4 s | 99.8%, 2.4 s | 99.6%, 2.6 s | +0.0 +- 0.3 | x1.03 | x0.98 | x1.04 |

- v6 against v4: +3.0 +- 0.6 (+0.0 to +6.8), 8 cases, delay x0.98, energy x1.00. Delivery is higher beyond the interval in 4 and lower in 0; clearly lower (section 4) in 0.
- v6 against v4: +1.9 +- 0.8 (+0.1 to +5.5), 12 cases, delay x1.01, energy x1.05. Delivery is higher beyond the interval in 7 and lower in 0; clearly lower (section 4) in 0.
  (the second line: the same sensors with 3 moving vehicles added, kept out of the main results)
<!-- end -->

- With 100 nodes v6 delivers 5.3-6.8 points more than v4 for 6-8% more energy, at about the same delay. With 300 nodes both deliver nearly everything and v6 uses 2-7% less energy.
- QLFR with the recovery parts delivers within 0.3 points of v6 in all 8 cases.

## 11. Failures, empty regions, rough sea, wrong gauges and clocks

Our setting, 5 sources, K = 9, seeds 470-479 (470-499 with 150 nodes; `results/ns3_v6_harsh.csv`):

<!-- table:harsh -->
| Case | QLFR | v4 | v6 | Q+ | v6 against v4, points | Delay | Energy | Lifetime |
|---|---|---|---|---|---|---|---|---|
| 20% of the nodes fail halfway, 150 nodes | 66.3%, 2.0 s | 96.7%, 2.8 s | 99.4%, 2.7 s | 99.3%, 2.8 s | +2.7 +- 0.6 | x0.99 | x1.03 | x1.01 |
| 20% of the nodes fail halfway, 300 nodes | 79.9%, 2.4 s | 99.7%, 2.4 s | 99.6%, 2.5 s | 99.6%, 2.8 s | -0.1 +- 0.4 | x1.05 | x1.00 | x1.02 |
| 40% of the nodes fail halfway, 150 nodes | 59.3%, 1.9 s | 93.9%, 2.9 s | 99.0%, 2.9 s | 98.9%, 2.9 s | +5.1 +- 0.8 | x0.99 | x1.06 | x0.97 |
| 40% of the nodes fail halfway, 300 nodes | 78.2%, 2.3 s | 99.4%, 2.5 s | 99.6%, 2.6 s | 99.8%, 2.8 s | +0.2 +- 0.5 | x1.03 | x1.00 | x1.03 |
| 3 of 5 buoys fail halfway, 150 nodes | 65.7%, 2.2 s | 96.7%, 3.0 s | 99.0%, 3.0 s | 98.3%, 3.2 s | +2.4 +- 0.7 | x0.99 | x0.99 | x1.01 |
| 3 of 5 buoys fail halfway, 300 nodes | 79.0%, 2.6 s | 99.3%, 2.6 s | 99.4%, 2.7 s | 99.1%, 3.1 s | +0.1 +- 0.7 | x1.05 | x0.97 | x1.02 |
| empty region, radius 100 m, 150 nodes | 71.3%, 2.0 s | 97.8%, 2.6 s | 99.6%, 2.7 s | 99.2%, 2.8 s | +1.7 +- 0.4 | x1.00 | x1.00 | x1.03 |
| empty region, radius 100 m, 300 nodes | 83.5%, 2.4 s | 99.8%, 2.3 s | 99.9%, 2.4 s | 99.9%, 2.6 s | +0.1 +- 0.2 | x1.02 | x0.99 | x1.02 |
| empty region, radius 150 m, 150 nodes | 71.1%, 2.0 s | 97.5%, 2.6 s | 99.4%, 2.6 s | 99.4%, 2.7 s | +1.9 +- 0.5 | x1.01 | x1.01 | x1.05 |
| empty region, radius 150 m, 300 nodes | 85.1%, 2.4 s | 99.8%, 2.3 s | 99.8%, 2.3 s | 99.7%, 2.6 s | -0.0 +- 0.3 | x1.03 | x0.96 | x1.07 |
| rough sea, 6 dB, 5 rounds, 150 nodes | 94.8%, 0.8 s | 100.0%, 0.8 s | 100.0%, 0.8 s | 100.0%, 0.9 s | +0.0 +- 0.0 | x1.10 | x0.89 | x1.11 |
| rough sea, 6 dB, 5 rounds, 300 nodes | 95.0%, 0.7 s | 100.0%, 0.7 s | 100.0%, 0.8 s | 100.0%, 0.9 s | +0.0 +- 0.0 | x1.15 | x0.97 | x1.05 |
| rough sea, 10 dB, 5 rounds, 150 nodes | 95.0%, 0.5 s | 100.0%, 0.6 s | 100.0%, 0.6 s | 100.0%, 0.7 s | +0.0 +- 0.0 | x1.09 | x0.93 | x1.12 |
| rough sea, 10 dB, 5 rounds, 300 nodes | 95.2%, 0.5 s | 100.0%, 0.6 s | 100.0%, 0.6 s | 100.0%, 0.7 s | +0.0 +- 0.0 | x1.09 | x0.98 | x1.03 |
| depth error 2 m, 150 nodes | 71.2%, 2.1 s | 97.7%, 2.7 s | 99.4%, 2.7 s | 99.5%, 2.8 s | +1.7 +- 0.5 | x1.00 | x1.01 | x0.99 |
| depth error 2 m, 300 nodes | 82.3%, 2.5 s | 99.7%, 2.4 s | 99.9%, 2.6 s | 99.6%, 2.7 s | +0.2 +- 0.2 | x1.07 | x0.99 | x1.01 |
| depth error 10 m, 150 nodes | 70.2%, 2.0 s | 97.3%, 2.7 s | 99.5%, 2.7 s | 99.2%, 2.8 s | +2.2 +- 0.6 | x1.00 | x1.01 | x1.01 |
| depth error 10 m, 300 nodes | 82.1%, 2.4 s | 99.6%, 2.4 s | 99.9%, 2.5 s | 99.7%, 2.7 s | +0.3 +- 0.4 | x1.06 | x1.00 | x0.99 |
| beacon times off by up to 2 s, 150 nodes | 67.8%, 2.1 s | 97.3%, 2.8 s | 99.5%, 2.8 s | 99.4%, 2.9 s | +2.2 +- 0.5 | x1.02 | x1.02 | x0.99 |
| beacon times off by up to 2 s, 300 nodes | 80.0%, 2.6 s | 99.6%, 2.5 s | 99.7%, 2.7 s | 99.8%, 2.9 s | +0.0 +- 0.5 | x1.06 | x1.00 | x1.02 |
| beacon times off by up to 10 s, 150 nodes | 20.4%, 1.6 s | 93.2%, 3.3 s | 99.1%, 3.2 s | 99.1%, 3.3 s | +5.9 +- 0.9 | x0.97 | x1.07 | x0.94 |
| beacon times off by up to 10 s, 300 nodes | 48.8%, 2.4 s | 99.3%, 3.1 s | 99.7%, 3.3 s | 99.4%, 3.6 s | +0.4 +- 0.5 | x1.06 | x1.02 | x0.99 |

- v6 against v4: +1.2 +- 0.2 (-0.1 to +5.9), 22 cases, delay x1.04, energy x1.00. Delivery is higher beyond the interval in 9 and lower in 0; clearly lower (section 4) in 0.
- v6 against QLFR: +25.0 +- 0.8 (+4.8 to +78.7), 22 cases, delay x1.23, energy x0.87. Delivery is higher beyond the interval in 22 and lower in 0; clearly lower (section 4) in 0.
- v6 against Q+: +0.1 +- 0.1 (-0.1 to +0.7), 22 cases, delay x0.94, energy x1.00. Delivery is higher beyond the interval in 3 and lower in 0; clearly lower (section 4) in 0.
<!-- end -->

- v6 delivers at least 99.0% in all 22 cases (v4 at least 93.2%). With 150 nodes, outside rough sea, it delivers 1.7-5.9 points more than v4 at the same delay (x0.97-1.02) for up to
  7% more energy. The gain is largest when 40% of the nodes fail (+5.1) and when beacon times are off by up to 10 s (+5.9).
- With 300 nodes both deliver nearly everything; there v6 takes 2-7% more time and brings no clear gain.
- In rough sea (5 rounds) both deliver everything; v6 saves 2-11% energy and takes 9-15% more time.
- QLFR depends on common beacon times: with errors of up to 10 s it falls to 20% at 150 nodes and 49% at 300.
- QLFR with the recovery parts delivers within 0.7 points of v6 in all 22 cases.

## 12. LQ-T2OR with the same recovery parts

LQ-T2OR got the parts of v6 that work without a candidate list (`lqt2or_v6`). Averages over the cases, with the range of the delivery difference:

<!-- table:lqt2or -->
| Group | LQ-T2OR + parts against LQ-T2OR, points | Delay | Energy | v6 against LQ-T2OR + parts, points | Delay | Energy |
|---|---|---|---|---|---|---|
| Main set | +30.5 +- 0.7 (+0.2 to +53.7), 32 cases | x1.29 | x1.11 | -0.3 +- 0.1 (-2.1 to +0.2), 32 cases | x0.57 | x0.60 |
| Fewer buoys | +33.8 +- 1.8 (+27.6 to +40.0), 7 cases | x1.31 | x1.16 | -1.7 +- 1.0 (-5.2 to -0.4), 7 cases | x0.61 | x0.55 |
| Harsh conditions | +24.3 +- 0.7 (+0.9 to +38.1), 22 cases | x1.17 | x0.98 | -0.2 +- 0.1 (-0.8 to +0.2), 22 cases | x0.71 | x0.60 |
| 20 and 50 sources | +35.9 +- 1.7 (+16.0 to +51.8), 3 cases | x7.54 | x1.60 | +15.5 +- 1.0 (+10.7 to +22.9), 3 cases | x0.34 | x0.92 |
<!-- end -->

- The recovery parts lift LQ-T2OR by 24-36 points on average, as they do QLFR. They are the main contribution of this work and not tied to one protocol.
- With up to 10 sources LQ-T2OR with the parts delivers slightly **more** than v6: 0.2-1.7 points on average, and clearly more in 4 of the 32 main cases (up to 2.1 points, at 100 nodes),
  2 of the 7 with fewer buoys and 2 of the 22 harsh ones. For that it uses 1.7-1.8 times the energy of v6 and takes 1.4-1.8 times as long; v6's first node lasts 1.3-2.0 times as long.
- With 20 and 50 sources v6 delivers 10.7-22.9 points more in about a third of the time.

## 13. v6 without each part

Change in delivery against full v6, in points; a minus means that the part helps. Seeds 480-489 (480-509 with 100 nodes; `results/ns3_v6_ablation.csv`).

<!-- table:ablation -->
| v6 without ... | 100 nodes, 5 sources (n = 30) | 100 nodes, 10 sources (n = 30) | 300 nodes, 5 sources (n = 10) | 300 nodes, 5 sources, nSinks=1 (n = 10) | 300 nodes, 10 sources (n = 10) | 500 nodes, 20 sources (n = 10) | Delay, average | Energy, average |
|---|---|---|---|---|---|---|---|---|
| retries | -25.8 +- 1.3 | -48.3 +- 1.1 | -21.3 +- 1.8 | -29.4 +- 2.3 | -41.2 +- 1.3 | -55.7 +- 4.6 | x0.56 | x0.66 |
| open retries and thin-area rule | -7.4 +- 0.9 | -10.5 +- 1.1 | -0.6 +- 0.4 | -3.4 +- 1.6 | -2.6 +- 0.7 | -4.5 +- 4.2 | x0.93 | x0.92 |
| delivery notices | -1.3 +- 0.5 | -6.2 +- 0.6 | -0.4 +- 0.4 | -2.0 +- 0.9 | -6.5 +- 0.5 | -34.8 +- 2.4 | x1.70 | x1.63 |
| one-retry limit for nodes that step in | +0.5 +- 0.4 | +1.2 +- 0.4 | -0.1 +- 0.3 | +0.4 +- 0.6 | -0.0 +- 0.2 | -21.4 +- 2.1 | x1.23 | x1.01 |
| Q-learning (depth and link quality only) | +0.0 +- 0.3 | -0.4 +- 0.5 | -0.5 +- 0.8 | -7.3 +- 3.4 | -0.1 +- 0.2 | +0.7 +- 1.1 | x1.07 | x0.97 |
| thin-area rule | -1.7 +- 0.5 | -2.1 +- 0.5 | +0.1 +- 0.2 | -0.4 +- 0.6 | -0.2 +- 0.3 | -0.4 +- 1.3 | x1.01 | x0.98 |
| delivered packets named in data | -0.1 +- 0.3 | +0.1 +- 0.4 | -0.1 +- 0.3 | +0.0 +- 0.6 | -0.3 +- 0.4 | -5.4 +- 2.0 | x1.04 | x1.03 |
| "delivered" answers | +0.3 +- 0.4 | -0.0 +- 0.4 | -0.0 +- 0.2 | +0.1 +- 0.7 | -0.0 +- 0.3 | -0.2 +- 1.3 | x0.98 | x1.00 |
| repeated buoy notices | +0.1 +- 0.4 | +0.6 +- 0.4 | -0.0 +- 0.2 | -0.2 +- 0.3 | -0.1 +- 0.2 | -1.8 +- 1.1 | x1.00 | x0.95 |
| v4's waits (v5's shorter waits instead) | -0.4 +- 0.4 | -2.2 +- 0.5 | -0.0 +- 0.2 | -0.6 +- 0.5 | -0.5 +- 0.4 | -5.3 +- 2.5 | x0.98 | x1.03 |
| no discount (0.8 instead) | +0.3 +- 0.4 | +0.1 +- 0.3 | +0.0 +- 0.3 | -1.1 +- 0.9 | -0.0 +- 0.2 | +1.2 +- 1.3 | x0.98 | x0.97 |
| (v5's gate added) | +0.2 +- 0.4 | +0.1 +- 0.4 | -0.1 +- 0.2 | -0.4 +- 0.5 | -0.2 +- 0.2 | +1.1 +- 3.1 | x1.01 | x0.97 |
| no links learned from forwards (added back) | +0.0 +- 0.3 | +0.1 +- 0.6 | +0.1 +- 0.3 | -0.0 +- 0.4 | -0.1 +- 0.2 | -3.7 +- 2.4 | x1.05 | x1.04 |
<!-- end -->

- **Parts that matter:** retries (21-56 points), delivery notices (up to 35 points with 20 sources, and 63% more energy without them), open retries (up to 10.5 points at 100 nodes) and the
  one-retry limit (21 points with 500 nodes and 20 sources).
- **Parts that matter in one situation:** Q-learning with 1 buoy (7.3 +- 3.4 points), the thin-area rule at 100 nodes (about 2), v4's waits (2.2 at 100 nodes with 10 sources, 5.3 with 20 sources),
  delivered packets named in data (5.4) and links not learned from forwards (3.7), both with 20 sources.
- **The one-retry limit has a price:** without it v6 would deliver 1.2 +- 0.4 points more at 100 nodes with 10 sources.
- "Delivered" answers show no effect here. The repeated buoy notices cost 5% energy and bring 1.8 +- 1.1 points only with 20 sources. Both could be dropped to make v6 simpler, but
  these 6 cases are all in our setting; docs/38, section 16 shows that small parts must also be tested in the paper's setting first.
- v5's gate would save 3% energy without a measurable change in delivery here; it was left out because it cost delivery with fast nodes in development.

### What Q-learning itself brings

v6 against the same protocol without Q-learning, where a node ranks its neighbours by depth and by the counted link quality only (`v6_fixed_rule`; same seeds as v6, 10 runs
per case). This test was added on 25 Dec 2026, after the final results, to explain them; nothing in v6 was changed because of it. A plus means that Q-learning helps.

<!-- table:noq -->
| Group | v6 against v6 without Q-learning, points | Delay | Energy | Cases higher / lower beyond the interval |
|---|---|---|---|---|
| Paper, normal packets, 1 m/s, k = 0.05 s | +0.5 +- 0.3 (+0.0 to +0.9), 9 cases | x0.93 | x1.01 | 3 / 0 |
| Paper, normal packets, 3 m/s, k = 0.01, 0.05, 0.1 s | +0.5 +- 0.1 (-0.3 to +1.2), 27 cases | x1.03 | x1.06 | 6 / 0 |
| Paper, normal packets, 5 m/s, k = 0.05 s | +0.4 +- 0.5 (+0.0 to +0.8), 9 cases | x1.08 | x1.09 | 1 / 0 |
| Paper, rare collisions, 1 m/s, k = 0.05 s | +1.9 +- 0.9 (+0.4 to +3.4), 9 cases | x0.90 | x1.06 | 4 / 0 |
| Paper, rare collisions, 3 m/s, k = 0.01, 0.05, 0.1 s | +1.5 +- 0.5 (-0.0 to +4.8), 27 cases | x0.97 | x1.11 | 15 / 0 |
| Paper, rare collisions, 5 m/s, k = 0.05 s | +1.6 +- 0.4 (+0.4 to +2.9), 9 cases | x0.99 | x1.16 | 6 / 0 |
| Ours, main cases | +0.5 +- 0.2 (-0.5 to +2.0), 32 cases | x0.99 | x1.05 | 6 / 0 |
| Ours, 1 buoy | +10.4 +- 4.3 (+7.9 to +12.4), 4 cases | x0.66 | x0.95 | 4 / 0 |
| Ours, 2 or 3 buoys | +2.7 +- 1.6 (+1.6 to +4.2), 3 cases | x0.81 | x1.00 | 1 / 0 |
| Heavy traffic | -2.0 +- 0.6 (-6.0 to +0.9), 9 cases | x1.10 | x1.05 | 1 / 4 |
<!-- end -->

- **With few buoys Q-learning is worth its place:** with 1 buoy +7.9 to +12.4 points and a third less delay, with 2 or 3 buoys +1.6 to +4.2 points and 19% less delay, at the same or less energy.
- **With 5 buoys it brings little:** about 0.5 points for 1-9% more energy in the paper's setting and in ours. With rare collisions it brings 1.5-1.9 points on average for 6-16% more energy.
- **In heavy traffic it costs delivery:** 2.0 points less on average (up to 6.0 with 500 nodes, 20 sources and no fading) and 10% more delay.
- So with 5 buoys the recovery parts do nearly all the work, and ranking by depth and link quality alone would be almost as good and simpler.

## 14. Recorded sea channels and 1,000 nodes

Averages over the cases, 5 runs per case, seeds 440-444 (`results/ns3_v6_trace.csv`, `ns3_v6_scale.csv`):

<!-- table:recorded -->
| Group | v6 against v4, points | Delay | Energy | v6 against QLFR, points | Delay | Energy | v6 against Q+, points | Delay | Energy |
|---|---|---|---|---|---|---|---|---|---|
| Fading recorded at 7 sea sites, 300 nodes | +0.2 +- 0.2 (-0.4 to +0.8), 21 cases | x1.02 | x0.96 | +19.1 +- 1.2 (+5.0 to +36.6), 21 cases | x1.07 | x0.76 | +0.3 +- 0.5 (-0.4 to +1.2), 21 cases | x0.93 | x0.98 |
| 300 nodes, 1, 3 or 10 buoys | +1.0 +- 1.7 (-0.2 to +3.4), 6 cases | x1.01 | x0.94 | +22.7 +- 4.2 (+12.8 to +35.2), 6 cases | x0.98 | x0.73 | +1.5 +- 1.9 (-0.3 to +4.2), 6 cases | x0.85 | x0.94 |
| 1,000 nodes, 750 m cube | +0.2 +- 0.3 (-0.2 to +0.5), 2 cases | x0.87 | x0.84 | +24.2 +- 4.3 (+23.8 to +24.6), 2 cases | x1.19 | x1.04 | +0.1 +- 0.3 (-0.1 to +0.2), 2 cases | x0.93 | x0.97 |

- 1,000 nodes, no fading: QLFR 76.0% 2.56 s, v4 99.4% 3.80 s, v6 99.8% 3.13 s, Q+ 99.6% 3.35 s
- 1,000 nodes, K = 9: QLFR 75.1% 3.19 s, v4 99.8% 4.10 s, v6 99.7% 3.73 s, Q+ 99.8% 4.03 s
<!-- end -->

- On fading recorded at sea and at 1,000 nodes v6 delivers as much as v4 with 4% and 16% less energy. At 1,000 nodes it is also 9-18% faster and the first node lasts about 1.3 times as long.
- Only 5 runs per case, so differences below about 1 point in a single case mean nothing.

## 15. Carrier sensing instead of ALOHA

The 32 main cases with the MAC UanMacCw, 5 runs per case, seeds 440-444 (`results/ns3_v6_cw.csv`):

<!-- table:cw -->
- v6 against v4: +1.1 +- 0.4 (-0.4 to +8.2), 32 cases, delay x1.03, energy x0.99. Delivery is higher beyond the interval in 5 and lower in 0; clearly lower (section 4) in 0.
- v6 against QLFR: +19.1 +- 0.7 (+4.8 to +55.4), 32 cases, delay x1.03, energy x0.78. Delivery is higher beyond the interval in 32 and lower in 0; clearly lower (section 4) in 0.
- v6 against Q+: +0.2 +- 0.2 (-0.4 to +1.0), 32 cases, delay x0.95, energy x0.99. Delivery is higher beyond the interval in 0 and lower in 0; clearly lower (section 4) in 0.
<!-- end -->

- v6 does not depend on ALOHA. Against v4 the gain is again at 100 nodes (+6.0 to +8.2 points for 9-12% more energy); with more nodes delivery is equal.
- With 5 m/s v6 takes 10-11% more time than v4, as with ALOHA. 5 runs per case.

## 16. Second simulator

`second_sim/uwsim2.cc` is a separate program written from the rules, not from the ns-3 code. Seeds 440-449 (`second_sim/run_v6.sh` -> `results/sim2_v6.csv`):

<!-- table:sim2 -->
| Case | QLFR | v4 | v6 | Q+ | v6 against v4, points | Delay | Energy | Lifetime |
|---|---|---|---|---|---|---|---|---|
| ours, 100, 10 | 32.7%, 1.8 s | 85.0%, 4.4 s | 95.4%, 4.5 s | 95.3%, 4.5 s | +10.4 +- 2.4 | x1.02 | x1.09 | x0.93 |
| ours, 100, 5 | 51.8%, 1.7 s | 89.8%, 3.0 s | 98.8%, 2.9 s | 97.9%, 2.9 s | +9.0 +- 2.6 | x0.94 | x1.07 | x1.01 |
| ours, 300, 10 | 67.2%, 2.9 s | 99.5%, 3.4 s | 99.8%, 3.6 s | 99.6%, 3.8 s | +0.4 +- 0.3 | x1.06 | x0.97 | x1.02 |
| ours, 300, 1buoy | 67.9%, 3.1 s | 93.4%, 3.6 s | 99.0%, 3.3 s | 93.3%, 4.9 s | +5.7 +- 4.2 | x0.92 | x0.87 | x1.09 |
| ours, 300, 20 | 43.0%, 3.4 s | 94.0%, 6.5 s | 97.5%, 6.5 s | 96.4%, 6.9 s | +3.5 +- 1.0 | x1.00 | x0.99 | x1.01 |
| ours, 300, 5 | 86.5%, 2.4 s | 99.6%, 2.3 s | 99.9%, 2.5 s | 99.9%, 2.6 s | +0.3 +- 0.4 | x1.09 | x0.99 | x0.99 |
| ours, 500, 20 | 44.8%, 3.8 s | 95.1%, 6.2 s | 98.3%, 6.5 s | 95.9%, 7.6 s | +3.2 +- 1.1 | x1.06 | x1.04 | x0.96 |
| paper, 100 | 48.2%, 1.0 s | 76.6%, 2.5 s | 89.6%, 2.6 s | 89.1%, 2.6 s | +13.1 +- 6.0 | x1.08 | x1.09 | x0.92 |
| paper, 200 | 71.4%, 1.2 s | 97.2%, 2.3 s | 98.6%, 2.1 s | 98.6%, 2.2 s | +1.5 +- 0.8 | x0.95 | x0.85 | x1.19 |
| paper, 300 | 76.6%, 1.3 s | 99.0%, 2.2 s | 99.9%, 1.9 s | 99.4%, 2.1 s | +0.8 +- 0.3 | x0.86 | x0.79 | x1.30 |
| paper, 400 | 79.2%, 1.4 s | 99.6%, 2.0 s | 99.8%, 1.9 s | 99.8%, 2.1 s | +0.2 +- 0.5 | x0.92 | x0.82 | x1.25 |
| paper, 500 | 80.1%, 1.4 s | 99.6%, 2.0 s | 99.7%, 1.8 s | 99.8%, 2.0 s | +0.1 +- 0.4 | x0.90 | x0.82 | x1.25 |

- v5 for comparison: ours, 300, 20: 96.9%; ours, 500, 20: 82.3%
<!-- end -->

- The second program shows the same picture: +9.0 to +13.1 points against v4 at 100 nodes for 7-9% more energy, and in the paper's setting equal or slightly higher delivery with 15-21% less
  energy from 200 nodes up.
- It also confirms that the breakdown is gone: with 500 nodes and 20 sources v6 delivers 98.3%, v4 95.1% (+3.2 +- 1.1) and v5 82.3%.
- With 1 buoy v6 delivers 5.7 points more than QLFR with the same recovery parts and is 1.5 s faster; elsewhere the two are within 1 point, except with 20 sources (1.1 and 2.4 points).

## 17. What can be claimed, and at what cost

| Claim | Evidence | Cost or limit |
|---|---|---|
| v6 delivers far more than published QLFR | +33 points on average over the paper's 45 settings, higher in all 45 (section 6) | 2.0 times the delay and 1.46 times the energy on average |
| The recovery parts cause that gain | QLFR with the same parts delivers within 0.8 points of v6 in all 45 settings with normal packets; LQ-T2OR gains 24-36 points from them (sections 6, 12) | The gain does not come from our choice of forwarders |
| v6 is better than v4 in small networks | +11.0 +- 1.0 points at 100 nodes in the paper's setting; the second simulator agrees (sections 5, 16) | 8% more energy, 5% more delay, 6% less lifetime |
| v6 saves energy in larger networks | 12-16% less than v4 from 200 nodes up in the paper's setting, at the same or higher delivery (section 5) | In our setting energy is about equal |
| v5's breakdown is gone | 500 nodes, 20 sources: v5 72.4%, v6 93.2%; second simulator 82.3% and 98.3% (sections 5, 16) | The lead over v4 there is not significant in ns-3 and takes 22% more time |
| Q-learning helps when buoys are few | 1 buoy: 8-12 points more and a third less delay than v6 without Q-learning; 2 or 3 buoys: 1.6-4.2 points (section 13) | With 5 buoys only about 0.5 points for 1-9% more energy; in heavy traffic 2.0 points less |
| Our choice of forwarders beats QLFR's with the same recovery parts when choices are few | 1 buoy: 5-7 points more and 0.8-1.9 s faster (section 8); short lists: 0.7-2.6 points (section 9) | With 5 buoys and normal lists it mainly saves delay (5%) and energy (2%) |
| v6 copes with failures and errors | At least 99.0% in all 22 harsh cases (section 11) | At 300 nodes no gain over v4, and 2-7% more delay |

**Set-up mistake found on 25 Dec 2026, after the final runs:** the level of the buoys' notices (126 dB) was chosen for our own setting, where sensors send at 114 dB, and was not
adjusted to the base paper's settings. There the notices were only 3 dB louder than the sensors (123 dB) and cut off at 150 m like every packet, and with rare collisions
(sensors at 143 dB) they were 17 dB quieter. This affects v4, v6 and QLFR with the recovery parts in sections 5, 6 and 7, not QLFR or DBR, which use no notices. It holds our own
protocols back, so the comparison with QLFR is not inflated by it. First tests with the intended level are in docs/40.

What cannot be claimed:
- **That Q-learning is the reason for the good results with 5 buoys.** The recovery parts are (sections 6, 13).
- **That v6 is fast.** On the same packets it takes 1.4-2.5 times as long as published QLFR (section 7).
- **That v6 is best everywhere.** With rare collisions DBR delivers the same in less time (section 6); LQ-T2OR with our parts delivers 0.2-1.7 points more on average with up to 10 sources, for
  1.7-1.8 times the energy (section 12); with fast nodes and rare collisions v6 takes up to 1.66 times as long as v4 (section 6).
- **That it works at sea.** All results are simulations; only the fading at 7 sites was recorded at sea (section 14).
- **That every part is new.** TSOR (2021) and SurOpp (2016) have not been read in full yet (docs/26, docs/29).

Runs: 10 per case, 30 in small networks (100 nodes, or 150 where stated), 5 in sections 14 and 15. The intervals are not corrected for the number of cases tested.
