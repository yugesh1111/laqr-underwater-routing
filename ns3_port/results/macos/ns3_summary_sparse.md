# Sparse networks, routing holes and heavy failures

5 sources, 3 m/s, ALOHA, Rician K = 9, 50 rounds of 20 s. d<N>_h<R>: N nodes, node-free sphere of radius R m at the centre (seeds 0–9). s_*: 100 nodes, failures at round 25 (seeds 0–19). * = 95% CI excludes no difference.

## Density and holes

| Configuration | QLFR | QLFR+R | QLFR-SR | QLAR | LAQR-E | LAQR-E + supp. |
|---|---|---|---|---|---|---|
| d60_h0 | 0.251 | 0.427 | 0.456 | 0.113 | 0.467 | 0.469 |
| d60_h200 | 0.162 | 0.296 | 0.328 | 0.067 | 0.314 | 0.347 |
| d100_h0 | 0.536 | 0.751 | 0.796 | 0.308 | 0.793 | 0.795 |
| d100_h200 | 0.440 | 0.640 | 0.720 | 0.222 | 0.688 | 0.700 |
| d150_h0 | 0.719 | 0.880 | 0.893 | 0.424 | 0.908 | 0.920 |
| d150_h200 | 0.697 | 0.872 | 0.892 | 0.392 | 0.896 | 0.903 |

Delivery (points), J per delivered packet and first-node lifetime, LAQR-E variant minus / over baseline:

| Configuration | LAQR variant | vs | Δ delivery | J / packet | First-node life |
|---|---|---|---|---|---|
| d60_h0 | LAQR-E | QLFR | +21.6 ± 4.0* | 0.71× ± 0.06* | 0.71× ± 0.09* |
| d60_h0 | LAQR-E | QLFR-SR | +1.1 ± 3.7 | 0.97× ± 0.04 | 0.98× ± 0.07 |
| d60_h0 | LAQR-E | QLAR | +35.4 ± 4.4* | 0.22× ± 0.04* | 1.32× ± 0.22* |
| d60_h0 | LAQR-E + supp. | QLFR | +21.8 ± 5.4* | 0.69× ± 0.06* | 0.72× ± 0.09* |
| d60_h0 | LAQR-E + supp. | QLFR-SR | +1.3 ± 2.2 | 0.94× ± 0.03* | 0.99× ± 0.05 |
| d60_h0 | LAQR-E + supp. | QLAR | +35.6 ± 4.9* | 0.21× ± 0.04* | 1.33× ± 0.20* |
| d60_h200 | LAQR-E | QLFR | +15.2 ± 5.4* | 0.64× ± 0.13* | 0.77× ± 0.14* |
| d60_h200 | LAQR-E | QLFR-SR | -1.4 ± 4.6 | 1.02× ± 0.13 | 1.03× ± 0.05 |
| d60_h200 | LAQR-E | QLAR | +24.7 ± 5.2* | 0.17× ± 0.06* | 1.36× ± 0.10* |
| d60_h200 | LAQR-E + supp. | QLFR | +18.5 ± 6.4* | 0.59× ± 0.12* | 0.75× ± 0.14* |
| d60_h200 | LAQR-E + supp. | QLFR-SR | +1.9 ± 3.2 | 0.93× ± 0.08 | 1.01× ± 0.05 |
| d60_h200 | LAQR-E + supp. | QLAR | +28.0 ± 5.7* | 0.15× ± 0.04* | 1.33× ± 0.12* |
| d100_h0 | LAQR-E | QLFR | +25.7 ± 4.9* | 0.84× ± 0.04* | 0.76× ± 0.08* |
| d100_h0 | LAQR-E | QLFR-SR | -0.2 ± 1.6 | 0.95× ± 0.02* | 1.02× ± 0.04 |
| d100_h0 | LAQR-E | QLAR | +48.5 ± 4.1* | 0.38× ± 0.03* | 1.11× ± 0.11* |
| d100_h0 | LAQR-E + supp. | QLFR | +25.9 ± 4.0* | 0.82× ± 0.04* | 0.78× ± 0.09* |
| d100_h0 | LAQR-E + supp. | QLFR-SR | -0.0 ± 2.2 | 0.93× ± 0.01* | 1.06× ± 0.04* |
| d100_h0 | LAQR-E + supp. | QLAR | +48.7 ± 3.5* | 0.37× ± 0.03* | 1.15× ± 0.09* |
| d100_h200 | LAQR-E | QLFR | +24.8 ± 4.7* | 0.80× ± 0.08* | 0.71× ± 0.08* |
| d100_h200 | LAQR-E | QLFR-SR | -3.2 ± 2.4* | 0.98× ± 0.04 | 1.02× ± 0.03 |
| d100_h200 | LAQR-E | QLAR | +46.7 ± 4.6* | 0.29× ± 0.03* | 1.16× ± 0.13* |
| d100_h200 | LAQR-E + supp. | QLFR | +26.0 ± 4.7* | 0.76× ± 0.06* | 0.73× ± 0.09* |
| d100_h200 | LAQR-E + supp. | QLFR-SR | -2.0 ± 2.7 | 0.94× ± 0.03* | 1.04× ± 0.04* |
| d100_h200 | LAQR-E + supp. | QLAR | +47.8 ± 6.9* | 0.28× ± 0.03* | 1.20× ± 0.15* |
| d150_h0 | LAQR-E | QLFR | +18.9 ± 2.5* | 0.93× ± 0.03* | 0.79× ± 0.05* |
| d150_h0 | LAQR-E | QLFR-SR | +1.5 ± 0.9* | 1.01× ± 0.03 | 0.97× ± 0.04 |
| d150_h0 | LAQR-E | QLAR | +48.4 ± 3.4* | 0.47× ± 0.03* | 0.98× ± 0.07 |
| d150_h0 | LAQR-E + supp. | QLFR | +20.0 ± 2.5* | 0.89× ± 0.02* | 0.81× ± 0.04* |
| d150_h0 | LAQR-E + supp. | QLFR-SR | +2.6 ± 0.8* | 0.96× ± 0.03* | 0.99× ± 0.03 |
| d150_h0 | LAQR-E + supp. | QLAR | +49.6 ± 3.2* | 0.45× ± 0.03* | 1.01× ± 0.07 |
| d150_h200 | LAQR-E | QLFR | +19.9 ± 2.2* | 0.89× ± 0.03* | 0.79× ± 0.06* |
| d150_h200 | LAQR-E | QLFR-SR | +0.4 ± 2.4 | 0.98× ± 0.03 | 1.02× ± 0.05 |
| d150_h200 | LAQR-E | QLAR | +50.4 ± 5.5* | 0.43× ± 0.05* | 1.14× ± 0.09* |
| d150_h200 | LAQR-E + supp. | QLFR | +20.6 ± 1.5* | 0.86× ± 0.02* | 0.81× ± 0.07* |
| d150_h200 | LAQR-E + supp. | QLFR-SR | +1.1 ± 1.2 | 0.94× ± 0.02* | 1.05× ± 0.03* |
| d150_h200 | LAQR-E + supp. | QLAR | +51.1 ± 5.2* | 0.41× ± 0.05* | 1.17× ± 0.10* |

## Cost of the hole (delivery with the hole minus without, points, paired by seed)

| Nodes | QLFR | QLFR+R | QLFR-SR | QLAR | LAQR-E | LAQR-E + supp. |
|---|---|---|---|---|---|---|
| 60 | -8.9 ± 3.9* | -13.2 ± 6.4* | -12.7 ± 9.0* | -4.6 ± 3.3* | -15.3 ± 7.8* | -12.2 ± 7.6* |
| 100 | -9.6 ± 6.0* | -11.1 ± 4.4* | -7.6 ± 4.7* | -8.7 ± 5.6* | -10.5 ± 5.9* | -9.5 ± 7.2* |
| 150 | -2.2 ± 2.2* | -0.7 ± 2.1 | -0.1 ± 1.1 | -3.2 ± 6.4 | -1.2 ± 2.5 | -1.6 ± 2.2 |

## Heavy failures, 100 nodes (whole run)

| Configuration | QLFR | QLFR+R | QLFR-SR | QLAR | LAQR-E | LAQR-E + supp. |
|---|---|---|---|---|---|---|
| s_none | 0.551 | 0.754 | 0.805 | 0.303 | 0.797 | 0.802 |
| s_kill30 | 0.451 | 0.662 | 0.689 | 0.226 | 0.679 | 0.692 |
| s_kill50 | 0.345 | 0.534 | 0.566 | 0.174 | 0.548 | 0.562 |
| s_sinks3 | 0.487 | 0.705 | 0.755 | 0.251 | 0.741 | 0.752 |

Delivery (points), J per delivered packet and first-node lifetime, LAQR-E variant minus / over baseline:

| Configuration | LAQR variant | vs | Δ delivery | J / packet | First-node life |
|---|---|---|---|---|---|
| s_none | LAQR-E | QLFR | +24.6 ± 3.1* | 0.87× ± 0.03* | 0.75× ± 0.05* |
| s_none | LAQR-E | QLFR-SR | -0.8 ± 1.3 | 0.97× ± 0.02* | 1.02× ± 0.03 |
| s_none | LAQR-E | QLAR | +49.5 ± 2.9* | 0.38× ± 0.02* | 1.07× ± 0.07* |
| s_none | LAQR-E + supp. | QLFR | +25.1 ± 2.8* | 0.84× ± 0.03* | 0.76× ± 0.06* |
| s_none | LAQR-E + supp. | QLFR-SR | -0.3 ± 1.3 | 0.94× ± 0.01* | 1.04× ± 0.03* |
| s_none | LAQR-E + supp. | QLAR | +49.9 ± 2.7* | 0.37× ± 0.01* | 1.09× ± 0.07* |
| s_kill30 | LAQR-E | QLFR | +22.8 ± 4.1* | 0.82× ± 0.02* | 0.77× ± 0.07* |
| s_kill30 | LAQR-E | QLFR-SR | -1.0 ± 1.5 | 0.97× ± 0.02* | 1.02× ± 0.04 |
| s_kill30 | LAQR-E | QLAR | +45.3 ± 4.1* | 0.32× ± 0.02* | 1.17× ± 0.08* |
| s_kill30 | LAQR-E + supp. | QLFR | +24.1 ± 4.2* | 0.79× ± 0.03* | 0.80× ± 0.08* |
| s_kill30 | LAQR-E + supp. | QLFR-SR | +0.3 ± 1.6 | 0.93× ± 0.02* | 1.07× ± 0.04* |
| s_kill30 | LAQR-E + supp. | QLAR | +46.6 ± 4.0* | 0.31× ± 0.02* | 1.22× ± 0.08* |
| s_kill50 | LAQR-E | QLFR | +20.4 ± 3.6* | 0.78× ± 0.04* | 0.75× ± 0.07* |
| s_kill50 | LAQR-E | QLFR-SR | -1.8 ± 2.0 | 0.98× ± 0.03 | 1.01× ± 0.03 |
| s_kill50 | LAQR-E | QLAR | +37.4 ± 3.7* | 0.30× ± 0.02* | 1.24× ± 0.08* |
| s_kill50 | LAQR-E + supp. | QLFR | +21.7 ± 3.6* | 0.75× ± 0.04* | 0.78× ± 0.08* |
| s_kill50 | LAQR-E + supp. | QLFR-SR | -0.5 ± 1.7 | 0.95× ± 0.02* | 1.05× ± 0.03* |
| s_kill50 | LAQR-E + supp. | QLAR | +38.8 ± 3.5* | 0.29× ± 0.02* | 1.29× ± 0.09* |
| s_sinks3 | LAQR-E | QLFR | +25.4 ± 3.1* | 0.84× ± 0.03* | 0.73× ± 0.05* |
| s_sinks3 | LAQR-E | QLFR-SR | -1.4 ± 1.1* | 0.98× ± 0.02* | 1.03× ± 0.02* |
| s_sinks3 | LAQR-E | QLAR | +49.0 ± 3.5* | 0.35× ± 0.02* | 1.03× ± 0.06 |
| s_sinks3 | LAQR-E + supp. | QLFR | +26.5 ± 3.1* | 0.80× ± 0.03* | 0.75× ± 0.06* |
| s_sinks3 | LAQR-E + supp. | QLFR-SR | -0.3 ± 1.3 | 0.94× ± 0.01* | 1.05× ± 0.02* |
| s_sinks3 | LAQR-E + supp. | QLAR | +50.1 ± 3.4* | 0.34× ± 0.02* | 1.05× ± 0.07 |

## Heavy failures: delivery in rounds 25–49, and loss against no event (points, paired by seed)

| Event | QLFR | QLFR+R | QLFR-SR | QLAR | LAQR-E | LAQR-E + supp. |
|---|---|---|---|---|---|---|
| s_kill30 | 0.369 (-20.0 ± 2.2*) | 0.573 (-18.5 ± 3.4*) | 0.598 (-23.2 ± 4.7*) | 0.194 (-15.3 ± 2.3*) | 0.593 (-23.6 ± 3.5*) | 0.607 (-22.0 ± 4.0*) |
| s_kill50 | 0.156 (-41.3 ± 2.8*) | 0.318 (-44.1 ± 4.6*) | 0.352 (-47.8 ± 4.6*) | 0.090 (-25.8 ± 1.7*) | 0.331 (-49.8 ± 4.3*) | 0.347 (-48.0 ± 3.4*) |
| s_sinks3 | 0.440 (-12.8 ± 3.0*) | 0.659 (-9.9 ± 4.2*) | 0.730 (-10.0 ± 3.2*) | 0.244 (-10.3 ± 2.7*) | 0.718 (-11.2 ± 3.6*) | 0.728 (-10.0 ± 2.4*) |

## Heavy failures: LAQR-E variant minus baseline, rounds 25–49 (points)

| Event | LAQR variant | vs QLFR | vs QLFR-SR | vs QLAR |
|---|---|---|---|---|
| s_kill30 | LAQR-E | +22.4 ± 6.3* | -0.4 ± 2.1 | +39.9 ± 6.0* |
| s_kill30 | LAQR-E + supp. | +23.8 ± 6.7* | +1.0 ± 2.0 | +41.3 ± 5.9* |
| s_kill50 | LAQR-E | +17.6 ± 5.6* | -2.0 ± 2.9 | +24.1 ± 5.6* |
| s_kill50 | LAQR-E + supp. | +19.1 ± 5.5* | -0.5 ± 2.8 | +25.7 ± 5.2* |
| s_sinks3 | LAQR-E | +27.7 ± 5.0* | -1.2 ± 2.1 | +47.3 ± 5.1* |
| s_sinks3 | LAQR-E + supp. | +28.7 ± 4.7* | -0.2 ± 2.0 | +48.3 ± 4.9* |
