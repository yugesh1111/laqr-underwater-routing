# Notice power margin: +0, +6 and +12 dB (held-out seeds 0-9)

Same frozen notice configuration (receiving sink only, one notice, censoring), notice sent at the sensors' power (+0 dB), +6 dB or +12 dB. ΔPDR against the same protocol without notices, in points, mean ± 95% t interval; **bold** = Holm-adjusted p < 0.05 within the comparison (16 cases: 8 scenarios × 2 channels). Energy: paired sensor-energy ratio, range over cases.

## LAQR-E + notice vs LAQR-E

| Case | +0 dB | +6 dB | +12 dB |
|---|---|---|---|
| density, desync, K = 9 | +0.0 ± 0.8 | **+1.4 ± 0.7** | **+2.2 ± 0.7** |
| density, sync, K = 9 | +0.0 ± 0.6 | **+1.2 ± 0.5** | **+1.7 ± 1.0** |
| 1 sources, K = 9 | +1.2 ± 3.3 | -0.2 ± 3.0 | +0.2 ± 2.0 |
| 2 sources, K = 9 | +1.3 ± 2.4 | +0.6 ± 2.3 | -0.3 ± 1.7 |
| 5 sources, K = 9 | -0.7 ± 1.6 | +1.0 ± 1.2 | **+2.2 ± 1.2** |
| 10 sources, K = 9 | +0.5 ± 1.4 | +2.2 ± 1.5 | **+6.1 ± 1.1** |
| 1 m/s, K = 9 | +0.2 ± 1.3 | +1.2 ± 1.4 | **+1.9 ± 1.2** |
| 5 m/s, K = 9 | +1.6 ± 1.9 | +1.6 ± 1.8 | **+3.5 ± 2.1** |
| density, desync, no fading | +0.2 ± 0.7 | **+1.2 ± 0.4** | **+2.6 ± 0.5** |
| density, sync, no fading | +0.6 ± 0.4 | **+1.5 ± 0.4** | **+3.5 ± 0.8** |
| 1 sources, no fading | +1.2 ± 1.5 | +1.0 ± 1.8 | +0.2 ± 2.5 |
| 2 sources, no fading | +0.9 ± 1.4 | +1.4 ± 1.7 | +0.7 ± 1.3 |
| 5 sources, no fading | +0.4 ± 1.4 | **+1.8 ± 0.8** | **+2.9 ± 1.2** |
| 10 sources, no fading | +0.0 ± 1.0 | **+2.3 ± 1.3** | **+7.6 ± 1.3** |
| 1 m/s, no fading | +0.3 ± 0.9 | +1.2 ± 0.9 | +1.6 ± 1.1 |
| 5 m/s, no fading | -0.3 ± 1.3 | +1.3 ± 1.3 | **+2.4 ± 1.1** |

Share of the +12 dB delivery gain kept, over the 11 cases where +12 dB gains significantly: +0 dB: 7%, +6 dB: 46%.

## LAQR-E + memory + 2 retries + notice vs LAQR-E + memory + 2 retries

| Case | +0 dB | +6 dB | +12 dB |
|---|---|---|---|
| density, desync, K = 9 | +0.2 ± 0.6 | +0.2 ± 0.7 | -0.2 ± 0.7 |
| density, sync, K = 9 | +0.6 ± 0.6 | +0.1 ± 0.8 | +0.6 ± 0.8 |
| 1 sources, K = 9 | +0.6 ± 2.4 | -1.4 ± 2.9 | -0.6 ± 3.2 |
| 2 sources, K = 9 | +0.4 ± 1.7 | +0.4 ± 1.7 | -1.1 ± 1.6 |
| 5 sources, K = 9 | +0.3 ± 1.3 | -0.1 ± 0.7 | +0.1 ± 1.2 |
| 10 sources, K = 9 | +0.4 ± 1.2 | +1.8 ± 1.1 | **+3.5 ± 1.1** |
| 1 m/s, K = 9 | +0.6 ± 0.6 | -0.3 ± 0.7 | +0.2 ± 0.8 |
| 5 m/s, K = 9 | -0.2 ± 1.5 | +0.0 ± 1.1 | +0.3 ± 0.9 |
| density, desync, no fading | +0.2 ± 0.6 | +0.6 ± 0.5 | +0.6 ± 0.6 |
| density, sync, no fading | -0.2 ± 0.7 | +0.4 ± 0.5 | +0.8 ± 0.8 |
| 1 sources, no fading | -0.4 ± 1.6 | -0.6 ± 2.1 | -0.8 ± 1.4 |
| 2 sources, no fading | -0.7 ± 0.8 | -0.7 ± 1.2 | **-1.7 ± 0.9** |
| 5 sources, no fading | -0.2 ± 0.6 | -0.2 ± 0.3 | -0.1 ± 0.9 |
| 10 sources, no fading | -1.1 ± 1.2 | +1.0 ± 1.1 | **+4.7 ± 1.1** |
| 1 m/s, no fading | -0.2 ± 0.4 | +0.1 ± 0.5 | +0.3 ± 0.5 |
| 5 m/s, no fading | -0.4 ± 1.3 | +0.3 ± 1.2 | +0.6 ± 1.0 |

Share of the +12 dB delivery gain kept, over the 2 cases where +12 dB gains significantly: +0 dB: -8%, +6 dB: 35%.

## Summary

| Protocol | Cases | Delivery higher / lower (Holm) | Energy ratio |
|---|---|---|---|
| LAQR-E + notice +0 dB | 16 | 0 / 0 | 0.98–1.00 |
| LAQR-E + notice +6 dB | 16 | 6 / 0 | 0.89–0.97 |
| LAQR-E + notice +12 dB | 16 | 11 / 0 | 0.70–0.93 |
| LAQR-E + memory + 2 retries + notice +0 dB | 16 | 0 / 0 | 0.98–1.01 |
| LAQR-E + memory + 2 retries + notice +6 dB | 16 | 0 / 0 | 0.90–0.98 |
| LAQR-E + memory + 2 retries + notice +12 dB | 16 | 2 / 1 | 0.67–0.96 |

