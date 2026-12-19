# Audible-slot holding time in LAQR-E full: held-out seeds 0-9

A candidate waits 0.3 instead of 1 slot for each better-ranked sensor it cannot hear.

## With it vs LAQR-E full

Delivery higher / lower: **0 / 1** of 16 (Holm). Delay longer / shorter: **1 / 7**. Mean change: -0.28 points, -3.0% delay; energy per delivered packet 1.02-1.12x.

| Case | Delivery | Change (points) | Delay (s) | Change (s) | Change | Energy per delivered |
|---|---|---|---|---|---|---|
| density, desync, K = 9 | 0.944 | +0.1 ± 0.4 | 2.70 | **-0.25 ± 0.04** | -9% | 1.04x |
| density, sync, K = 9 | 0.931 | -0.8 ± 0.6 | 3.19 | **-0.20 ± 0.04** | -6% | 1.04x |
| 1 sources, K = 9 | 0.950 | -0.2 ± 3.3 | 1.98 | -0.22 ± 0.17 | -10% | 1.02x |
| 2 sources, K = 9 | 0.965 | -1.0 ± 1.5 | 2.04 | **-0.26 ± 0.13** | -11% | 1.04x |
| 5 sources, K = 9 | 0.972 | +0.2 ± 1.0 | 2.57 | **-0.27 ± 0.07** | -10% | 1.04x |
| 10 sources, K = 9 | 0.934 | -0.6 ± 0.8 | 3.99 | **-0.34 ± 0.12** | -8% | 1.02x |
| 1 m/s, K = 9 | 0.985 | +0.4 ± 0.4 | 2.18 | **-0.24 ± 0.08** | -10% | 1.04x |
| 5 m/s, K = 9 | 0.957 | +0.3 ± 1.4 | 2.84 | **-0.35 ± 0.13** | -11% | 1.04x |
| density, desync, no fading | 0.953 | +0.0 ± 0.6 | 2.16 | +0.02 ± 0.05 | +1% | 1.07x |
| density, sync, no fading | 0.941 | -0.3 ± 0.5 | 2.89 | +0.04 ± 0.05 | +2% | 1.06x |
| 1 sources, no fading | 0.942 | -2.0 ± 2.8 | 1.36 | +0.10 ± 0.25 | +8% | 1.05x |
| 2 sources, no fading | 0.983 | +1.3 ± 1.4 | 1.37 | +0.03 ± 0.06 | +2% | 1.06x |
| 5 sources, no fading | 0.988 | -0.0 ± 0.7 | 2.07 | -0.00 ± 0.07 | -0% | 1.07x |
| 10 sources, no fading | 0.937 | **-1.9 ± 0.9** | 4.23 | +0.11 ± 0.16 | +3% | 1.06x |
| 1 m/s, no fading | 0.995 | +0.0 ± 0.5 | 1.61 | **+0.15 ± 0.05** | +10% | 1.12x |
| 5 m/s, no fading | 0.968 | -0.2 ± 1.0 | 2.35 | +0.04 ± 0.08 | +2% | 1.08x |

## With it vs QLFR

Delivery higher / lower: **15 / 0** of 16 (Holm). Delay longer / shorter: **13 / 2**. Mean change: +15.58 points, +23.7% delay; energy per delivered packet 0.59-0.76x.

| Case | Delivery | Change (points) | Delay (s) | Change (s) | Change | Energy per delivered |
|---|---|---|---|---|---|---|
| density, desync, K = 9 | 0.944 | **+17.8 ± 1.3** | 2.70 | **+0.39 ± 0.05** | +17% | 0.62x |
| density, sync, K = 9 | 0.931 | **+24.0 ± 1.7** | 3.19 | **+0.66 ± 0.07** | +26% | 0.61x |
| 1 sources, K = 9 | 0.950 | **+5.6 ± 2.5** | 1.98 | **+0.68 ± 0.14** | +52% | 0.59x |
| 2 sources, K = 9 | 0.965 | **+7.7 ± 1.3** | 2.04 | **+0.49 ± 0.12** | +32% | 0.60x |
| 5 sources, K = 9 | 0.972 | **+14.0 ± 1.7** | 2.57 | **+0.22 ± 0.09** | +9% | 0.64x |
| 10 sources, K = 9 | 0.934 | **+32.4 ± 1.0** | 3.99 | **+1.00 ± 0.13** | +33% | 0.69x |
| 1 m/s, K = 9 | 0.985 | **+14.8 ± 2.3** | 2.18 | **-0.12 ± 0.08** | -5% | 0.62x |
| 5 m/s, K = 9 | 0.957 | **+12.0 ± 1.8** | 2.84 | **+0.39 ± 0.11** | +16% | 0.65x |
| density, desync, no fading | 0.953 | **+15.3 ± 1.1** | 2.16 | **+0.14 ± 0.06** | +7% | 0.64x |
| density, sync, no fading | 0.941 | **+23.7 ± 1.2** | 2.89 | **+0.58 ± 0.07** | +25% | 0.65x |
| 1 sources, no fading | 0.942 | +0.0 ± 2.9 | 1.36 | **+0.65 ± 0.23** | +93% | 0.69x |
| 2 sources, no fading | 0.983 | **+8.2 ± 0.9** | 1.37 | **+0.34 ± 0.11** | +33% | 0.61x |
| 5 sources, no fading | 0.988 | **+14.9 ± 1.1** | 2.07 | -0.05 ± 0.11 | -2% | 0.63x |
| 10 sources, no fading | 0.937 | **+32.3 ± 1.0** | 4.23 | **+1.41 ± 0.27** | +50% | 0.76x |
| 1 m/s, no fading | 0.995 | **+13.7 ± 2.1** | 1.61 | **-0.37 ± 0.08** | -19% | 0.64x |
| 5 m/s, no fading | 0.968 | **+13.0 ± 2.1** | 2.35 | **+0.23 ± 0.13** | +11% | 0.65x |

## LAQR-E full vs QLFR

Delivery higher / lower: **15 / 0** of 16 (Holm). Delay longer / shorter: **13 / 1**. Mean change: +15.87 points, +27.9% delay; energy per delivered packet 0.57-0.72x.

| Case | Delivery | Change (points) | Delay (s) | Change (s) | Change | Energy per delivered |
|---|---|---|---|---|---|---|
| density, desync, K = 9 | 0.943 | **+17.7 ± 1.5** | 2.95 | **+0.64 ± 0.06** | +28% | 0.59x |
| density, sync, K = 9 | 0.939 | **+24.7 ± 1.8** | 3.39 | **+0.85 ± 0.07** | +34% | 0.58x |
| 1 sources, K = 9 | 0.952 | **+5.8 ± 2.0** | 2.20 | **+0.89 ± 0.18** | +68% | 0.57x |
| 2 sources, K = 9 | 0.975 | **+8.7 ± 2.1** | 2.30 | **+0.75 ± 0.10** | +49% | 0.58x |
| 5 sources, K = 9 | 0.970 | **+13.8 ± 1.7** | 2.85 | **+0.49 ± 0.10** | +21% | 0.62x |
| 10 sources, K = 9 | 0.940 | **+33.0 ± 1.2** | 4.34 | **+1.35 ± 0.21** | +45% | 0.67x |
| 1 m/s, K = 9 | 0.981 | **+14.4 ± 2.1** | 2.42 | +0.11 ± 0.12 | +5% | 0.60x |
| 5 m/s, K = 9 | 0.954 | **+11.7 ± 1.5** | 3.19 | **+0.74 ± 0.09** | +30% | 0.62x |
| density, desync, no fading | 0.952 | **+15.3 ± 1.0** | 2.14 | **+0.13 ± 0.05** | +6% | 0.60x |
| density, sync, no fading | 0.943 | **+23.9 ± 1.1** | 2.85 | **+0.53 ± 0.05** | +23% | 0.61x |
| 1 sources, no fading | 0.962 | +2.0 ± 3.2 | 1.26 | **+0.56 ± 0.07** | +79% | 0.66x |
| 2 sources, no fading | 0.970 | **+6.9 ± 1.4** | 1.34 | **+0.31 ± 0.09** | +30% | 0.57x |
| 5 sources, no fading | 0.988 | **+14.9 ± 1.7** | 2.07 | -0.05 ± 0.11 | -2% | 0.59x |
| 10 sources, no fading | 0.955 | **+34.2 ± 1.1** | 4.12 | **+1.31 ± 0.22** | +46% | 0.72x |
| 1 m/s, no fading | 0.995 | **+13.7 ± 2.0** | 1.47 | **-0.51 ± 0.07** | -26% | 0.57x |
| 5 m/s, no fading | 0.970 | **+13.2 ± 2.0** | 2.31 | **+0.19 ± 0.11** | +9% | 0.60x |
