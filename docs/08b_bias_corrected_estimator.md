# 08b. LAQR-CB: bias-corrected estimator, trade-off curves and loss correlation

This report follows [08](08_collision_aware_estimator.md). Every number here comes from these files:

- `ns3_port/results/ns3_summary_cb.md`, built by `report_cb.py`;
- `ns3_port/results/ns3_summary_frontier.md`, built by `report_frontier.py`.

## 1. Problem

LAQR-CA's rank-attributed estimate is 0.17–0.22 below the true reception rate (ns-3 ground truth, 2.6 M samples). Most of the gap is forwards that happened but that the sender did not overhear.

For the top-ranked candidate, E[y] = p·f·q, where:

- p is the probability the candidate receives the packet;
- f is the probability it forwards a packet it received;
- q is the probability the sender overhears that forward.

## 2. Fix: overhearing rate from beacon counters (`--ackMode=4`)

Each beacon from neighbour j carries j's transmission counter. Between two consecutive-round beacons, the counter jump minus one is s, the number of data packets j sent. The sender counts h, how many of those it decoded.

The overhearing estimate is q̂ = max(0.2, (H+1)/(S+2)), where H and S are h and s summed with forgetting λ = 0.9. The list rule then uses p̂ = ȳ / q̂.

This adds no packets and no header fields.

**Code:**

- `LearnOverhearing()` and `Overhearing()`;
- `Peff()`, in `ns3_port/scratch/laqr-sim/laqr-sim.cc`.

## 3. Estimator accuracy (4.7 M samples)

| | Bias against ground truth |
|---|---|
| Raw (LAQR-CA) | −0.172 to −0.224 |
| Corrected (LAQR-CB) | +0.016 to +0.095 (largest at 100 nodes) |

## 4. Protocol results (evaluation seeds 0–9, paired against QLFR)

| Scenario | LAQR-CB (ρ = 0.999) | LAQR-CB-HR (ρ = 0.9999) |
|---|---|---|
| Density, spread-out traffic | −3.4 ± 1.2 points, 0.94× energy | −2.5 ± 0.9 points, 0.96× energy |
| Density, simultaneous traffic | −4.1 ± 1.1 points, 0.95× energy | −2.1 ± 0.9 points, 0.97× energy |
| 2 sources | **+5.8 ± 2.0 points**, 1.13× energy | **+6.9 ± 1.0 points**, 1.20× energy |
| 5 sources | −3.7 ± 2.6 points, 0.95× energy | −2.8 ± 2.1 points, 0.97× energy |
| 10 sources | −2.9 ± 1.4 points, 0.96× energy | −2.6 ± 1.8 points, 0.97× energy |

With more accurate estimates, the rule names shorter lists. At a fixed ρ, it therefore runs at a lower-energy, lower-delivery point.

## 5. Trade-off curves: is it better or just elsewhere on the curve?

`run_frontier.sh` runs QLFR with every fixed global list length L = 1, 2, 3, 4, 6, 8 (`--fixedL`) and LAQR-CB with ρ = 0.9 to 0.9999. The setup is 300 nodes, 2 and 5 sources, seeds 0–9.

For each run, the comparison is the paired PDR difference against QLFR's fixed-L curve, interpolated at the same energy. See `ns3_summary_frontier.md` for the table and `ns3_frontier.png` for the plot.

## 6. Why accurate marginals are not enough: hop-level loss correlation

`run_correlation.sh` uses a diagnostic in `CheckList()` that does not change the simulation. It runs LAQR-CB with ρ = 0.999 at 300 nodes. For every packet sent to a list without a sink, it records whether **no** listed candidate decoded it. It compares that observed rate with the failure rate that independent per-link losses would predict.

| Sources | Observed / independent hop failure |
|---|---|
| 1 | about 0.8 |
| 2 | about 1.2 |
| 5 | about 2.0 |
| 10 | about 2.4 |

Under collisions, candidates fail **together**: one interfering transmission near the sender's neighbourhood corrupts the packet at several candidates at once. A list rule that multiplies independent failure probabilities, as PRO and our Eq. (1) do, therefore over-estimates what an extra candidate buys.

This is the first measurement of this effect for underwater anypath routing that we know of. A correlation-aware list rule is the next research step.
