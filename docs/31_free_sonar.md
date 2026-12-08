# N5: Free sonar, ranges from the routing traffic (Dec 2026)

**Short version.** In holding-time anypath routing (DBR, QLFR, LAQR-E), a listed node that decodes a packet forwards it after a fixed wait set by its rank: k·m seconds. The sender already listens for that forward, because it is how it learns the hop worked. So the time between its own send and the forward it hears is a two-way travel time with a known turnaround:

    t1 − t0 = 2d/c + T (data) + T (forward) + k·m     →     d = c (t1 − t0 − k·m − 2T) / 2

The surface buoy's delivery notice (N4) works the same way. It leaves 1 ms after the buoy decodes the copy, and it names the node whose copy it decoded, so the sender gets a range to a buoy with GPS.

- **No clock sync:** both times are on the sender's own clock.
- **No extra packet.**
- **No extra byte:** the forward's header already carries its attempt number, and the notice reuses its unused sequence field for the node it names.

**Held-out result** (seeds 0–9; settings fixed on seeds 101–103 first). Setup: LAQR-E + notice, 300 nodes, 5 sources, Rician K = 9.

| | Moored (0 m/s) | Moving (3 m/s) |
|---|---|---|
| Ranges a sender keeps, per run | 1,666 | 2,023 |
| of which forward echoes / notice echoes | 1,443 / 223 | 1,807 / 216 |
| Echoes that are true ranges (caused by the sender's own copy) | 96.0% (94.8–96.7) | 95.7% |
| Range error, ns-3 timing | 0 (< 1 µm) | 0 |
| Range error, measured sea channels (median / 90%) | 1.6 / 2.5 m | 1.6 / 2.4 m |
| Range error, pessimistic (median / 90%) | 4.1 / 15.9 m | 4.0 / 16.0 m |
| Sensors with at least one range (of 300) | 235 | 293 |
| Sensors with a range to a buoy | 62 | 100 |
| Sensors placed without GPS (measured channels) | 178, median error 6.2 m (4.8–8.8 m across seeds) | not tried |
| Same ranges from separate two-way pings | +83% data transmissions | +83% |

The ranges are pooled over the 10 seeds:
- **Measured channels:** 75% of placed sensors are within 10 m, median 6.3 m.
- **ns-3 timing:** 86% are within 10 m, median 1.5 m.

The tail (90th percentile 33–56 m) comes from mirror flips. These happen in parts of the network that few ranged links hold together. The self-check (four or more partners, ranges that fit) does not catch them all.

Figure: `ns3_port/results/free_sonar.pdf`.
- (a) range error of the echoes a sender keeps;
- (b) position error of the moored sensors.

## 1. Why the echo is a range

- The sender i lists candidates c_0, c_1, ... in rank order.
- Candidate c_m holds the packet for k·m (QLFR Eq. 15, `laqr-sim.cc`: `tau = P.k * rank`) and then forwards it.
- In the trace, every forward that c_m sends because of i's copy satisfies the identity above exactly. Over all clean echoes the largest error is below 1 µm.
- The only exception is the moving case. When an echo straddles a round boundary, the nodes jump to new positions between send and echo. The largest error from this on development seed 101 was 12 m.

**What the sender can and cannot check.** It keeps the first echo from each listed candidate when three conditions hold:
1. it comes from that candidate's first transmission (the header's attempt field is 0);
2. it arrives before the sender's own next attempt;
3. it gives a range between 0 and the longest decoded link.

It cannot tell whether the candidate forwarded because of *its* copy or another node's. That happens for 4% of the kept echoes. They are outliers of up to about 220 m, and the localisation's robust second pass removes them.

For notices, the buoy names the node whose copy it decoded. So every kept notice echo is a true range: 100% clean in all 20 runs.

## 2. Timing on measured channels

ns-3 times every packet perfectly, so we add the three things a real modem gets wrong.

1. **Detection lateness.** A receiver that times a packet by its correlation peak locks onto the strongest arrival, not the first one. We measured that lateness on the channel impulse responses of the Underwater Acoustic Channel Library: the strongest tap minus the first tap within 10 dB of it. Output: `scripts/uwa_toa_spread.py`, `data/uwa_channels_sample/toa_peak_minus_first.csv`.

   | Recording | Link | Carrier | Lateness median / 90% / 99% | As one-way range |
   |---|---|---|---|---|
   | green (Norway) | 0.27 km | 6 kHz | 0.11 / 0.11 / 0.11 ms | 0.17 m |
   | purple_5 (North Atlantic) | 1 km | 12.5 kHz | 0.46 / 0.69 / 1.84 ms | 0.7 / 1.0 / 2.8 m |
   | yellow_4 (Hawaii) | 7 km | 13 kHz | 0.48 / 0.64 / 0.72 ms | 0.7 / 1.0 / 1.1 m |
   | black (Mariana Trench) | 8.7 km | 18 kHz | 0.04 / 0.08 / 0.08 ms | 0.06 / 0.12 m |
   | pink_3 (Japan) | 14 km | 6 kHz | 8.9 / 17.0 / 18.5 ms | 13 / 26 / 28 m |

   A range has two detections: the forwarder's and the sender's. Each echo therefore draws two latenesses.
2. **Turnaround jitter** of the forwarder's modem.
3. **Sound-speed error:** one value for the whole deployment, random sign.

| Case | Lateness drawn from | Turnaround jitter | Sound speed | Depth sensor | Buoy GPS |
|---|---|---|---|---|---|
| measured | green, purple_5 (the recordings closest to our 50–300 m links) | 0.1 ms | ±1% | 0.5 m | 3 m |
| pessimistic | all five recordings, up to 14 km | 1 ms | ±2% | 1 m | 5 m |

## 3. Placing the sensors

Each sensor knows its depth from a pressure sensor, and the buoys know theirs by GPS. Only the two horizontal coordinates are unknown. The placement runs in four steps (`free_sonar.localize`):

1. **Reduce:** each pair of nodes becomes the median of its ranges.
2. **Start:** place every node that three placed partners (not on a line) constrain, sweep after sweep. Nodes that never get three start from DV-distance [Niculescu and Nath, APS, 2001]: their distance to each buoy along the shortest chain of ranged links.
3. **Refine:** all positions together, with a robust (soft-L1) loss. Then drop the ranges that disagree by more than 20 m and refine again.
4. **Report:** a sensor counts as placed only if it has four or more partners and its ranges fit (median residual below 5 m). This check uses only measured data.

These settings were fixed on development seeds 101–103 before the held-out run. We changed the start (DV-distance, then the mixed start) and added the second pass and the four-partner rule after looking at those three seeds only.

## 4. What is new, and what is not

- **Ranging with acoustic modems is old.** Two-way ranging needs a ping and a reply. One-way ranging needs synchronised clocks: Walls and Eustice, WUWNet 2015, doi:10.1145/2831296.2831335.
- **Positioning from anchors is old.** UPS listens to beacons from four anchors and uses time differences: Cheng et al., IEEE TVT 2008, doi:10.1109/TVT.2007.912142.
- **Ranging inside the communication stack exists.** Montanari, Campagnaro and Zorzi (Computer Networks 247, 2024, doi:10.1016/j.comnet.2024.110430) insert ranging entries into data packets to cut the overhead. That still adds bytes and timestamps.
- **Ours.** In holding-time anypath the turnaround is fixed by the protocol (the rank × k). So the forward the sender already waits for is a two-way range:
  - nothing is added to any packet;
  - no node keeps time for another;
  - the buoy's delivery notice turns the same trick into a range to a GPS anchor.

  We found no paper that reads ranges from the holding-time forwards of DBR-style routing. The search was IEEE, ACM and Elsevier through web search, December 2026; it is not exhaustive.
- **Verdict:** new as a mechanism, shown in simulation only.

## 5. Limits

- **Simulation only.** Real modems add their own timing behaviour (DSP queues, wake-up). Our 0.1 ms and 1 ms jitter cases bracket it, but do not replace a sea test.
- **Sound speed** must be known to about 1%. One CTD cast, or estimating a common scale factor, gives that.
- **Coverage follows the traffic.** Sensors that never forward or send get no range: 65 of 300 when moored.
- **Moving nodes** get ranges but no positions yet. That needs tracking over rounds, which we did not try.
- **Position tail.** 1 in 4 placed sensors is more than 10 m off.

## 6. Reproduce

```bash
bash ns3_port/build_ns3.sh
ns3_port/run_free_sonar.sh /path/to/ns-3 3   # 20 traced runs, then scripts/free_sonar.py -> results/free_sonar_eval.csv
python3 scripts/fig_free_sonar.py ns3_port/results/free_sonar <trace dir>/sp*_s*.csv
python3 -I scripts/uwa_toa_spread.py data/uwa_channels_sample/toa_peak_minus_first.csv green.mat purple_5.mat yellow_4.mat pink_3.mat data/uwa_channels_sample/black_cir_first2s.npz
```

The traces come from `laqr-sim --trace`. That run writes times to 12 digits and logs the echo's attempt (R events) and the node a notice names (Q events). These trace-only additions do not change any result: the regression test passes 13 of 13.
