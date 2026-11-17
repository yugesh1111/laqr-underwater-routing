# LAQR-E against the base paper (ns-3, ALOHA, evaluation seeds 0–9)

LAQR-E has three parts:

- rank-attributed per-hop candidate lists (LAQR-CA, ρ = 0.9999);
- a learned link-survival model g(age) applied to each candidate's estimate;
- routing state carried in every data header, so each node beacons every 2 rounds instead of every round.

Settings were fixed on development seeds 101–103 before these runs.

Baselines:

- QLFR exactly as published (beacon every round);
- QLFR given the same sparse beaconing, a stronger baseline we constructed for fairness.

Mean ± 95% CI over 10 seeds. Paired columns compare the same seeds and topologies. Verdicts use the 95% CIs: a difference counts only if its CI excludes zero (PDR) or one (energy ratio).

## Summary: LAQR-E against both QLFR baselines

| Scenario | Baseline | ΔPDR | Energy ratio | Verdict |
|---|---|---|---|---|
| Density 100–500 nodes, spread-out traffic, 5 sources | QLFR (base paper, as published) | -0.004 ± 0.012 | 0.75 ± 0.00 | **same PDR, lower energy** |
| Density 100–500 nodes, spread-out traffic, 5 sources | QLFR + sparse beacons (same as ours) | -0.002 ± 0.009 | 0.98 ± 0.01 | **same PDR, lower energy** |
| Density 100–500 nodes, simultaneous traffic, 5 sources | QLFR (base paper, as published) | +0.002 ± 0.013 | 0.76 ± 0.01 | **same PDR, lower energy** |
| Density 100–500 nodes, simultaneous traffic, 5 sources | QLFR + sparse beacons (same as ours) | -0.016 ± 0.007 | 0.98 ± 0.00 | lower PDR, lower energy |
| Offered load: 1 source, 300 nodes | QLFR (base paper, as published) | +0.034 ± 0.026 | 0.82 ± 0.05 | **better on both** (higher PDR, lower energy) |
| Offered load: 1 source, 300 nodes | QLFR + sparse beacons (same as ours) | +0.092 ± 0.014 | 1.06 ± 0.05 | higher PDR, more energy |
| Offered load: 1 source, 300 nodes | LAQR-E without the survival model (ablation) | +0.012 ± 0.017 | 1.04 ± 0.01 | same PDR, more energy |
| Offered load: 2 sources, 300 nodes | QLFR (base paper, as published) | +0.076 ± 0.009 | 0.87 ± 0.05 | **better on both** (higher PDR, lower energy) |
| Offered load: 2 sources, 300 nodes | QLFR + sparse beacons (same as ours) | +0.083 ± 0.017 | 1.14 ± 0.05 | higher PDR, more energy |
| Offered load: 2 sources, 300 nodes | LAQR-E without the survival model (ablation) | +0.006 ± 0.015 | 1.01 ± 0.01 | same PDR, more energy |
| Offered load: 5 sources, 300 nodes | QLFR (base paper, as published) | +0.015 ± 0.026 | 0.75 ± 0.01 | **same PDR, lower energy** |
| Offered load: 5 sources, 300 nodes | QLFR + sparse beacons (same as ours) | +0.017 ± 0.026 | 0.99 ± 0.02 | no significant difference |
| Offered load: 5 sources, 300 nodes | LAQR-E without the survival model (ablation) | +0.015 ± 0.027 | 1.00 ± 0.01 | no significant difference |
| Offered load: 10 sources, 300 nodes | QLFR (base paper, as published) | +0.014 ± 0.020 | 0.77 ± 0.01 | **same PDR, lower energy** |
| Offered load: 10 sources, 300 nodes | QLFR + sparse beacons (same as ours) | +0.004 ± 0.017 | 1.01 ± 0.01 | no significant difference |
| Offered load: 10 sources, 300 nodes | LAQR-E without the survival model (ablation) | +0.007 ± 0.023 | 1.00 ± 0.01 | no significant difference |
| Mobility 1 m/s, 300 nodes, 5 sources | QLFR (base paper, as published) | +0.028 ± 0.020 | 0.75 ± 0.02 | **better on both** (higher PDR, lower energy) |
| Mobility 1 m/s, 300 nodes, 5 sources | QLFR + sparse beacons (same as ours) | +0.012 ± 0.022 | 1.01 ± 0.03 | no significant difference |
| Mobility 1 m/s, 300 nodes, 5 sources | LAQR-E without the survival model (ablation) | +0.006 ± 0.015 | 1.00 ± 0.01 | no significant difference |
| Mobility 5 m/s, 300 nodes, 5 sources | QLFR (base paper, as published) | -0.052 ± 0.025 | 0.75 ± 0.02 | lower PDR, lower energy |
| Mobility 5 m/s, 300 nodes, 5 sources | QLFR + sparse beacons (same as ours) | +0.010 ± 0.013 | 1.00 ± 0.01 | no significant difference |
| Mobility 5 m/s, 300 nodes, 5 sources | LAQR-E without the survival model (ablation) | +0.004 ± 0.020 | 1.00 ± 0.01 | no significant difference |

## Density 100–500 nodes, spread-out traffic, 5 sources

| Protocol | PDR | Delay (s) | Energy (J) | Lifetime (s) | Tx/packet | Beacons | Seeds |
|---|---|---|---|---|---|---|---|
| QLFR (base paper, as published) | 0.800 ± 0.008 | 2.00 | 4,663 ± 39 | 46,045 | 37.5 | 15,250 | 10 |
| QLFR + sparse beacons (same as ours) | 0.798 ± 0.010 | 2.11 | 3,562 ± 20 | 54,975 | 30.0 | 7,625 | 10 |
| LAQR-CA | 0.793 ± 0.008 | 1.98 | 4,607 ± 34 | 46,078 | 36.4 | 15,250 | 10 |
| **LAQR-E (ours)** | 0.796 ± 0.007 | 2.07 | 3,487 ± 24 | 55,396 | 28.9 | 7,625 | 10 |

| LAQR-E vs | ΔPDR | ΔDelay (s) | Energy ratio | Lifetime ratio | Seeds | Verdict |
|---|---|---|---|---|---|---|
| QLFR (base paper, as published) | -0.004 ± 0.012 | +0.07 ± 0.03 | 0.75 ± 0.00 | 1.20 | 10 | **same PDR, lower energy** |
| QLFR + sparse beacons (same as ours) | -0.002 ± 0.009 | -0.04 ± 0.02 | 0.98 ± 0.01 | 1.01 | 10 | **same PDR, lower energy** |

## Density 100–500 nodes, simultaneous traffic, 5 sources

| Protocol | PDR | Delay (s) | Energy (J) | Lifetime (s) | Tx/packet | Beacons | Seeds |
|---|---|---|---|---|---|---|---|
| QLFR (base paper, as published) | 0.703 ± 0.010 | 2.30 | 4,294 ± 42 | 53,760 | 33.2 | 15,250 | 10 |
| QLFR + sparse beacons (same as ours) | 0.721 ± 0.010 | 2.39 | 3,329 ± 17 | 62,006 | 27.8 | 7,625 | 10 |
| LAQR-CA | 0.703 ± 0.012 | 2.30 | 4,236 ± 35 | 54,365 | 32.1 | 15,250 | 10 |
| **LAQR-E (ours)** | 0.706 ± 0.009 | 2.35 | 3,250 ± 21 | 63,269 | 26.5 | 7,625 | 10 |

| LAQR-E vs | ΔPDR | ΔDelay (s) | Energy ratio | Lifetime ratio | Seeds | Verdict |
|---|---|---|---|---|---|---|
| QLFR (base paper, as published) | +0.002 ± 0.013 | +0.05 ± 0.06 | 0.76 ± 0.01 | 1.18 | 10 | **same PDR, lower energy** |
| QLFR + sparse beacons (same as ours) | -0.016 ± 0.007 | -0.04 ± 0.03 | 0.98 ± 0.00 | 1.02 | 10 | lower PDR, lower energy |

## Offered load: 1 source, 300 nodes

| Protocol | PDR | Delay (s) | Energy (J) | Lifetime (s) | Tx/packet | Beacons | Seeds |
|---|---|---|---|---|---|---|---|
| QLFR (base paper, as published) | 0.952 ± 0.029 | 0.74 | 2,314 ± 154 | 94,051 | 16.2 | 15,250 | 10 |
| QLFR + sparse beacons (same as ours) | 0.894 ± 0.010 | 0.96 | 1,771 ± 67 | 110,044 | 29.9 | 7,625 | 10 |
| LAQR-CA | 0.980 ± 0.036 | 0.79 | 2,715 ± 60 | 73,148 | 41.9 | 15,250 | 10 |
| LAQR-E without the survival model (ablation) | 0.974 ± 0.020 | 0.98 | 1,811 ± 56 | 103,219 | 32.0 | 7,625 | 10 |
| **LAQR-E (ours)** | 0.986 ± 0.019 | 0.99 | 1,875 ± 47 | 99,057 | 35.9 | 7,625 | 10 |

| LAQR-E vs | ΔPDR | ΔDelay (s) | Energy ratio | Lifetime ratio | Seeds | Verdict |
|---|---|---|---|---|---|---|
| QLFR (base paper, as published) | +0.034 ± 0.026 | +0.26 ± 0.11 | 0.82 ± 0.05 | 1.07 | 10 | **better on both** (higher PDR, lower energy) |
| QLFR + sparse beacons (same as ours) | +0.092 ± 0.014 | +0.03 ± 0.04 | 1.06 ± 0.05 | 0.90 | 10 | higher PDR, more energy |
| LAQR-E without the survival model (ablation) | +0.012 ± 0.017 | +0.01 ± 0.03 | 1.04 ± 0.01 | 0.96 | 10 | same PDR, more energy |

## Offered load: 2 sources, 300 nodes

| Protocol | PDR | Delay (s) | Energy (J) | Lifetime (s) | Tx/packet | Beacons | Seeds |
|---|---|---|---|---|---|---|---|
| QLFR (base paper, as published) | 0.894 ± 0.007 | 0.95 | 2,864 ± 196 | 71,747 | 27.9 | 15,250 | 10 |
| QLFR + sparse beacons (same as ours) | 0.887 ± 0.011 | 1.24 | 2,191 ± 117 | 82,784 | 29.6 | 7,625 | 10 |
| LAQR-CA | 0.964 ± 0.016 | 1.16 | 3,451 ± 56 | 54,949 | 49.2 | 15,250 | 10 |
| LAQR-E without the survival model (ablation) | 0.964 ± 0.014 | 1.37 | 2,463 ± 57 | 69,056 | 38.8 | 7,625 | 10 |
| **LAQR-E (ours)** | 0.970 ± 0.008 | 1.39 | 2,484 ± 51 | 68,041 | 39.5 | 7,625 | 10 |

| LAQR-E vs | ΔPDR | ΔDelay (s) | Energy ratio | Lifetime ratio | Seeds | Verdict |
|---|---|---|---|---|---|---|
| QLFR (base paper, as published) | +0.076 ± 0.009 | +0.44 ± 0.09 | 0.87 ± 0.05 | 0.96 | 10 | **better on both** (higher PDR, lower energy) |
| QLFR + sparse beacons (same as ours) | +0.083 ± 0.017 | +0.14 ± 0.03 | 1.14 ± 0.05 | 0.83 | 10 | higher PDR, more energy |
| LAQR-E without the survival model (ablation) | +0.006 ± 0.015 | +0.02 ± 0.03 | 1.01 ± 0.01 | 0.99 | 10 | same PDR, more energy |

## Offered load: 5 sources, 300 nodes

| Protocol | PDR | Delay (s) | Energy (J) | Lifetime (s) | Tx/packet | Beacons | Seeds |
|---|---|---|---|---|---|---|---|
| QLFR (base paper, as published) | 0.844 ± 0.015 | 2.07 | 4,617 ± 85 | 39,930 | 41.1 | 15,250 | 10 |
| QLFR + sparse beacons (same as ours) | 0.842 ± 0.020 | 2.15 | 3,494 ± 46 | 48,027 | 32.7 | 7,625 | 10 |
| LAQR-CA | 0.836 ± 0.016 | 2.06 | 4,581 ± 88 | 40,505 | 40.2 | 15,250 | 10 |
| LAQR-E without the survival model (ablation) | 0.844 ± 0.017 | 2.14 | 3,446 ± 29 | 49,179 | 31.9 | 7,625 | 10 |
| **LAQR-E (ours)** | 0.859 ± 0.019 | 2.16 | 3,463 ± 51 | 47,719 | 32.2 | 7,625 | 10 |

| LAQR-E vs | ΔPDR | ΔDelay (s) | Energy ratio | Lifetime ratio | Seeds | Verdict |
|---|---|---|---|---|---|---|
| QLFR (base paper, as published) | +0.015 ± 0.026 | +0.09 ± 0.11 | 0.75 ± 0.01 | 1.20 | 10 | **same PDR, lower energy** |
| QLFR + sparse beacons (same as ours) | +0.017 ± 0.026 | +0.02 ± 0.08 | 0.99 ± 0.02 | 0.99 | 10 | no significant difference |
| LAQR-E without the survival model (ablation) | +0.015 ± 0.027 | +0.03 ± 0.08 | 1.00 ± 0.01 | 0.97 | 10 | no significant difference |

## Offered load: 10 sources, 300 nodes

| Protocol | PDR | Delay (s) | Energy (J) | Lifetime (s) | Tx/packet | Beacons | Seeds |
|---|---|---|---|---|---|---|---|
| QLFR (base paper, as published) | 0.615 ± 0.011 | 2.80 | 5,186 ± 41 | 36,782 | 27.6 | 15,250 | 10 |
| QLFR + sparse beacons (same as ours) | 0.625 ± 0.019 | 2.83 | 3,994 ± 38 | 43,261 | 22.6 | 7,625 | 10 |
| LAQR-CA | 0.620 ± 0.018 | 2.82 | 5,252 ± 77 | 36,704 | 28.1 | 15,250 | 10 |
| LAQR-E without the survival model (ablation) | 0.622 ± 0.020 | 2.82 | 4,009 ± 46 | 43,069 | 22.7 | 7,625 | 10 |
| **LAQR-E (ours)** | 0.629 ± 0.020 | 2.82 | 4,018 ± 32 | 42,927 | 22.8 | 7,625 | 10 |

| LAQR-E vs | ΔPDR | ΔDelay (s) | Energy ratio | Lifetime ratio | Seeds | Verdict |
|---|---|---|---|---|---|---|
| QLFR (base paper, as published) | +0.014 ± 0.020 | +0.02 ± 0.08 | 0.77 ± 0.01 | 1.17 | 10 | **same PDR, lower energy** |
| QLFR + sparse beacons (same as ours) | +0.004 ± 0.017 | -0.01 ± 0.06 | 1.01 ± 0.01 | 0.99 | 10 | no significant difference |
| LAQR-E without the survival model (ablation) | +0.007 ± 0.023 | -0.00 ± 0.05 | 1.00 ± 0.01 | 1.00 | 10 | no significant difference |

## Mobility 1 m/s, 300 nodes, 5 sources

| Protocol | PDR | Delay (s) | Energy (J) | Lifetime (s) | Tx/packet | Beacons | Seeds |
|---|---|---|---|---|---|---|---|
| QLFR (base paper, as published) | 0.860 ± 0.016 | 2.00 | 4,519 ± 134 | 35,595 | 39.2 | 15,250 | 10 |
| QLFR + sparse beacons (same as ours) | 0.876 ± 0.013 | 1.78 | 3,328 ± 95 | 41,226 | 31.3 | 7,625 | 10 |
| LAQR-CA | 0.858 ± 0.013 | 1.95 | 4,475 ± 146 | 36,179 | 38.4 | 15,250 | 10 |
| LAQR-E without the survival model (ablation) | 0.882 ± 0.017 | 1.81 | 3,359 ± 34 | 40,446 | 31.7 | 7,625 | 10 |
| **LAQR-E (ours)** | 0.888 ± 0.017 | 1.81 | 3,369 ± 56 | 40,255 | 31.8 | 7,625 | 10 |

| LAQR-E vs | ΔPDR | ΔDelay (s) | Energy ratio | Lifetime ratio | Seeds | Verdict |
|---|---|---|---|---|---|---|
| QLFR (base paper, as published) | +0.028 ± 0.020 | -0.19 ± 0.13 | 0.75 ± 0.02 | 1.14 | 10 | **better on both** (higher PDR, lower energy) |
| QLFR + sparse beacons (same as ours) | +0.012 ± 0.022 | +0.03 ± 0.08 | 1.01 ± 0.03 | 0.98 | 10 | no significant difference |
| LAQR-E without the survival model (ablation) | +0.006 ± 0.015 | +0.00 ± 0.03 | 1.00 ± 0.01 | 1.00 | 10 | no significant difference |

## Mobility 5 m/s, 300 nodes, 5 sources

| Protocol | PDR | Delay (s) | Energy (J) | Lifetime (s) | Tx/packet | Beacons | Seeds |
|---|---|---|---|---|---|---|---|
| QLFR (base paper, as published) | 0.853 ± 0.018 | 2.11 | 4,655 ± 81 | 44,785 | 42.0 | 15,250 | 10 |
| QLFR + sparse beacons (same as ours) | 0.791 ± 0.018 | 2.30 | 3,491 ± 57 | 55,583 | 31.9 | 7,625 | 10 |
| LAQR-CA | 0.837 ± 0.021 | 2.09 | 4,621 ± 73 | 45,070 | 41.1 | 15,250 | 10 |
| LAQR-E without the survival model (ablation) | 0.797 ± 0.013 | 2.29 | 3,476 ± 38 | 56,870 | 31.6 | 7,625 | 10 |
| **LAQR-E (ours)** | 0.801 ± 0.016 | 2.32 | 3,487 ± 58 | 56,618 | 31.9 | 7,625 | 10 |

| LAQR-E vs | ΔPDR | ΔDelay (s) | Energy ratio | Lifetime ratio | Seeds | Verdict |
|---|---|---|---|---|---|---|
| QLFR (base paper, as published) | -0.052 ± 0.025 | +0.21 ± 0.12 | 0.75 ± 0.02 | 1.27 | 10 | lower PDR, lower energy |
| QLFR + sparse beacons (same as ours) | +0.010 ± 0.013 | +0.02 ± 0.07 | 1.00 ± 0.01 | 1.02 | 10 | no significant difference |
| LAQR-E without the survival model (ablation) | +0.004 ± 0.020 | +0.03 ± 0.06 | 1.00 ± 0.01 | 1.00 | 10 | no significant difference |
