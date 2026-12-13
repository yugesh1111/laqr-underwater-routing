# Delivery notices vs QLFR's best fixed list length at equal energy (held-out seeds 0-19)

Baseline: per seed, the upper concave hull of QLFR with L = 1, 2, 3, 4, 6, 8, without and with one retry, with beacons every round and every second round (achievable by alternating two list lengths). Per run, on the same seed: ΔPDR at equal energy is the delivery difference to the hull at the energy the run used (only runs inside the hull's energy range; points, mean ± 95% t interval over 20 seeds, number of runs); energy ratio at equal delivery is the run's energy over the energy the hull needs for the same delivery (only runs inside its delivery range); runs beyond QLFR deliver more than the hull reaches at any energy, or more than QLFR's cheapest point with less energy than it. Energy is sensor energy.

## no fading, 2 sources

| Protocol | PDR | Energy (J) | ΔPDR at equal energy (pts) | Energy ratio at equal delivery | Runs beyond QLFR |
|---|---|---|---|---|---|
| QLFR best single list length (qlfr_r_L8) | 0.998 | 4457 | | | |
| LAQR-E | 0.970 | 2416 | -0.6 ± 1.0 (20) | 1.02 (20) | 0 of 20 |
| LAQR-E + memory + 2 retries | 0.984 | 2192 | +2.7 ± 0.7 (20) | 0.85 (20) | 0 of 20 |
| LAQR-E + notice (receiving sink) + notice censoring | 0.971 | 1900 | +6.9 ± 1.2 (20) | 0.81 (20) | 0 of 20 |
| LAQR-E + memory + 2 retries + notice + notice censoring | 0.973 | 1869 | +8.0 ± 1.5 (20) | 0.78 (20) | 0 of 20 |

## no fading, 5 sources

| Protocol | PDR | Energy (J) | ΔPDR at equal energy (pts) | Energy ratio at equal delivery | Runs beyond QLFR |
|---|---|---|---|---|---|
| QLFR best single list length (qlfr_h2r_L8) | 0.967 | 5360 | | | |
| LAQR-E | 0.950 | 4815 | -0.2 ± 0.6 (20) | 1.02 (19) | 1 of 20 |
| LAQR-E + memory + 2 retries | 0.983 | 4530 | +3.9 ± 0.4 (20) | 0.85 (1) | 19 of 20 |
| LAQR-E + notice (receiving sink) + notice censoring | 0.972 | 3493 | +8.6 ± 0.8 (20) | 0.69 (10) | 10 of 20 |
| LAQR-E + memory + 2 retries + notice + notice censoring | 0.984 | 3360 | +10.9 ± 1.1 (20) | 0.62 (2) | 18 of 20 |

## no fading, 10 sources

| Protocol | PDR | Energy (J) | ΔPDR at equal energy (pts) | Energy ratio at equal delivery | Runs beyond QLFR |
|---|---|---|---|---|---|
| QLFR best single list length (qlfr_h2r_L8) | 0.816 | 6930 | | | |
| LAQR-E | 0.809 | 6684 | +0.1 ± 0.6 (20) | 1.02 (14) | 6 of 20 |
| LAQR-E + memory + 2 retries | 0.905 | 7506 | +8.0 ± 3.8 (3) | – | 20 of 20 |
| LAQR-E + notice (receiving sink) + notice censoring | 0.886 | 5604 | +11.5 ± 0.6 (20) | – | 20 of 20 |
| LAQR-E + memory + 2 retries + notice + notice censoring | 0.952 | 6006 | +16.6 ± 0.7 (20) | – | 20 of 20 |

## measured fading, K = 9, 2 sources

| Protocol | PDR | Energy (J) | ΔPDR at equal energy (pts) | Energy ratio at equal delivery | Runs beyond QLFR |
|---|---|---|---|---|---|
| QLFR best single list length (qlfr_r_L8) | 0.996 | 4328 | | | |
| LAQR-E | 0.959 | 2577 | -1.9 ± 0.9 (19) | 1.07 (20) | 0 of 20 |
| LAQR-E + memory + 2 retries | 0.977 | 2355 | +2.7 ± 1.1 (20) | 0.90 (19) | 1 of 20 |
| LAQR-E + notice (receiving sink) + notice censoring | 0.950 | 2027 | +7.0 ± 1.2 (20) | 0.86 (20) | 0 of 20 |
| LAQR-E + memory + 2 retries + notice + notice censoring | 0.967 | 1973 | +11.2 ± 1.6 (20) | 0.79 (20) | 0 of 20 |

## measured fading, K = 9, 5 sources

| Protocol | PDR | Energy (J) | ΔPDR at equal energy (pts) | Energy ratio at equal delivery | Runs beyond QLFR |
|---|---|---|---|---|---|
| QLFR best single list length (qlfr_r_L8) | 0.958 | 6367 | | | |
| LAQR-E | 0.928 | 4404 | -0.5 ± 0.9 (20) | 1.02 (20) | 0 of 20 |
| LAQR-E + memory + 2 retries | 0.969 | 4149 | +5.0 ± 1.0 (20) | 0.82 (9) | 11 of 20 |
| LAQR-E + notice (receiving sink) + notice censoring | 0.948 | 3334 | +9.9 ± 0.8 (20) | 0.70 (17) | 3 of 20 |
| LAQR-E + memory + 2 retries + notice + notice censoring | 0.973 | 3223 | +13.9 ± 0.7 (20) | 0.63 (7) | 13 of 20 |

## measured fading, K = 9, 10 sources

| Protocol | PDR | Energy (J) | ΔPDR at equal energy (pts) | Energy ratio at equal delivery | Runs beyond QLFR |
|---|---|---|---|---|---|
| QLFR best single list length (qlfr_h2r_L8) | 0.825 | 6317 | | | |
| LAQR-E | 0.797 | 6046 | -0.9 ± 1.0 (20) | 1.02 (20) | 0 of 20 |
| LAQR-E + memory + 2 retries | 0.904 | 6791 | +8.2 ± 2.1 (6) | – | 20 of 20 |
| LAQR-E + notice (receiving sink) + notice censoring | 0.865 | 5016 | +13.2 ± 0.8 (20) | 0.77 (1) | 19 of 20 |
| LAQR-E + memory + 2 retries + notice + notice censoring | 0.936 | 5322 | +18.1 ± 0.8 (20) | – | 20 of 20 |

## Holm check

Each protocol is one family over the settings above; one-sample t-test of the per-seed ΔPDR at equal energy against zero (runs inside the hull's energy range only), Holm-adjusted, 0.05.

| Protocol | Settings | Above / below the hull (95% interval) | Above / below (after Holm) |
|---|---|---|---|
| LAQR-E | 6 | 0 / 1 | 0 / 1 |
| LAQR-E + memory + 2 retries | 6 | 6 / 0 | 6 / 0 |
| LAQR-E + notice (receiving sink) + notice censoring | 6 | 6 / 0 | 6 / 0 |
| LAQR-E + memory + 2 retries + notice + notice censoring | 6 | 6 / 0 | 6 / 0 |

