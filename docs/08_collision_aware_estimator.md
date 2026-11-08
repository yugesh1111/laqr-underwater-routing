# LAQR-CA: A Collision-Aware Link Estimator That Closes the ns-3 Delivery Gap

**Date:** 7 Nov 2026.
- **Code:** `ns3_port/scratch/laqr-sim/laqr-sim.cc` (`--ackMode=3`, `--retx`).
- **Evaluation:** `ns3_port/run_eval.sh` with `ns3_port/variants_ca.txt`; report `ns3_port/report_ca.py`.
- **Results:** `ns3_port/results/ns3_eval_ca.csv` (300 runs), `ns3_summary_ca.md`, `ns3_eval_ca.png`.

## 1. The problem

In ns-3 with a real MAC, LAQR delivered 23–45 points less than QLFR (`06_ns3_port.md`).

The diagnosis, on development seeds 101–103:
- LAQR with its lists **forced to QLFR's cap of 8** delivers as much as QLFR (0.844 vs 0.822 with spread-out sources; 0.771 vs 0.733 with simultaneous sources). So LAQR's Q-ranking is fine.
- The whole gap is **list sizing**. LAQR's estimate p̂ comes from beacons, which are spread over 6 s and almost never collide, so p̂ ≈ 0.9. The rule 1 − Π(1 − p̂) ≥ ρ then chooses about 2 candidates.
- Data packets meet correlated collisions that beacons never see.

## 2. The estimator (rank-attributed implicit acknowledgements)

LAQR uses holding-time forwarding: candidate n waits k·n seconds and forwards unless it first overhears a higher-ranked forward. That ordering makes the sender's observations informative. After broadcasting with list (c₀, …, c_{L−1}), the sender listens for k(L − 1) + W seconds, with W = 0.5 s, enough for two propagation delays plus the airtime.

- If the **first** candidate the sender hears forwarding is c_m:
  - **c₀ … c_{m−1} did not receive the packet.** Had any of them received it, it would have forwarded earlier, because nothing ranked above it was forwarding. These are failure samples.
  - **c_m received it.** Success sample.
  - **c_{m+1} … are censored.** They were suppressed, so their outcome is unknown and no sample is recorded.
- If **no** forward is heard: every listed candidate is a failure sample.
- **Sinks** never forward, so they are unobservable and are skipped.

Each sample y updates a per-link data-plane estimate p̂ᵈ_ij ← p̂ᵈ_ij + β_d (y − p̂ᵈ_ij), with β_d = 0.2. Each node also keeps an observed and a predicted success rate (EWMA of y, and of the beacon p̂ on the same samples).

**List sizing then uses:**
- p̂ᵈ_ij, once the link has at least 3 data samples;
- otherwise, the beacon estimate scaled by the node's observed/predicted ratio, p̂_ij · min(1, ō_i / π̄_i).

The rule 1 − Π(1 − p_eff) ≥ ρ is unchanged.

**Optional retransmission (R).** If no forward is heard and no sink was listed, the sender re-broadcasts once with a freshly built list. For fairness, the same option was also given to QLFR.

**Statistical properties:**
- If the sender always overhears forwards, the samples are unbiased for each candidate's data-time reception probability. Censoring removes exactly the cases where the outcome is not identifiable.
- If the sender misses a forward (a reverse-link loss or a collision at the sender), the estimate is biased **downward**: it measures reception × overhearing. That errs toward longer lists, the safe direction for a reliability target.

**Overhead:** none on the air. It reuses overheard data packets; memory is two numbers per neighbour and a short per-packet timer.

## 3. How the configurations were chosen (development seeds 101–103, 300 nodes)

| Variant | PDR spread out | PDR simultaneous | Energy (J) | Mean list length |
|---|---|---|---|---|
| QLFR | 0.822 | 0.733 | 2,671 / 2,464 | 5.4 |
| LAQR (beacon estimator) | 0.580 | 0.249 | 1,604 / 1,408 | 1.9 |
| LAQR, lists forced to 8 (diagnostic) | 0.844 | 0.771 | 2,842 / 2,544 | 5.5 |
| CA, ρ = 0.99 | 0.767 | 0.633 | 2,335 / 2,171 | 4.6 |
| CA, ρ = 0.999 | 0.813 | 0.682 | 2,595 / 2,350 | 5.2 |
| **CA, ρ = 0.9999** | **0.818** | **0.716** | 2,617 / 2,391 | 5.3 |
| QLFR + R | 0.882 | 0.873 | 3,003 / 3,401 | 4.8 / 5.4 |
| CA, ρ = 0.95, + R | 0.920 | 0.864 | 3,275 / 3,256 | 4.8 |
| CA, ρ = 0.99, + R | 0.927 | 0.884 | 3,496 / 3,450 | 5.2 |

**Frozen before the evaluation seeds were run:**
- **LAQR-CA** = CA with ρ = 0.9999: the variant closest to QLFR's delivery without retransmission.
- **LAQR-CA+R** = CA with ρ = 0.95 and 1 retry: the high-reliability point, compared against QLFR + R.

## 4. Evaluation (seeds 0–9, 100–500 nodes, ALOHA, 50 rounds of 20 s)

| Comparison (paired) | Traffic | ΔPDR | ΔDelay (s) | Lifetime ratio | Energy ratio |
|---|---|---|---|---|---|
| LAQR-CA vs LAQR (beacon) | spread out | **+0.221 ± 0.013** | +1.15 | 0.55 | 1.61 |
| LAQR-CA vs LAQR (beacon) | simultaneous | **+0.454 ± 0.008** | +1.36 | 0.53 | 1.70 |
| LAQR-CA vs QLFR | spread out | −0.007 ± 0.009 (n.s.) | −0.02 | 1.00 | 0.99 |
| LAQR-CA vs QLFR | simultaneous | +0.000 ± 0.009 (n.s.) | −0.00 | 1.01 | 0.99 |
| LAQR-CA+R vs QLFR + R | spread out | **+0.025 ± 0.007** | +0.09 | 0.94 | 1.04 |
| LAQR-CA+R vs QLFR + R | simultaneous | +0.004 ± 0.007 (n.s.) | +0.01 | 1.01 | 0.99 |

Absolute PDR:

| Variant | Spread out | Simultaneous |
|---|---|---|
| QLFR | 0.800 | 0.703 |
| QLFR + R | 0.870 | 0.838 |
| LAQR | 0.572 | 0.250 |
| LAQR-CA | 0.793 | 0.703 |
| LAQR-CA+R | **0.895** | **0.842** |

Per-density tables are in `ns3_summary_ca.md`.

## 4b. Same evaluation under the carrier-sense MAC (`UanMacCw`)

The design is unchanged: seeds 0–9, 100–500 nodes, the same frozen configurations, and `--mac=cw --maxAttempts=400`. Results are in `ns3_port/results/ns3_eval_ca_cw.csv` and `ns3_summary_ca_cw.md`.

| Comparison (paired) | Traffic | ΔPDR | ΔDelay (s) | Lifetime ratio | Energy ratio |
|---|---|---|---|---|---|
| LAQR-CA vs LAQR (beacon) | spread out | **+0.231 ± 0.012** | +1.53 | 0.51 | 1.73 |
| LAQR-CA vs LAQR (beacon) | simultaneous | **+0.438 ± 0.010** | +1.67 | 0.49 | 1.81 |
| LAQR-CA vs QLFR | spread out | −0.001 ± 0.006 (n.s.) | +0.01 | 1.00 | 1.00 |
| LAQR-CA vs QLFR | simultaneous | +0.000 ± 0.008 (n.s.) | −0.02 | 1.01 | 0.99 |
| LAQR-CA+R vs QLFR + R | spread out | **+0.032 ± 0.004** | +0.42 | 0.88 | 1.13 |
| LAQR-CA+R vs QLFR + R | simultaneous | **+0.022 ± 0.008** | +0.10 | 0.95 | 1.04 |

Absolute PDR under UanMacCw:

| Variant | Spread out | Simultaneous |
|---|---|---|
| QLFR | 0.821 | 0.747 |
| QLFR + R | 0.878 | 0.851 |
| LAQR | 0.589 | 0.310 |
| LAQR-CA | 0.820 | 0.745 |
| LAQR-CA+R | **0.911** | **0.873** |

The conclusions hold under both MACs: the estimator closes the gap, and LAQR-CA matches QLFR. Under carrier sensing, LAQR-CA+R beats QLFR + R significantly in **both** traffic patterns (+3.2 and +2.2 points), at 4–13% more energy.

## 5. What this does and does not show

- **The delivery gap is closed.** The new estimator lifts LAQR by 22–45 points. It now equals QLFR on delivery, delay, energy and lifetime, with no significant difference.
- **It does not beat QLFR in this collision-bound setting.** Both protocols end up near the same delivery–energy curve. The significant wins are for LAQR-CA+R over QLFR + R: +2.5 points under ALOHA with spread-out traffic, and +3.2 / +2.2 points under UanMacCw in both traffic patterns, at 4–13% more energy.
- **What LAQR-CA adds over QLFR** is *how* the list size is set:
  - It is per hop and local, driven by measured data-plane reliability and a tunable target ρ.
  - It needs no end-to-end PDR feedback. QLFR's P_th knob has no effect in ns-3, because its PDR never reaches the threshold; the list just sits at the cap.
  - The same mechanism carries over unchanged to fading-dominated channels. There, in the Python simulator, beacon-based LAQR already beat QLFR on delivery and lifetime together. LAQR-CA has not yet been run in the Python simulator, so that claim is still to be tested for the new estimator.
- **Still to do:**
  - LAQR-CA in the Python (fading) simulator.
  - More baselines (DBR, EEDBR, VBF) in ns-3.
  - A formal analysis of the censored estimator's bias.
