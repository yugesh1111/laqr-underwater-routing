# Sparse networks, routing holes and heavy failures

5 sources, 3 m/s, ALOHA, Rician K = 9, 50 rounds of 20 s. d<N>_h<R>: N nodes, node-free sphere of radius R m at the centre (seeds 0–9). s_*: 100 nodes, failures at round 25 (seeds 0–19). * = 95% CI excludes no difference.

## Density and holes

| Configuration | QLFR | QLFR+R | QLFR-SR | QLAR | LAQR-E | LAQR-E + supp. |
|---|---|---|---|---|---|---|
| d60_h0 | 0.246 | 0.441 | 0.460 | 0.099 | 0.454 | 0.455 |
| d60_h200 | 0.150 | 0.294 | 0.354 | 0.089 | 0.347 | 0.370 |
| d100_h0 | 0.543 | 0.760 | 0.809 | 0.289 | 0.800 | 0.828 |
| d100_h200 | 0.445 | 0.650 | 0.695 | 0.221 | 0.666 | 0.686 |
| d150_h0 | 0.724 | 0.877 | 0.891 | 0.424 | 0.901 | 0.913 |
| d150_h200 | 0.714 | 0.866 | 0.885 | 0.390 | 0.898 | 0.900 |

Delivery (points), J per delivered packet and first-node lifetime, LAQR-E variant minus / over baseline:

| Configuration | LAQR variant | vs | Δ delivery | J / packet | First-node life |
|---|---|---|---|---|---|
| d60_h0 | LAQR-E | QLFR | +20.7 ± 7.4* | 0.68× ± 0.08* | 0.80× ± 0.06* |
| d60_h0 | LAQR-E | QLFR-SR | -0.7 ± 3.3 | 1.00× ± 0.06 | 1.01× ± 0.05 |
| d60_h0 | LAQR-E | QLAR | +35.4 ± 5.8* | 0.20× ± 0.03* | 1.40× ± 0.16* |
| d60_h0 | LAQR-E + supp. | QLFR | +20.8 ± 5.9* | 0.67× ± 0.06* | 0.79× ± 0.05* |
| d60_h0 | LAQR-E + supp. | QLFR-SR | -0.6 ± 2.8 | 0.99× ± 0.05 | 1.00× ± 0.06 |
| d60_h0 | LAQR-E + supp. | QLAR | +35.6 ± 4.5* | 0.19× ± 0.03* | 1.38× ± 0.13* |
| d60_h200 | LAQR-E | QLFR | +19.7 ± 4.6* | 0.49× ± 0.12* | 0.87× ± 0.16 |
| d60_h200 | LAQR-E | QLFR-SR | -0.8 ± 3.0 | 1.01× ± 0.05 | 0.98× ± 0.05 |
| d60_h200 | LAQR-E | QLAR | +25.8 ± 4.5* | 0.20× ± 0.06* | 1.42× ± 0.15* |
| d60_h200 | LAQR-E + supp. | QLFR | +22.1 ± 5.0* | 0.46× ± 0.11* | 0.86× ± 0.17 |
| d60_h200 | LAQR-E + supp. | QLFR-SR | +1.6 ± 2.2 | 0.94× ± 0.03* | 0.97× ± 0.06 |
| d60_h200 | LAQR-E + supp. | QLAR | +28.1 ± 5.0* | 0.18× ± 0.06* | 1.40× ± 0.19* |
| d100_h0 | LAQR-E | QLFR | +25.7 ± 2.5* | 0.85× ± 0.03* | 0.75× ± 0.06* |
| d100_h0 | LAQR-E | QLFR-SR | -0.9 ± 1.9 | 0.97× ± 0.02* | 1.03× ± 0.05 |
| d100_h0 | LAQR-E | QLAR | +51.1 ± 3.6* | 0.35× ± 0.02* | 1.13× ± 0.15 |
| d100_h0 | LAQR-E + supp. | QLFR | +28.5 ± 1.8* | 0.80× ± 0.03* | 0.77× ± 0.06* |
| d100_h0 | LAQR-E + supp. | QLFR-SR | +1.9 ± 1.5* | 0.91× ± 0.03* | 1.05× ± 0.05 |
| d100_h0 | LAQR-E + supp. | QLAR | +54.0 ± 3.1* | 0.33× ± 0.02* | 1.15× ± 0.15* |
| d100_h200 | LAQR-E | QLFR | +22.1 ± 6.2* | 0.81× ± 0.06* | 0.74× ± 0.09* |
| d100_h200 | LAQR-E | QLFR-SR | -2.9 ± 2.5* | 0.97× ± 0.03 | 1.05× ± 0.05 |
| d100_h200 | LAQR-E | QLAR | +44.5 ± 4.5* | 0.31× ± 0.04* | 1.27× ± 0.18* |
| d100_h200 | LAQR-E + supp. | QLFR | +24.1 ± 6.3* | 0.79× ± 0.06* | 0.74× ± 0.08* |
| d100_h200 | LAQR-E + supp. | QLFR-SR | -0.9 ± 2.4 | 0.94× ± 0.04* | 1.05× ± 0.03* |
| d100_h200 | LAQR-E + supp. | QLAR | +46.5 ± 5.5* | 0.30× ± 0.04* | 1.27× ± 0.16* |
| d150_h0 | LAQR-E | QLFR | +17.8 ± 2.7* | 0.95× ± 0.04* | 0.79× ± 0.07* |
| d150_h0 | LAQR-E | QLFR-SR | +1.0 ± 1.6 | 1.00× ± 0.04 | 1.02× ± 0.07 |
| d150_h0 | LAQR-E | QLAR | +47.8 ± 3.6* | 0.49× ± 0.03* | 0.96× ± 0.09 |
| d150_h0 | LAQR-E + supp. | QLFR | +19.0 ± 2.5* | 0.88× ± 0.03* | 0.82× ± 0.05* |
| d150_h0 | LAQR-E + supp. | QLFR-SR | +2.2 ± 0.8* | 0.92× ± 0.03* | 1.07× ± 0.05* |
| d150_h0 | LAQR-E + supp. | QLAR | +49.0 ± 3.0* | 0.45× ± 0.03* | 1.00× ± 0.08 |
| d150_h200 | LAQR-E | QLFR | +18.4 ± 1.9* | 0.93× ± 0.03* | 0.80× ± 0.12* |
| d150_h200 | LAQR-E | QLFR-SR | +1.2 ± 1.6 | 0.97× ± 0.03 | 1.02× ± 0.05 |
| d150_h200 | LAQR-E | QLAR | +50.8 ± 4.6* | 0.42× ± 0.04* | 1.12× ± 0.17 |
| d150_h200 | LAQR-E + supp. | QLFR | +18.6 ± 2.6* | 0.88× ± 0.02* | 0.82× ± 0.11* |
| d150_h200 | LAQR-E + supp. | QLFR-SR | +1.5 ± 1.4* | 0.93× ± 0.04* | 1.05× ± 0.06 |
| d150_h200 | LAQR-E + supp. | QLAR | +51.0 ± 4.7* | 0.40× ± 0.04* | 1.15× ± 0.16 |

## Cost of the hole (delivery with the hole minus without, points, paired by seed)

| Nodes | QLFR | QLFR+R | QLFR-SR | QLAR | LAQR-E | LAQR-E + supp. |
|---|---|---|---|---|---|---|
| 60 | -9.7 ± 4.3* | -14.7 ± 4.8* | -10.6 ± 9.0* | -1.0 ± 4.1 | -10.7 ± 8.7* | -8.4 ± 7.0* |
| 100 | -9.8 ± 4.0* | -11.0 ± 6.0* | -11.4 ± 3.8* | -6.8 ± 4.5* | -13.4 ± 4.9* | -14.2 ± 5.1* |
| 150 | -1.0 ± 4.5 | -1.1 ± 2.6 | -0.6 ± 1.8 | -3.4 ± 5.9 | -0.4 ± 4.3 | -1.3 ± 3.3 |

## Heavy failures, 100 nodes (whole run)

| Configuration | QLFR | QLFR+R | QLFR-SR | QLAR | LAQR-E | LAQR-E + supp. |
|---|---|---|---|---|---|---|
| s_none | 0.540 | 0.747 | 0.803 | 0.295 | 0.792 | 0.815 |
| s_kill30 | 0.433 | 0.634 | 0.700 | 0.213 | 0.687 | 0.701 |
| s_kill50 | 0.339 | 0.520 | 0.579 | 0.174 | 0.547 | 0.556 |
| s_sinks3 | 0.481 | 0.679 | 0.749 | 0.241 | 0.739 | 0.747 |

Delivery (points), J per delivered packet and first-node lifetime, LAQR-E variant minus / over baseline:

| Configuration | LAQR variant | vs | Δ delivery | J / packet | First-node life |
|---|---|---|---|---|---|
| s_none | LAQR-E | QLFR | +25.2 ± 2.4* | 0.86× ± 0.03* | 0.73× ± 0.04* |
| s_none | LAQR-E | QLFR-SR | -1.1 ± 1.2 | 0.97× ± 0.01* | 1.05× ± 0.03* |
| s_none | LAQR-E | QLAR | +49.7 ± 3.1* | 0.37× ± 0.02* | 1.08× ± 0.09 |
| s_none | LAQR-E + supp. | QLFR | +27.5 ± 2.4* | 0.81× ± 0.02* | 0.74× ± 0.04* |
| s_none | LAQR-E + supp. | QLFR-SR | +1.2 ± 1.1* | 0.91× ± 0.02* | 1.07× ± 0.04* |
| s_none | LAQR-E + supp. | QLAR | +52.0 ± 3.2* | 0.35× ± 0.02* | 1.10× ± 0.09* |
| s_kill30 | LAQR-E | QLFR | +25.5 ± 3.2* | 0.80× ± 0.03* | 0.74× ± 0.06* |
| s_kill30 | LAQR-E | QLFR-SR | -1.3 ± 1.8 | 0.98× ± 0.02* | 1.05× ± 0.03* |
| s_kill30 | LAQR-E | QLAR | +47.4 ± 3.0* | 0.30× ± 0.02* | 1.21× ± 0.11* |
| s_kill30 | LAQR-E + supp. | QLFR | +26.8 ± 3.1* | 0.76× ± 0.02* | 0.77× ± 0.06* |
| s_kill30 | LAQR-E + supp. | QLFR-SR | +0.0 ± 1.8 | 0.93× ± 0.02* | 1.09× ± 0.03* |
| s_kill30 | LAQR-E + supp. | QLAR | +48.7 ± 2.7* | 0.29× ± 0.02* | 1.27× ± 0.12* |
| s_kill50 | LAQR-E | QLFR | +20.8 ± 3.3* | 0.77× ± 0.05* | 0.76× ± 0.08* |
| s_kill50 | LAQR-E | QLFR-SR | -3.2 ± 1.6* | 1.01× ± 0.03 | 1.05× ± 0.03* |
| s_kill50 | LAQR-E | QLAR | +37.4 ± 2.8* | 0.30× ± 0.02* | 1.32× ± 0.12* |
| s_kill50 | LAQR-E + supp. | QLFR | +21.6 ± 3.5* | 0.74× ± 0.05* | 0.78× ± 0.08* |
| s_kill50 | LAQR-E + supp. | QLFR-SR | -2.3 ± 1.9* | 0.96× ± 0.03* | 1.08× ± 0.04* |
| s_kill50 | LAQR-E + supp. | QLAR | +38.2 ± 3.1* | 0.28× ± 0.02* | 1.36× ± 0.12* |
| s_sinks3 | LAQR-E | QLFR | +25.7 ± 2.6* | 0.84× ± 0.03* | 0.71× ± 0.05* |
| s_sinks3 | LAQR-E | QLFR-SR | -1.1 ± 1.6 | 0.98× ± 0.02 | 1.05× ± 0.03* |
| s_sinks3 | LAQR-E | QLAR | +49.8 ± 2.6* | 0.34× ± 0.02* | 1.07× ± 0.08 |
| s_sinks3 | LAQR-E + supp. | QLFR | +26.6 ± 2.8* | 0.81× ± 0.03* | 0.73× ± 0.05* |
| s_sinks3 | LAQR-E + supp. | QLFR-SR | -0.2 ± 1.8 | 0.94× ± 0.02* | 1.08× ± 0.04* |
| s_sinks3 | LAQR-E + supp. | QLAR | +50.6 ± 2.7* | 0.32× ± 0.02* | 1.10× ± 0.11 |

## Heavy failures: delivery in rounds 25–49, and loss against no event (points, paired by seed)

| Event | QLFR | QLFR+R | QLFR-SR | QLAR | LAQR-E | LAQR-E + supp. |
|---|---|---|---|---|---|---|
| s_kill30 | 0.338 (-21.5 ± 3.3*) | 0.537 (-22.7 ± 3.1*) | 0.615 (-20.5 ± 3.0*) | 0.169 (-16.2 ± 2.7*) | 0.611 (-20.9 ± 3.5*) | 0.628 (-22.8 ± 3.7*) |
| s_kill50 | 0.152 (-40.1 ± 2.9*) | 0.311 (-45.3 ± 2.9*) | 0.372 (-44.8 ± 2.9*) | 0.090 (-24.2 ± 3.2*) | 0.331 (-48.9 ± 3.3*) | 0.338 (-51.8 ± 4.5*) |
| s_sinks3 | 0.436 (-11.7 ± 3.5*) | 0.628 (-13.6 ± 3.7*) | 0.713 (-10.7 ± 4.1*) | 0.224 (-10.7 ± 4.0*) | 0.713 (-10.6 ± 3.1*) | 0.720 (-13.5 ± 3.8*) |

## Heavy failures: LAQR-E variant minus baseline, rounds 25–49 (points)

| Event | LAQR variant | vs QLFR | vs QLFR-SR | vs QLAR |
|---|---|---|---|---|
| s_kill30 | LAQR-E | +27.2 ± 4.5* | -0.4 ± 2.8 | +44.2 ± 4.8* |
| s_kill30 | LAQR-E + supp. | +28.9 ± 4.8* | +1.2 ± 2.8 | +45.8 ± 4.5* |
| s_kill50 | LAQR-E | +17.9 ± 5.1* | -4.2 ± 2.4* | +24.1 ± 4.4* |
| s_kill50 | LAQR-E + supp. | +18.6 ± 5.7* | -3.5 ± 3.0* | +24.8 ± 5.0* |
| s_sinks3 | LAQR-E | +27.7 ± 3.9* | +0.0 ± 1.8 | +48.9 ± 4.7* |
| s_sinks3 | LAQR-E + supp. | +28.4 ± 4.3* | +0.8 ± 2.3 | +49.6 ± 4.6* |
