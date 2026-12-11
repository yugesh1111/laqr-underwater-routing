# Notice power margin: +0, +6 and +12 dB (held-out seeds 0-9)

Same frozen notice configuration (receiving sink only, one notice, censoring), notice sent at the sensors' power (+0 dB), +6 dB or +12 dB. ΔPDR against the same protocol without notices, in points, mean ± 95% t interval; **bold** = Holm-adjusted p < 0.05 within the comparison (16 cases: 8 scenarios × 2 channels). Energy: paired sensor-energy ratio, range over cases.

## LAQR-E + notice vs LAQR-E

| Case | +0 dB | +6 dB | +12 dB |
|---|---|---|---|
| density, desync, K = 9 | +0.0 ± 0.0 | +1.4 ± 1.5 | **+2.2 ± 0.7** |
| density, sync, K = 9 | +0.2 ± 6.1 | +1.0 ± 4.1 | **+1.7 ± 1.0** |
| 1 sources, K = 9 | -3.0 ± 12.7 | -2.0 ± 25.4 | +0.2 ± 2.0 |
| 2 sources, K = 9 | +1.0 ± 25.4 | +0.5 ± 31.8 | -0.3 ± 1.7 |
| 5 sources, K = 9 | -3.6 ± 10.2 | +0.6 ± 22.9 | **+2.2 ± 1.2** |
| 10 sources, K = 9 | -0.4 ± 10.2 | +1.2 ± 30.5 | **+6.1 ± 1.1** |
| 1 m/s, K = 9 | -1.4 ± 7.6 | +1.4 ± 7.6 | **+1.9 ± 1.2** |
| 5 m/s, K = 9 | -0.6 ± 2.5 | **-0.4 ± 0.0** | **+3.5 ± 2.1** |

Share of the +12 dB delivery gain kept, over the 11 cases where +12 dB gains significantly: .

## LAQR-E + memory + 2 retries + notice vs LAQR-E + memory + 2 retries

| Case | +0 dB | +6 dB | +12 dB |
|---|---|---|---|
| density, desync, K = 9 | +0.1 ± 2.5 | -0.0 ± 3.9 | -0.2 ± 0.7 |
| density, sync, K = 9 | +0.2 ± 3.0 | -1.6 ± 10.2 | +0.6 ± 0.8 |
| 1 sources, K = 9 | +0.0 ± 0.0 | +0.0 ± 0.0 | -0.6 ± 3.2 |
| 2 sources, K = 9 | +1.5 ± 6.4 | **+1.0 ± 0.0** | -1.1 ± 1.6 |
| 5 sources, K = 9 | +0.8 ± 10.2 | +0.6 ± 2.5 | +0.1 ± 1.2 |
| 10 sources, K = 9 | +0.3 ± 21.6 | +2.4 ± 2.5 | **+3.5 ± 1.1** |
| 1 m/s, K = 9 | +0.6 ± 7.6 | -0.8 ± 5.1 | +0.2 ± 0.8 |
| 5 m/s, K = 9 | +1.0 ± 12.7 | +1.6 ± 15.2 | +0.3 ± 0.9 |

Share of the +12 dB delivery gain kept, over the 2 cases where +12 dB gains significantly: .

## Summary

| Protocol | Cases | Delivery higher / lower (Holm) | Energy ratio |
|---|---|---|---|
| LAQR-E + notice +0 dB | 8 | 0 / 0 | 0.95–1.01 |
| LAQR-E + notice +6 dB | 8 | 0 / 1 | 0.88–0.95 |
| LAQR-E + notice +12 dB | 16 | 11 / 0 | 0.70–0.93 |
| LAQR-E + memory + 2 retries + notice +0 dB | 8 | 0 / 0 | 0.98–1.04 |
| LAQR-E + memory + 2 retries + notice +6 dB | 8 | 1 / 0 | 0.91–0.98 |
| LAQR-E + memory + 2 retries + notice +12 dB | 16 | 2 / 1 | 0.67–0.96 |

