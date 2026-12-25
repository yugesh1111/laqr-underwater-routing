# Retest of the base paper's settings with the intended notice level

Status: finished on 25 Dec 2026. The rules (section 3) were written before any run on seeds 510 and above; 7 of 8 are met. Sections 5, 5b and 6 were added while the runs were under way, each before its own runs. Hard cases in the same setting: docs/42.

## 1. Why

A buoy's delivery notice was designed to be 12 dB louder than the sensors (docs/29), and it is in our own setting (sensors 114 dB, notices 126 dB). The level stayed at 126 dB in the base
paper's settings, where sensors send at 123 dB (3 dB below the notices) or, with rare collisions, at 143 dB (17 dB above them), and the range cut of 150 m applied to the notices too.
Found on 25 Dec 2026, after the final tests of v6 (docs/39, section 17; first tests in docs/40).

## 2. What changes

| Setting | Sensors | Notices before | Notices now |
|---|---|---|---|
| Base paper | 123 dB, heard up to 150 m | 126 dB, heard up to 150 m | 135 dB, no range cut |
| Base paper, rare collisions | 143 dB, heard up to 150 m | 126 dB, heard up to 150 m | 155 dB, no range cut |
| Ours | 114 dB | 126 dB | unchanged, not rerun |

- Only the settings change. LAQR-E v6, v4 and QLFR with the recovery parts of v6 ("Q+") are the versions of docs/39. QLFR and DBR send no notices, so nothing changes for them.
- New option `--noticeFar=1` (both simulators): the range cut does not apply to the buoys' notices. Without it every earlier result stays the same: 51 of 51 reported runs, 32 of 32 runs of v6's
  final tests and 16 of 16 of the second simulator are identical, and all 54 mechanism checks pass.
- **The assumption:** buoys have a transmitter 12 dB stronger than the sensors' (about 16 times the power) and are heard beyond the paper's common range of 150 m. The base paper does not
  give its buoys such a transmitter. Section 4 therefore also tests smaller differences, down to buoys exactly like sensors.

## 3. Rules set before the runs

"Clearly lower" as in docs/39: the mean difference in delivery is below -0.5 points and its 95% interval (paired by seed) does not include 0. All versions use the new notice level unless
"old level" is written. Rules 1 to 4 are rules 1, 2, 3 and 7 of docs/39, unchanged.

| No. | Setting | Rule |
|---|---|---|
| 1 | Paper, k = 0.05 s, 3 m/s, 100-500 nodes | Delivery at 100 nodes higher than v4's, at no node count more than 0.5 points lower |
| 2 | same | Energy at least 10% lower than v4's at every node count from 200 up |
| 3 | same | Mean delay at most 5% longer than v4's at every node count from 200 up |
| 4 | Rare collisions, k = 0.05 s, 3 m/s | Delivery at no node count clearly lower than v4's; on average less energy and at most 0.3 s more delay |
| 5 | Paper, all 45 settings | Delivery higher than QLFR's in every setting, beyond the 95% interval |
| 6 | Paper, the 35 settings with 200-500 nodes | On average less energy and a longer lifetime than QLFR |
| 7 | Paper, k = 0.05 s, 3 m/s, against v6 with the old level | Delivery at no node count clearly lower, on average at least 20% less energy, on average no longer delay |
| 8 | Rare collisions, k = 0.05 s, 3 m/s, against v6 with the old level | Delivery at no node count clearly lower, on average less energy, delay on average at most 5% longer |

Expected from the development runs (seeds 101-103) and reported whatever the rules say: a longer delay than QLFR at every node count, more energy than QLFR with 100 nodes, more energy than DBR
everywhere. If a rule is missed, the result is reported as it is; nothing is tuned after these runs.

## 4. Runs

| Part | Cases | Seeds |
|---|---|---|
| Paper, normal packets | QLFR (threshold 0.95), v4, v6, Q+: 45 settings; DBR: 9 node counts | 510-519; 100 and 150 nodes also 520-539 |
| Paper, rare collisions | the same | the same |
| v6 with the old level | k = 0.05 s, 3 m/s, 9 node counts, normal and rare | the same |
| v6 without Q-learning | k = 0.05 s, 3 m/s, 9 node counts, normal and rare | 510-519 |
| How loud must the buoys be? | v6, k = 0.05 s, 3 m/s, 100, 300 and 500 nodes: like the sensors (123 dB, 150 m); 123, 129 and 135 dB without range cut | 510-519 |
| Delay on the same packets | QLFR, v4, v6, Q+, k = 0.05 s, 3 m/s, 100, 300 and 500 nodes | 510-519 |
| Second simulator | QLFR, v4, v6, Q+, k = 0.05 s, 3 m/s, 100 to 500 nodes | 510-519 |

Queue: `v5_work/final7.sh`. Results: `ns3_port/results/paper_tests/v6_loud/`, `second_sim/results/sim2_v6_loud.csv`. Tables: `scripts/report_loud.py`.

## 5. Added baseline: QLFR with plain retries

Written on 25 Dec 2026, about 11:20, while the runs of section 4 were under way and before any run of this baseline.

Reading the base paper again showed one sentence in its Sec. II: "packet retransmission occurs only if it is not received by any candidate". Its Algorithm 1 and its delivery formula
(Eqs. 23 to 26) contain no such step: no timer, no limit, and a node drops a packet that it has forwarded before. Our QLFR follows Algorithm 1 and sends each packet once per hop, and with
rare collisions it gives the paper's own figures. A reader may still ask how QLFR does with retries. So one baseline is added:

- **QLFR + 3 retries:** a node that hears none of its candidates forward the packet sends it again, up to 3 times, with the waits of v6 (`ns3_port/qlfr_retries.py`). Nothing else changes.
- **Cases:** the base paper's setting, k = 0.05 s, 3 m/s, 100-500 nodes, normal packets and rare collisions (seeds 510-519; 100 and 150 nodes also 520-539), and the 32 main cases of our own
  setting (seeds 440-449; 100 nodes also 450-469), so that every run is paired with the runs of v6 and QLFR on the same network.
- **No tuning and no pass rule.** The result is reported whatever it is. Expected: clearly more delivery than QLFR, for clearly more energy than v6, because nothing stops copies of packets that
  have already arrived.

Queue: `v5_work/final8.sh`, after final7.sh. Results: `ns3_port/results/paper_tests/v6_loud/retries.csv`, `retries_rare.csv` and `ns3_port/results/ns3_v6_qlfr_retries.csv`.

### 5b. QLFR with a higher delivery target

Written on 25 Dec 2026, about 13:40, after seeing the runs of section 5 in the base paper's setting and before any run of this test.

With retries, and also with rare collisions, QLFR settles close to 95% at every size from 200 nodes up. That is its own rule: it shortens the candidate list whenever the delivery measured at the buoys is above its
threshold P_th, which the paper sets to 0.95. So part of the last 5 points between QLFR and v6 comes from this target and not from the way packets are recovered. With normal packets and no retries
the threshold does not matter, because delivery stays far below it. To see how much it matters elsewhere, three parts are run with **P_th = 0.99** and nothing else changed:

- QLFR + 3 retries, base paper's setting, k = 0.05 s, 3 m/s, normal packets (`retries99.csv`);
- QLFR without retries, the same with rare collisions (`qlfr99_rare.csv`);
- QLFR + 3 retries, the 32 main cases of our own setting (`ns3_v6_qlfr99_retries.csv`).

Same seeds as v6. No pass rule; reported whatever it is. Expected: more delivery than with 0.95, for more energy. Queue: `v5_work/final10.sh`.

Added at 14:20, after seeing these three parts: both together, QLFR + 3 retries with P_th = 0.99 and rare collisions (`retries99_rare.csv`, 130 runs, `v5_work/final12.sh`), because it is the strongest QLFR in that setting.

## 6. Added check: buoys without a radio link between them

Written on 25 Dec 2026, about 11:30, before any run of this check.

One assumption of v4, v5 and v6 was not written down in docs/36 to 39: a notice also names the last 3 packets delivered at **any** buoy, so the buoys must tell each other about deliveries. The simulator
does this by radio in no time. It is reasonable for buoys at the surface, and nothing else depends on it: every buoy that decodes a packet sends a notice for it, whether another buoy had it before or not.

- **New option:** `--sinkShare=0`: a buoy names only packets that it decoded itself. The default (1) changes nothing; the first runs of the queue check this against 18 stored runs.
- **Cases:** the 6 cases of the ablation in docs/39, section 13, same seeds (480-489; 100 nodes 480-509), against v6. No pass rule; the result is reported whatever it is. Expected: hardly any change.

Queue: `v5_work/final9.sh`, after final8.sh. Results: `ns3_port/results/ns3_v6_share.csv`.

## 7. Results

All runs finished without a failed run. One part of the queue (buoys like the sensors, 30 runs) did not start at first because of a mistake in the call (an option without a space was not
accepted); it was run separately on 25 Dec with the same program, seeds and options as planned.

### 7.1 The rules of section 3

<!-- table:rules -->
| Rule | Result | Measured |
|---|---|---|
| 1 | **Passed** | 100 nodes +12.3 +- 1.6 points; lowest at any node count -0.0 |
| 2 | **Passed** | energy x0.74 to x0.79 |
| 3 | **Passed** | delay x0.91 to x0.95 |
| 4 | **Missed** | clearly lower at 0 node counts; energy x1.03, delay +0.06 s |
| 5 | **Passed** | higher beyond the interval in 45 of 45; +16.5 to +67.0 points |
| 6 | **Passed** | energy x0.91 on average (x0.71 to x1.26, less in 28 of 35); lifetime x1.11 (x0.80 to x1.41, longer in 28 of 35) |
| 7 | **Passed** | clearly lower at 0 node counts; energy x0.66, delay x0.81 |
| 8 | **Passed** | clearly lower at 0 node counts; energy x0.75, delay x0.98 |
<!-- end -->

**Seven of eight rules are met; rule 4 is missed.** With rare collisions v6 uses 3% more energy than v4 on average (at k = 0.05 s, 3 m/s), where the rule asked for less. Its delivery is nowhere lower
and its delay is 0.06 s longer, within the limit. Nothing was tuned afterwards.

### 7.2 The base paper's main test: k = 0.05 s, 3 m/s

Means of 10 runs (30 with 100 and 150 nodes).

<!-- table:main -->
| Delivery, % | QLFR | DBR | v4 | Q+ | v6, old level | v6 |
|---|---|---|---|---|---|---|
| 100 nodes | 42.4 | 48.7 | 78.3 | 90.5 | 89.0 | 90.6 |
| 150 nodes | 56.4 | 60.6 | 93.2 | 96.9 | 96.5 | 97.4 |
| 200 nodes | 67.8 | 66.7 | 97.6 | 99.3 | 98.9 | 99.1 |
| 250 nodes | 68.2 | 67.5 | 99.3 | 99.7 | 99.5 | 99.8 |
| 300 nodes | 71.4 | 69.4 | 99.6 | 99.7 | 99.6 | 99.8 |
| 350 nodes | 71.5 | 67.4 | 99.7 | 99.7 | 99.3 | 99.8 |
| 400 nodes | 70.0 | 65.9 | 99.6 | 99.7 | 99.8 | 99.8 |
| 450 nodes | 71.5 | 67.1 | 99.6 | 99.8 | 99.6 | 99.9 |
| 500 nodes | 75.8 | 67.0 | 99.9 | 99.9 | 100.0 | 99.9 |

| Mean delay, s | QLFR | DBR | v4 | Q+ | v6, old level | v6 |
|---|---|---|---|---|---|---|
| 100 nodes | 1.02 | 1.35 | 2.50 | 2.54 | 2.94 | 2.52 |
| 150 nodes | 1.14 | 1.40 | 2.25 | 2.25 | 2.68 | 2.19 |
| 200 nodes | 1.22 | 1.42 | 2.03 | 1.93 | 2.35 | 1.92 |
| 250 nodes | 1.30 | 1.48 | 1.98 | 1.93 | 2.36 | 1.85 |
| 300 nodes | 1.35 | 1.53 | 1.92 | 1.87 | 2.29 | 1.83 |
| 350 nodes | 1.38 | 1.55 | 1.92 | 1.90 | 2.19 | 1.79 |
| 400 nodes | 1.42 | 1.63 | 1.95 | 1.96 | 2.24 | 1.77 |
| 450 nodes | 1.45 | 1.65 | 1.90 | 1.90 | 2.21 | 1.74 |
| 500 nodes | 1.48 | 1.68 | 1.79 | 1.83 | 2.12 | 1.69 |

| Energy, kJ | QLFR | DBR | v4 | Q+ | v6, old level | v6 |
|---|---|---|---|---|---|---|
| 100 nodes | 3.3 | 2.0 | 4.3 | 4.2 | 6.3 | 4.3 |
| 150 nodes | 6.4 | 3.6 | 8.0 | 6.9 | 10.7 | 7.0 |
| 200 nodes | 10.2 | 5.2 | 12.0 | 9.6 | 14.7 | 9.5 |
| 250 nodes | 13.9 | 6.6 | 16.2 | 12.7 | 19.2 | 12.5 |
| 300 nodes | 17.8 | 7.9 | 20.5 | 15.9 | 23.8 | 15.6 |
| 350 nodes | 21.6 | 9.1 | 25.2 | 19.4 | 28.1 | 18.6 |
| 400 nodes | 25.4 | 10.2 | 29.8 | 23.3 | 33.3 | 22.1 |
| 450 nodes | 29.2 | 11.3 | 34.5 | 26.9 | 37.7 | 25.4 |
| 500 nodes | 32.6 | 12.1 | 37.9 | 29.9 | 42.2 | 28.6 |

| Lifetime, h | QLFR | DBR | v4 | Q+ | v6, old level | v6 |
|---|---|---|---|---|---|---|
| 100 nodes | 6.86 | 10.88 | 5.15 | 5.35 | 3.55 | 5.25 |
| 150 nodes | 5.25 | 9.13 | 4.21 | 4.88 | 3.13 | 4.83 |
| 200 nodes | 4.50 | 8.64 | 3.77 | 4.76 | 3.05 | 4.78 |
| 250 nodes | 4.09 | 8.44 | 3.45 | 4.42 | 2.89 | 4.49 |
| 300 nodes | 3.79 | 8.42 | 3.23 | 4.25 | 2.79 | 4.32 |
| 350 nodes | 3.67 | 8.56 | 3.10 | 4.09 | 2.78 | 4.23 |
| 400 nodes | 3.57 | 8.71 | 2.97 | 3.88 | 2.65 | 4.05 |
| 450 nodes | 3.48 | 8.70 | 2.88 | 3.74 | 2.64 | 3.95 |
| 500 nodes | 3.50 | 8.91 | 2.93 | 3.78 | 2.63 | 3.93 |

| v6 against | Delivery, points | Delay | Energy | Lifetime |
|---|---|---|---|---|
| QLFR | +32.4 (+24.0 to +48.2) | x1.51 (1.14-2.47) | x0.95 (0.86-1.31) | x1.06 (0.77-1.15) |
| DBR | +34.0 (+30.4 to +41.9) | x1.28 (1.01-1.87) | x2.07 (1.85-2.36) | x0.50 (0.44-0.55) |
| v4 | +2.2 (-0.0 to +12.3) | x0.95 (0.91-1.01) | x0.80 (0.74-0.99) | x1.28 (1.02-1.37) |
| Q+ | +0.1 (-0.2 to +0.5) | x0.95 (0.90-1.00) | x0.98 (0.95-1.01) | x1.02 (0.98-1.06) |
| v6, old level | +0.4 (-0.1 to +1.6) | x0.81 (0.78-0.86) | x0.66 (0.65-0.68) | x1.53 (1.48-1.57) |
<!-- end -->

- v6 delivers 24 to 48 points more than QLFR and takes 1.14 to 2.47 times its delay. With 200 to 500 nodes it uses less energy than QLFR; with 100 nodes 1.31 times as much.
- v6 and QLFR with the same recovery parts ("Q+") deliver the same. **In this setting the gain comes from the recovery parts, not from our choice of forwarders.**
- DBR uses about half of v6's energy and delivers 30 to 42 points less.
- The intended notice level saves a third of the energy and a fifth of the delay of v6's first tests; delivery changes by -0.1 to +1.6 points.

### 7.3 The same with rare collisions, as in the paper's model

<!-- table:rare -->
| Delivery, % | QLFR | DBR | v4 | Q+ | v6, old level | v6 |
|---|---|---|---|---|---|---|
| 100 nodes | 91.7 | 93.8 | 87.0 | 92.9 | 93.5 | 93.6 |
| 150 nodes | 94.8 | 98.6 | 96.7 | 98.1 | 98.3 | 98.4 |
| 200 nodes | 95.0 | 99.5 | 99.1 | 99.5 | 99.7 | 99.7 |
| 250 nodes | 94.7 | 99.8 | 99.9 | 99.9 | 100.0 | 99.9 |
| 300 nodes | 95.1 | 100.0 | 100.0 | 99.7 | 100.0 | 100.0 |
| 350 nodes | 94.9 | 100.0 | 99.9 | 99.8 | 99.9 | 100.0 |
| 400 nodes | 95.0 | 100.0 | 100.0 | 99.6 | 100.0 | 100.0 |
| 450 nodes | 95.1 | 100.0 | 100.0 | 99.7 | 99.9 | 99.9 |
| 500 nodes | 95.1 | 100.0 | 99.9 | 100.0 | 99.8 | 99.9 |

| Mean delay, s | QLFR | DBR | v4 | Q+ | v6, old level | v6 |
|---|---|---|---|---|---|---|
| 100 nodes | 0.54 | 0.78 | 0.75 | 0.79 | 0.78 | 0.78 |
| 150 nodes | 0.52 | 0.69 | 0.68 | 0.71 | 0.71 | 0.71 |
| 200 nodes | 0.50 | 0.62 | 0.63 | 0.65 | 0.67 | 0.66 |
| 250 nodes | 0.50 | 0.59 | 0.62 | 0.66 | 0.69 | 0.67 |
| 300 nodes | 0.49 | 0.56 | 0.60 | 0.63 | 0.69 | 0.67 |
| 350 nodes | 0.49 | 0.55 | 0.59 | 0.64 | 0.70 | 0.66 |
| 400 nodes | 0.50 | 0.54 | 0.59 | 0.64 | 0.70 | 0.69 |
| 450 nodes | 0.49 | 0.53 | 0.58 | 0.64 | 0.68 | 0.68 |
| 500 nodes | 0.48 | 0.51 | 0.56 | 0.63 | 0.68 | 0.68 |

| Energy, kJ | QLFR | DBR | v4 | Q+ | v6, old level | v6 |
|---|---|---|---|---|---|---|
| 100 nodes | 0.1 | 0.1 | 0.0 | 0.1 | 0.1 | 0.1 |
| 150 nodes | 0.2 | 0.2 | 0.1 | 0.1 | 0.1 | 0.1 |
| 200 nodes | 0.2 | 0.4 | 0.1 | 0.1 | 0.2 | 0.1 |
| 250 nodes | 0.3 | 0.6 | 0.1 | 0.2 | 0.2 | 0.1 |
| 300 nodes | 0.4 | 0.8 | 0.2 | 0.2 | 0.2 | 0.2 |
| 350 nodes | 0.5 | 1.1 | 0.2 | 0.2 | 0.3 | 0.2 |
| 400 nodes | 0.6 | 1.5 | 0.3 | 0.3 | 0.3 | 0.3 |
| 450 nodes | 0.6 | 1.8 | 0.3 | 0.4 | 0.4 | 0.3 |
| 500 nodes | 0.8 | 2.2 | 0.4 | 0.4 | 0.5 | 0.4 |

| Lifetime, h | QLFR | DBR | v4 | Q+ | v6, old level | v6 |
|---|---|---|---|---|---|---|
| 100 nodes | 267.23 | 275.15 | 499.14 | 449.77 | 297.48 | 435.30 |
| 150 nodes | 206.37 | 163.23 | 432.23 | 392.33 | 274.52 | 402.91 |
| 200 nodes | 189.89 | 114.36 | 409.02 | 374.03 | 275.57 | 401.13 |
| 250 nodes | 176.09 | 91.11 | 376.99 | 347.32 | 267.17 | 378.21 |
| 300 nodes | 172.75 | 75.71 | 354.95 | 332.91 | 264.24 | 361.56 |
| 350 nodes | 159.69 | 66.26 | 343.07 | 315.93 | 261.48 | 350.31 |
| 400 nodes | 149.05 | 57.03 | 319.47 | 297.95 | 249.21 | 326.04 |
| 450 nodes | 148.59 | 51.11 | 305.19 | 279.69 | 242.59 | 311.20 |
| 500 nodes | 137.11 | 46.90 | 299.31 | 276.58 | 233.85 | 300.37 |

| v6 against | Delivery, points | Delay | Energy | Lifetime |
|---|---|---|---|---|
| QLFR | +4.4 (+1.9 to +5.2) | x1.37 (1.34-1.43) | x0.50 (0.47-0.63) | x2.07 (1.63-2.19) |
| DBR | -0.0 (-0.2 to +0.2) | x1.17 (0.99-1.33) | x0.29 (0.16-0.66) | x4.44 (1.58-6.40) |
| v4 | +1.0 (-0.0 to +6.5) | x1.11 (1.03-1.20) | x1.03 (0.98-1.16) | x0.99 (0.87-1.02) |
| Q+ | +0.2 (-0.1 to +0.7) | x1.04 (0.99-1.08) | x0.93 (0.90-1.03) | x1.07 (0.97-1.11) |
| v6, old level | +0.0 (-0.1 to +0.1) | x0.98 (0.95-1.00) | x0.75 (0.70-0.80) | x1.38 (1.28-1.47) |
<!-- end -->

- Here QLFR is within a few points of the paper's figures, and there is less to gain: +1.9 to +5.2 points for 1.34 to 1.43 times the delay and about half the energy.
- DBR delivers as much as v6 and is mostly faster, but uses 1.5 to 6 times the energy.

### 7.4 All 45 settings, normal packets

<!-- table:paper45 -->
| k, speed | Compared with | Its delivery | v6's delivery | Points | Delay | Energy | Lifetime |
|---|---|---|---|---|---|---|---|
| 0.01 s, 3 m/s | QLFR | 22.9-48.8% | 89.9-99.9% | +51.0 to +67.0 | x2.00-3.29 | x1.14-1.60 | x0.62-0.87 |
| 0.01 s, 3 m/s | v4 | 78.3-99.4% | 89.9-99.9% | +0.4 to +11.7 | x0.90-0.98 | x0.77-0.98 | x1.02-1.31 |
| 0.01 s, 3 m/s | Q+ | 90.0-99.8% | 89.9-99.9% | -0.1 to +0.2 | x0.93-1.03 | x0.97-1.01 | x0.98-1.02 |
| 0.05 s, 1 m/s | QLFR | 41.8-76.6% | 91.7-100.0% | +23.4 to +49.9 | x0.93-2.33 | x0.83-1.33 | x0.75-1.17 |
| 0.05 s, 1 m/s | v4 | 85.6-100.0% | 91.7-100.0% | +0.0 to +6.1 | x0.81-1.02 | x0.67-0.93 | x1.09-1.52 |
| 0.05 s, 1 m/s | Q+ | 91.1-100.0% | 91.7-100.0% | +0.0 to +0.6 | x0.87-1.00 | x0.96-1.02 | x0.98-1.05 |
| 0.05 s, 3 m/s | QLFR | 42.4-75.8% | 90.6-99.9% | +24.0 to +48.2 | x1.14-2.47 | x0.86-1.31 | x0.77-1.15 |
| 0.05 s, 3 m/s | v4 | 78.3-99.9% | 90.6-99.9% | -0.0 to +12.3 | x0.91-1.01 | x0.74-0.99 | x1.02-1.37 |
| 0.05 s, 3 m/s | Q+ | 90.5-99.9% | 90.6-99.9% | -0.2 to +0.5 | x0.90-1.00 | x0.95-1.01 | x0.98-1.06 |
| 0.05 s, 5 m/s | QLFR | 41.6-75.2% | 88.1-99.6% | +24.4 to +46.4 | x1.53-2.73 | x0.89-1.29 | x0.77-1.11 |
| 0.05 s, 5 m/s | v4 | 65.3-99.6% | 88.1-99.6% | -0.1 to +22.7 | x0.98-1.08 | x0.79-1.06 | x0.96-1.28 |
| 0.05 s, 5 m/s | Q+ | 87.8-99.7% | 88.1-99.6% | -0.2 to +0.5 | x1.01-1.10 | x0.97-1.01 | x0.98-1.03 |
| 0.1 s, 3 m/s | QLFR | 51.8-83.4% | 90.6-100.0% | +16.5 to +38.8 | x0.96-2.21 | x0.71-1.16 | x0.86-1.41 |
| 0.1 s, 3 m/s | v4 | 78.9-99.9% | 90.6-100.0% | -0.1 to +11.7 | x0.99-1.05 | x0.76-1.02 | x0.99-1.34 |
| 0.1 s, 3 m/s | Q+ | 89.9-99.9% | 90.6-100.0% | +0.0 to +0.7 | x0.93-1.01 | x0.94-1.03 | x0.96-1.06 |

- v6 against QLFR, all node counts, 45 settings: +34.8 points, higher beyond the interval in 45, lower in 0; delay x1.65, energy x0.98, lifetime x1.05.
- v6 against QLFR, 200-500 nodes, 35 settings: +31.5 points, higher beyond the interval in 35, lower in 0; delay x1.46, energy x0.91, lifetime x1.11.
- v6 against QLFR, 100 and 150 nodes, 10 settings: +46.4 points, higher beyond the interval in 10, lower in 0; delay x2.32, energy x1.23, lifetime x0.83.
- v6 against v4, all node counts, 45 settings: +2.3 points, higher beyond the interval in 25, lower in 0; delay x0.96, energy x0.80, lifetime x1.27.
- v6 against v4, 200-500 nodes, 35 settings: +0.5 points, higher beyond the interval in 15, lower in 0; delay x0.95, energy x0.76, lifetime x1.32.
- v6 against v4, 100 and 150 nodes, 10 settings: +8.8 points, higher beyond the interval in 10, lower in 0; delay x0.99, energy x0.94, lifetime x1.08.
- v6 against Q+, all node counts, 45 settings: +0.1 points, higher beyond the interval in 1, lower in 0; delay x0.98, energy x0.98, lifetime x1.01.
- v6 against Q+, 200-500 nodes, 35 settings: +0.1 points, higher beyond the interval in 0, lower in 0; delay x0.97, energy x0.97, lifetime x1.02.
- v6 against Q+, 100 and 150 nodes, 10 settings: +0.3 points, higher beyond the interval in 1, lower in 0; delay x0.99, energy x1.01, lifetime x0.98.
<!-- end -->

- **Against QLFR:** higher in all 45 settings, by 34.8 points on average. The price is delay (1.65 times on average, up to 3.29 times at k = 0.01 s) and, with 100 and 150 nodes, energy (1.23 times)
  and lifetime (0.83 times). With 200 to 500 nodes v6 uses 9% less energy on average, but not in every setting: 28 of 35.
- **Against Q+:** 0.1 points on average, higher in 1 of 45 settings. QLFR's own learning does as well as ours here.

### 7.5 All 45 settings, rare collisions

<!-- table:rare45 -->
| k, speed | Compared with | Its delivery | v6's delivery | Points | Delay | Energy | Lifetime |
|---|---|---|---|---|---|---|---|
| 0.01 s, 3 m/s | QLFR | 92.1-95.1% | 94.9-100.0% | +2.7 to +5.2 | x1.09-1.20 | x0.46-0.73 | x1.39-2.24 |
| 0.01 s, 3 m/s | v4 | 90.0-100.0% | 94.9-100.0% | -0.1 to +4.9 | x1.01-1.08 | x0.80-1.11 | x0.91-1.27 |
| 0.01 s, 3 m/s | Q+ | 94.5-100.0% | 94.9-100.0% | -0.1 to +0.4 | x0.99-1.01 | x0.86-1.04 | x0.96-1.17 |
| 0.05 s, 1 m/s | QLFR | 91.1-95.2% | 95.4-100.0% | +4.2 to +5.0 | x1.06-1.15 | x0.53-0.71 | x1.46-1.94 |
| 0.05 s, 1 m/s | v4 | 92.5-100.0% | 95.4-100.0% | +0.0 to +2.9 | x0.99-1.02 | x1.00-1.15 | x0.89-1.02 |
| 0.05 s, 1 m/s | Q+ | 93.9-100.0% | 95.4-100.0% | -0.0 to +1.5 | x0.92-0.96 | x0.93-1.05 | x0.96-1.08 |
| 0.05 s, 3 m/s | QLFR | 91.7-95.1% | 93.6-100.0% | +1.9 to +5.2 | x1.34-1.43 | x0.47-0.63 | x1.63-2.19 |
| 0.05 s, 3 m/s | v4 | 87.0-100.0% | 93.6-100.0% | -0.0 to +6.5 | x1.03-1.20 | x0.98-1.16 | x0.87-1.02 |
| 0.05 s, 3 m/s | Q+ | 92.9-100.0% | 93.6-100.0% | -0.1 to +0.7 | x0.99-1.08 | x0.90-1.03 | x0.97-1.11 |
| 0.05 s, 5 m/s | QLFR | 91.8-95.0% | 91.3-99.6% | -0.4 to +5.0 | x1.71-2.06 | x0.46-0.59 | x1.72-2.28 |
| 0.05 s, 5 m/s | v4 | 77.2-99.9% | 91.3-99.6% | -0.4 to +14.2 | x1.03-1.49 | x0.94-1.17 | x0.86-1.07 |
| 0.05 s, 5 m/s | Q+ | 91.0-99.9% | 91.3-99.6% | -0.3 to +0.4 | x1.01-1.43 | x0.90-1.03 | x0.97-1.11 |
| 0.1 s, 3 m/s | QLFR | 90.8-95.1% | 92.7-100.0% | +1.8 to +5.2 | x1.58-1.68 | x0.46-0.59 | x1.74-2.22 |
| 0.1 s, 3 m/s | v4 | 85.6-100.0% | 92.7-100.0% | -0.1 to +7.0 | x1.01-1.19 | x1.01-1.13 | x0.88-1.00 |
| 0.1 s, 3 m/s | Q+ | 91.9-99.9% | 92.7-100.0% | +0.0 to +0.7 | x0.98-1.12 | x0.93-1.01 | x0.98-1.08 |

- v6 against QLFR, all node counts, 45 settings: +4.4 points, higher beyond the interval in 44, lower in 0; delay x1.41, energy x0.52, lifetime x2.01.
- v6 against QLFR, 200-500 nodes, 35 settings: +4.9 points, higher beyond the interval in 35, lower in 0; delay x1.41, energy x0.50, lifetime x2.09.
- v6 against QLFR, 100 and 150 nodes, 10 settings: +2.9 points, higher beyond the interval in 9, lower in 0; delay x1.39, energy x0.60, lifetime x1.72.
- v6 against v4, all node counts, 45 settings: +1.0 points, higher beyond the interval in 12, lower in 1; delay x1.11, energy x1.00, lifetime x1.02.
- v6 against v4, 200-500 nodes, 35 settings: +0.0 points, higher beyond the interval in 2, lower in 1; delay x1.14, energy x0.97, lifetime x1.05.
- v6 against v4, 100 and 150 nodes, 10 settings: +4.4 points, higher beyond the interval in 10, lower in 0; delay x1.03, energy x1.10, lifetime x0.92.
- v6 against Q+, all node counts, 45 settings: +0.1 points, higher beyond the interval in 6, lower in 0; delay x1.06, energy x0.94, lifetime x1.07.
- v6 against Q+, 200-500 nodes, 35 settings: +0.0 points, higher beyond the interval in 1, lower in 0; delay x1.08, energy x0.92, lifetime x1.09.
- v6 against Q+, 100 and 150 nodes, 10 settings: +0.5 points, higher beyond the interval in 5, lower in 0; delay x1.00, energy x1.00, lifetime x1.00.
<!-- end -->

- **Against QLFR:** +4.4 points on average, higher in 44 settings and lower in none, for 1.41 times the delay and half the energy. In the one other setting (100 nodes, 5 m/s) v6 is 0.4 points
  lower, within the interval.
- **Against v4:** the same delivery with 200 to 500 nodes, 4.4 points more with 100 and 150. Energy is the same on average (1.00 times), 14% more delay with 200 to 500 nodes.
- **Against Q+:** 0.1 points on average, higher in 6 of 45.

### 7.6 How loud must the buoys be?

v6 with k = 0.05 s, 3 m/s, seeds 510-519.

<!-- table:level -->
| Nodes | Notices of the buoys | Delivery | Delay | Energy | Delay against QLFR | Energy | Lifetime |
|---|---|---|---|---|---|---|---|
| 100 | 123 dB, heard up to 150 m (like the sensors) | 88.4% | 3.02 s | 6.2 kJ | x2.94 | x1.93 | x0.51 |
| 100 | 126 dB, heard up to 150 m (old level) | 88.7% | 2.97 s | 6.3 kJ | x2.89 | x1.95 | x0.51 |
| 100 | 123 dB, no range cut | 90.0% | 2.73 s | 4.8 kJ | x2.66 | x1.51 | x0.66 |
| 100 | 129 dB, no range cut | 89.9% | 2.58 s | 4.5 kJ | x2.51 | x1.39 | x0.72 |
| 100 | 135 dB, no range cut (now) | 90.0% | 2.65 s | 4.3 kJ | x2.57 | x1.34 | x0.75 |
| 300 | 123 dB, heard up to 150 m (like the sensors) | 99.6% | 2.27 s | 23.6 kJ | x1.68 | x1.33 | x0.74 |
| 300 | 126 dB, heard up to 150 m (old level) | 99.6% | 2.29 s | 23.8 kJ | x1.70 | x1.34 | x0.74 |
| 300 | 123 dB, no range cut | 99.8% | 1.98 s | 17.9 kJ | x1.47 | x1.01 | x0.98 |
| 300 | 129 dB, no range cut | 99.7% | 1.88 s | 16.3 kJ | x1.39 | x0.92 | x1.08 |
| 300 | 135 dB, no range cut (now) | 99.8% | 1.83 s | 15.6 kJ | x1.35 | x0.88 | x1.14 |
| 500 | 123 dB, heard up to 150 m (like the sensors) | 100.0% | 2.11 s | 42.1 kJ | x1.42 | x1.29 | x0.75 |
| 500 | 126 dB, heard up to 150 m (old level) | 100.0% | 2.12 s | 42.2 kJ | x1.43 | x1.30 | x0.75 |
| 500 | 123 dB, no range cut | 99.9% | 1.86 s | 32.5 kJ | x1.25 | x1.00 | x0.98 |
| 500 | 129 dB, no range cut | 99.8% | 1.74 s | 29.7 kJ | x1.17 | x0.91 | x1.07 |
| 500 | 135 dB, no range cut (now) | 99.9% | 1.69 s | 28.6 kJ | x1.14 | x0.88 | x1.12 |
<!-- end -->

- **The gain in delivery does not depend on loud buoys:** with buoys exactly like the sensors v6 still delivers 88.4%, 99.6% and 100.0% (QLFR: 40.5%, 71.4% and 75.8% on these seeds).
- **The energy saving does.** With such buoys v6 uses 1.29 to 1.93 times QLFR's energy, and its first node dies earlier at every size tested.
- **How far a notice is heard matters more than its level:** at the same 123 dB, a notice that is not cut off at 150 m brings the energy to 1.51, 1.01 and 1.00 times QLFR's; 12 dB more to 1.34, 0.88 and 0.88.

### 7.7 Delay on the same packets

Delay over the packets that both protocols delivered in the same run, so that the difficult packets, which only one of them delivers, do not count.

<!-- table:same -->
| Nodes | Compared with | Common packets | Its delay | v6 | Difference |
|---|---|---|---|---|---|
| 100 | v4 | 182 | 2.53 s | 2.51 s | -0.02 +- 0.10 s |
| 100 | Q+ | 213 | 2.54 s | 2.61 s | +0.06 +- 0.08 s |
| 100 | QLFR | 98 | 1.03 s | 2.39 s | +1.36 +- 0.17 s |
| 300 | v4 | 249 | 1.92 s | 1.82 s | -0.09 +- 0.04 s |
| 300 | Q+ | 249 | 1.87 s | 1.83 s | -0.05 +- 0.05 s |
| 300 | QLFR | 178 | 1.35 s | 1.73 s | +0.39 +- 0.08 s |
| 500 | v4 | 250 | 1.79 s | 1.69 s | -0.10 +- 0.06 s |
| 500 | Q+ | 250 | 1.84 s | 1.69 s | -0.15 +- 0.10 s |
| 500 | QLFR | 189 | 1.48 s | 1.61 s | +0.12 +- 0.04 s |
<!-- end -->

Against QLFR most of the longer delay remains (+0.12 to +1.36 s), so it is a real cost and not only an effect of delivering more. v6 is no slower than v4 or Q+.

### 7.8 Without Q-learning

<!-- table:noq -->
| k = 0.05 s, 3 m/s | v6 against v6 without Q-learning, points | Higher / lower beyond the interval | Delay | Energy | Lifetime |
|---|---|---|---|---|---|
| normal packets | +0.4 (+0.1 to +1.3) | 0 / 0 of 9 | x1.01 | x1.04 | x0.96 |
| rare collisions | +1.8 (+0.6 to +2.8) | 4 / 0 of 9 | x0.96 | x1.10 | x0.91 |
<!-- end -->

With five buoys the Q-learning adds little here, as in our own setting (docs/39, section 13).

### 7.9 Second simulator

<!-- table:sim2 -->
| Nodes | QLFR | v4 | Q+ | v6 | v6 against QLFR, points | Delay | Energy | Lifetime |
|---|---|---|---|---|---|---|---|---|
| 100 | 49.2%, 0.97 s | 81.2%, 2.12 s | 91.1%, 2.14 s | 88.5%, 2.15 s | +39.2 +- 5.3 | x2.20 | x1.14 | x0.87 |
| 200 | 69.5%, 1.21 s | 97.8%, 1.84 s | 98.8%, 1.93 s | 99.4%, 1.81 s | +29.9 +- 3.0 | x1.49 | x0.88 | x1.13 |
| 300 | 77.4%, 1.31 s | 99.5%, 1.62 s | 100.0%, 1.65 s | 99.9%, 1.57 s | +22.5 +- 1.7 | x1.20 | x0.79 | x1.23 |
| 400 | 78.8%, 1.39 s | 99.8%, 1.57 s | 100.0%, 1.57 s | 99.9%, 1.51 s | +21.1 +- 1.7 | x1.09 | x0.78 | x1.27 |
| 500 | 79.0%, 1.41 s | 99.8%, 1.62 s | 99.7%, 1.68 s | 99.8%, 1.52 s | +20.9 +- 3.3 | x1.07 | x0.81 | x1.22 |
<!-- end -->

The second simulator agrees on every point: a gain of 21 to 39 points, a longer delay, less energy with 200 to 500 nodes and more with 100.

### 7.10 QLFR with plain retries (section 5)

<!-- table:retries -->
| Setting | QLFR | QLFR + 3 retries | v6 | v6 against QLFR + 3 retries, points | Delay | Energy | Lifetime |
|---|---|---|---|---|---|---|---|
| Normal packets, 100 nodes | 42.4%, 1.02 s, 3.3 kJ | 81.1%, 2.76 s, 6.9 kJ | 90.6%, 2.52 s, 4.3 kJ | +9.5 +- 1.0 | x0.91 | x0.62 | x1.63 |
| Normal packets, 150 nodes | 56.4%, 1.14 s, 6.4 kJ | 91.5%, 2.88 s, 12.9 kJ | 97.4%, 2.19 s, 7.0 kJ | +5.9 +- 0.8 | x0.76 | x0.54 | x1.88 |
| Normal packets, 200 nodes | 67.8%, 1.22 s, 10.2 kJ | 94.2%, 2.83 s, 17.8 kJ | 99.1%, 1.92 s, 9.5 kJ | +5.0 +- 0.7 | x0.68 | x0.54 | x1.89 |
| Normal packets, 250 nodes | 68.2%, 1.30 s, 13.9 kJ | 94.9%, 2.93 s, 23.1 kJ | 99.8%, 1.85 s, 12.5 kJ | +4.9 +- 0.3 | x0.63 | x0.54 | x1.88 |
| Normal packets, 300 nodes | 71.4%, 1.35 s, 17.8 kJ | 95.2%, 3.00 s, 28.0 kJ | 99.8%, 1.83 s, 15.6 kJ | +4.7 +- 0.4 | x0.61 | x0.56 | x1.80 |
| Normal packets, 350 nodes | 71.5%, 1.38 s, 21.6 kJ | 95.3%, 3.15 s, 34.7 kJ | 99.8%, 1.79 s, 18.6 kJ | +4.6 +- 0.3 | x0.57 | x0.54 | x1.87 |
| Normal packets, 400 nodes | 70.0%, 1.42 s, 25.4 kJ | 95.0%, 3.34 s, 40.3 kJ | 99.8%, 1.77 s, 22.1 kJ | +4.8 +- 0.4 | x0.53 | x0.55 | x1.82 |
| Normal packets, 450 nodes | 71.5%, 1.45 s, 29.2 kJ | 94.7%, 3.33 s, 45.8 kJ | 99.9%, 1.74 s, 25.4 kJ | +5.2 +- 0.4 | x0.52 | x0.56 | x1.80 |
| Normal packets, 500 nodes | 75.8%, 1.48 s, 32.6 kJ | 94.9%, 3.16 s, 47.0 kJ | 99.9%, 1.69 s, 28.6 kJ | +5.0 +- 0.5 | x0.53 | x0.61 | x1.65 |
| Rare collisions, 100 nodes | 91.7%, 0.54 s, 0.08 kJ | 92.7%, 0.58 s, 0.09 kJ | 93.6%, 0.78 s, 0.05 kJ | +0.9 +- 0.6 | x1.33 | x0.59 | x1.73 |
| Rare collisions, 150 nodes | 94.8%, 0.52 s, 0.16 kJ | 94.9%, 0.63 s, 0.14 kJ | 98.4%, 0.71 s, 0.08 kJ | +3.5 +- 0.4 | x1.12 | x0.58 | x1.74 |
| Rare collisions, 200 nodes | 95.0%, 0.50 s, 0.23 kJ | 95.1%, 0.66 s, 0.18 kJ | 99.7%, 0.66 s, 0.11 kJ | +4.6 +- 0.5 | x1.01 | x0.64 | x1.56 |
| Rare collisions, 250 nodes | 94.7%, 0.50 s, 0.30 kJ | 95.4%, 0.74 s, 0.22 kJ | 99.9%, 0.67 s, 0.15 kJ | +4.5 +- 0.7 | x0.90 | x0.68 | x1.42 |
| Rare collisions, 300 nodes | 95.1%, 0.49 s, 0.37 kJ | 95.3%, 0.70 s, 0.30 kJ | 100.0%, 0.67 s, 0.18 kJ | +4.7 +- 0.4 | x0.95 | x0.61 | x1.61 |
| Rare collisions, 350 nodes | 94.9%, 0.49 s, 0.47 kJ | 95.2%, 0.67 s, 0.39 kJ | 100.0%, 0.66 s, 0.22 kJ | +4.8 +- 0.2 | x0.98 | x0.57 | x1.74 |
| Rare collisions, 400 nodes | 95.0%, 0.50 s, 0.58 kJ | 95.3%, 0.67 s, 0.50 kJ | 100.0%, 0.69 s, 0.27 kJ | +4.7 +- 0.2 | x1.03 | x0.54 | x1.85 |
| Rare collisions, 450 nodes | 95.1%, 0.49 s, 0.65 kJ | 95.4%, 0.68 s, 0.57 kJ | 99.9%, 0.68 s, 0.32 kJ | +4.6 +- 0.5 | x0.99 | x0.56 | x1.76 |
| Rare collisions, 500 nodes | 95.1%, 0.48 s, 0.78 kJ | 95.8%, 0.74 s, 0.63 kJ | 99.9%, 0.68 s, 0.37 kJ | +4.1 +- 0.4 | x0.92 | x0.58 | x1.72 |
<!-- end -->

**Most of the extra delivery comes from retrying at all.** With normal packets, three plain retries lift QLFR from 42-76% to 81-95%. They cost 1.4 to 2.1 times QLFR's energy and more than twice its delay. v6 delivers
4.6 to 9.5 points more than QLFR with retries, at 0.54 to 0.62 times its energy and 0.52 to 0.91 times its delay. So the notices and open retries make retries cheap and fast and recover most of what is left; they do not
account for the whole gain over QLFR. With rare collisions retries change little, because QLFR already delivers what it aims at.

### 7.11 QLFR with the target 99% (section 5b)

<!-- table:target -->
| Normal packets: QLFR + 3 retries, nodes | target 95% (the paper's) | target 99% | v6 | v6 against target 99%, points | Delay | Energy | Lifetime |
|---|---|---|---|---|---|---|---|
| 100 | 81.1%, 2.76 s, 6.85 kJ | 81.1%, 2.76 s, 6.85 kJ | 90.6%, 2.52 s, 4.27 kJ | +9.5 +- 1.0 | x0.91 | x0.62 | x1.63 |
| 150 | 91.5%, 2.88 s, 12.93 kJ | 91.6%, 2.90 s, 13.11 kJ | 97.4%, 2.19 s, 6.97 kJ | +5.8 +- 0.8 | x0.76 | x0.53 | x1.90 |
| 200 | 94.2%, 2.83 s, 17.76 kJ | 96.0%, 2.98 s, 19.64 kJ | 99.1%, 1.92 s, 9.53 kJ | +3.1 +- 0.9 | x0.64 | x0.49 | x2.10 |
| 250 | 94.9%, 2.93 s, 23.14 kJ | 96.8%, 3.06 s, 26.03 kJ | 99.8%, 1.85 s, 12.50 kJ | +3.0 +- 0.6 | x0.60 | x0.48 | x2.13 |
| 300 | 95.2%, 3.00 s, 28.00 kJ | 97.8%, 3.28 s, 32.16 kJ | 99.8%, 1.83 s, 15.57 kJ | +2.1 +- 0.9 | x0.56 | x0.48 | x2.10 |
| 350 | 95.3%, 3.15 s, 34.68 kJ | 97.2%, 3.36 s, 38.03 kJ | 99.8%, 1.79 s, 18.63 kJ | +2.6 +- 0.6 | x0.53 | x0.49 | x2.07 |
| 400 | 95.0%, 3.34 s, 40.32 kJ | 97.2%, 3.66 s, 44.14 kJ | 99.8%, 1.77 s, 22.10 kJ | +2.6 +- 1.1 | x0.48 | x0.50 | x1.99 |
| 450 | 94.7%, 3.33 s, 45.79 kJ | 96.8%, 3.75 s, 49.52 kJ | 99.9%, 1.74 s, 25.43 kJ | +3.1 +- 0.9 | x0.46 | x0.51 | x1.95 |
| 500 | 94.9%, 3.16 s, 47.03 kJ | 97.8%, 3.68 s, 53.98 kJ | 99.9%, 1.69 s, 28.57 kJ | +2.1 +- 0.8 | x0.46 | x0.53 | x1.90 |

| Rare collisions: QLFR without retries, nodes | target 95% (the paper's) | target 99% | v6 | v6 against target 99%, points | Delay | Energy | Lifetime |
|---|---|---|---|---|---|---|---|
| 100 | 91.7%, 0.54 s, 0.08 kJ | 92.2%, 0.54 s, 0.08 kJ | 93.6%, 0.78 s, 0.05 kJ | +1.4 +- 0.6 | x1.43 | x0.61 | x1.68 |
| 150 | 94.8%, 0.52 s, 0.16 kJ | 97.1%, 0.52 s, 0.19 kJ | 98.4%, 0.71 s, 0.08 kJ | +1.3 +- 0.4 | x1.36 | x0.45 | x2.30 |
| 200 | 95.0%, 0.50 s, 0.23 kJ | 98.1%, 0.50 s, 0.29 kJ | 99.7%, 0.66 s, 0.11 kJ | +1.6 +- 0.3 | x1.33 | x0.39 | x2.74 |
| 250 | 94.7%, 0.50 s, 0.30 kJ | 98.4%, 0.50 s, 0.39 kJ | 99.9%, 0.67 s, 0.15 kJ | +1.5 +- 0.3 | x1.35 | x0.38 | x2.83 |
| 300 | 95.1%, 0.49 s, 0.37 kJ | 98.4%, 0.49 s, 0.47 kJ | 100.0%, 0.67 s, 0.18 kJ | +1.6 +- 0.3 | x1.35 | x0.39 | x2.71 |
| 350 | 94.9%, 0.49 s, 0.47 kJ | 98.4%, 0.49 s, 0.58 kJ | 100.0%, 0.66 s, 0.22 kJ | +1.5 +- 0.3 | x1.34 | x0.38 | x2.74 |
| 400 | 95.0%, 0.50 s, 0.58 kJ | 98.2%, 0.50 s, 0.69 kJ | 100.0%, 0.69 s, 0.27 kJ | +1.8 +- 0.3 | x1.39 | x0.39 | x2.67 |
| 450 | 95.1%, 0.49 s, 0.65 kJ | 98.5%, 0.50 s, 0.82 kJ | 99.9%, 0.68 s, 0.32 kJ | +1.4 +- 0.2 | x1.36 | x0.39 | x2.71 |
| 500 | 95.1%, 0.48 s, 0.78 kJ | 98.5%, 0.48 s, 0.93 kJ | 99.9%, 0.68 s, 0.37 kJ | +1.4 +- 0.2 | x1.40 | x0.40 | x2.64 |

| Rare collisions: QLFR + 3 retries, nodes | target 95% (the paper's) | target 99% | v6 | v6 against target 99%, points | Delay | Energy | Lifetime |
|---|---|---|---|---|---|---|---|
| 100 | 92.7%, 0.58 s, 0.09 kJ | 93.9%, 0.57 s, 0.09 kJ | 93.6%, 0.78 s, 0.05 kJ | -0.4 +- 0.5 | x1.36 | x0.55 | x1.88 |
| 150 | 94.9%, 0.63 s, 0.14 kJ | 97.7%, 0.54 s, 0.19 kJ | 98.4%, 0.71 s, 0.08 kJ | +0.7 +- 0.3 | x1.30 | x0.43 | x2.39 |
| 200 | 95.1%, 0.66 s, 0.18 kJ | 98.7%, 0.54 s, 0.28 kJ | 99.7%, 0.66 s, 0.11 kJ | +1.0 +- 0.3 | x1.23 | x0.40 | x2.62 |
| 250 | 95.4%, 0.74 s, 0.22 kJ | 98.8%, 0.54 s, 0.37 kJ | 99.9%, 0.67 s, 0.15 kJ | +1.1 +- 0.2 | x1.24 | x0.40 | x2.67 |
| 300 | 95.3%, 0.70 s, 0.30 kJ | 98.8%, 0.54 s, 0.46 kJ | 100.0%, 0.67 s, 0.18 kJ | +1.2 +- 0.3 | x1.24 | x0.40 | x2.62 |
| 350 | 95.2%, 0.67 s, 0.39 kJ | 98.8%, 0.52 s, 0.60 kJ | 100.0%, 0.66 s, 0.22 kJ | +1.2 +- 0.1 | x1.27 | x0.37 | x2.81 |
| 400 | 95.3%, 0.67 s, 0.50 kJ | 98.5%, 0.55 s, 0.69 kJ | 100.0%, 0.69 s, 0.27 kJ | +1.5 +- 0.3 | x1.25 | x0.39 | x2.64 |
| 450 | 95.4%, 0.68 s, 0.57 kJ | 98.8%, 0.56 s, 0.77 kJ | 99.9%, 0.68 s, 0.32 kJ | +1.1 +- 0.2 | x1.21 | x0.41 | x2.52 |
| 500 | 95.8%, 0.74 s, 0.63 kJ | 98.8%, 0.54 s, 0.89 kJ | 99.9%, 0.68 s, 0.37 kJ | +1.1 +- 0.2 | x1.25 | x0.41 | x2.54 |
<!-- end -->

**The target explains a part, not all.** With normal packets and three retries, the 99% target lifts QLFR by up to 2.9 points, for up to 15% more energy. v6 still delivers 2.1 to 9.5 points more, at 0.48 to 0.62 times the energy and
0.46 to 0.91 times the delay. With 100 nodes the target changes nothing, because delivery never gets near it. In the 32 main cases of our own setting v6 is higher in all 32, by 4.6 points on average (6.6 with the target 95%), at 0.49 times
the energy. With rare collisions and no retries the target matters most: QLFR rises from 92-95% to 92-98.5%, and v6 is 1.3 to 1.8 points higher, at 0.38 to 0.61 times the energy but 1.33 to 1.43 times the delay.

**The strongest QLFR.** Rare collisions, three retries and the 99% target together give 93.9-98.8%. With 100 nodes that equals v6 (v6 -0.4 +- 0.5 points); from 150 nodes on v6 is 0.7 to 1.5 points higher. v6 uses 0.37 to 0.55 times the energy
and takes 1.21 to 1.36 times as long. So where packets hardly collide, a well-tuned QLFR with retries comes within about 1 point of v6, and what v6 mainly saves is energy.

### 7.12 Buoys without a radio link between them (section 6)

100 runs, 0 failed. The check against stored runs first printed "15 identical, 3 different": the checking script did not tell the 1-buoy case from the 5-buoy case. Compared case by case, all 18 runs are identical.

| Case | Delivery, points against v6 | Energy | Delay |
|---|---|---|---|
| 100 nodes, 5 sources | -0.1 +- 0.4 | x1.03 | -0.03 s |
| 100 nodes, 10 sources | +0.1 +- 0.3 | x1.03 | +0.08 s |
| 300 nodes, 5 sources | -0.3 +- 0.4 | x1.03 | +0.03 s |
| 300 nodes, 5 sources, 1 buoy | 0 (nothing to share) | x1.00 | 0 |
| 300 nodes, 10 sources | -0.1 +- 0.3 | x1.03 | +0.01 s |
| 500 nodes, 20 sources | **-4.1 +- 2.0** | x1.04 | +1.73 s |

**Not what we expected in heavy traffic.** We expected hardly any change. That holds for the five cases with 5 or 10 sources, but with 500 nodes and 20 sources v6 loses 4.1 points and becomes 1.7 s slower without the link. The radio
link between the buoys is therefore a real assumption of v6 for busy networks, and is stated as one.

