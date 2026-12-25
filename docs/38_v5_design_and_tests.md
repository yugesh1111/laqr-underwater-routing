# LAQR-E v5: design, frozen settings and test plan

Status on 24 Dec 2026: settings frozen, all planned tests finished. v5 passed 3 of the 5 rules (section 5) and breaks down with 20 sources
(section 13), so it was not adopted. docs/39 describes its successor v6.

## 1. Why v4 loses packets and energy

Measured on development seeds 101-103 in the base paper's setting (500 m cube, 100 nodes, k = 0.05 s, 3 m/s):

- Lost packets die in their first hops. In 93% of their failed tries, a shallower node that was not on the list and had not sent
  the packet did receive it, about 5 such nodes per try, but had to stay silent. Only about one listed node in three was still
  in range: the nodes move up to 60 m between two rounds and beacons go out every second round.
- 12% of all data packets were retries sent after a buoy had already received that node's own copy (300 nodes).

## 2. What v5 changes

| Part | Rule | Option |
|---|---|---|
| Open retry | From the third copy on, any shallower node that decodes the packet, is not listed and has heard only one node send it may forward it, after the listed nodes' time slots. One header bit marks such a copy | `--openRetry=2 --openHeard=1` |
| Thin areas | A node that has heard fewer than 10 neighbours lately opens its first copy already and never declines to forward. With no candidate at all it sends an open copy | `--thin=10 --openEmpty=1` |
| Gate | On the first copy, a listed node from which more than 2 better-ranked nodes are hidden leaves the packet to the others. It steps in when the sender retries | `--gate=4 --gateRelease=1 --gateAttempts=1` |
| Delivered packets | Every data packet names 2 packets its sender knows were delivered. The list is cut from 8 to 6 candidates, so the packet stays at 63 bytes | `--goneIds=2 --listMax=6` |
| Answers | A listed node that knows a packet was delivered answers with a notice instead of staying silent | `--answer=1` |
| Buoys | A buoy that receives a delivered packet again repeats its notice, at most every 0.5 s | `--sinkAgain=0.5` |
| Waits | 0.3 s plus up to 0.5 s at random before a retry (v4: 0.5 s plus up to 1 s) | `--ackWait=0.3 --retxJitter=0.5` |

Removed because they brought nothing on the development seeds: the discount factor (0.8 in v4) and the links learned from data.
The link quality is counted from the packets heard and missed. (Wording corrected on 25 Dec 2026: every packet a node hears from a neighbour, hello or data, carries a counter, and a gap counts as missed packets. Earlier texts said "from beacons only", which was wrong; the program and all results are unchanged.) The Q-learning of the remaining time to a buoy stays.

## 3. Frozen settings

`laqr_v5` in `ns3_port/batch.py`, frozen on 24 Dec 2026 after development on seeds 101-120 and before any run on seeds 380 and above.

A second variant, `qlfr_v5`, gives QLFR (its own Q-learning and its own order of candidates) every recovery part of v5. It shows how
much of a gain comes from the recovery parts and how much from our learning. On the development seeds it was within about 1 point
of v5 with 5 buoys and clearly behind it only with 1 buoy.

## 4. Rules set before the final runs

v5 replaces v4 only if all of these hold on seeds that were never used before. Otherwise v4 stays and the result is reported as it is.

Base paper's setting (k = 0.05 s, 3 m/s, 100-500 nodes, seeds 380-389):
1. Delivery at 100 nodes is higher than v4's, and at no other node count more than 0.5 points lower.
2. Total energy from 200 nodes up is at least 10% lower than v4's.
3. Mean delay from 200 nodes up is at most 5% longer than v4's.

Our setting (the main cases, seeds 390-399; first written here as "16 cases", but the set has 32: 16 with Rician fading, K = 9, and the same 16 without fading):
4. Delivery is in no case more than 0.5 points lower than v4's.
5. On average over the cases, energy is at most 5% higher and the delay at most 0.3 s longer than v4's.

Every table shows delivery together with delay, energy and lifetime, for QLFR, v4, v5 and `qlfr_v5`.

## 5. Results of the five rules

Base paper's setting, k = 0.05 s, 3 m/s, seeds 380-389 (`results/paper_tests/v5/paper_v5.csv`), means of 10 runs. In brackets: v5 against v4.

| Nodes | Delivery QLFR | v4 | v5 | Delay QLFR | v4 | v5 | Energy QLFR | v4 | v5 |
|---|---|---|---|---|---|---|---|---|---|
| 100 | 43.6% | 77.7% | 87.4% (+9.7) | 0.99 s | 2.74 s | 2.70 s | 3.19 kJ | 5.48 kJ | 5.85 kJ (x1.07) |
| 150 | 57.0% | 92.5% | 96.6% (+4.1) | 1.15 s | 2.72 s | 2.70 s | 6.56 kJ | 11.40 kJ | 10.66 kJ (x0.94) |
| 200 | 66.5% | 97.6% | 98.3% (+0.7) | 1.24 s | 2.63 s | 2.49 s | 10.06 kJ | 16.98 kJ | 14.75 kJ (x0.87) |
| 250 | 69.1% | 98.1% | 99.3% (+1.2) | 1.29 s | 2.55 s | 2.41 s | 13.88 kJ | 22.84 kJ | 19.46 kJ (x0.85) |
| 300 | 73.5% | 99.4% | 99.8% (+0.4) | 1.35 s | 2.44 s | 2.27 s | 17.73 kJ | 27.82 kJ | 23.67 kJ (x0.85) |
| 350 | 72.8% | 99.3% | 99.5% (+0.2) | 1.41 s | 2.48 s | 2.29 s | 21.77 kJ | 33.63 kJ | 29.02 kJ (x0.86) |
| 400 | 74.6% | 99.6% | 99.7% (+0.1) | 1.40 s | 2.37 s | 2.20 s | 25.57 kJ | 38.59 kJ | 33.74 kJ (x0.87) |
| 450 | 74.0% | 99.3% | 99.8% (+0.6) | 1.46 s | 2.43 s | 2.27 s | 29.35 kJ | 44.04 kJ | 39.68 kJ (x0.90) |
| 500 | 75.0% | 99.5% | 99.7% (+0.2) | 1.49 s | 2.36 s | 2.15 s | 33.00 kJ | 49.07 kJ | 44.51 kJ (x0.91) |

| Rule | Result |
|---|---|
| 1. Delivery | Passed: +9.7 points at 100 nodes, at no node count lower |
| 2. Energy at least 10% lower from 200 nodes up | **Missed** at 450 nodes (9.9%) and 500 nodes (9.3%); 13-15% lower at 200-400 nodes |
| 3. Delay from 200 nodes up | Passed: 6-9% shorter |
| 4. Never more than 0.5 points below v4 in our setting | **Missed** in 2 of 32 cases, by 0.6 points each (300 nodes with 1 source without fading and with 2 sources with fading; the 95% intervals include 0) |
| 5. Average energy and delay in our setting | Passed: energy x1.00, delay +0.11 s |

What this says, costs included:
- v5 is clearly better than v4 in thin networks: +9.7 points at 100 nodes in the paper's setting for 7% more energy, and +5.6 to +9.0
  points in ours for 11-13% more energy.
- From 200 nodes up both deliver nearly everything. In the paper's setting v5 needs 9-15% less energy and 6-9% less time than v4;
  in ours it is about equal, with 0.1 s more delay on average and up to 0.46 s more at 5 m/s.
- Against QLFR as published, v5 delivers 25 to 44 points more but takes 1.45 to 2.7 times as long and uses 1.32 to 1.83 times the
  energy (paper's setting). Per delivered packet both use about the same energy (v5 0.93 to 1.02 times QLFR's).
- QLFR with the same recovery parts (`qlfr_v5`) delivers within 1 point of v5 at every node count, at 0-6% more energy and, from 350
  nodes up, 11-21% more delay. The gain in delivery comes from the recovery parts, not from our learning; our learning saves some
  time and energy in large networks.

## 6. Delay on the same packets

QLFR's mean delay counts only the packets it delivered, and those are the easier ones. `ns3_port/same_packets.py` therefore compares the
delay on packets that both protocols delivered in the same run (paper's setting, seeds 380-389,
`results/paper_tests/v5/same_packets.csv`; differences with 95% intervals over 10 runs).

| Nodes | Common packets | QLFR | v5 | v5 longer by | Common packets | v4 | v5 | v5 against v4 |
|---|---|---|---|---|---|---|---|---|
| 100 | 103 | 0.99 s | 2.44 s | 1.45 +- 0.10 s (x2.47) | 181 | 2.71 s | 2.60 s | -0.10 +- 0.13 s |
| 300 | 183 | 1.35 s | 2.15 s | 0.80 +- 0.07 s (x1.60) | 248 | 2.44 s | 2.27 s | -0.17 +- 0.07 s |
| 500 | 187 | 1.49 s | 2.07 s | 0.58 +- 0.08 s (x1.39) | 248 | 2.36 s | 2.15 s | -0.21 +- 0.09 s |

The longer delay against QLFR is real: it stays on the packets QLFR delivers too. Only a small part of the gap comes from the extra
packets v5 delivers (at 300 nodes 0.92 s over all packets, 0.80 s on common ones). At 100 nodes the difference between v5 and v4 is
within the spread between runs. At 500 nodes QLFR with our recovery parts takes 0.46 +- 0.10 s longer than v5.

## 7. Second simulator

`second_sim/uwsim2.cc` is a separate program written from the rules, not from the ns-3 code. 400 runs, seeds 390-399
(`second_sim/run_v5.sh` -> `results/sim2_v5.csv`), means of 10 runs:

| Case | Delivery QLFR | v4 | v5 | QLFR + parts | v5 against v4 | Delay v4 -> v5 | Energy v5 / v4 | Lifetime v5 / v4 |
|---|---|---|---|---|---|---|---|---|
| Ours, 100 nodes, 5 sources | 52.2% | 89.1% | 97.8% | 97.4% | +8.7 +- 2.4 | 2.95 -> 2.86 s | x1.12 | x0.91 |
| Ours, 100 nodes, 10 sources | 33.3% | 86.2% | 94.3% | 94.6% | +8.1 +- 1.4 | 4.67 -> 4.49 s | x1.06 | x0.96 |
| Ours, 300 nodes, 5 sources | 85.1% | 99.6% | 99.7% | 99.7% | +0.1 +- 0.4 | 2.33 -> 2.54 s | x0.97 | x0.99 |
| Ours, 300 nodes, 10 sources | 65.3% | 99.3% | 99.7% | 99.7% | +0.3 +- 0.4 | 3.60 -> 3.73 s | x0.97 | x0.98 |
| Ours, 300 nodes, 1 buoy | 65.2% | 95.3% | 98.4% | 93.4% | +3.1 +- 1.9 | 3.36 -> 3.28 s | x0.91 | x0.99 |
| Paper, 100 nodes | 47.4% | 73.2% | 88.7% | 87.7% | +15.6 +- 5.5 | 2.44 -> 2.55 s | x1.15 | x0.86 |
| Paper, 200 nodes | 72.2% | 98.2% | 98.2% | 99.1% | +0.0 +- 0.6 | 2.24 -> 2.16 s | x0.83 | x1.23 |
| Paper, 300 nodes | 75.9% | 99.2% | 99.8% | 99.5% | +0.7 +- 0.6 | 2.30 -> 2.04 s | x0.82 | x1.23 |
| Paper, 400 nodes | 79.4% | 99.3% | 99.8% | 99.8% | +0.5 +- 0.4 | 2.06 -> 1.88 s | x0.82 | x1.25 |
| Paper, 500 nodes | 79.4% | 99.9% | 99.9% | 99.5% | +0.0 +- 0.2 | 2.00 -> 1.83 s | x0.85 | x1.21 |

It shows the same picture as ns-3: a clear gain at 100 nodes that costs 6-15% more energy and up to 14% of the lifetime, and equal
delivery with 15-18% less energy from 200 nodes up in the paper's setting. In our setting with 300 nodes and 5 sources v5 is 9%
slower than v4. It also confirms that QLFR with our recovery parts delivers about as much as v5 with 5 buoys; with 1 buoy v5
delivers 5.0 +- 2.8 points more, in 0.58 times the delay and with 0.78 times the energy.

## 8. When collisions are rare

The base paper has no MAC, so its results are closer to a network with few collisions. The same setting (k = 0.05 s, 3 m/s, seeds
380-389) with 2 Mbit/s packets, which are 100 times shorter (`results/paper_tests/v5/paper_v5_rare.csv`):

| Nodes | Delivery QLFR | DBR | v4 | v5 | Delay QLFR | DBR | v4 | v5 | Energy QLFR | DBR | v4 | v5 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 100 | 90.8% | 93.2% | 87.2% | 92.5% | 0.54 s | 0.78 s | 0.75 s | 0.76 s | 0.08 kJ | 0.08 kJ | 0.07 kJ | 0.07 kJ |
| 200 | 94.5% | 99.7% | 99.2% | 99.6% | 0.51 s | 0.63 s | 0.64 s | 0.69 s | 0.23 kJ | 0.36 kJ | 0.20 kJ | 0.15 kJ |
| 300 | 94.8% | 100.0% | 100.0% | 100.0% | 0.49 s | 0.56 s | 0.60 s | 0.68 s | 0.37 kJ | 0.82 kJ | 0.34 kJ | 0.23 kJ |
| 400 | 94.8% | 100.0% | 100.0% | 99.7% | 0.49 s | 0.53 s | 0.57 s | 0.68 s | 0.55 kJ | 1.46 kJ | 0.47 kJ | 0.32 kJ |
| 500 | 94.8% | 100.0% | 99.9% | 99.8% | 0.49 s | 0.52 s | 0.56 s | 0.69 s | 0.75 kJ | 2.23 kJ | 0.60 kJ | 0.44 kJ |

- The gain over QLFR is much smaller here: 4 to 5 points from 150 nodes up, and 1.7 +- 1.7 at 100 nodes. The large gains in section 5
  therefore come mainly from handling collisions.
- v5 uses 13-42% less energy than QLFR but takes 1.37-1.43 times as long.
- v5 uses 22-33% less energy than v4 from 150 nodes up, but is 6-23% slower (0.04-0.13 s). The delay rule of section 4 covers only the
  setting of section 5, where v5 is faster than v4; here v5 would miss it.
- DBR delivers as much as v5 and from 150 nodes up is faster, but uses 1.8 to 5 times its energy.

## 9. All 45 settings of the base paper

9 node counts (100-500) x 5 pairs of the movement factor k and the speed, 10 runs per point (seeds 380-389). Ranges are over the 9 node
counts. "Clearly" means that the 95% interval of the paired difference leaves out 0; it is not corrected for testing 45 settings, so one
or two cases on each side may be chance.

Normal packets, 20 kbit/s (`paper_v5.csv`):

| k, speed | Delivery QLFR | v4 | v5 | QLFR + parts | v5 against v4, points | Delay v5 / v4 | Energy v5 / v4 | Delay v5 / QLFR | Energy v5 / QLFR |
|---|---|---|---|---|---|---|---|---|---|
| 0.01 s, 3 m/s | 24.0-50.4% | 76.4-98.8% | 86.8-99.6% | 86.8-99.4% | +0.7 to +10.4 | x0.92-1.03 | x0.90-1.08 | x2.63-3.43 | x1.67-2.18 |
| 0.05 s, 1 m/s | 43.4-74.6% | 85.1-99.9% | 88.3-100.0% | 87.2-99.9% | +0.0 to +3.2 | x0.75-1.01 | x0.79-0.98 | x1.20-2.62 | x1.27-1.91 |
| 0.05 s, 3 m/s | 43.6-75.0% | 77.7-99.6% | 87.4-99.8% | 86.6-99.6% | +0.1 to +9.7 | x0.91-0.99 | x0.85-1.07 | x1.45-2.73 | x1.32-1.83 |
| 0.05 s, 5 m/s | 43.7-74.2% | 69.4-98.6% | 86.7-99.1% | 85.6-99.4% | +0.0 to +17.4 | x1.02-1.12 | x0.89-1.16 | x2.03-2.97 | x1.37-1.78 |
| 0.1 s, 3 m/s | 53.5-84.2% | 78.6-99.7% | 88.9-99.8% | 87.8-99.5% | +0.0 to +10.4 | x0.84-1.04 | x0.75-1.09 | x1.15-2.47 | x1.07-1.69 |

- Against v4: delivery is clearly higher in 27 of 45 settings and clearly lower in none. Averaged over the 45, +2.1 points, delay x0.95 and
  energy x0.90. At 5 m/s v5 is 2-12% slower than v4. At 100 nodes it uses 7-16% more energy, except at 1 m/s.
- Against QLFR: higher in all 45 (+15.5 to +62.8 points), at 1.15-3.43 times the delay and 1.07-2.18 times the total energy.
- Against QLFR with our recovery parts: +0.3 points on average (-0.9 to +1.2), delay x0.94, energy x0.98. Delivery is the same; the
  learning only saves some delay and energy.

Rare collisions, 2 Mbit/s (`paper_v5_rare.csv`):

| k, speed | Delivery QLFR | v4 | v5 | QLFR + parts | v5 against v4, points | Delay v5 / v4 | Energy v5 / v4 | Delay v5 / QLFR | Energy v5 / QLFR |
|---|---|---|---|---|---|---|---|---|---|
| 0.01 s, 3 m/s | 91.8-95.2% | 90.2-100.0% | 93.8-100.0% | 94.2-100.0% | -0.1 to +3.6 | x1.01-1.10 | x0.65-0.96 | x1.09-1.19 | x0.46-0.82 |
| 0.05 s, 1 m/s | 89.2-95.1% | 91.5-100.0% | 93.2-100.0% | 92.6-99.9% | -0.1 to +1.7 | x0.97-1.02 | x0.64-0.95 | x1.06-1.12 | x0.61-0.97 |
| 0.05 s, 3 m/s | 90.8-95.0% | 87.2-100.0% | 92.5-100.0% | 92.0-99.8% | -0.2 to +5.2 | x1.01-1.23 | x0.67-1.01 | x1.37-1.43 | x0.58-0.87 |
| 0.05 s, 5 m/s | 91.9-95.2% | 79.6-99.8% | 90.8-99.3% | 90.0-99.5% | -1.2 to +11.2 | x1.05-1.65 | x0.67-1.05 | x1.75-2.15 | x0.57-0.82 |
| 0.1 s, 3 m/s | 90.5-95.1% | 84.8-100.0% | 92.1-99.8% | 91.1-99.8% | -0.4 to +7.3 | x1.03-1.31 | x0.64-1.01 | x1.65-1.75 | x0.60-0.92 |

- Against v4: delivery is clearly higher in 7 of 45 settings and clearly **lower in 6**, five of them at 5 m/s (up to -1.2 points).
  Energy is x0.73 on average, delay x1.15.
- **Weak point: fast movement with rare collisions.** At 5 m/s v5 takes up to 1.65 times v4's delay and, from 200 nodes up, delivers
  0.3-1.2 points less. QLFR with our recovery parts is faster there (v5 takes up to 1.45 times as long).
- Against QLFR: clearly higher in 44 of 45 (at most +5.2 points), with 3-54% less energy and 6-115% more delay. At 100 nodes and 5 m/s QLFR
  delivers 1.0 +- 1.1 points more.

## 10. Fewer buoys

Our setting, 5 sources, seeds 390-399 (`results/ns3_v5_buoys.csv`):

| Case | Delivery QLFR | v4 | v5 | QLFR + parts | v5 against v4 | Delay QLFR | v4 | v5 | QLFR + parts | Energy v5 / v4 | Lifetime v5 / v4 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 300 nodes, 1 buoy, 3 vehicles | 66.1% | 93.8% | 96.0% | 90.1% | +2.2 +- 2.0 | 2.16 s | 1.97 s | 1.75 s | 2.66 s | x0.88 | x1.11 |
| 300 nodes, 1 buoy, no fading | 66.7% | 97.6% | 98.2% | 92.6% | +0.7 +- 1.1 | 2.87 s | 3.02 s | 2.57 s | 3.80 s | x0.80 | x1.12 |
| 300 nodes, 1 buoy | 63.8% | 95.9% | 98.9% | 95.6% | +3.0 +- 1.7 | 3.21 s | 3.55 s | 3.31 s | 4.89 s | x0.89 | x1.03 |
| 300 nodes, 2 buoys | 76.5% | 99.0% | 99.3% | 98.6% | +0.2 +- 0.6 | 2.82 s | 2.81 s | 2.91 s | 3.50 s | x0.95 | x1.00 |
| 300 nodes, 3 buoys | 80.8% | 99.4% | 99.4% | 99.6% | -0.0 +- 0.7 | 2.66 s | 2.50 s | 2.68 s | 3.00 s | x0.99 | x0.98 |
| 500 nodes, 600 m cube, 1 buoy | 52.4% | 92.0% | 97.9% | 93.5% | +5.8 +- 2.5 | 3.91 s | 5.20 s | 4.76 s | 7.54 s | x0.87 | x1.11 |
| 500 nodes, 600 m cube, 2 buoys | 67.4% | 97.4% | 99.3% | 97.6% | +1.9 +- 2.2 | 3.58 s | 4.10 s | 3.79 s | 5.36 s | x0.87 | x1.12 |

This is where our learning and list order matter. With 1 buoy v5 delivers 3.3 to 5.9 points more than QLFR with the same recovery parts and is 0.9 to
2.8 s faster. With 3 buoys the two are equal in delivery.

## 11. Short candidate lists

A shorter list makes the packet smaller but names fewer forwarders. 10 sources, seeds 390-399 (`results/ns3_v5_shortlist.csv`):

| Case | Delivery QLFR | v4 | v5 | QLFR + parts | v5 against v4 | Delay QLFR | v4 | v5 | QLFR + parts | Energy v5 / v4 | Lifetime v5 / v4 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 100 nodes, list of 2 | 13.3% | 53.7% | 87.5% | 86.6% | +33.8 +- 1.5 | 0.97 s | 4.90 s | 5.69 s | 5.71 s | x1.67 | x0.65 |
| 100 nodes, list of 3 | 23.2% | 71.8% | 90.9% | 90.5% | +19.1 +- 2.1 | 1.28 s | 4.80 s | 5.15 s | 5.35 s | x1.37 | x0.78 |
| 100 nodes, list of 4 | 28.8% | 79.2% | 93.2% | 92.6% | +14.0 +- 1.7 | 1.49 s | 4.77 s | 4.88 s | 5.02 s | x1.25 | x0.82 |
| 300 nodes, list of 2 | 17.9% | 66.4% | 95.9% | 94.2% | +29.5 +- 2.3 | 0.95 s | 4.60 s | 6.58 s | 6.86 s | x1.95 | x0.53 |
| 300 nodes, list of 3 | 32.4% | 85.0% | 98.4% | 98.0% | +13.4 +- 1.6 | 1.29 s | 4.16 s | 5.39 s | 5.96 s | x1.60 | x0.60 |
| 300 nodes, list of 4 | 41.5% | 92.8% | 99.3% | 98.9% | +6.5 +- 1.0 | 1.69 s | 3.94 s | 4.56 s | 5.12 s | x1.35 | x0.72 |
| 300 nodes, list of 6 | 53.2% | 97.8% | 99.7% | 99.5% | +1.8 +- 0.5 | 2.44 s | 3.81 s | 4.08 s | 4.50 s | x1.13 | x0.89 |
| 500 nodes, list of 3 | 34.5% | 85.0% | 98.2% | 97.4% | +13.2 +- 1.5 | 1.35 s | 4.08 s | 6.29 s | 7.27 s | x1.75 | x0.55 |

v5 keeps 87-99% delivery with only 2-4 names, where v4 falls to 54-93%, but it pays with 25-95% more energy, 18-47% less lifetime and
longer delay. This only shows that v5 does not depend on a long list; we do not recommend short lists. QLFR with our parts does the same.

## 12. Real node types

5 sources, seeds 390-399 (`results/ns3_v5_real.csv`), differences averaged over the cases:

| Group | v5 against v4, points | Delay | Energy | QLFR + parts against v4, points | Delay | Energy |
|---|---|---|---|---|---|---|
| Sensors only, 8 cases | +2.9 (worst -0.0) | -0.07 s | x1.02 | +2.7 (worst -0.3) | +0.13 s | x1.02 |
| With 3 vehicles, 12 cases | +2.1 (worst +0.2) | -0.00 s | x1.07 | +1.6 (worst -0.6) | +0.17 s | x1.06 |

The cases without vehicles:

| Case | Delivery QLFR | v4 | v5 | QLFR + parts | v5 against v4 | Delay QLFR | v4 | v5 | QLFR + parts | Energy v5 / v4 | Lifetime v5 / v4 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| random movement, 100 nodes | 50.7% | 90.2% | 98.4% | 98.1% | +8.2 +- 3.0 | 1.73 s | 3.04 s | 2.88 s | 3.01 s | x1.11 | x0.95 |
| fixed sensors, 100 nodes | 49.7% | 93.8% | 99.2% | 99.2% | +5.4 +- 2.8 | 1.64 s | 2.52 s | 2.41 s | 2.49 s | x1.08 | x0.97 |
| moored sensors, 0.3 m/s current, 100 nodes | 50.3% | 93.6% | 99.2% | 98.9% | +5.6 +- 2.3 | 1.65 s | 2.57 s | 2.42 s | 2.51 s | x1.07 | x1.02 |
| floating sensors, 0.3 m/s current, 100 nodes | 52.2% | 95.3% | 99.4% | 99.0% | +4.1 +- 1.8 | 1.69 s | 2.44 s | 2.37 s | 2.48 s | x1.08 | x0.98 |
| random movement, 300 nodes | 82.5% | 99.7% | 99.7% | 99.4% | -0.0 +- 0.5 | 2.45 s | 2.38 s | 2.55 s | 2.76 s | x1.01 | x1.00 |
| fixed sensors, 300 nodes | 84.4% | 99.8% | 99.9% | 99.8% | +0.1 +- 0.1 | 2.36 s | 2.03 s | 1.98 s | 2.23 s | x0.95 | x1.08 |
| moored sensors, 0.3 m/s current, 300 nodes | 83.2% | 99.7% | 99.9% | 99.6% | +0.2 +- 0.3 | 2.37 s | 2.04 s | 1.95 s | 2.28 s | x0.94 | x1.06 |
| floating sensors, 0.3 m/s current, 300 nodes | 84.2% | 99.9% | 99.9% | 99.8% | +0.0 +- 0.2 | 2.41 s | 2.04 s | 1.95 s | 2.33 s | x0.94 | x1.07 |

v5 is better at 100 nodes (+4.1 to +8.2 points for 7-11% more energy) and equal at 300. The runs with 3 vehicles are only an extra check;
the main story follows the base paper's movement.

## 13. Heavy traffic: v5 breaks down with 20 sources

Our setting, K = 9, 5 buoys, seeds 400-409 (`results/ns3_v5_harsh.csv`):

| Case | QLFR | v4 | v5 | QLFR + parts | v5 against v4 | Delay v4 -> v5 | Energy v5 / v4 | Lifetime v5 / v4 |
|---|---|---|---|---|---|---|---|---|
| 300 nodes, 20 sources | 39.5% | 91.1% | 88.3% | 88.4% | -2.7 +- 1.5 | 7.42 -> 11.42 s | x1.23 | x0.82 |
| 500 nodes, 20 sources | 40.6% | 92.8% | 72.9% | 72.6% | -19.9 +- 2.8 | 6.94 -> 17.97 s | x1.11 | x0.91 |
| 300 nodes, 50 sources | 15.3% | 30.6% | 34.2% | 35.1% | +3.6 +- 1.1 | 15.19 -> 18.21 s | x1.06 | x1.04 |

**This is v5's most serious weakness.** Up to 10 sources it delivers as much as v4 or more. With 20 sources it delivers 2.7 points less
than v4 at 300 nodes and 19.9 points less at 500 nodes, with 1.5-2.6 times the delay. The channel fills with repeated copies;
transmissions per packet, v4 -> v5: 300 nodes, 20 sources: 31 -> 57; 500 nodes, 20 sources: 30 -> 100; 300 nodes, 50 sources: 26 -> 37. QLFR with our recovery parts fails in the same way, so the cause is in the
recovery parts, not in the learning. With 50 sources no protocol works (v5 34%, v4 31%, QLFR 15%). The rules of section 4 did not cover
more than 10 sources.

## 14. Failures, empty regions, rough sea, wrong gauges and clocks

Our setting, 5 sources, K = 9, seeds 400-409 (`results/ns3_v5_harsh.csv`):

| Case | QLFR | v4 | v5 | QLFR + parts | v5 against v4 | Delay v4 -> v5 | Energy v5 / v4 | Lifetime v5 / v4 |
|---|---|---|---|---|---|---|---|---|
| 20% of the nodes fail halfway, 150 nodes | 66.2% | 97.5% | 99.3% | 99.1% | +1.8 +- 1.4 | 2.73 -> 2.76 s | x1.03 | x0.98 |
| 20% of the nodes fail halfway, 300 nodes | 82.5% | 99.8% | 99.8% | 99.7% | +0.0 +- 0.3 | 2.25 -> 2.50 s | x1.00 | x1.00 |
| 40% of the nodes fail halfway, 150 nodes | 59.6% | 93.8% | 98.9% | 98.1% | +5.1 +- 2.1 | 2.86 -> 2.87 s | x1.08 | x0.95 |
| 40% of the nodes fail halfway, 300 nodes | 80.0% | 99.4% | 99.8% | 99.6% | +0.4 +- 0.3 | 2.34 -> 2.51 s | x1.00 | x0.98 |
| 3 of 5 buoys fail halfway, 150 nodes | 64.4% | 95.6% | 98.4% | 97.5% | +2.8 +- 1.8 | 3.05 -> 3.06 s | x1.00 | x1.02 |
| 3 of 5 buoys fail halfway, 300 nodes | 80.0% | 99.2% | 99.5% | 99.0% | +0.3 +- 0.5 | 2.52 -> 2.65 s | x0.95 | x1.04 |
| empty region, radius 100 m, 150 nodes | 69.5% | 97.5% | 99.2% | 98.9% | +1.6 +- 1.0 | 2.69 -> 2.70 s | x0.99 | x1.02 |
| empty region, radius 100 m, 300 nodes | 80.8% | 99.1% | 99.6% | 98.8% | +0.4 +- 0.8 | 2.46 -> 2.58 s | x0.99 | x1.03 |
| empty region, radius 150 m, 150 nodes | 68.6% | 97.6% | 99.2% | 99.4% | +1.6 +- 0.6 | 2.66 -> 2.58 s | x1.01 | x1.00 |
| empty region, radius 150 m, 300 nodes | 84.5% | 99.6% | 99.6% | 99.5% | +0.0 +- 0.5 | 2.23 -> 2.34 s | x0.98 | x1.02 |
| rough sea, 6 dB, 5 rounds, 150 nodes | 95.0% | 100.0% | 99.9% | 99.9% | -0.1 +- 0.1 | 0.78 -> 0.89 s | x0.83 | x1.19 |
| rough sea, 6 dB, 5 rounds, 300 nodes | 94.8% | 100.0% | 100.0% | 99.9% | +0.0 +- 0.0 | 0.73 -> 0.86 s | x0.94 | x1.08 |
| rough sea, 10 dB, 5 rounds, 150 nodes | 95.1% | 100.0% | 100.0% | 100.0% | -0.0 +- 0.1 | 0.58 -> 0.63 s | x0.89 | x1.18 |
| rough sea, 10 dB, 5 rounds, 300 nodes | 95.1% | 100.0% | 100.0% | 100.0% | -0.0 +- 0.1 | 0.56 -> 0.63 s | x0.97 | x1.06 |
| depth error 2 m, 150 nodes | 70.5% | 98.4% | 99.5% | 99.3% | +1.1 +- 0.4 | 2.69 -> 2.70 s | x0.98 | x1.01 |
| depth error 2 m, 300 nodes | 84.3% | 99.7% | 99.7% | 99.6% | +0.0 +- 0.3 | 2.26 -> 2.41 s | x0.99 | x1.03 |
| depth error 10 m, 150 nodes | 70.1% | 97.8% | 99.3% | 99.2% | +1.5 +- 1.1 | 2.68 -> 2.69 s | x1.00 | x1.03 |
| depth error 10 m, 300 nodes | 83.4% | 99.8% | 99.4% | 99.8% | -0.4 +- 0.4 | 2.28 -> 2.46 s | x0.99 | x1.01 |
| beacon times off by up to 2 s, 150 nodes | 67.0% | 97.6% | 99.4% | 99.4% | +1.8 +- 1.0 | 2.73 -> 2.79 s | x1.02 | x0.96 |
| beacon times off by up to 2 s, 300 nodes | 81.6% | 99.7% | 99.8% | 99.8% | +0.1 +- 0.4 | 2.39 -> 2.61 s | x1.01 | x0.99 |
| beacon times off by up to 10 s, 150 nodes | 17.8% | 94.0% | 99.2% | 99.1% | +5.2 +- 1.6 | 3.29 -> 3.19 s | x1.08 | x0.94 |
| beacon times off by up to 10 s, 300 nodes | 48.5% | 98.8% | 99.7% | 99.5% | +0.8 +- 0.3 | 3.02 -> 3.29 s | x1.02 | x0.98 |

v5 keeps at least 98.4% delivery in all 22 cases. Against v4 it gains 1.1-5.2 points at 150 nodes, except in rough sea, where both deliver
everything, and is equal at 300 nodes with up to 0.27 s more delay. QLFR depends on common beacon times: with errors of up to 10 s it
falls to 18% at 150 nodes and 49% at 300.

## 15. LQ-T2OR with the same recovery parts

LQ-T2OR got the parts that work without a candidate list (`lqt2or_v5`), so that the comparison is fair. Averages over the cases, with the
range of the delivery difference:

| Group | LQ-T2OR + parts against LQ-T2OR, points | Delay | Energy | v5 against LQ-T2OR + parts, points | Delay | Energy |
|---|---|---|---|---|---|---|
| Main set, 32 cases | +31.0 (+0.2 to +54.6) | +1.02 s | x1.12 | -0.4 (-1.7 to +0.5) | -1.85 s | x0.60 |
| Fewer buoys, 7 cases | +32.7 (+27.9 to +39.8) | +1.15 s | x1.16 | -1.3 (-3.4 to -0.6) | -1.93 s | x0.55 |
| Harsh conditions, 22 cases | +24.5 (+1.0 to +41.2) | +0.54 s | x0.98 | -0.3 (-1.0 to +0.2) | -0.91 s | x0.60 |
| 20 and 50 sources, 3 cases | +35.7 (+15.7 to +52.1) | +25.59 s | x1.60 | +5.0 (+2.8 to +6.3) | -13.96 s | x0.98 |

- Our recovery parts lift LQ-T2OR by 25-36 points on average, as they do QLFR. They are the main contribution and not tied to one protocol.
- With the parts, LQ-T2OR delivers slightly **more** than v5 (0.3-1.3 points on average, up to 3.4), but v5 needs 40-45% less energy and is
  0.9-1.9 s faster. Only with 20 and 50 sources does v5 deliver more.

## 16. v5 without each part

Change in delivery against full v5, in points with 95% intervals, seeds 390-399 (`results/ns3_v5_ablation.csv`). A minus means that the
part helps.

| v5 without ... | 100 nodes, 5 sources | 100 nodes, 10 sources | 300 nodes, 5 sources | 300 nodes, 5 sources, 1 buoy | 300 nodes, 10 sources | Delay, average | Energy, average |
|---|---|---|---|---|---|---|---|
| retries | -30.9 +- 2.8 | -50.4 +- 1.6 | -33.4 +- 3.0 | -39.4 +- 2.6 | -49.9 +- 1.5 | -1.58 s | x0.63 |
| open retries and thin-area rule | -10.3 +- 2.6 | -14.9 +- 2.1 | -1.4 +- 0.7 | -4.4 +- 1.8 | -4.5 +- 1.0 | -0.17 s | x0.91 |
| delivery notices | -1.8 +- 0.7 | -6.2 +- 1.5 | -0.2 +- 0.5 | -3.4 +- 1.2 | -13.7 +- 1.8 | +3.78 s | x1.97 |
| Q-learning (depth and link quality only) | -0.6 +- 0.5 | -0.8 +- 1.2 | -0.1 +- 0.5 | -4.7 +- 2.3 | -0.2 +- 0.4 | +0.43 s | x1.00 |
| thin-area rule | -1.8 +- 0.6 | -3.1 +- 1.3 | -0.1 +- 0.4 | -0.3 +- 1.0 | -0.0 +- 0.3 | +0.05 s | x0.99 |
| delivered packets named in data | +0.0 +- 0.8 | -0.5 +- 1.0 | +0.0 +- 0.2 | -0.5 +- 0.8 | +0.1 +- 0.3 | +0.06 s | x1.04 |
| gate | +0.0 +- 1.1 | -0.1 +- 1.2 | +0.0 +- 0.3 | +0.4 +- 0.5 | +0.0 +- 0.2 | +0.00 s | x1.03 |
| one-sender rule | +0.4 +- 0.8 | -0.3 +- 0.9 | +0.1 +- 0.4 | -0.0 +- 0.5 | +0.2 +- 0.2 | +0.01 s | x1.01 |
| "delivered" answers | +0.3 +- 0.6 | +0.6 +- 1.0 | -0.0 +- 0.3 | -0.1 +- 0.5 | -0.0 +- 0.3 | -0.03 s | x1.02 |
| repeated buoy notices | -0.5 +- 0.9 | +0.1 +- 1.0 | +0.1 +- 0.3 | -0.1 +- 0.4 | +0.0 +- 0.3 | -0.01 s | x0.95 |
| shorter waits (v4 waits instead) | -0.0 +- 0.8 | +1.6 +- 1.1 | -0.2 +- 0.4 | -0.6 +- 0.8 | +0.2 +- 0.2 | +0.04 s | x0.96 |
| no discount (0.8 instead) | +0.1 +- 0.7 | -0.4 +- 0.8 | +0.1 +- 0.4 | -1.2 +- 0.6 | +0.1 +- 0.3 | +0.02 s | x0.99 |
| no links learned from forwards (added back) | -0.3 +- 0.7 | -0.7 +- 1.1 | +0.1 +- 0.3 | -0.8 +- 0.6 | -0.1 +- 0.3 | +0.01 s | x1.03 |

- **Parts that matter:** retries, open retries, delivery notices, the thin-area rule at 100 nodes, and Q-learning with 1 buoy.
- **Parts with no measurable effect on delivery:** the gate, the one-sender rule, "delivered" answers, repeated buoy notices, delivered packets
  named in data. The gate and the named packets save 3-4% energy; the repeated buoy notices cost 5% energy for nothing.
- **Shorter waits bring little:** they save 0.1-0.2 s with 5 sources, but with v4's waits v5 uses 4% less energy and delivers
  1.6 +- 1.1 points more at 100 nodes with 10 sources.
- Dropping the discount helps only with 1 buoy (1.2 +- 0.6 points).
- These 5 cases are all in our setting with at most 10 sources. A later check on development seeds 101-103 shows that the small parts must not
  be judged from them alone: without the gate, the one-sender rule, the answers and the repeated buoy notices, and with v4's waits, v5 uses 41%
  more energy and 16% more time in the paper's setting with 300 nodes, and loses 3.5-4.0 more points with 20 sources.

## 17. Recorded sea channels and 1,000 nodes

Averages over the cases, 5 runs per case, seeds 390-394, with the range of the delivery difference:

| Group | v5 against v4, points | Delay | Energy | v5 against QLFR, points | Delay | Energy |
|---|---|---|---|---|---|---|
| Fading recorded at 7 sea sites, 300 nodes, 2-10 sources, 21 cases | +0.2 (-0.8 to +1.4) | +0.01 s | x0.97 | +19.9 (+4.8 to +39.7) | +0.23 s | x0.78 |
| 300 nodes with 1, 3 or 10 buoys, 6 cases | +0.6 (-0.2 to +3.8) | -0.02 s | x0.95 | +22.3 (+14.5 to +36.5) | -0.09 s | x0.73 |
| 1,000 nodes in a 750 m cube, 2 cases | +0.2 (+0.1 to +0.4) | -0.47 s | x0.83 | +24.6 (+24.2 to +24.9) | +0.68 s | x1.02 |

At 1,000 nodes v5 delivers 99.4%, like v4, with 13-20% less energy.

## 18. Carrier sensing instead of ALOHA

The 32 main cases with the MAC UanMacCw, seeds 390-394, 5 runs per case (`results/ns3_v5_cw.csv`). Against v4, v5 delivers 1.0 point more on
average (worst -0.8), with 0.09 s more delay and x1.01 the energy. Against QLFR it delivers 19.0 points more on average with x0.79 the energy.

## 19. How consistent are the runs?

Checked over every case of sections 5-18 (`scripts/run_spread.py`, `scripts/run_spread_old_new.py`, run from the repository folder):

- **Same seed, same result:** repeating a run gives identical output (`check_mechanisms.sh`).
- **Other seeds, same average:** v4 on seeds 350-359 (tested on 20 Dec) and on 390-399 (tested on 24 Dec) agrees within its 95% interval in all
  30 cases that both sets contain; the mean difference is -0.08 points.
- **Spread between runs:** the standard deviation of v5's delivery is 0.5 points in the median case and below 2 points in 90% of the cases. It is
  large only with 100-150 nodes: there delivery depends on where the nodes happen to be. In the paper's setting with 100 nodes at 1 m/s, v5
  ranges from 64.8% to 95.6%. The hard layouts are the same for every protocol (correlation over the seeds, v5 with v4: 0.97 and 0.92 in
  the two settings checked), and every protocol runs on the same layouts, so the comparison between protocols is more precise than each average.
- **Odd runs:** 60 single runs lie far from the other runs of their case (over 5 standard deviations and 3 points). 58 of them are low, and in
  53 of these most other protocols are low on the same seed as well: a hard layout, not an error of one protocol.
- **10 runs are too few at 100-150 nodes:** v5's own average is known to +-7.2 points in the worst case and the difference to v4 to +-2.8.
  From 200 nodes up both are at most +-1.3 (all in the paper's setting). Later final tests therefore use 30 runs at 100 and 150 nodes.
- **What the tests missed:** the development cases had at most 10 sources, so the breakdown with 20 sources (section 13) showed only in the
  final runs. Development now includes 20 sources.
