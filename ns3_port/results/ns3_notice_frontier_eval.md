# Delivery notices vs QLFR's best fixed list length at equal energy (held-out seeds 0-9)

Baseline: per seed, the upper concave hull of QLFR with L = 1, 2, 3, 4, 6, 8, without and with one retry, with beacons every round and every second round (achievable by alternating two list lengths). Per run, on the same seed: ΔPDR at equal energy is the delivery difference to the hull at the energy the run used (only runs inside the hull's energy range; points, mean ± 95% t interval over 10 seeds, number of runs); energy ratio at equal delivery is the run's energy over the energy the hull needs for the same delivery (only runs inside its delivery range); runs beyond QLFR deliver more than the hull reaches at any energy, or more than QLFR's cheapest point with less energy than it. Energy is sensor energy.

## no fading, 2 sources

| Protocol | PDR | Energy (J) | ΔPDR at equal energy (pts) | Energy ratio at equal delivery | Runs beyond QLFR |
|---|---|---|---|---|---|
| QLFR best single list length (qlfr_h2r_L8) | 0.998 | 3215 | | | |
| LAQR-E | 0.961 | 2367 | -1.3 ± 1.5 (10) | 1.08 (10) | 0 of 10 |
| LAQR-E + memory + 2 retries | 0.984 | 2151 | +2.8 ± 1.3 (10) | 0.86 (10) | 0 of 10 |
| LAQR-E + notice (receiving sink) + notice censoring | 0.968 | 1889 | +6.2 ± 2.0 (10) | 0.83 (10) | 0 of 10 |
| LAQR-E + memory + 2 retries + notice + notice censoring | 0.967 | 1866 | +6.5 ± 2.2 (10) | 0.82 (10) | 0 of 10 |

## no fading, 5 sources

| Protocol | PDR | Energy (J) | ΔPDR at equal energy (pts) | Energy ratio at equal delivery | Runs beyond QLFR |
|---|---|---|---|---|---|
| QLFR best single list length (qlfr_h2r_L8) | 0.966 | 5324 | | | |
| LAQR-E | 0.950 | 4753 | -0.2 ± 0.8 (10) | 1.02 (9) | 1 of 10 |
| LAQR-E + memory + 2 retries | 0.986 | 4481 | +4.1 ± 0.8 (10) | 0.85 (1) | 9 of 10 |
| LAQR-E + notice (receiving sink) + notice censoring | 0.978 | 3445 | +9.1 ± 1.5 (10) | 0.65 (4) | 6 of 10 |
| LAQR-E + memory + 2 retries + notice + notice censoring | 0.985 | 3286 | +11.0 ± 1.9 (10) | 0.62 (2) | 8 of 10 |

## no fading, 10 sources

| Protocol | PDR | Energy (J) | ΔPDR at equal energy (pts) | Energy ratio at equal delivery | Runs beyond QLFR |
|---|---|---|---|---|---|
| QLFR best single list length (qlfr_h2r_L8) | 0.815 | 6899 | | | |
| LAQR-E | 0.812 | 6652 | +0.4 ± 1.1 (10) | 1.03 (6) | 4 of 10 |
| LAQR-E + memory + 2 retries | 0.910 | 7467 | +9.5 ± nan (1) | – | 10 of 10 |
| LAQR-E + notice (receiving sink) + notice censoring | 0.889 | 5546 | +11.4 ± 0.9 (10) | – | 10 of 10 |
| LAQR-E + memory + 2 retries + notice + notice censoring | 0.957 | 5919 | +16.9 ± 1.2 (10) | – | 10 of 10 |

## measured fading, K = 9, 2 sources

| Protocol | PDR | Energy (J) | ΔPDR at equal energy (pts) | Energy ratio at equal delivery | Runs beyond QLFR |
|---|---|---|---|---|---|
| QLFR best single list length (qlfr_r_L8) | 0.996 | 4288 | | | |
| LAQR-E | 0.959 | 2576 | -2.2 ± 1.8 (9) | 1.06 (10) | 0 of 10 |
| LAQR-E + memory + 2 retries | 0.974 | 2343 | +2.4 ± 2.0 (10) | 0.89 (10) | 0 of 10 |
| LAQR-E + notice (receiving sink) + notice censoring | 0.956 | 2028 | +6.6 ± 2.1 (10) | 0.86 (10) | 0 of 10 |
| LAQR-E + memory + 2 retries + notice + notice censoring | 0.963 | 1962 | +10.3 ± 2.2 (10) | 0.81 (10) | 0 of 10 |

## measured fading, K = 9, 5 sources

| Protocol | PDR | Energy (J) | ΔPDR at equal energy (pts) | Energy ratio at equal delivery | Runs beyond QLFR |
|---|---|---|---|---|---|
| QLFR best single list length (qlfr_h2r_L8) | 0.960 | 4786 | | | |
| LAQR-E | 0.933 | 4378 | -0.5 ± 1.5 (10) | 1.02 (10) | 0 of 10 |
| LAQR-E + memory + 2 retries | 0.971 | 4054 | +5.1 ± 1.1 (10) | 0.78 (5) | 5 of 10 |
| LAQR-E + notice (receiving sink) + notice censoring | 0.954 | 3256 | +10.9 ± 1.0 (10) | 0.67 (9) | 1 of 10 |
| LAQR-E + memory + 2 retries + notice + notice censoring | 0.972 | 3132 | +14.4 ± 0.9 (10) | 0.61 (5) | 5 of 10 |

## measured fading, K = 9, 10 sources

| Protocol | PDR | Energy (J) | ΔPDR at equal energy (pts) | Energy ratio at equal delivery | Runs beyond QLFR |
|---|---|---|---|---|---|
| QLFR best single list length (qlfr_h2r_L8) | 0.826 | 6281 | | | |
| LAQR-E | 0.804 | 6009 | -0.2 ± 1.7 (10) | 0.99 (10) | 0 of 10 |
| LAQR-E + memory + 2 retries | 0.903 | 6715 | +8.3 ± 4.1 (4) | – | 10 of 10 |
| LAQR-E + notice (receiving sink) + notice censoring | 0.865 | 4984 | +13.3 ± 1.0 (10) | – | 10 of 10 |
| LAQR-E + memory + 2 retries + notice + notice censoring | 0.938 | 5261 | +18.6 ± 1.5 (10) | – | 10 of 10 |

