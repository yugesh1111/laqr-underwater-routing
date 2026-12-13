# Ablation of LAQR-E at the measured fading level (Rician K = 9)

Evaluation seeds 0–9, 8 scenarios, ALOHA, Linux build (all variants on one platform). Ratios are the later step / the earlier (cumulative) or the variant / full LAQR-E (leave-one-out). Bold Δ = significant after Holm.

## Absolute means (all 8 scenarios pooled)

| Variant | PDR | Energy (J) | J per packet | First-node life (s) | Half-node life (s) | Delay p50 (s) | Delay p99 (s) | Energy fairness (Jain) |
|---|---|---|---|---|---|---|---|---|
| QLFR as published | 0.800 | 4097 | 27.2 | 52361 | 79735 | 2.10 | 4.92 | 0.953 |
| + per-hop lists (beacon estimates) | 0.265 | 2424 | 55.4 | 94189 | 128778 | 0.91 | 1.53 | 0.977 |
| + rank-attributed estimator | 0.656 | 3404 | 28.4 | 64886 | 94570 | 1.77 | 4.24 | 0.964 |
| + beacons every 2nd round | 0.564 | 2259 | 23.2 | 94424 | 142902 | 1.82 | 4.18 | 0.956 |
| + link-survival model | 0.600 | 2341 | 21.9 | 90575 | 138322 | 1.89 | 4.39 | 0.955 |
| + one retry (fixed timeout) | 0.890 | 3763 | 21.2 | 54273 | 90596 | 2.70 | 6.90 | 0.930 |
| + random retry delay (= LAQR-E) | 0.909 | 3989 | 21.9 | 51109 | 87102 | 2.78 | 7.94 | 0.922 |
| + spurious-retry suppression | 0.914 | 3654 | 19.9 | 56480 | 95296 | 2.68 | 8.10 | 0.927 |
| LAQR-E without the estimator | 0.442 | 2030 | 25.6 | 99226 | 156102 | 2.12 | 5.48 | 0.957 |
| LAQR-E without per-hop lists (= QLFR-SR) | 0.879 | 3948 | 22.6 | 50452 | 87925 | 2.65 | 7.53 | 0.919 |
| LAQR-E without sparse beacons | 0.918 | 5351 | 29.5 | 39970 | 63438 | 2.75 | 7.71 | 0.938 |
| LAQR-E without the retry | 0.600 | 2341 | 21.9 | 90575 | 138322 | 1.89 | 4.39 | 0.955 |
| LAQR-E without the survival model | 0.901 | 3902 | 21.5 | 52634 | 89322 | 2.79 | 8.00 | 0.925 |
| QLFR + retry + random delay (QLFR+R) | 0.875 | 5055 | 29.9 | 42243 | 66307 | 2.60 | 7.36 | 0.941 |

## A. Cumulative: what each part adds

Holm correction over 72 delivery comparisons. Per step: mean over the 8 scenarios, and the number of scenarios where the difference is significant.

| Step | Δ delivery (points), mean | higher / lower (Holm) | Energy ratio, mean | Energy lower / higher | J per delivered packet | First-node lifetime | Half-node lifetime | Delay p99 |
|---|---|---|---|---|---|---|---|---|
| + per-hop lists (beacon estimates) vs QLFR as published | -53.5 | 0 / 8 | 0.61× | 8 / 0 | 2.03× | 1.87× | 1.66× | 0.34× |
| + rank-attributed estimator vs + per-hop lists (beacon estimates) | +39.1 | 8 / 0 | 1.39× | 0 / 8 | 0.54× | 0.68× | 0.73× | 2.79× |
| + beacons every 2nd round vs + rank-attributed estimator | -9.2 | 0 / 5 | 0.66× | 8 / 0 | 0.79× | 1.45× | 1.50× | 1.01× |
| + link-survival model vs + beacons every 2nd round | +3.7 | 3 / 0 | 1.04× | 0 / 8 | 0.97× | 0.96× | 0.97× | 1.07× |
| + one retry (fixed timeout) vs + link-survival model | +29.0 | 8 / 0 | 1.58× | 0 / 8 | 1.07× | 0.59× | 0.64× | 1.58× |
| + random retry delay (= LAQR-E) vs + one retry (fixed timeout) | +1.9 | 3 / 0 | 1.05× | 0 / 6 | 1.03× | 0.93× | 0.96× | 1.18× |
| + spurious-retry suppression vs + random retry delay (= LAQR-E) | +0.6 | 2 / 0 | 0.91× | 8 / 0 | 0.91× | 1.10× | 1.09× | 1.03× |
| + rank-attributed estimator vs QLFR as published | -14.4 | 0 / 8 | 0.83× | 8 / 0 | 1.02× | 1.24× | 1.19× | 0.86× |
| + random retry delay (= LAQR-E) vs QLFR as published | +10.9 | 7 / 0 | 0.95× | 5 / 2 | 0.84× | 0.95× | 1.06× | 1.67× |

Per scenario (Δ delivery in points, paired 95% CI; energy ratio):

| Step | Density, spread-out | Density, simultaneous | 1 source | 2 sources | 5 sources | 10 sources | 1 m/s | 5 m/s |
|---|---|---|---|---|---|---|---|---|
| + per-hop lists (beacon estimates) | **-51.4** (0.57×) | **-57.2** (0.57×) | **-48.0** (0.82×) | **-56.4** (0.72×) | **-56.9** (0.55×) | **-44.0** (0.53×) | **-61.0** (0.55×) | **-53.4** (0.56×) |
| + rank-attributed estimator | **+37.3** (1.41×) | **+40.6** (1.43×) | **+29.4** (1.05×) | **+37.7** (1.15×) | **+43.6** (1.48×) | **+37.4** (1.70×) | **+48.0** (1.49×) | **+38.8** (1.45×) |
| + beacons every 2nd round | **-6.4** (0.67×) | **-5.4** (0.67×) | **-23.8** (0.62×) | -10.1 (0.64×) | **-9.1** (0.66×) | -2.9 (0.70×) | +1.1 (0.68×) | **-16.8** (0.64×) |
| + link-survival model | **+4.1** (1.05×) | **+3.8** (1.04×) | +6.6 (1.03×) | +3.4 (1.03×) | +5.4 (1.06×) | +1.2 (1.02×) | -0.2 (1.02×) | **+5.0** (1.04×) |
| + one retry (fixed timeout) | **+26.5** (1.64×) | **+32.9** (1.70×) | **+43.4** (1.26×) | **+32.0** (1.49×) | **+24.5** (1.62×) | **+21.2** (1.67×) | **+21.6** (1.59×) | **+29.6** (1.69×) |
| + random retry delay (= LAQR-E) | **+2.4** (1.06×) | **+3.7** (1.05×) | -2.2 (1.02×) | -0.0 (1.02×) | +2.1 (1.07×) | **+6.1** (1.12×) | +1.1 (1.04×) | +1.6 (1.04×) |
| + spurious-retry suppression | **+1.4** (0.91×) | +0.4 (0.91×) | -1.8 (0.92×) | -1.4 (0.88×) | +0.5 (0.90×) | +2.9 (0.95×) | +0.2 (0.92×) | **+2.4** (0.91×) |
| + rank-attributed estimator | **-14.1** (0.80×) | **-16.6** (0.81×) | **-18.6** (0.87×) | **-18.7** (0.82×) | **-13.3** (0.82×) | **-6.6** (0.90×) | **-13.1** (0.82×) | **-14.6** (0.81×) |
| + random retry delay (= LAQR-E) | **+12.5** (0.98×) | **+18.5** (1.02×) | +5.4 (0.71×) | **+6.6** (0.82×) | **+9.6** (0.99×) | **+19.0** (1.19×) | **+10.6** (0.95×) | **+4.8** (0.96×) |

## B. Leave one out: what LAQR-E loses without each part

Holm correction over 48 delivery comparisons. Per step: mean over the 8 scenarios, and the number of scenarios where the difference is significant.

| Step | Δ delivery (points), mean | higher / lower (Holm) | Energy ratio, mean | Energy lower / higher | J per delivered packet | First-node lifetime | Half-node lifetime | Delay p99 |
|---|---|---|---|---|---|---|---|---|
| LAQR-E without the estimator vs + random retry delay (= LAQR-E) | -46.6 | 0 / 8 | 0.54× | 8 / 0 | 1.12× | 2.10× | 1.91× | 0.72× |
| LAQR-E without per-hop lists (= QLFR-SR) vs + random retry delay (= LAQR-E) | -2.9 | 0 / 5 | 0.99× | 2 / 3 | 1.02× | 0.99× | 1.01× | 0.94× |
| LAQR-E without sparse beacons vs + random retry delay (= LAQR-E) | +1.0 | 1 / 0 | 1.36× | 0 / 8 | 1.34× | 0.80× | 0.74× | 0.97× |
| LAQR-E without the retry vs + random retry delay (= LAQR-E) | -30.8 | 0 / 8 | 0.61× | 8 / 0 | 0.94× | 1.85× | 1.65× | 0.56× |
| LAQR-E without the survival model vs + random retry delay (= LAQR-E) | -0.8 | 0 / 1 | 0.98× | 6 / 0 | 0.98× | 1.03× | 1.02× | 1.02× |
| QLFR + retry + random delay (QLFR+R) vs + random retry delay (= LAQR-E) | -3.4 | 0 / 6 | 1.29× | 0 / 8 | 1.33× | 0.85× | 0.78× | 0.92× |

Per scenario (Δ delivery in points, paired 95% CI; energy ratio):

| Step | Density, spread-out | Density, simultaneous | 1 source | 2 sources | 5 sources | 10 sources | 1 m/s | 5 m/s |
|---|---|---|---|---|---|---|---|---|
| LAQR-E without the estimator | **-46.0** (0.50×) | **-49.8** (0.50×) | **-45.2** (0.77×) | **-42.7** (0.64×) | **-47.9** (0.48×) | **-48.1** (0.43×) | **-48.1** (0.49×) | **-45.2** (0.50×) |
| LAQR-E without per-hop lists (= QLFR-SR) | **-1.8** (0.98×) | **-1.3** (1.01×) | -5.6 (1.04×) | **-6.6** (0.97×) | **-3.3** (0.98×) | +0.1 (1.02×) | **-5.6** (0.88×) | +0.7 (1.04×) |
| LAQR-E without sparse beacons | -0.5 (1.32×) | -0.9 (1.36×) | +2.8 (1.46×) | +1.4 (1.39×) | +1.0 (1.33×) | -0.6 (1.25×) | -1.0 (1.36×) | **+5.4** (1.39×) |
| LAQR-E without the retry | **-28.9** (0.58×) | **-36.6** (0.56×) | **-41.2** (0.77×) | **-32.0** (0.66×) | **-26.6** (0.58×) | **-27.3** (0.53×) | **-22.7** (0.60×) | **-31.2** (0.57×) |
| LAQR-E without the survival model | -0.8 (0.98×) | **-1.0** (0.98×) | -0.8 (0.98×) | -0.8 (0.94×) | -1.6 (0.97×) | -0.3 (0.99×) | -0.5 (0.98×) | -0.5 (0.98×) |
| QLFR + retry + random delay (QLFR+R) | **-3.5** (1.22×) | **-2.7** (1.29×) | **-5.6** (1.48×) | **-6.1** (1.34×) | **-4.2** (1.19×) | -0.0 (1.26×) | **-5.8** (1.24×) | +0.6 (1.27×) |

