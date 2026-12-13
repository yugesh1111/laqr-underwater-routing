# Ablation of LAQR-E at the measured fading level (Rician K = 9)

Evaluation seeds 0–9, 8 scenarios, ALOHA, macOS build (all variants on one platform). Ratios are the later step / the earlier (cumulative) or the variant / full LAQR-E (leave-one-out). Bold Δ = significant after Holm.

## Absolute means (all 8 scenarios pooled)

| Variant | PDR | Energy (J) | J per packet | First-node life (s) | Half-node life (s) | Delay p50 (s) | Delay p99 (s) | Energy fairness (Jain) |
|---|---|---|---|---|---|---|---|---|
| QLFR as published | 0.794 | 4097 | 27.4 | 52014 | 79387 | 2.09 | 4.93 | 0.952 |
| + per-hop lists (beacon estimates) | 0.262 | 2433 | 56.1 | 93656 | 128060 | 0.92 | 1.53 | 0.977 |
| + rank-attributed estimator | 0.644 | 3414 | 29.1 | 65209 | 94477 | 1.76 | 4.26 | 0.962 |
| + beacons every 2nd round | 0.553 | 2238 | 23.2 | 95887 | 144539 | 1.80 | 4.18 | 0.957 |
| + link-survival model | 0.598 | 2333 | 21.8 | 91400 | 139267 | 1.90 | 4.37 | 0.955 |
| + one retry (fixed timeout) | 0.887 | 3749 | 21.3 | 53975 | 90851 | 2.70 | 6.96 | 0.929 |
| + random retry delay (= LAQR-E) | 0.908 | 3985 | 21.9 | 50940 | 87471 | 2.76 | 7.74 | 0.921 |
| + spurious-retry suppression | 0.916 | 3651 | 19.9 | 56477 | 94941 | 2.70 | 8.19 | 0.927 |
| LAQR-E without the estimator | 0.439 | 2019 | 25.5 | 100254 | 156966 | 2.11 | 5.41 | 0.957 |
| LAQR-E without per-hop lists (= QLFR-SR) | 0.879 | 3927 | 22.7 | 50320 | 87886 | 2.63 | 7.41 | 0.918 |
| LAQR-E without sparse beacons | 0.916 | 5385 | 29.7 | 39720 | 63129 | 2.76 | 7.72 | 0.937 |
| LAQR-E without the retry | 0.598 | 2333 | 21.8 | 91400 | 139267 | 1.90 | 4.37 | 0.955 |
| LAQR-E without the survival model | 0.900 | 3873 | 21.4 | 52974 | 89945 | 2.75 | 7.89 | 0.924 |
| QLFR + retry + random delay (QLFR+R) | 0.875 | 5101 | 30.2 | 41608 | 65511 | 2.61 | 7.48 | 0.939 |

## A. Cumulative: what each part adds

Holm correction over 72 delivery comparisons. Per step: mean over the 8 scenarios, and the number of scenarios where the difference is significant.

| Step | Δ delivery (points), mean | higher / lower (Holm) | Energy ratio, mean | Energy lower / higher | J per delivered packet | First-node lifetime | Half-node lifetime | Delay p99 |
|---|---|---|---|---|---|---|---|---|
| + per-hop lists (beacon estimates) vs QLFR as published | -53.2 | 0 / 8 | 0.61× | 8 / 0 | 2.01× | 1.86× | 1.66× | 0.34× |
| + rank-attributed estimator vs + per-hop lists (beacon estimates) | +38.2 | 8 / 0 | 1.39× | 0 / 8 | 0.55× | 0.69× | 0.73× | 2.80× |
| + beacons every 2nd round vs + rank-attributed estimator | -9.1 | 0 / 6 | 0.65× | 8 / 0 | 0.78× | 1.47× | 1.52× | 1.01× |
| + link-survival model vs + beacons every 2nd round | +4.5 | 4 / 0 | 1.04× | 0 / 8 | 0.96× | 0.95× | 0.96× | 1.06× |
| + one retry (fixed timeout) vs + link-survival model | +28.9 | 8 / 0 | 1.58× | 0 / 8 | 1.07× | 0.58× | 0.64× | 1.60× |
| + random retry delay (= LAQR-E) vs + one retry (fixed timeout) | +2.1 | 3 / 0 | 1.06× | 0 / 7 | 1.03× | 0.93× | 0.96× | 1.12× |
| + spurious-retry suppression vs + random retry delay (= LAQR-E) | +0.8 | 1 / 0 | 0.92× | 8 / 0 | 0.91× | 1.10× | 1.09× | 1.09× |
| + rank-attributed estimator vs QLFR as published | -15.0 | 0 / 8 | 0.83× | 8 / 0 | 1.04× | 1.25× | 1.19× | 0.87× |
| + random retry delay (= LAQR-E) vs QLFR as published | +11.3 | 8 / 0 | 0.95× | 5 / 1 | 0.83× | 0.95× | 1.07× | 1.59× |

Per scenario (Δ delivery in points, paired 95% CI; energy ratio):

| Step | Density, spread-out | Density, simultaneous | 1 source | 2 sources | 5 sources | 10 sources | 1 m/s | 5 m/s |
|---|---|---|---|---|---|---|---|---|
| + per-hop lists (beacon estimates) | **-50.1** (0.57×) | **-56.6** (0.57×) | **-52.6** (0.82×) | **-56.0** (0.72×) | **-54.2** (0.56×) | **-42.8** (0.53×) | **-58.8** (0.56×) | **-54.5** (0.56×) |
| + rank-attributed estimator | **+36.9** (1.41×) | **+40.9** (1.44×) | **+30.0** (1.05×) | **+36.2** (1.13×) | **+39.0** (1.46×) | **+36.3** (1.71×) | **+46.7** (1.50×) | **+39.5** (1.44×) |
| + beacons every 2nd round | **-6.4** (0.67×) | **-5.9** (0.67×) | **-16.2** (0.63×) | **-15.6** (0.63×) | **-6.5** (0.66×) | -2.4 (0.68×) | -1.7 (0.66×) | **-18.4** (0.63×) |
| + link-survival model | **+3.3** (1.04×) | **+2.8** (1.04×) | +4.2 (1.01×) | +9.6 (1.04×) | +3.5 (1.04×) | +1.2 (1.02×) | **+3.9** (1.04×) | **+7.4** (1.09×) |
| + one retry (fixed timeout) | **+27.1** (1.64×) | **+32.7** (1.69×) | **+41.2** (1.27×) | **+32.5** (1.49×) | **+26.1** (1.65×) | **+20.9** (1.66×) | **+20.6** (1.58×) | **+29.9** (1.68×) |
| + random retry delay (= LAQR-E) | **+1.9** (1.06×) | **+4.3** (1.07×) | -0.6 (1.01×) | -0.2 (1.03×) | +2.0 (1.06×) | **+5.4** (1.12×) | +1.6 (1.04×) | +2.5 (1.06×) |
| + spurious-retry suppression | +0.9 (0.90×) | +1.2 (0.91×) | -1.4 (0.93×) | +1.5 (0.91×) | +0.5 (0.90×) | **+4.3** (0.95×) | +0.1 (0.93×) | -0.4 (0.89×) |
| + rank-attributed estimator | **-13.2** (0.80×) | **-15.7** (0.81×) | **-22.6** (0.86×) | **-19.8** (0.81×) | **-15.2** (0.82×) | **-6.4** (0.91×) | **-12.2** (0.83×) | **-15.0** (0.81×) |
| + random retry delay (= LAQR-E) | **+12.7** (0.98×) | **+18.3** (1.01×) | **+6.0** (0.71×) | **+6.5** (0.82×) | **+10.0** (0.99×) | **+18.7** (1.19×) | **+12.2** (0.94×) | **+6.3** (0.98×) |

## B. Leave one out: what LAQR-E loses without each part

Holm correction over 48 delivery comparisons. Per step: mean over the 8 scenarios, and the number of scenarios where the difference is significant.

| Step | Δ delivery (points), mean | higher / lower (Holm) | Energy ratio, mean | Energy lower / higher | J per delivered packet | First-node lifetime | Half-node lifetime | Delay p99 |
|---|---|---|---|---|---|---|---|---|
| LAQR-E without the estimator vs + random retry delay (= LAQR-E) | -46.9 | 0 / 8 | 0.54× | 8 / 0 | 1.12× | 2.14× | 1.92× | 0.73× |
| LAQR-E without per-hop lists (= QLFR-SR) vs + random retry delay (= LAQR-E) | -2.9 | 0 / 5 | 0.99× | 3 / 2 | 1.02× | 1.00× | 1.01× | 0.95× |
| LAQR-E without sparse beacons vs + random retry delay (= LAQR-E) | +0.9 | 1 / 0 | 1.37× | 0 / 8 | 1.35× | 0.79× | 0.73× | 0.99× |
| LAQR-E without the retry vs + random retry delay (= LAQR-E) | -31.0 | 0 / 8 | 0.61× | 8 / 0 | 0.94× | 1.88× | 1.66× | 0.57× |
| LAQR-E without the survival model vs + random retry delay (= LAQR-E) | -0.7 | 0 / 0 | 0.97× | 8 / 0 | 0.98× | 1.04× | 1.03× | 1.03× |
| QLFR + retry + random delay (QLFR+R) vs + random retry delay (= LAQR-E) | -3.3 | 0 / 6 | 1.30× | 0 / 8 | 1.35× | 0.84× | 0.76× | 0.95× |

Per scenario (Δ delivery in points, paired 95% CI; energy ratio):

| Step | Density, spread-out | Density, simultaneous | 1 source | 2 sources | 5 sources | 10 sources | 1 m/s | 5 m/s |
|---|---|---|---|---|---|---|---|---|
| LAQR-E without the estimator | **-46.1** (0.50×) | **-49.6** (0.50×) | **-42.0** (0.79×) | **-42.4** (0.64×) | **-49.8** (0.48×) | **-47.5** (0.43×) | **-49.4** (0.49×) | **-48.4** (0.48×) |
| LAQR-E without per-hop lists (= QLFR-SR) | **-1.7** (0.98×) | -1.0 (0.99×) | **-5.8** (1.07×) | **-5.9** (1.00×) | **-3.4** (0.94×) | +0.6 (1.02×) | **-6.0** (0.90×) | -0.2 (1.02×) |
| LAQR-E without sparse beacons | +0.1 (1.34×) | -0.4 (1.37×) | +2.6 (1.46×) | +1.7 (1.39×) | +0.6 (1.35×) | -0.5 (1.26×) | -1.3 (1.40×) | **+4.0** (1.35×) |
| LAQR-E without the retry | **-29.0** (0.57×) | **-37.0** (0.56×) | **-40.6** (0.78×) | **-32.3** (0.65×) | **-28.1** (0.57×) | **-26.3** (0.54×) | **-22.2** (0.61×) | **-32.4** (0.57×) |
| LAQR-E without the survival model | -0.5 (0.97×) | -1.0 (0.98×) | -1.0 (0.97×) | -0.2 (0.96×) | -1.0 (0.96×) | -0.1 (0.98×) | -1.4 (0.97×) | -0.7 (0.97×) |
| QLFR + retry + random delay (QLFR+R) | **-2.6** (1.24×) | **-2.2** (1.31×) | **-5.6** (1.51×) | **-6.0** (1.34×) | **-3.3** (1.24×) | +0.6 (1.27×) | **-6.4** (1.25×) | -0.8 (1.25×) |

