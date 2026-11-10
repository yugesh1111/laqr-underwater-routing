# Week 8: Classic baseline, mobility, offered load, and the estimator against ground truth

## Goal

Test LAQR-CA beyond the main comparison:
- against a classic protocol (DBR);
- across node speeds;
- across traffic loads;
- and measure its estimator directly against what really happened in ns-3.

## What we built and ran

All on evaluation seeds 0–9, ALOHA MAC, 50 rounds of 20 s. Tables are in [`ns3_port/results/ns3_summary_sweeps.md`](../../ns3_port/results/ns3_summary_sweeps.md); the figure is [`ns3_sweeps.png`](../../ns3_port/results/ns3_sweeps.png).

| Experiment | Script | Runs |
|---|---|---|
| **DBR** baseline (Yan, Shi, Cui 2008): beaconless; every shallower receiver holds for 2(R − Δdepth)/v | `run_sweeps.sh` (stage `dbr`) | 100 |
| **Mobility**: 1, 3, 5 m/s, 300 nodes | `run_sweeps.sh` (stage `speed`) | 150 |
| **Offered load**: 1, 2, 5, 10 sources, 300 nodes | `run_load_sweep.sh` | 120 |
| **Estimator ground truth**: ns-3 logs which candidates really decoded each copy | `run_sweeps.sh` (stage `truth`) | 100 |

## Results

**DBR** delivers far less (0.37 with spread-out traffic, 0.16 simultaneous) using a third of the energy. That is the classic flooding trade-off. LAQR-CA delivers +0.43 and +0.55 more.

**Mobility (300 nodes):**

| Speed | LAQR-CA vs QLFR | LAQR-CA+R vs QLFR + R |
|---|---|---|
| 1 m/s | −0.002 ± 0.014 (equal) | **+0.040 ± 0.010** |
| 3 m/s | −0.008 ± 0.019 (equal) | **+0.034 ± 0.015** |
| 5 m/s | −0.016 ± 0.019 (equal) | **+0.031 ± 0.024** |

The results are stable across speeds.

**Offered load (300 nodes). The honest finding of the week:**

| Sources | LAQR-CA vs QLFR: ΔPDR | Energy ratio | Transmissions ratio |
|---|---|---|---|
| 1 | +0.028 ± 0.034 | 1.18 | 4.41 |
| 2 | **+0.070 ± 0.011** | 1.21 | 1.99 |
| 5 | −0.008 ± 0.019 | 0.99 | 0.98 |
| 10 | +0.005 ± 0.014 | 1.01 | 1.02 |

- At **heavy load**, LAQR-CA and QLFR are equal.
- At **light load**, LAQR-CA delivers more (+7 points at 2 sources) but uses about 20% more energy. QLFR's list shrinks at light load, because its delivery clears the 0.90 threshold. LAQR-CA's estimator, being biased low (below), keeps lists long.

**We expected LAQR-CA to save energy at light load. It does not.** We report that as it is.

**Estimator vs ground truth (LAQR-CA, 2.6 million samples):**

| Traffic | Estimated | True | Bias | Missed forwards | Received, not forwarded | False success |
|---|---|---|---|---|---|---|
| Spread out, 100–500 nodes | 0.20–0.32 | 0.37–0.54 | **−0.17 to −0.22** | 0.17–0.23 | 0.05–0.07 | 0.06–0.07 |
| Simultaneous, 100–500 nodes | 0.18–0.27 | 0.35–0.49 | −0.17 to −0.22 | 0.16–0.23 | 0.05–0.06 | 0.05–0.06 |

- The estimator is **consistently conservative**. The main cause is **forwards that happened but that the sender did not hear** (a collision at the sender, or a reverse-link loss).
- True candidate reception is only 35–54%. That is why long lists are optimal under heavy collisions, and why LAQR-CA ties QLFR there.

## What this means for the paper

The bias is now measured and decomposed. The next contribution follows directly: **a bias-corrected estimator.** Model the probability that the sender overhears a forward, which can be learned from data the node already sees, and divide it out. If that works, lists shrink at light load and LAQR-CA should become *both* more reliable *and* cheaper than QLFR. That is the claim a strong journal needs. It is the first item for Review 5, and the ground-truth instrumentation needed to validate it is already in the simulator.

## Next

Week 9: visualisation, code quality, and the plan.
