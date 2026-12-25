# Is there a better design than v6? First tests

25 Dec 2026. Development seeds 101-103 only, 3 runs per case: these numbers show directions and are not results to report. All variants are v6 with single changes,
built as a separate program; with the changes switched off it gives the same output as v6 (4 of 4 runs).

## 1. How much room is left

Base paper's setting, 3 m/s, k = 0.05 s. "Best case" is a calculation, not a protocol: one copy per hop, the sender picks the forwarder, no collisions, every node knows
its best next hop, no beacons.

| Nodes | Data transmissions per packet, v6 | Best case | Energy per packet sent, DBR | QLFR | v6 | Best case |
|---|---|---|---|---|---|---|
| 100 | 42 | 6.5 | 8 J | 12 J | 24 J | 4 J |
| 300 | 55 | 5.6 | 31 J | 70 J | 91 J | 10 J |
| 500 | 62 | 5.2 | 50 J | 132 J | 170 J | 16 J |

So energy could fall a lot in principle. Delay could not: the best case takes 2.2-2.6 s, longer than QLFR (1.0-1.5 s), because a choice by the sender costs a round trip at every hop.

## 2. What was tried

| Idea | Result against v6 | Verdict |
|---|---|---|
| No beacons; any shallower node may take the packet | 98.9-100% delivered with 300-500 nodes and light traffic, but in the paper's setting 1.4-1.8 times the delay at 0.93-0.99 times the energy | no |
| Fewer beacons (every 4th round, or fewer in dense areas) | 8-16% less energy in the paper's setting with 300-500 nodes, 15-65% more delay | no |
| "Taken" message: the sender tells its other candidates that the packet was forwarded | about half the data transmissions, 19-34% less energy, but 6-17 points less delivery | no |
| "Taken" message that does not stop retries, with 3 to 7 retries | same delivery with 300 nodes, 0.97-1.17 times the energy, more delay | no |
| The source sends again if it knows of no delivery after 6 s | with 100 nodes 96-97% instead of 86% (with loud notices, 22% more delay than v6); with 20 sources 73-76% instead of 95% | only with a limit for heavy traffic |
| **Buoy notices heard in the whole volume** (12 dB louder than the sensors, as in our own setting, and not cut off at 150 m) | see below | **yes** |

## 3. Notices heard in the whole volume

| Setting | Delivery v6 -> new | Delay | Energy | Lifetime |
|---|---|---|---|---|
| 100 nodes | 86.0 -> 85.3% | 2.84 -> 2.35 s | x0.67 | x1.49 |
| 300 nodes | 100 -> 100% | 2.17 -> 1.78 s | x0.66 | x1.52 |
| 300 nodes, 5 m/s | 99.3 -> 99.6% | 2.73 -> 2.25 s | x0.67 | x1.54 |
| 500 nodes (with sending again) | 99.6 -> 100% | 2.29 -> 1.81 s | x0.69 | x1.46 |
| Rare collisions, 300 nodes | 99.9 -> 99.3% | 0.66 -> 0.65 s | x0.77 | x1.32 |
| Rare collisions, 500 nodes, 5 m/s | 99.7 -> 98.9% | 1.10 -> 1.12 s | x0.77 | x1.33 |

This is how the notice was designed (docs/29) and how it works in our own setting. In the base paper's settings its level had not been adjusted (docs/39, section 17), so this
corrects the set-up rather than adding a new part. It needs buoys with a stronger transmitter than the sensors, which must be said wherever the result is shown.

Against QLFR on the same seeds, with 300 and 500 nodes: 100% against 72.5-72.8% delivered, 11-14% less energy, 9-15% more lifetime, but still 1.2-1.4 times the delay.
With 100 nodes it uses 1.28 times QLFR's energy. DBR stays far below both in energy (it delivers 67% with 300 and 500 nodes).

## 4. What follows

- No variant won on every measure. More delivery costs retries, and retries cost time and energy.
- The next step is to repeat the tests of the base paper with the intended notice level, on new seeds (510 and above), for v4, v6 and QLFR with the recovery parts.
- Handshake designs where the sender picks among nodes that offer themselves exist since Focused Beam Routing (2008), so a design of that kind would not be new by itself. Whether loud buoy notices are new is still
  open until SurOpp (2016) and the 2021 COMST survey have been read in full (docs/29).
