# 42. Where does v6 fail? Hard cases in the base paper's setting

Status: cases and rules written on 25 Dec 2026, before any of these runs. All 920 runs finished the same day, none failed. In short: v6 delivers more than QLFR, QLFR with 3 plain retries and DBR in all 20 hard cases, but in 15 of them it breaks
at least one of the limits set beforehand: under 80% delivered in 9, more than twice QLFR's delay in 15, more than 1.5 times its energy in 11. Its limits are sparse networks and overloaded channels.

## 1. Why

The base paper's own tests (45 settings, docs/41) are 100 to 500 nodes, 5 sources, 5 buoys, k = 0.01 to 0.1 s and 1 to 5 m/s. LAQR-E v6 delivers more than QLFR in all of them. A test in which our protocol always wins says
little about its limits. This test looks for them: it keeps the base paper's setting and changes one thing at a time to a value where v6 may fail. Some of these cases were run before in our own setting (docs/39: heavy traffic,
failures, few buoys, empty regions), but never in the base paper's, where links are longer and the buoys' notices reach the whole network and can also collide with data everywhere.

## 2. Cases

Base paper's setting as in docs/41 (sensors 123 dB, heard up to 150 m; notices 135 dB; 20 kbit/s; Rayleigh fading; k = 0.05 s; 3 m/s; 5 sources; 5 buoys; 50 rounds of 20 s), except for what the table names.

| No. | Case | Nodes | Why v6 may fail |
|---|---|---|---|
| 0 | reference: nothing changed | 100, 300, 500 | short deadlines: v6 is slower than QLFR |
| 1 | 20 sources instead of 5 | 100, 300, 500 | retries and notices add load to a busy channel |
| 2 | 50 sources | 300 | the same, channel full |
| 3 | thin network | 50, 75 | fewer nodes than the paper's minimum; often no path at all |
| 4 | 10 m/s | 100, 300 | twice the paper's fastest speed; v6 sends beacons only every second round |
| 5 | 1 buoy | 100, 300 | long ways, one point where all packets meet |
| 6 | 40% of the sensors and 2 of 5 buoys fail after half the run | 100, 300 | the learned times are wrong at once |
| 7 | every sender 6 dB weaker, buoys too | 100, 300 | many links near their limit |
| 8 | 5 kbit/s modem, same signal-to-noise ratio | 100, 300 | packets four times longer on air, longer than the waiting step k |
| 9 | all sources send at the same moment | 300 | the packets of a round meet |
| 10 | no nodes within 150 m of the centre | 300 | the way up is blocked |
| 11 | k = 0.01 s and 5 m/s together | 100 | the paper's two hardest values; it changes only one at a time |
| 12 | 20 sources, 1 buoy, 5 m/s together | 100 | everything at once |

Protocols: QLFR (P_th 0.95), QLFR + 3 plain retries, DBR, LAQR-E v6. Seeds 540-549, never used before. 23 cases x 4 protocols x 10 seeds = 920 runs. Same network, movement and packet times for every protocol on a seed.

## 3. Rules set before the runs

- **v6 loses a case** against another protocol if its delivery is lower and the difference, paired by seed, is significant after Holm's correction over the 20 cases 1 to 12.
- **v6 is not usable in a case** if it delivers less than 80%, even if the others deliver less.
- **v6 is too expensive in a case** if it uses more than 1.5 times QLFR's energy or takes more than twice QLFR's delay.
- **Deadlines:** in every case we also count the packets that arrive within 1, 2 and 5 s. v6 loses at a deadline by the same rule as above.
- Nothing in v6 is changed after these runs. Every case is reported, whatever it shows. A repair would be a new version, tested on new seeds.

## 4. What we expect

Written before the runs. v6 will not be usable with 50 sources and with the 5 kbit/s modem at 300 nodes; it will be too expensive with 50 and 75 nodes; and within 1 s it may deliver less than QLFR with 100 nodes.

## 5. Results

### 5.1 Delivery and cost

<!-- table:stress -->
| Case | QLFR | QLFR + 3 retries | DBR | v6 | v6 - QLFR | v6 - QLFR + 3 retries | v6 - DBR | Delay / QLFR | Energy / QLFR | Energy / QLFR + 3 retries | Lifetime / QLFR |
|---|---|---|---|---|---|---|---|---|---|---|---|
| reference, 100 nodes | 42.7% | 78.4% | 49.4% | 88.3% | +45.6 +- 4.8 | +10.0 +- 1.9 | +39.0 +- 4.1 | x2.43 | x1.26 | x0.62 | x0.80 |
| reference, 300 nodes | 70.7% | 94.8% | 68.7% | 99.8% | +29.1 +- 1.8 | +5.0 +- 0.4 | +31.1 +- 1.7 | x1.35 | x0.88 | x0.52 | x1.14 |
| reference, 500 nodes | 75.5% | 95.1% | 67.2% | 100.0% | +24.4 +- 2.6 | +4.8 +- 0.3 | +32.8 +- 1.9 | x1.16 | x0.87 | x0.63 | x1.13 |
| 20 sources, 100 nodes | 13.3% | 40.9% | 16.1% | 62.6% | +49.3 +- 1.8 | +21.7 +- 2.0 | +46.5 +- 1.9 | x6.37 | x2.39 | x0.92 | x0.42 |
| 20 sources, 300 nodes | 31.0% | 57.9% | 29.9% | 93.1% | +62.2 +- 1.1 | +35.2 +- 2.8 | +63.2 +- 1.2 | x3.82 | x1.63 | x0.94 | x0.62 |
| 20 sources, 500 nodes | 32.7% | 55.7% | 28.6% | 95.0% | +62.3 +- 1.5 | +39.3 +- 2.4 | +66.4 +- 1.1 | x3.35 | x1.54 | x1.10 | x0.64 |
| 50 sources, 300 nodes | 12.4% | 23.7% | 12.7% | 50.1% | +37.6 +- 1.7 | +26.3 +- 0.9 | +37.4 +- 1.4 | x7.16 | x1.67 | x1.01 | x0.59 |
| few nodes, 50 nodes | 10.8% | 25.6% | 14.7% | 35.8% | +24.9 +- 4.7 | +10.2 +- 3.3 | +21.0 +- 4.8 | x3.52 | x1.64 | x0.91 | x0.60 |
| few nodes, 75 nodes | 26.4% | 55.9% | 32.9% | 68.9% | +42.5 +- 4.7 | +13.0 +- 2.8 | +36.0 +- 5.2 | x2.88 | x1.41 | x0.74 | x0.70 |
| 10 m/s, 100 nodes | 42.6% | 80.6% | 50.0% | 86.5% | +43.8 +- 3.0 | +5.8 +- 1.2 | +36.5 +- 3.2 | x3.01 | x1.25 | x0.61 | x0.79 |
| 10 m/s, 300 nodes | 71.4% | 94.8% | 68.4% | 97.5% | +26.1 +- 2.1 | +2.7 +- 0.7 | +29.1 +- 2.4 | x2.33 | x0.98 | x0.60 | x1.03 |
| 1 buoy, 100 nodes | 20.8% | 47.9% | 24.5% | 64.6% | +43.8 +- 4.5 | +16.6 +- 2.9 | +40.1 +- 5.5 | x3.36 | x1.66 | x0.78 | x0.61 |
| 1 buoy, 300 nodes | 42.0% | 76.2% | 40.2% | 95.3% | +53.2 +- 3.5 | +19.1 +- 5.0 | +55.1 +- 3.3 | x1.88 | x1.12 | x0.59 | x0.88 |
| 40% of nodes and 2 buoys fail, 100 nodes | 27.9% | 55.6% | 34.4% | 67.4% | +39.5 +- 4.1 | +11.8 +- 2.4 | +33.0 +- 3.7 | x2.76 | x1.41 | x0.71 | x0.71 |
| 40% of nodes and 2 buoys fail, 300 nodes | 64.1% | 93.0% | 64.3% | 98.9% | +34.8 +- 2.2 | +5.9 +- 0.8 | +34.6 +- 1.8 | x1.58 | x0.97 | x0.54 | x1.03 |
| all senders 6 dB weaker, 100 nodes | 27.5% | 68.6% | 43.1% | 86.6% | +59.1 +- 3.8 | +18.1 +- 2.9 | +43.6 +- 4.7 | x2.87 | x1.59 | x0.71 | x0.64 |
| all senders 6 dB weaker, 300 nodes | 65.1% | 94.5% | 67.4% | 99.8% | +34.7 +- 2.7 | +5.3 +- 0.4 | +32.4 +- 2.3 | x1.49 | x0.97 | x0.52 | x1.01 |
| 5 kbit/s modem, 100 nodes | 2.2% | 22.1% | 6.1% | 60.3% | +58.1 +- 3.3 | +38.2 +- 2.5 | +54.2 +- 3.8 | x5.73 | x2.37 | x1.15 | x0.41 |
| 5 kbit/s modem, 300 nodes | 1.0% | 18.1% | 3.8% | 69.9% | +68.9 +- 3.0 | +51.8 +- 1.9 | +66.1 +- 3.6 | x6.71 | x2.22 | x0.99 | x0.48 |
| all sources at the same moment, 300 nodes | 47.6% | 94.6% | 40.4% | 99.7% | +52.1 +- 2.7 | +5.1 +- 0.5 | +59.4 +- 3.2 | x1.65 | x1.07 | x0.51 | x0.93 |
| no nodes near the centre, 300 nodes | 72.0% | 94.4% | 70.1% | 99.6% | +27.7 +- 2.5 | +5.2 +- 0.8 | +29.5 +- 2.4 | x1.32 | x0.88 | x0.56 | x1.12 |
| k = 0.01 s, 5 m/s, 100 nodes | 24.4% | 77.9% | 48.5% | 86.4% | +62.0 +- 4.3 | +8.6 +- 2.0 | +38.0 +- 2.7 | x3.22 | x1.52 | x0.64 | x0.66 |
| 20 sources, 1 buoy, 5 m/s, 100 nodes | 6.1% | 19.9% | 7.1% | 38.4% | +32.2 +- 3.0 | +18.5 +- 2.2 | +31.2 +- 3.1 | x7.69 | x2.78 | x1.05 | x0.36 |
<!-- end -->

### 5.2 Packets that arrive in time

<!-- table:deadlines -->
| Case (QLFR / QLFR + 3 retries / DBR / v6, % of all packets) | within 1 s | within 2 s | within 5 s |
|---|---|---|---|
| reference, 100 nodes | 24.2 / 14.2 / 7.7 / 11.8, **lower than QLFR**, **lower than QLFR + 3 retries** | 42.6 / 35.2 / 46.9 / 44.0, **lower than DBR** | 42.7 / 69.0 / 49.4 / 82.0 |
| reference, 300 nodes | 17.8 / 16.3 / 7.8 / 20.0 | 63.7 / 38.9 / 57.6 / 64.7 | 70.7 / 75.7 / 68.7 / 98.8 |
| reference, 500 nodes | 16.4 / 19.2 / 7.9 / 26.3 | 63.1 / 40.1 / 50.4 / 69.4 | 75.5 / 76.4 / 67.2 / 99.6 |
| 20 sources, 100 nodes | 7.3 / 2.9 / 1.7 / 2.1, **lower than QLFR**, **lower than QLFR + 3 retries** | 13.3 / 6.8 / 15.2 / 8.3, **lower than QLFR**, **lower than DBR** | 13.3 / 17.3 / 16.1 / 23.4 |
| 20 sources, 300 nodes | 4.7 / 1.8 / 2.1 / 3.8 | 24.7 / 7.2 / 22.3 / 15.1, **lower than QLFR**, **lower than DBR** | 31.0 / 17.7 / 29.9 / 39.3 |
| 20 sources, 500 nodes | 3.6 / 1.3 / 1.9 / 4.6 | 22.2 / 5.6 / 17.7 / 17.3, **lower than QLFR** | 32.7 / 15.4 / 28.6 / 41.5 |
| 50 sources, 300 nodes | 1.6 / 0.4 / 0.8 / 0.4, **lower than QLFR**, **lower than DBR** | 10.0 / 1.6 / 9.2 / 2.1, **lower than QLFR**, **lower than DBR** | 12.4 / 4.9 / 12.7 / 7.1, **lower than QLFR**, **lower than DBR** |
| few nodes, 50 nodes | 9.0 / 6.6 / 2.6 / 5.7, **lower than QLFR** | 10.8 / 13.2 / 14.4 / 14.4 | 10.8 / 23.5 / 14.7 / 30.7 |
| few nodes, 75 nodes | 18.2 / 12.1 / 5.2 / 9.9, **lower than QLFR** | 26.4 / 25.8 / 32.0 / 31.7 | 26.4 / 51.4 / 32.9 / 62.0 |
| 10 m/s, 100 nodes | 23.0 / 14.0 / 7.2 / 3.7, **lower than QLFR**, **lower than QLFR + 3 retries**, **lower than DBR** | 42.5 / 34.3 / 47.9 / 29.4, **lower than QLFR**, **lower than QLFR + 3 retries**, **lower than DBR** | 42.6 / 71.3 / 50.0 / 74.9 |
| 10 m/s, 300 nodes | 17.1 / 16.1 / 6.2 / 4.2, **lower than QLFR**, **lower than QLFR + 3 retries** | 63.0 / 39.8 / 56.9 / 32.4, **lower than QLFR**, **lower than QLFR + 3 retries**, **lower than DBR** | 71.4 / 76.2 / 68.4 / 80.8 |
| 1 buoy, 100 nodes | 7.8 / 5.7 / 1.4 / 3.8, **lower than QLFR**, **lower than QLFR + 3 retries** | 20.5 / 15.4 / 21.7 / 18.2 | 20.8 / 36.2 / 24.5 / 47.2 |
| 1 buoy, 300 nodes | 5.2 / 3.2 / 1.9 / 8.1 | 31.1 / 16.0 / 24.3 / 36.6 | 42.0 / 37.5 / 40.2 / 79.5 |
| 40% of nodes and 2 buoys fail, 100 nodes | 17.4 / 11.2 / 5.8 / 8.2, **lower than QLFR**, **lower than QLFR + 3 retries** | 27.8 / 25.9 / 33.0 / 30.2 | 27.9 / 49.8 / 34.4 / 60.2 |
| 40% of nodes and 2 buoys fail, 300 nodes | 18.7 / 14.4 / 6.7 / 16.2 | 58.6 / 36.8 / 54.9 / 57.8 | 64.1 / 72.2 / 64.3 / 95.8 |
| all senders 6 dB weaker, 100 nodes | 14.2 / 8.2 / 5.1 / 5.9, **lower than QLFR** | 27.5 / 24.1 / 40.4 / 33.6, **lower than DBR** | 27.5 / 56.4 / 43.1 / 75.0 |
| all senders 6 dB weaker, 300 nodes | 12.4 / 11.4 / 6.9 / 13.1 | 56.5 / 32.6 / 53.8 / 54.8 | 65.1 / 69.9 / 67.4 / 97.7 |
| 5 kbit/s modem, 100 nodes | 0.1 / 0.0 / 0.1 / 0.0 | 2.1 / 1.0 / 3.6 / 2.1 | 2.2 / 6.0 / 6.1 / 15.4 |
| 5 kbit/s modem, 300 nodes | 0.1 / 0.0 / 0.0 / 0.0 | 0.9 / 0.5 / 2.1 / 0.6, **lower than DBR** | 1.0 / 3.6 / 3.8 / 10.2 |
| all sources at the same moment, 300 nodes | 8.5 / 8.9 / 6.1 / 9.5 | 38.5 / 34.8 / 32.7 / 40.7 | 47.6 / 69.8 / 40.4 / 96.3 |
| no nodes near the centre, 300 nodes | 19.5 / 19.0 / 7.9 / 23.0 | 64.7 / 44.0 / 59.2 / 67.8 | 72.0 / 80.1 / 70.1 / 98.5 |
| k = 0.01 s, 5 m/s, 100 nodes | 20.6 / 12.0 / 7.8 / 11.8, **lower than QLFR** | 24.4 / 27.9 / 45.6 / 34.5, **lower than DBR** | 24.4 / 65.2 / 48.5 / 76.8 |
| 20 sources, 1 buoy, 5 m/s, 100 nodes | 2.4 / 1.1 / 0.5 / 0.3, **lower than QLFR**, **lower than QLFR + 3 retries** | 6.1 / 2.7 / 6.3 / 2.7, **lower than QLFR**, **lower than DBR** | 6.1 / 7.0 / 7.1 / 8.8 |
<!-- end -->

Delay is the mean over the packets that arrive, so it compares different packets: QLFR loses the difficult ones. The deadline table counts all packets and does not have this problem. With the 5 kbit/s modem and 300 nodes
QLFR delivered nothing in 1 of the 10 runs; that run is left out of the delay ratio.

### 5.3 What the runs show

**Judged by the rules of section 3 (20 hard cases):**

| Rule | Cases that break it |
|---|---|
| lower delivery than QLFR, QLFR + 3 retries or DBR | 0 of 20 |
| not usable: under 80% delivered | 9 of 20: 50 nodes, 75 nodes; 100 nodes with 20 sources, with 1 buoy, with failures, with the 5 kbit/s modem, or with everything at once; 300 nodes with 50 sources or the 5 kbit/s modem |
| more than 1.5 times QLFR's energy | 11 of 20 |
| more than twice QLFR's delay | 15 of 20 |
| any of these | 15 of 20 |

The five cases inside every limit all have 300 nodes: 1 buoy, failures, 6 dB weaker, all sources at the same moment, no nodes near the centre.

**Two weak spots.**

(1) Sparse networks. We counted how often a source has any chain of hops of at most 150 m to a buoy, without collisions, fading or movement (`scripts/check_connectivity.py`, 2,000 random networks per case):

| Case | Any path | Path in which each hop goes up | v6 delivers |
|---|---|---|---|
| 50 nodes | 67% | 47% | 35.8% |
| 75 nodes | 93% | 86% | 68.9% |
| 100 nodes | 98% | 96% | 88.3% |
| 100 nodes, 1 buoy | 94% | 91% | 64.6% |
| 100 nodes, 40% and 2 buoys failed | 83% | 68% | 67.4% (whole run; the failure is halfway) |

With 50 nodes geometry sets the limit: half of the sources have no upward path, and v6 only sends upward. With 75 and 100 nodes a path nearly always exists and v6 still loses 8 to 26 points: that is a weakness of v6, not of the network.
A likely reason is that each hop then has only one or two possible receivers, so three retries are not always enough; we did not test this separately.

(2) A full channel: 50 sources, or packets four times longer on air. Each retry is one more packet that can collide. v6 delivers more than the others, but only 50-70%, after 8 to 11 s.

**Deadlines.** Within 1 s QLFR delivers more than v6 in 11 of the 20 cases (and in the reference case with 100 nodes), within 2 s in 7, within 5 s in 1 (50 sources). DBR delivers more than v6 within 2 s in 9 cases. v6 is for data that may be
late, not for alarms.

**Against QLFR with plain retries.** v6 delivers 2.7 to 51.8 points more (17.9 on average). Its low energy does not hold everywhere: about half of what QLFR with retries uses in dense, calm networks, but 0.91 to 1.15 times as much with 50 nodes, with 20 or 50
sources and with the slow modem.

**What we expected and what we did not.** Expected and confirmed: 50 sources and the slow modem at 300 nodes are not usable; 50 and 75 nodes are too expensive; QLFR is ahead within 1 s at 100 nodes. Not expected: with 100 nodes,
more load, a single buoy, failures or the slow modem take v6 to 60-67% (10 m/s and weaker senders do not: 86-87%); the delay limit is broken in 15 cases; QLFR is still ahead within 2 s with 20 sources and at 10 m/s.

**What this test cannot say.** The step k = 0.05 s was kept with the 5 kbit/s modem although a packet then takes 0.1 s on air, so a waiting node cannot hear the first forward in time. That hurts every protocol with waiting times, QLFR most. With a
larger k all of them should do better; we did not test it. The cases are single points, not a map of the limits.

## 6. Consequences

v6 stays as it is. For the slides, the paper and the final report: claim higher delivery than the compared protocols, not "works everywhere". Conditions for use that these runs support: 300 nodes or more in this volume (100 are too few with
more load, a single buoy, failures or a slow modem; 150 and 200 were not tested in the hard cases), up to 20 sources at 20 kbit/s with 300 nodes (93% delivered, at 1.6 times the energy), and data that may take several seconds. Possible repairs, each a new version with new seeds: fewer retries when the channel is busy, a waiting step tied to the packet's airtime, more retries where a
node has only one or two receivers, sideways hops for nodes with no shallower neighbour.
