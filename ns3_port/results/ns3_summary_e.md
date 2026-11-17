# LAQR-E against the base paper (ns-3, ALOHA, evaluation seeds 0–9)

LAQR-E has three parts:

- rank-attributed per-hop candidate lists (LAQR-CA, ρ = 0.9999);
- a learned link-survival model g(age) applied to each candidate's estimate;
- routing state carried in every data header, so each node beacons every 2 rounds instead of every round.

Settings were fixed on development seeds 101–103 before these runs.

Baselines:

- QLFR exactly as published (beacon every round);
- QLFR given the same sparse beaconing, a stronger baseline we constructed for fairness.

Mean ± 95% CI over 10 seeds. Paired columns compare the same seeds and topologies. **Dominates** = delivery not lower (CI of ΔPDR above −0.005) and energy lower (CI of the ratio below 1).

## Density 100–500 nodes, spread-out traffic, 5 sources

| Protocol | PDR | Delay (s) | Energy (J) | Lifetime (s) | Tx/packet | Beacons | Seeds |
|---|---|---|---|---|---|---|---|
| QLFR (base paper, as published) | 0.800 ± 0.008 | 2.00 | 4,663 ± 39 | 46,045 | 37.5 | 15,250 | 10 |
| QLFR + sparse beacons (same as ours) | 0.803 ± nan | 2.11 | 2,169 ± nan | 59,442 | 26.6 | 5,125 | 1 |
| LAQR-CA | 0.793 ± 0.008 | 1.98 | 4,607 ± 34 | 46,078 | 36.4 | 15,250 | 10 |
| **LAQR-E (ours)** | 0.779 ± nan | 2.04 | 2,161 ± nan | 59,084 | 26.1 | 5,125 | 1 |

| LAQR-E vs | ΔPDR | ΔDelay (s) | Energy ratio | Lifetime ratio | Seeds | Verdict |
|---|---|---|---|---|---|---|

## Offered load: 1 source, 300 nodes

| Protocol | PDR | Delay (s) | Energy (J) | Lifetime (s) | Tx/packet | Beacons | Seeds |
|---|---|---|---|---|---|---|---|
| QLFR (base paper, as published) | 0.952 ± 0.029 | 0.74 | 2,314 ± 154 | 94,051 | 16.2 | 15,250 | 10 |
| QLFR + sparse beacons (same as ours) | 0.900 ± nan | 0.87 | 1,748 ± nan | 114,872 | 31.5 | 7,625 | 1 |
| LAQR-CA | 0.980 ± 0.036 | 0.79 | 2,715 ± 60 | 73,148 | 41.9 | 15,250 | 10 |
| **LAQR-E (ours)** | 1.000 ± nan | 0.92 | 1,802 ± nan | 106,084 | 33.8 | 7,625 | 1 |

| LAQR-E vs | ΔPDR | ΔDelay (s) | Energy ratio | Lifetime ratio | Seeds | Verdict |
|---|---|---|---|---|---|---|

## Offered load: 2 sources, 300 nodes

| Protocol | PDR | Delay (s) | Energy (J) | Lifetime (s) | Tx/packet | Beacons | Seeds |
|---|---|---|---|---|---|---|---|
| QLFR (base paper, as published) | 0.894 ± 0.007 | 0.95 | 2,864 ± 196 | 71,747 | 27.9 | 15,250 | 10 |
| QLFR + sparse beacons (same as ours) | 0.900 ± nan | 1.15 | 2,065 ± nan | 86,309 | 27.1 | 7,625 | 1 |
| LAQR-CA | 0.964 ± 0.016 | 1.16 | 3,451 ± 56 | 54,949 | 49.2 | 15,250 | 10 |
| **LAQR-E (ours)** | 0.950 ± nan | 1.27 | 2,396 ± nan | 66,953 | 38.1 | 7,625 | 1 |

| LAQR-E vs | ΔPDR | ΔDelay (s) | Energy ratio | Lifetime ratio | Seeds | Verdict |
|---|---|---|---|---|---|---|

## Offered load: 5 sources, 300 nodes

| Protocol | PDR | Delay (s) | Energy (J) | Lifetime (s) | Tx/packet | Beacons | Seeds |
|---|---|---|---|---|---|---|---|
| QLFR (base paper, as published) | 0.844 ± 0.015 | 2.07 | 4,617 ± 85 | 39,930 | 41.1 | 15,250 | 10 |
| QLFR + sparse beacons (same as ours) | 0.876 ± nan | 2.11 | 3,491 ± nan | 47,542 | 32.6 | 7,625 | 1 |
| LAQR-CA | 0.836 ± 0.016 | 2.06 | 4,581 ± 88 | 40,505 | 40.2 | 15,250 | 10 |
| **LAQR-E (ours)** | 0.868 ± nan | 2.06 | 3,503 ± nan | 48,136 | 32.4 | 7,625 | 1 |

| LAQR-E vs | ΔPDR | ΔDelay (s) | Energy ratio | Lifetime ratio | Seeds | Verdict |
|---|---|---|---|---|---|---|

## Offered load: 10 sources, 300 nodes

| Protocol | PDR | Delay (s) | Energy (J) | Lifetime (s) | Tx/packet | Beacons | Seeds |
|---|---|---|---|---|---|---|---|
| QLFR (base paper, as published) | 0.615 ± 0.011 | 2.80 | 5,186 ± 41 | 36,782 | 27.6 | 15,250 | 10 |
| QLFR + sparse beacons (same as ours) | 0.614 ± nan | 2.70 | 3,891 ± nan | 43,457 | 21.7 | 7,625 | 1 |
| LAQR-CA | 0.620 ± 0.018 | 2.82 | 5,252 ± 77 | 36,704 | 28.1 | 15,250 | 10 |
| **LAQR-E (ours)** | 0.622 ± nan | 2.66 | 3,978 ± nan | 43,043 | 22.1 | 7,625 | 1 |

| LAQR-E vs | ΔPDR | ΔDelay (s) | Energy ratio | Lifetime ratio | Seeds | Verdict |
|---|---|---|---|---|---|---|

## Mobility 1 m/s, 300 nodes, 5 sources

| Protocol | PDR | Delay (s) | Energy (J) | Lifetime (s) | Tx/packet | Beacons | Seeds |
|---|---|---|---|---|---|---|---|
| QLFR (base paper, as published) | 0.860 ± 0.016 | 2.00 | 4,519 ± 134 | 35,595 | 39.2 | 15,250 | 10 |
| QLFR + sparse beacons (same as ours) | 0.888 ± nan | 1.71 | 3,338 ± nan | 38,695 | 30.8 | 7,625 | 1 |
| LAQR-CA | 0.858 ± 0.013 | 1.95 | 4,475 ± 146 | 36,179 | 38.4 | 15,250 | 10 |
| **LAQR-E (ours)** | 0.892 ± nan | 1.92 | 3,397 ± nan | 38,865 | 31.5 | 7,625 | 1 |

| LAQR-E vs | ΔPDR | ΔDelay (s) | Energy ratio | Lifetime ratio | Seeds | Verdict |
|---|---|---|---|---|---|---|

## Mobility 5 m/s, 300 nodes, 5 sources

| Protocol | PDR | Delay (s) | Energy (J) | Lifetime (s) | Tx/packet | Beacons | Seeds |
|---|---|---|---|---|---|---|---|
| QLFR (base paper, as published) | 0.853 ± 0.018 | 2.11 | 4,655 ± 81 | 44,785 | 42.0 | 15,250 | 10 |
| QLFR + sparse beacons (same as ours) | 0.776 ± nan | 2.21 | 3,371 ± nan | 58,407 | 29.6 | 7,625 | 1 |
| LAQR-CA | 0.837 ± 0.021 | 2.09 | 4,621 ± 73 | 45,070 | 41.1 | 15,250 | 10 |
| **LAQR-E (ours)** | 0.776 ± nan | 2.20 | 3,357 ± nan | 61,212 | 29.8 | 7,625 | 1 |

| LAQR-E vs | ΔPDR | ΔDelay (s) | Energy ratio | Lifetime ratio | Seeds | Verdict |
|---|---|---|---|---|---|---|
