# Sparse networks, routing holes and heavy failures (24 Nov 2026; reviewer item 6, and the stronger test planned in doc 20)

> **Linux rerun (13 Dec 2026).** The numbers below are from the first run, on macOS; that data is now in `ns3_port/results/macos/`. The paper uses the Linux rerun of the same scripts (`ns3_port/results/`). On Linux two results change. With a 200 m hole at 100 nodes, LAQR-E is 2.9 points below QLFR-SR (significant; LAQR-E+S is level). After half the sensors fail, LAQR-E is 4.2 points below QLFR-SR (3.5 with suppression, both significant); after 30% of the sensors or 3 sinks fail it stays level. Every protocol loses 11–52 points; LAQR-E stays 18–29 points ahead of QLFR and 24–50 ahead of QLAR. The hole costs 7–15 points at 60–100 nodes.

Raw data: `ns3_port/results/ns3_sparse.csv` (840 runs, `run_sparse.sh`). Tables: `ns3_port/results/ns3_summary_sparse.md` (`report_mobility_sparse.py`).

## Setup

- 5 sources, 3 m/s random walk, ALOHA, Rician K = 9, 50 rounds of 20 s, a 500 m cube, 150 m range.
- Six protocols, as in doc 22.
- **Density and holes** (seeds 0–9):
  - 60, 100 and 150 nodes, each without and with a hole.
  - The hole is a node-free sphere of radius 200 m at the centre (new option `--holeR`): 27% of the volume, and wider than the radio range.
  - No node is placed in it or can drift into it (checked on a trace). Sources sit on the floor below it, so many paths must go around.
- **Heavy failures** (100 nodes, seeds 0–19). At round 25, one of:
  - 30% of the non-source sensors fail;
  - 50% of them fail;
  - 3 of the 5 surface sinks fail (`--killSink` now takes a count).
- All new options are off by default; the 13 regression configurations are unchanged.

## Density and holes: delivery

| Nodes | Hole | QLFR | QLFR+R | QLFR-SR | QLAR | LAQR-E | LAQR-E + supp. |
|---|---|---|---|---|---|---|---|
| 60 | none | 0.251 | 0.427 | 0.456 | 0.113 | 0.467 | 0.469 |
| 60 | 200 m | 0.162 | 0.296 | 0.328 | 0.067 | 0.314 | 0.347 |
| 100 | none | 0.536 | 0.751 | 0.796 | 0.308 | 0.793 | 0.795 |
| 100 | 200 m | 0.440 | 0.640 | 0.720 | 0.222 | 0.688 | 0.700 |
| 150 | none | 0.719 | 0.880 | 0.893 | 0.424 | 0.908 | 0.920 |
| 150 | 200 m | 0.697 | 0.872 | 0.892 | 0.392 | 0.896 | 0.903 |

- **Against QLFR:** LAQR-E is +15 to +26 points in all six configurations, at 0.64–0.93× the energy per delivered packet.
- **Against QLFR-SR:**
  - At 150 nodes, LAQR-E is +1.5 without the hole (significant) and +0.4 with it. LAQR-E with suppression is +2.6 and +1.1.
  - At 60 and 100 nodes they are tied (−2.0 to +1.9, n.s.). There is one exception: plain LAQR-E is **3.2 ± 2.4 points lower** at 100 nodes with the hole.
  - Suppression closes that gap (−2.0, n.s.) and uses 0.93–0.96× the energy in every configuration.
- **The hole costs every protocol about the same:** 5–15 points at 60 and 100 nodes (8–15 for every protocol except QLAR, which has less to lose), 0–3 at 150. No protocol here has void recovery, so packets that reach the hole's edge with no shallower neighbour are dropped. LAQR-E does not solve voids, and the paper should not suggest it does. Void handling (e.g. a depth-adjustment or recovery mode) is future work.

## Heavy failures (100 nodes): delivery after the event (rounds 25–49) and loss against no event

| Event | QLFR | QLFR+R | QLFR-SR | QLAR | LAQR-E | LAQR-E + supp. |
|---|---|---|---|---|---|---|
| 30% of sensors | 0.369 (−20.0) | 0.573 (−18.5) | 0.598 (−23.2) | 0.194 (−15.3) | 0.593 (−23.6) | 0.607 (−22.0) |
| 50% of sensors | 0.156 (−41.3) | 0.318 (−44.1) | 0.352 (−47.8) | 0.090 (−25.8) | 0.331 (−49.8) | 0.347 (−48.0) |
| 3 of 5 sinks | 0.440 (−12.8) | 0.659 (−9.9) | 0.730 (−10.0) | 0.244 (−10.3) | 0.718 (−11.2) | 0.728 (−10.0) |

Losses are in points, paired by seed; every loss is significant.

After the event, LAQR-E minus each baseline (rounds 25–49, points):

| Event | vs QLFR | vs QLFR-SR | vs QLAR |
|---|---|---|---|
| 30% of sensors | +22.4* (supp.: +23.8*) | −0.4 (supp.: +1.0) | +39.9* (supp.: +41.3*) |
| 50% of sensors | +17.6* (supp.: +19.1*) | −2.0 (supp.: −0.5) | +24.1* (supp.: +25.7*) |
| 3 of 5 sinks | +27.7* (supp.: +28.7*) | −1.2 (supp.: −0.2) | +47.3* (supp.: +48.3*) |

\* 95% CI excludes 0.

## Reading

1. **The stress test now separates the protocols' resilience, and LAQR-E is as resilient as the best baseline, not more.**
   - After heavy failures it keeps its 18–29 point lead over QLFR (17.6 to 28.7) and its 24–48 point lead over QLAR.
   - It stays level with QLFR-SR (all differences n.s.).
   - The learned per-link records do not make LAQR-E slower to adapt. That was the worry in doc 20, since the records have to be relearned for new neighbours.
2. **Large failures cost about as much as the equivalent density drop.** After 50% of the sensors fail, about 52 live sensors remain, fewer than in the 60-node network (delivery 0.46–0.47 there). Delivery of 0.33–0.35 is roughly what that density allows. The network does not recover because the topology is gone, not because routing fails to adapt.
3. **Losing sinks hurts least** (−10 to −13 points), because a packet can reach any of the five surface sinks.
4. **The density pattern from doc 22 holds.** The per-hop list gain over QLFR-SR needs about 150 nodes or more in this volume. Below that, LAQR-E's estimator and retry match QLFR-SR, and suppression gives the same delivery for 6–7% less energy.
5. **The hole is a limitation shared by every protocol.** It belongs in the limitations section of the paper, not in the claimed results.

## For the paper

- One density figure: delivery against nodes, with and without the hole, for the six protocols.
- One failure table (the 30%, 50% and sinks rows above).
- Limitations section: no void recovery, and the per-hop gain depends on density.
