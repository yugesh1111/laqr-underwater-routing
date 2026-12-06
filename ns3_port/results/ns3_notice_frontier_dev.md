# Delivery notices vs QLFR's best fixed list length at equal energy (development seeds 101-103)

Baseline: per seed, the upper concave hull of QLFR with L = 1, 2, 3, 4, 6, 8, without and with one retry, with beacons every round and every second round (achievable by alternating two list lengths). Per run, on the same seed: ΔPDR at equal energy is the delivery difference to the hull at the energy the run used (only runs inside the hull's energy range; points, mean ± 95% t interval over 3 seeds, number of runs); energy ratio at equal delivery is the run's energy over the energy the hull needs for the same delivery (only runs inside its delivery range); runs beyond QLFR deliver more than the hull reaches at any energy, or more than QLFR's cheapest point with less energy than it. Energy is sensor energy.

## no fading, 2 sources

| Protocol | PDR | Energy (J) | ΔPDR at equal energy (pts) | Energy ratio at equal delivery | Runs beyond QLFR |
|---|---|---|---|---|---|
| QLFR best single list length (qlfr_h2r_L8) | 1.000 | 3243 | | | |
| LAQR-E | 0.973 | 2398 | -0.9 ± 5.7 (3) | 1.05 (3) | 0 of 3 |
| LAQR-E + notice (receiving sink, +12 dB) | 0.977 | 1880 | +10.2 ± 2.0 (3) | 0.82 (3) | 0 of 3 |
| LAQR-E + notice (every sink, +12 dB) | 0.970 | 2225 | -0.2 ± 4.3 (3) | 0.99 (3) | 0 of 3 |
| LAQR-E + memory + 2 retries | 0.987 | 2196 | +2.3 ± 9.0 (3) | 0.88 (3) | 0 of 3 |
| LAQR-E + memory + 2 retries + notice (receiving sink) | 0.973 | 1875 | +9.9 ± 5.5 (3) | 0.83 (3) | 0 of 3 |
| LAQR-E + memory + 2 retries + notice (every sink) | 0.973 | 2208 | +0.2 ± 6.4 (3) | 0.94 (3) | 0 of 3 |
| LAQR-E + notice (receiving sink) + notice censoring | 0.970 | 1890 | +9.3 ± 1.4 (3) | 0.86 (3) | 0 of 3 |
| LAQR-E + memory + 2 retries + notice + notice censoring | 0.973 | 1878 | +10.1 ± 5.6 (3) | 0.83 (3) | 0 of 3 |
| QLFR L = 2 + notice | 0.803 | 2496 | -18.4 ± 20.7 (3) | 1.44 (3) | 0 of 3 |
| QLFR L = 4 + notice | 0.963 | 2708 | -3.3 ± 3.4 (3) | 1.24 (3) | 0 of 3 |
| QLFR L = 8 + notice | 1.000 | 3116 | – | 1.11 (3) | 0 of 3 |

## no fading, 5 sources

| Protocol | PDR | Energy (J) | ΔPDR at equal energy (pts) | Energy ratio at equal delivery | Runs beyond QLFR |
|---|---|---|---|---|---|
| QLFR best single list length (qlfr_r_L8) | 0.964 | 6556 | | | |
| LAQR-E | 0.952 | 4602 | +1.0 ± 6.4 (3) | 0.90 (3) | 0 of 3 |
| LAQR-E + notice (receiving sink, +12 dB) | 0.980 | 3576 | +8.5 ± 5.7 (3) | – | 3 of 3 |
| LAQR-E + notice (every sink, +12 dB) | 0.983 | 3878 | +7.2 ± 3.6 (3) | – | 3 of 3 |
| LAQR-E + memory + 2 retries | 0.977 | 4358 | +4.3 ± 5.6 (3) | 0.74 (1) | 2 of 3 |
| LAQR-E + memory + 2 retries + notice (receiving sink) | 0.988 | 3279 | +11.2 ± 4.0 (3) | – | 3 of 3 |
| LAQR-E + memory + 2 retries + notice (every sink) | 0.979 | 3813 | +7.1 ± 3.3 (3) | – | 3 of 3 |
| LAQR-E + notice (receiving sink) + notice censoring | 0.979 | 3488 | +9.0 ± 2.8 (3) | – | 3 of 3 |
| LAQR-E + memory + 2 retries + notice + notice censoring | 0.983 | 3295 | +10.3 ± 5.9 (3) | – | 3 of 3 |
| QLFR L = 2 + notice | 0.592 | 2835 | -21.8 ± 2.0 (3) | 1.40 (3) | 0 of 3 |
| QLFR L = 4 + notice | 0.803 | 3320 | -7.9 ± 8.9 (3) | 1.19 (3) | 0 of 3 |
| QLFR L = 8 + notice | 0.909 | 4135 | -1.7 ± 6.9 (3) | 1.05 (3) | 0 of 3 |

## no fading, 10 sources

| Protocol | PDR | Energy (J) | ΔPDR at equal energy (pts) | Energy ratio at equal delivery | Runs beyond QLFR |
|---|---|---|---|---|---|
| QLFR best single list length (qlfr_h2r_L8) | 0.849 | 6869 | | | |
| LAQR-E | 0.827 | 6546 | -0.9 ± 1.3 (3) | 1.03 (3) | 0 of 3 |
| LAQR-E + notice (receiving sink, +12 dB) | 0.917 | 5478 | +12.7 ± 1.2 (3) | – | 3 of 3 |
| LAQR-E + notice (every sink, +12 dB) | 0.903 | 5965 | +9.1 ± 4.1 (3) | – | 3 of 3 |
| LAQR-E + memory + 2 retries | 0.917 | 7543 | – | – | 3 of 3 |
| LAQR-E + memory + 2 retries + notice (receiving sink) | 0.967 | 6040 | +15.3 ± 2.9 (3) | – | 3 of 3 |
| LAQR-E + memory + 2 retries + notice (every sink) | 0.967 | 6369 | +13.9 ± 2.3 (3) | – | 3 of 3 |
| LAQR-E + notice (receiving sink) + notice censoring | 0.898 | 5515 | +10.7 ± 3.8 (3) | – | 3 of 3 |
| LAQR-E + memory + 2 retries + notice + notice censoring | 0.961 | 6008 | +14.8 ± 2.1 (3) | – | 3 of 3 |
| QLFR L = 2 + notice | 0.407 | 3171 | -14.1 ± 6.7 (3) | 1.33 (3) | 0 of 3 |
| QLFR L = 4 + notice | 0.594 | 3814 | -4.1 ± 1.4 (3) | 1.10 (3) | 0 of 3 |
| QLFR L = 8 + notice | 0.743 | 4988 | -0.8 ± 4.8 (3) | 1.02 (3) | 0 of 3 |

## measured fading, K = 9, 2 sources

| Protocol | PDR | Energy (J) | ΔPDR at equal energy (pts) | Energy ratio at equal delivery | Runs beyond QLFR |
|---|---|---|---|---|---|
| QLFR best single list length (qlfr_r_L6) | 1.000 | 3863 | | | |
| LAQR-E | 0.957 | 2499 | -1.9 ± 5.0 (3) | 1.09 (3) | 0 of 3 |
| LAQR-E + notice (receiving sink, +12 dB) | 0.963 | 2006 | +6.8 ± 15.8 (3) | 0.83 (3) | 0 of 3 |
| LAQR-E + notice (every sink, +12 dB) | 0.967 | 2288 | +1.6 ± 1.8 (3) | 0.95 (3) | 0 of 3 |
| LAQR-E + memory + 2 retries | 0.967 | 2329 | +1.2 ± 2.0 (3) | 0.94 (3) | 0 of 3 |
| LAQR-E + memory + 2 retries + notice (receiving sink) | 0.963 | 1972 | +7.7 ± 6.9 (3) | 0.79 (3) | 0 of 3 |
| LAQR-E + memory + 2 retries + notice (every sink) | 0.973 | 2272 | +2.5 ± 2.1 (3) | 0.90 (3) | 0 of 3 |
| LAQR-E + notice (receiving sink) + notice censoring | 0.977 | 2023 | +6.8 ± 8.4 (3) | 0.78 (3) | 0 of 3 |
| LAQR-E + memory + 2 retries + notice + notice censoring | 0.957 | 1970 | +6.5 ± 4.3 (3) | 0.85 (3) | 0 of 3 |
| QLFR L = 2 + notice | 0.347 | 2309 | -60.8 ± 19.0 (3) | 1.60 (3) | 0 of 3 |
| QLFR L = 4 + notice | 0.833 | 2624 | -15.2 ± 15.1 (3) | 1.39 (3) | 0 of 3 |
| QLFR L = 8 + notice | 0.963 | 2960 | -2.9 ± 7.4 (3) | 1.22 (3) | 0 of 3 |

## measured fading, K = 9, 5 sources

| Protocol | PDR | Energy (J) | ΔPDR at equal energy (pts) | Energy ratio at equal delivery | Runs beyond QLFR |
|---|---|---|---|---|---|
| QLFR best single list length (qlfr_h2r_L8) | 0.956 | 4743 | | | |
| LAQR-E | 0.945 | 4313 | +1.7 ± 4.1 (3) | 0.97 (2) | 1 of 3 |
| LAQR-E + notice (receiving sink, +12 dB) | 0.945 | 3328 | +9.8 ± 6.9 (3) | 0.73 (3) | 0 of 3 |
| LAQR-E + notice (every sink, +12 dB) | 0.956 | 3747 | +6.4 ± 2.3 (3) | 0.84 (1) | 2 of 3 |
| LAQR-E + memory + 2 retries | 0.973 | 4111 | +5.7 ± 3.9 (3) | 0.87 (1) | 2 of 3 |
| LAQR-E + memory + 2 retries + notice (receiving sink) | 0.975 | 3174 | +15.1 ± 3.1 (3) | – | 3 of 3 |
| LAQR-E + memory + 2 retries + notice (every sink) | 0.961 | 3775 | +6.6 ± 1.1 (3) | 0.81 (1) | 2 of 3 |
| LAQR-E + notice (receiving sink) + notice censoring | 0.957 | 3321 | +11.0 ± 6.0 (3) | 0.71 (2) | 1 of 3 |
| LAQR-E + memory + 2 retries + notice + notice censoring | 0.983 | 3213 | +15.0 ± 7.7 (3) | – | 3 of 3 |
| QLFR L = 2 + notice | 0.264 | 2498 | -42.4 ± 11.0 (3) | 1.51 (3) | 0 of 3 |
| QLFR L = 4 + notice | 0.651 | 3055 | -15.6 ± 5.5 (3) | 1.28 (3) | 0 of 3 |
| QLFR L = 8 + notice | 0.881 | 3880 | -2.0 ± 4.8 (3) | 1.07 (3) | 0 of 3 |

## measured fading, K = 9, 10 sources

| Protocol | PDR | Energy (J) | ΔPDR at equal energy (pts) | Energy ratio at equal delivery | Runs beyond QLFR |
|---|---|---|---|---|---|
| QLFR best single list length (qlfr_h2r_L8) | 0.851 | 6331 | | | |
| LAQR-E | 0.810 | 6057 | -2.1 ± 3.2 (3) | 1.05 (3) | 0 of 3 |
| LAQR-E + notice (receiving sink, +12 dB) | 0.894 | 4977 | +14.2 ± 6.2 (3) | – | 3 of 3 |
| LAQR-E + notice (every sink, +12 dB) | 0.881 | 5584 | +8.5 ± 7.1 (3) | – | 3 of 3 |
| LAQR-E + memory + 2 retries | 0.923 | 6758 | – | – | 3 of 3 |
| LAQR-E + memory + 2 retries + notice (receiving sink) | 0.949 | 5246 | +17.6 ± 4.0 (3) | – | 3 of 3 |
| LAQR-E + memory + 2 retries + notice (every sink) | 0.951 | 6002 | +12.4 ± 1.6 (3) | – | 3 of 3 |
| LAQR-E + notice (receiving sink) + notice censoring | 0.891 | 4939 | +14.1 ± 6.4 (3) | – | 3 of 3 |
| LAQR-E + memory + 2 retries + notice + notice censoring | 0.965 | 5326 | +18.7 ± 5.1 (3) | – | 3 of 3 |
| QLFR L = 2 + notice | 0.177 | 2758 | -29.6 ± 5.6 (3) | 1.50 (3) | 0 of 3 |
| QLFR L = 4 + notice | 0.472 | 3527 | -13.3 ± 1.5 (3) | 1.28 (3) | 0 of 3 |
| QLFR L = 8 + notice | 0.727 | 4806 | -1.3 ± 9.6 (3) | 1.04 (3) | 0 of 3 |

