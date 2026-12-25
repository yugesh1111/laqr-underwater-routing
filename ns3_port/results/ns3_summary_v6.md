# LAQR-E v6: summary tables (25 Dec 2026)

LAQR-E v6: the summary tables that the slides, the guide and the paper use (docs/39, docs/41). v6 was chosen on development seeds
101-120 and frozen on 24 Dec 2026 before any run on seeds 410 and above.

Data (written by batch.py and paper_tests.py):
  results/ns3_v6_main.csv       32 main cases, seeds 440-449 (440-469 with 100 nodes)
  results/ns3_v6_cw.csv         the same cases with carrier sensing (UanMacCw) instead of ALOHA, seeds 440-444
  results/ns3_v6_trace.csv      fading replayed from recordings at 7 sea sites, seeds 440-444
  results/ns3_v6_scale.csv      1,000 nodes in a 750 m cube with 11 buoys; 300 nodes with 1, 3 or 10 buoys, seeds 440-444
  results/ns3_v6_buoys.csv      1 to 3 buoys, seeds 440-449; the case with 3 vehicles is left out here (it is in docs/39, section 8)
  results/ns3_v6_shortlist.csv  lists of 2, 3, 4 and 6 candidates, seeds 440-449 (440-469 with 100 nodes)
  results/ns3_v6_harsh.csv      failing nodes and buoys, empty regions, rough sea, wrong gauges and clocks, seeds 470-479 (470-499 with 150 nodes)
  results/ns3_v6_heavy.csv      10 to 50 sources, seeds 470-479 (470-499 with 100 nodes)
  results/ns3_v6_ablation.csv   v6 without one part, seeds 480-489 (480-509 with 100 nodes)
  results/ns3_v6_share.csv      v6 when the buoys do not tell each other about deliveries, cases and seeds of the ablation (docs/41, section 6)
  results/ns3_v6_qlfr_retries.csv, results/paper_tests/v6_loud/retries.csv, retries_rare.csv   QLFR with up to 3 plain retries (docs/41, section 5)
  results/ns3_v6_qlfr99_retries.csv, retries99.csv, qlfr99_rare.csv   the same and QLFR without retries, delivery target P_th = 0.99 (docs/41, section 5b)
  results/paper_tests/v6_loud/  the base paper's own tests, seeds 510-519 (510-539 with 100 and 150 nodes); buoy notices 12 dB louder than the sensors
Differences are paired by seed. A case counts as higher or lower only if its paired t-test survives Holm's correction over the
cases of that comparison. "Mean" is the average over cases for each seed, with a 95% t interval over the seeds that every case has.

Usage: python3 ns3_port/report_v6.py [--partial]   -> results/ns3_summary_v6.md


## 1. Main cases

| Comparison | Cases | Delivery higher / lower (Holm) | Mean change in delivery (points) | Range over cases | Delay shorter / longer (Holm) | Mean change in delay (s) | Slowest 10% of packets (s) | Energy | Energy per delivered packet | First-node lifetime |
|---|---|---|---|---|---|---|---|---|---|---|
| LAQR-E v6 vs QLFR | 32 | **32 / 0** | +21.64 ± 0.58 | +4.2 to +58.5 | 8 / 15 | +0.24 ± 0.03 | +0.48 ± 0.07 | 0.63-1.46× (mean 0.82) | 0.57-0.75× | 0.64-1.68× |
| LAQR-E v6 vs QLFR + the same parts | 32 | **0 / 0** | +0.17 ± 0.11 | -0.2 to +0.5 | 3 / 1 | -0.11 ± 0.05 | -0.23 ± 0.11 | 0.96-1.02× (mean 0.99) | 0.96-1.02× | 0.94-1.02× |
| LAQR-E v6 vs LAQR-E v4 | 32 | **4 / 0** | +0.98 ± 0.19 | -0.2 to +7.5 | 2 / 10 | +0.09 ± 0.03 | +0.26 ± 0.07 | 0.88-1.10× (mean 0.99) | 0.88-1.04× | 0.95-1.16× |
| QLFR + the same parts vs QLFR | 32 | **32 / 0** | +21.47 ± 0.54 | +4.0 to +58.4 | 7 / 22 | +0.34 ± 0.05 | +0.71 ± 0.09 | 0.63-1.43× (mean 0.83) | 0.57-0.75× | 0.68-1.65× |
| LAQR-E v6 vs no Q-learning: depth and link quality | 32 | **0 / 0** | +0.48 ± 0.23 | -0.5 to +2.0 | 0 / 0 | -0.02 ± 0.07 | -0.19 ± 0.15 | 1.01-1.08× (mean 1.05) | 1.00-1.07× | 0.87-0.96× |
| LAQR-E v6 vs LQ-T2OR + the same parts | 32 | **0 / 2** | -0.30 ± 0.09 | -2.1 to +0.2 | 32 / 0 | -1.89 ± 0.04 | -2.94 ± 0.08 | 0.53-0.75× (mean 0.60) | 0.53-0.76× | 1.38-2.04× |
| LQ-T2OR + the same parts vs LQ-T2OR | 32 | **30 / 0** | +30.48 ± 0.67 | +0.2 to +53.7 | 1 / 28 | +1.00 ± 0.03 | +2.44 ± 0.08 | 0.68-1.55× (mean 1.11) | 0.65-0.81× | 0.65-1.49× |
| LAQR-E v6 vs LQ-T2OR | 32 | **30 / 0** | +30.19 ± 0.71 | +0.2 to +54.0 | 28 / 2 | -0.89 ± 0.03 | -0.50 ± 0.06 | 0.44-1.02× (mean 0.66) | 0.40-0.55× | 1.03-2.40× |

| Case | LAQR-E v6 | QLFR | QLFR + the same parts | LAQR-E v4 | LQ-T2OR | LQ-T2OR + the same parts | no Q-learning: depth and link quality |
|---|---|---|---|---|---|---|---|
| 1 source, K = 9 | 100.0%, 1.55 s | 92.6%, 1.27 s | 99.8%, 1.62 s | 100.0%, 1.53 s | 99.8%, 1.99 s | 100.0%, 1.95 s | 100.0%, 1.68 s |
| 2 sources, K = 9 | 99.9%, 1.82 s | 93.7%, 1.69 s | 99.7%, 1.96 s | 99.6%, 1.72 s | 95.3%, 2.48 s | 100.0%, 2.39 s | 99.3%, 1.96 s |
| 5 sources, K = 9 | 99.8%, 2.42 s | 84.8%, 2.43 s | 99.6%, 2.61 s | 99.8%, 2.35 s | 75.0%, 3.18 s | 99.9%, 3.65 s | 99.6%, 2.62 s |
| 300 nodes, spread, K = 9 | 99.8%, 2.42 s | 84.8%, 2.43 s | 99.6%, 2.61 s | 99.8%, 2.35 s | 75.0%, 3.18 s | 99.9%, 3.65 s | 99.6%, 2.62 s |
| 10 sources, K = 9 | 99.7%, 3.85 s | 62.1%, 3.02 s | 99.3%, 4.18 s | 99.2%, 3.79 s | 49.7%, 3.56 s | 99.8%, 5.96 s | 99.3%, 3.79 s |
| 1 m/s, K = 9 | 99.9%, 2.03 s | 83.7%, 2.40 s | 99.8%, 2.25 s | 99.8%, 2.06 s | 73.8%, 3.22 s | 100.0%, 3.70 s | 99.6%, 2.29 s |
| 100 nodes, spread, K = 9 | 98.4%, 2.87 s | 54.6%, 1.72 s | 98.2%, 2.94 s | 91.6%, 2.97 s | 63.8%, 2.72 s | 99.2%, 4.15 s | 99.0%, 2.83 s |
| 100 nodes, simultaneous, K = 9 | 98.3%, 3.40 s | 39.7%, 1.90 s | 98.1%, 3.39 s | 90.8%, 3.45 s | 53.4%, 2.98 s | 98.8%, 4.91 s | 98.4%, 3.29 s |
| 5 m/s, K = 9 | 99.1%, 3.23 s | 81.8%, 2.43 s | 99.3%, 3.12 s | 99.2%, 2.79 s | 72.9%, 3.18 s | 99.9%, 3.63 s | 99.2%, 3.21 s |
| 200 nodes, spread, K = 9 | 99.8%, 2.60 s | 76.0%, 2.27 s | 99.5%, 2.83 s | 99.2%, 2.54 s | 73.3%, 3.01 s | 99.9%, 3.58 s | 99.4%, 2.77 s |
| 200 nodes, simultaneous, K = 9 | 99.6%, 3.05 s | 68.8%, 2.46 s | 99.4%, 3.23 s | 98.6%, 3.04 s | 65.2%, 3.23 s | 99.9%, 4.28 s | 99.4%, 3.17 s |
| 300 nodes, simultaneous, K = 9 | 99.7%, 2.89 s | 78.5%, 2.67 s | 99.8%, 3.12 s | 99.6%, 2.75 s | 68.6%, 3.45 s | 99.8%, 4.25 s | 99.6%, 2.97 s |
| 400 nodes, spread, K = 9 | 99.6%, 2.48 s | 85.4%, 2.49 s | 99.8%, 2.62 s | 99.8%, 2.26 s | 73.4%, 3.37 s | 100.0%, 3.86 s | 99.8%, 2.49 s |
| 400 nodes, simultaneous, K = 9 | 99.8%, 2.89 s | 81.2%, 2.75 s | 99.7%, 3.00 s | 99.8%, 2.70 s | 68.8%, 3.67 s | 100.0%, 4.52 s | 99.6%, 2.93 s |
| 500 nodes, spread, K = 9 | 99.7%, 2.42 s | 84.2%, 2.60 s | 99.7%, 2.56 s | 99.8%, 2.25 s | 72.8%, 3.56 s | 99.9%, 4.22 s | 99.6%, 2.57 s |
| 1 source, no fading | 99.6%, 1.07 s | 95.4%, 0.77 s | 99.4%, 1.05 s | 99.4%, 1.03 s | 99.0%, 2.28 s | 99.8%, 2.22 s | 99.2%, 1.12 s |
| 500 nodes, simultaneous, K = 9 | 99.6%, 2.91 s | 81.2%, 2.87 s | 99.6%, 3.09 s | 99.6%, 2.68 s | 66.6%, 3.84 s | 100.0%, 4.85 s | 99.6%, 3.00 s |
| 2 sources, no fading | 99.8%, 1.26 s | 94.1%, 1.15 s | 99.4%, 1.26 s | 99.7%, 1.17 s | 93.2%, 2.82 s | 100.0%, 2.75 s | 97.8%, 1.29 s |
| 5 sources, no fading | 100.0%, 1.87 s | 84.6%, 2.11 s | 99.8%, 2.00 s | 99.8%, 1.81 s | 70.1%, 3.47 s | 99.9%, 4.25 s | 98.8%, 1.80 s |
| 300 nodes, spread, no fading | 100.0%, 1.87 s | 84.6%, 2.11 s | 99.8%, 2.00 s | 99.8%, 1.81 s | 70.1%, 3.47 s | 99.9%, 4.25 s | 98.8%, 1.80 s |
| 1 m/s, no fading | 100.0%, 1.32 s | 85.6%, 2.04 s | 99.8%, 1.50 s | 99.8%, 1.35 s | 68.7%, 3.53 s | 99.9%, 4.30 s | 99.0%, 1.51 s |
| 10 sources, no fading | 99.7%, 3.30 s | 62.1%, 2.75 s | 99.5%, 3.57 s | 99.5%, 3.60 s | 45.8%, 3.83 s | 99.5%, 7.17 s | 99.2%, 3.18 s |
| 100 nodes, spread, no fading | 95.3%, 2.38 s | 65.0%, 1.31 s | 94.7%, 2.41 s | 89.8%, 2.24 s | 57.4%, 3.02 s | 97.1%, 5.07 s | 93.3%, 2.23 s |
| 100 nodes, simultaneous, no fading | 94.5%, 3.15 s | 45.7%, 1.60 s | 94.0%, 3.15 s | 87.7%, 2.99 s | 45.8%, 3.24 s | 96.2%, 5.77 s | 92.8%, 2.96 s |
| 5 m/s, no fading | 99.3%, 2.64 s | 83.5%, 2.14 s | 99.3%, 2.34 s | 99.0%, 2.37 s | 69.5%, 3.41 s | 99.9%, 4.22 s | 98.7%, 2.42 s |
| 200 nodes, spread, no fading | 99.8%, 2.07 s | 80.0%, 1.90 s | 99.4%, 2.16 s | 99.0%, 2.00 s | 67.6%, 3.26 s | 99.9%, 4.24 s | 99.0%, 2.02 s |
| 200 nodes, simultaneous, no fading | 99.4%, 2.73 s | 68.7%, 2.25 s | 99.3%, 2.87 s | 98.5%, 2.69 s | 59.4%, 3.47 s | 99.9%, 4.97 s | 98.9%, 2.78 s |
| 300 nodes, simultaneous, no fading | 99.8%, 2.52 s | 77.8%, 2.42 s | 99.6%, 2.66 s | 99.6%, 2.42 s | 62.2%, 3.78 s | 99.9%, 4.92 s | 99.4%, 2.44 s |
| 400 nodes, spread, no fading | 99.8%, 1.85 s | 85.8%, 2.27 s | 99.7%, 1.91 s | 99.9%, 1.70 s | 68.0%, 3.69 s | 100.0%, 4.48 s | 99.1%, 1.73 s |
| 400 nodes, simultaneous, no fading | 99.8%, 2.48 s | 79.0%, 2.59 s | 99.9%, 2.53 s | 99.9%, 2.36 s | 61.3%, 3.98 s | 100.0%, 5.19 s | 99.6%, 2.41 s |
| 500 nodes, spread, no fading | 99.8%, 1.86 s | 85.3%, 2.39 s | 99.5%, 1.89 s | 99.8%, 1.70 s | 67.5%, 3.86 s | 99.9%, 4.82 s | 99.4%, 1.86 s |
| 500 nodes, simultaneous, no fading | 99.8%, 2.48 s | 78.2%, 2.74 s | 99.8%, 2.55 s | 99.9%, 2.34 s | 60.3%, 4.17 s | 100.0%, 5.65 s | 99.6%, 2.47 s |

## 2. Carrier sensing

| Comparison | Cases | Delivery higher / lower (Holm) | Mean change in delivery (points) | Range over cases | Delay shorter / longer (Holm) | Mean change in delay (s) | Slowest 10% of packets (s) | Energy | Energy per delivered packet | First-node lifetime |
|---|---|---|---|---|---|---|---|---|---|---|
| LAQR-E v6 vs QLFR | 32 | **32 / 0** | +19.15 ± 0.72 | +4.8 to +55.4 | 12 / 7 | -0.04 ± 0.05 | -0.07 ± 0.10 | 0.59-1.45× (mean 0.78) | 0.55-0.77× | 0.67-1.83× |
| LAQR-E v6 vs QLFR + the same parts | 32 | **0 / 0** | +0.16 ± 0.19 | -0.4 to +1.0 | 0 / 0 | -0.12 ± 0.07 | -0.25 ± 0.14 | 0.95-1.03× (mean 0.99) | 0.95-1.03× | 0.93-1.03× |
| LAQR-E v6 vs LAQR-E v4 | 32 | **1 / 0** | +1.08 ± 0.37 | -0.4 to +8.2 | 0 / 0 | +0.05 ± 0.04 | +0.16 ± 0.06 | 0.85-1.12× (mean 0.99) | 0.84-1.04× | 0.90-1.26× |
| QLFR + the same parts vs QLFR | 32 | **32 / 0** | +18.99 ± 0.57 | +5.2 to +55.1 | 7 / 9 | +0.09 ± 0.08 | +0.18 ± 0.10 | 0.61-1.43× (mean 0.79) | 0.57-0.75× | 0.69-1.80× |

| Case | LAQR-E v6 | QLFR | QLFR + the same parts | LAQR-E v4 |
|---|---|---|---|---|
| 1 source, K = 9 | 100.0%, 1.57 s | 93.6%, 1.28 s | 100.0%, 1.71 s | 100.0%, 1.47 s |
| 2 sources, K = 9 | 99.8%, 1.83 s | 94.0%, 1.86 s | 99.2%, 2.06 s | 99.8%, 1.74 s |
| 5 sources, K = 9 | 99.8%, 2.67 s | 85.3%, 2.80 s | 99.9%, 2.86 s | 99.5%, 2.54 s |
| 300 nodes, spread, K = 9 | 99.8%, 2.67 s | 85.3%, 2.80 s | 99.9%, 2.86 s | 99.5%, 2.54 s |
| 10 sources, K = 9 | 99.8%, 4.05 s | 66.8%, 3.67 s | 99.5%, 4.28 s | 99.5%, 4.21 s |
| 1 m/s, K = 9 | 100.0%, 2.14 s | 84.2%, 2.77 s | 99.8%, 2.45 s | 99.8%, 2.23 s |
| 100 nodes, spread, K = 9 | 98.6%, 3.00 s | 55.2%, 1.86 s | 98.7%, 3.00 s | 91.0%, 3.05 s |
| 100 nodes, simultaneous, K = 9 | 98.6%, 3.53 s | 43.1%, 2.09 s | 98.2%, 3.59 s | 90.4%, 3.57 s |
| 5 m/s, K = 9 | 99.3%, 3.38 s | 84.8%, 2.87 s | 99.2%, 3.35 s | 99.0%, 3.08 s |
| 200 nodes, spread, K = 9 | 99.8%, 2.69 s | 80.5%, 2.59 s | 99.3%, 2.87 s | 99.2%, 2.70 s |
| 200 nodes, simultaneous, K = 9 | 99.6%, 3.19 s | 73.2%, 2.78 s | 99.4%, 3.41 s | 99.1%, 3.17 s |
| 300 nodes, simultaneous, K = 9 | 99.8%, 3.06 s | 80.2%, 3.08 s | 99.8%, 3.32 s | 99.6%, 2.95 s |
| 400 nodes, spread, K = 9 | 99.8%, 2.52 s | 85.7%, 2.94 s | 99.8%, 2.64 s | 99.9%, 2.41 s |
| 400 nodes, simultaneous, K = 9 | 99.8%, 3.08 s | 84.4%, 3.28 s | 99.9%, 3.21 s | 99.9%, 2.92 s |
| 500 nodes, spread, K = 9 | 99.8%, 2.58 s | 86.8%, 3.09 s | 100.0%, 2.71 s | 99.7%, 2.38 s |
| 1 source, no fading | 99.2%, 1.06 s | 94.4%, 0.75 s | 99.6%, 1.07 s | 99.6%, 0.99 s |
| 500 nodes, simultaneous, K = 9 | 99.8%, 3.01 s | 84.0%, 3.49 s | 99.7%, 3.25 s | 99.9%, 2.85 s |
| 2 sources, no fading | 100.0%, 1.26 s | 93.6%, 1.34 s | 99.4%, 1.39 s | 99.6%, 1.27 s |
| 5 sources, no fading | 99.8%, 2.06 s | 86.1%, 2.68 s | 99.4%, 2.20 s | 99.8%, 1.99 s |
| 300 nodes, spread, no fading | 99.8%, 2.06 s | 86.1%, 2.68 s | 99.4%, 2.20 s | 99.8%, 1.99 s |
| 1 m/s, no fading | 100.0%, 1.47 s | 87.5%, 2.55 s | 99.9%, 1.66 s | 99.8%, 1.58 s |
| 10 sources, no fading | 99.7%, 3.65 s | 66.5%, 3.59 s | 99.6%, 3.93 s | 99.4%, 4.30 s |
| 100 nodes, spread, no fading | 95.4%, 2.54 s | 68.1%, 1.54 s | 94.4%, 2.48 s | 89.4%, 2.40 s |
| 100 nodes, simultaneous, no fading | 94.3%, 3.23 s | 50.3%, 1.81 s | 93.7%, 3.22 s | 87.0%, 3.14 s |
| 5 m/s, no fading | 99.3%, 2.80 s | 85.8%, 2.75 s | 99.3%, 2.62 s | 99.3%, 2.52 s |
| 200 nodes, spread, no fading | 99.4%, 2.26 s | 83.5%, 2.33 s | 99.7%, 2.30 s | 98.8%, 2.14 s |
| 200 nodes, simultaneous, no fading | 99.9%, 2.92 s | 75.1%, 2.63 s | 99.4%, 3.01 s | 98.2%, 2.92 s |
| 300 nodes, simultaneous, no fading | 99.6%, 2.78 s | 81.3%, 2.99 s | 99.8%, 2.99 s | 99.7%, 2.73 s |
| 400 nodes, spread, no fading | 99.9%, 2.03 s | 87.9%, 2.81 s | 99.8%, 2.03 s | 100.0%, 1.92 s |
| 400 nodes, simultaneous, no fading | 100.0%, 2.63 s | 84.9%, 3.19 s | 99.8%, 2.75 s | 99.9%, 2.62 s |
| 500 nodes, spread, no fading | 100.0%, 1.96 s | 86.9%, 3.07 s | 99.9%, 2.04 s | 99.7%, 1.87 s |
| 500 nodes, simultaneous, no fading | 99.9%, 2.70 s | 82.7%, 3.55 s | 99.9%, 2.85 s | 99.9%, 2.64 s |

## 3. Fading recorded at sea

| Comparison | Cases | Delivery higher / lower (Holm) | Mean change in delivery (points) | Range over cases | Delay shorter / longer (Holm) | Mean change in delay (s) | Slowest 10% of packets (s) | Energy | Energy per delivered packet | First-node lifetime |
|---|---|---|---|---|---|---|---|---|---|---|
| LAQR-E v6 vs QLFR | 21 | **21 / 0** | +19.09 ± 1.18 | +5.0 to +36.6 | 2 / 6 | +0.17 ± 0.08 | +0.34 ± 0.16 | 0.60-0.96× (mean 0.76) | 0.56-0.62× | 1.11-1.82× |
| LAQR-E v6 vs QLFR + the same parts | 21 | **0 / 0** | +0.26 ± 0.48 | -0.4 to +1.2 | 1 / 0 | -0.16 ± 0.08 | -0.31 ± 0.12 | 0.96-0.99× (mean 0.98) | 0.95-0.99× | 0.97-1.06× |
| LAQR-E v6 vs LAQR-E v4 | 21 | **0 / 0** | +0.16 ± 0.20 | -0.4 to +0.8 | 0 / 0 | +0.00 ± 0.07 | +0.05 ± 0.15 | 0.87-1.01× (mean 0.96) | 0.87-1.01× | 1.00-1.20× |
| QLFR + the same parts vs QLFR | 21 | **21 / 0** | +18.83 ± 1.49 | +4.2 to +36.2 | 0 / 2 | +0.33 ± 0.12 | +0.64 ± 0.25 | 0.62-0.99× (mean 0.78) | 0.59-0.64× | 1.11-1.75× |

| Case | LAQR-E v6 | QLFR | QLFR + the same parts | LAQR-E v4 |
|---|---|---|---|---|
| green, 2 sources | 100.0%, 1.25 s | 93.6%, 1.25 s | 99.4%, 1.37 s | 99.8%, 1.22 s |
| red_1, 2 sources | 100.0%, 1.60 s | 94.4%, 1.42 s | 99.4%, 1.75 s | 99.2%, 1.51 s |
| purple_5, 2 sources | 99.8%, 1.52 s | 94.8%, 1.46 s | 99.0%, 1.61 s | 99.8%, 1.43 s |
| blue_1, 2 sources | 99.6%, 1.52 s | 93.4%, 1.42 s | 99.2%, 1.65 s | 99.4%, 1.49 s |
| yellow_4, 2 sources | 99.6%, 1.52 s | 94.6%, 1.27 s | 99.4%, 1.59 s | 100.0%, 1.44 s |
| black, 2 sources | 99.8%, 1.30 s | 93.4%, 1.20 s | 98.6%, 1.37 s | 99.8%, 1.22 s |
| pink_3, 2 sources | 99.8%, 1.29 s | 94.8%, 1.23 s | 99.2%, 1.38 s | 99.8%, 1.22 s |
| red_1, 5 sources | 99.7%, 2.30 s | 84.4%, 2.24 s | 99.4%, 2.42 s | 99.8%, 2.13 s |
| green, 5 sources | 99.8%, 1.84 s | 84.2%, 2.16 s | 99.7%, 2.03 s | 99.8%, 1.82 s |
| purple_5, 5 sources | 99.8%, 2.17 s | 83.0%, 2.31 s | 99.8%, 2.28 s | 99.8%, 2.06 s |
| blue_1, 5 sources | 99.7%, 2.19 s | 85.2%, 2.33 s | 99.8%, 2.32 s | 99.7%, 2.07 s |
| yellow_4, 5 sources | 99.5%, 2.10 s | 82.5%, 2.18 s | 99.9%, 2.22 s | 99.7%, 2.03 s |
| black, 5 sources | 99.5%, 1.90 s | 82.4%, 2.13 s | 99.6%, 2.01 s | 99.9%, 1.83 s |
| pink_3, 5 sources | 99.9%, 1.94 s | 84.2%, 2.19 s | 99.8%, 2.09 s | 99.6%, 1.85 s |
| red_1, 10 sources | 99.7%, 3.53 s | 64.7%, 2.82 s | 99.6%, 3.73 s | 99.4%, 3.57 s |
| green, 10 sources | 99.8%, 3.22 s | 65.5%, 2.74 s | 99.7%, 3.45 s | 99.4%, 3.42 s |
| purple_5, 10 sources | 99.7%, 3.41 s | 63.5%, 2.84 s | 99.7%, 3.70 s | 99.5%, 3.50 s |
| blue_1, 10 sources | 99.8%, 3.45 s | 63.3%, 2.87 s | 99.5%, 3.78 s | 99.3%, 3.52 s |
| yellow_4, 10 sources | 99.8%, 3.37 s | 64.5%, 2.81 s | 99.6%, 3.64 s | 99.2%, 3.53 s |
| black, 10 sources | 99.8%, 3.21 s | 63.6%, 2.68 s | 99.4%, 3.41 s | 99.5%, 3.46 s |
| pink_3, 10 sources | 99.7%, 3.22 s | 64.1%, 2.74 s | 99.7%, 3.45 s | 99.3%, 3.50 s |

## 4. 1,000 nodes, and 1 to 10 buoys

| Comparison | Cases | Delivery higher / lower (Holm) | Mean change in delivery (points) | Range over cases | Delay shorter / longer (Holm) | Mean change in delay (s) | Slowest 10% of packets (s) | Energy | Energy per delivered packet | First-node lifetime |
|---|---|---|---|---|---|---|---|---|---|---|
| LAQR-E v6 vs QLFR | 8 | **8 / 0** | +23.04 ± 3.14 | +12.8 to +35.2 | 0 / 1 | +0.10 ± 0.19 | +0.35 ± 0.39 | 0.69-1.07× (mean 0.81) | 0.49-0.81× | 0.91-1.53× |
| LAQR-E v6 vs QLFR + the same parts | 8 | **0 / 0** | +1.12 ± 1.43 | -0.3 to +4.2 | 3 / 0 | -0.53 ± 0.28 | -1.12 ± 0.55 | 0.85-0.99× (mean 0.95) | 0.81-1.00× | 0.98-1.05× |
| LAQR-E v6 vs LAQR-E v4 | 8 | **0 / 0** | +0.78 ± 1.32 | -0.2 to +3.4 | 2 / 0 | -0.14 ± 0.07 | -0.14 ± 0.22 | 0.82-1.05× (mean 0.92) | 0.80-1.05× | 0.98-1.33× |
| QLFR + the same parts vs QLFR | 8 | **8 / 0** | +21.92 ± 2.42 | +13.0 to +31.0 | 0 / 2 | +0.63 ± 0.43 | +1.46 ± 0.86 | 0.73-1.11× (mean 0.86) | 0.57-0.85× | 0.88-1.51× |

| Case | LAQR-E v6 | QLFR | QLFR + the same parts | LAQR-E v4 |
|---|---|---|---|---|
| 300 nodes, 1 buoy, K = 9 | 96.7%, 3.47 s | 61.5%, 3.24 s | 92.5%, 5.01 s | 93.4%, 3.44 s |
| 300 nodes, 1 buoy, no fading | 96.8%, 2.68 s | 67.0%, 2.91 s | 92.7%, 4.09 s | 94.6%, 3.05 s |
| 300 nodes, 3 buoys, K = 9 | 99.4%, 2.74 s | 76.0%, 2.68 s | 98.7%, 3.16 s | 98.9%, 2.72 s |
| 1000 nodes, 11 buoys, K = 9 | 99.7%, 3.73 s | 75.1%, 3.19 s | 99.8%, 4.03 s | 99.8%, 4.10 s |
| 1000 nodes, 11 buoys, no fading | 99.8%, 3.13 s | 76.0%, 2.56 s | 99.6%, 3.35 s | 99.4%, 3.80 s |
| 300 nodes, 3 buoys, no fading | 99.4%, 2.09 s | 79.0%, 2.36 s | 99.0%, 2.38 s | 99.1%, 2.13 s |
| 300 nodes, 10 buoys, K = 9 | 99.7%, 2.31 s | 85.3%, 2.21 s | 100.0%, 2.39 s | 99.9%, 2.13 s |
| 300 nodes, 10 buoys, no fading | 99.8%, 1.80 s | 87.0%, 1.96 s | 99.9%, 1.76 s | 99.8%, 1.67 s |

## 5. 1 to 3 buoys

| Comparison | Cases | Delivery higher / lower (Holm) | Mean change in delivery (points) | Range over cases | Delay shorter / longer (Holm) | Mean change in delay (s) | Slowest 10% of packets (s) | Energy | Energy per delivered packet | First-node lifetime |
|---|---|---|---|---|---|---|---|---|---|---|
| LAQR-E v6 vs QLFR | 6 | **6 / 0** | +31.51 ± 2.62 | +20.4 to +44.9 | 0 / 1 | +0.19 ± 0.09 | +0.70 ± 0.25 | 0.73-0.91× (mean 0.79) | 0.48-0.58× | 1.07-1.43× |
| LAQR-E v6 vs QLFR + the same parts | 6 | **1 / 0** | +3.30 ± 1.64 | +0.6 to +5.1 | 6 / 0 | -1.16 ± 0.29 | -2.32 ± 0.61 | 0.87-0.96× (mean 0.92) | 0.82-0.96× | 1.00-1.11× |
| LAQR-E v6 vs LAQR-E v4 | 6 | **1 / 0** | +2.97 ± 1.56 | +0.6 to +5.7 | 2 / 0 | -0.19 ± 0.09 | -0.31 ± 0.20 | 0.82-0.94× (mean 0.89) | 0.80-0.94× | 1.03-1.17× |
| QLFR + the same parts vs QLFR | 6 | **6 / 0** | +28.21 ± 1.43 | +19.8 to +40.0 | 0 / 6 | +1.34 ± 0.36 | +3.02 ± 0.77 | 0.76-1.01× (mean 0.87) | 0.57-0.62× | 0.98-1.42× |
| LAQR-E v6 vs no Q-learning: depth and link quality | 6 | **3 / 0** | +6.23 ± 2.64 | +1.6 to +12.4 | 6 / 0 | -1.21 ± 0.31 | -2.64 ± 0.57 | 0.94-1.02× (mean 0.98) | 0.84-1.00× | 0.94-1.06× |
| LAQR-E v6 vs LQ-T2OR + the same parts | 6 | **0 / 0** | -1.13 ± 0.82 | -2.2 to -0.4 | 6 / 0 | -2.01 ± 0.07 | -2.86 ± 0.16 | 0.52-0.55× (mean 0.54) | 0.52-0.56× | 1.88-2.00× |

| Case | LAQR-E v6 | QLFR | QLFR + the same parts | LAQR-E v4 | LQ-T2OR | LQ-T2OR + the same parts | no Q-learning: depth and link quality |
|---|---|---|---|---|---|---|---|
| 300 nodes, 2 buoys | 99.5%, 2.84 s | 76.0%, 2.79 s | 98.0%, 3.47 s | 98.7%, 2.88 s | 70.3%, 3.52 s | 100.0%, 4.24 s | 97.2%, 3.57 s |
| 300 nodes, 1 buoy | 97.6%, 3.44 s | 62.3%, 3.24 s | 92.6%, 4.97 s | 93.8%, 3.52 s | 64.9%, 3.93 s | 99.8%, 5.20 s | 88.6%, 5.05 s |
| 300 nodes, 3 buoys | 99.6%, 2.65 s | 79.2%, 2.65 s | 99.0%, 3.05 s | 99.0%, 2.58 s | 72.3%, 3.37 s | 99.9%, 3.96 s | 98.0%, 3.10 s |
| 300 nodes, 1 buoy, no fading | 97.6%, 2.70 s | 66.2%, 2.90 s | 92.6%, 4.04 s | 94.2%, 3.09 s | 59.6%, 4.17 s | 99.6%, 5.78 s | 85.2%, 3.99 s |
| 500 nodes, 1 buoy | 97.9%, 4.62 s | 53.0%, 3.93 s | 93.0%, 6.51 s | 92.2%, 4.99 s | 63.1%, 5.06 s | 99.1%, 7.02 s | 90.0%, 6.58 s |
| 500 nodes, 2 buoys | 99.4%, 3.90 s | 65.8%, 3.53 s | 96.6%, 5.06 s | 95.8%, 4.24 s | 67.3%, 4.59 s | 99.9%, 6.03 s | 95.2%, 5.10 s |

## 6. Short candidate lists

| Comparison | Cases | Delivery higher / lower (Holm) | Mean change in delivery (points) | Range over cases | Delay shorter / longer (Holm) | Mean change in delay (s) | Slowest 10% of packets (s) | Energy | Energy per delivered packet | First-node lifetime |
|---|---|---|---|---|---|---|---|---|---|---|
| LAQR-E v6 vs QLFR | 8 | **8 / 0** | +59.85 ± 1.09 | +44.7 to +65.5 | 0 / 8 | +3.44 ± 0.07 | +6.18 ± 0.11 | 1.20-2.57× (mean 1.87) | 0.43-0.66× | 0.37-0.83× |
| LAQR-E v6 vs QLFR + the same parts | 8 | **5 / 0** | +1.50 ± 0.23 | +0.4 to +2.6 | 4 / 0 | -0.22 ± 0.07 | -0.34 ± 0.14 | 0.96-1.02× (mean 0.99) | 0.95-1.00× | 0.94-1.01× |
| LAQR-E v6 vs LAQR-E v4 | 8 | **8 / 0** | +11.22 ± 0.76 | +1.3 to +22.2 | 0 / 8 | +0.60 ± 0.06 | +0.74 ± 0.14 | 1.07-1.36× (mean 1.23) | 0.92-1.22× | 0.74-0.95× |
| QLFR + the same parts vs QLFR | 8 | **8 / 0** | +58.35 ± 0.90 | +44.2 to +64.6 | 0 / 8 | +3.66 ± 0.13 | +6.53 ± 0.21 | 1.23-2.54× (mean 1.88) | 0.46-0.68× | 0.39-0.84× |

| Case | LAQR-E v6 | QLFR | QLFR + the same parts | LAQR-E v4 |
|---|---|---|---|---|
| 100 nodes, list of 2 | 78.3%, 5.24 s | 13.8%, 0.96 s | 76.1%, 5.28 s | 56.2%, 4.94 s |
| 100 nodes, list of 3 | 89.8%, 5.03 s | 24.2%, 1.25 s | 88.9%, 5.11 s | 72.4%, 4.68 s |
| 100 nodes, list of 4 | 94.2%, 4.77 s | 30.0%, 1.52 s | 93.0%, 4.84 s | 80.4%, 4.62 s |
| 300 nodes, list of 2 | 80.3%, 5.65 s | 18.3%, 0.96 s | 77.6%, 5.96 s | 67.2%, 4.53 s |
| 300 nodes, list of 3 | 94.3%, 5.10 s | 33.3%, 1.30 s | 92.5%, 5.36 s | 85.8%, 4.11 s |
| 300 nodes, list of 4 | 98.2%, 4.41 s | 42.6%, 1.66 s | 97.5%, 4.83 s | 93.1%, 3.84 s |
| 300 nodes, list of 6 | 99.7%, 3.85 s | 55.0%, 2.42 s | 99.3%, 4.18 s | 98.4%, 3.72 s |
| 500 nodes, list of 3 | 94.4%, 5.15 s | 35.0%, 1.32 s | 92.3%, 5.44 s | 87.3%, 3.92 s |

## 7. Failures and errors

| Comparison | Cases | Delivery higher / lower (Holm) | Mean change in delivery (points) | Range over cases | Delay shorter / longer (Holm) | Mean change in delay (s) | Slowest 10% of packets (s) | Energy | Energy per delivered packet | First-node lifetime |
|---|---|---|---|---|---|---|---|---|---|---|
| LAQR-E v6 vs QLFR | 22 | **22 / 0** | +24.71 ± 0.80 | +4.8 to +78.7 | 0 / 15 | +0.41 ± 0.02 | +0.95 ± 0.08 | 0.68-1.53× (mean 0.87) | 0.31-0.75× | 0.64-1.66× |
| LAQR-E v6 vs QLFR + the same parts | 22 | **0 / 0** | +0.13 ± 0.11 | -0.1 to +0.7 | 22 / 0 | -0.16 ± 0.03 | -0.32 ± 0.06 | 0.97-1.05× (mean 1.00) | 0.96-1.05× | 0.93-1.02× |
| LAQR-E v6 vs LAQR-E v4 | 22 | **9 / 0** | +1.18 ± 0.15 | -0.1 to +5.9 | 1 / 7 | +0.05 ± 0.03 | +0.21 ± 0.07 | 0.89-1.07× (mean 1.00) | 0.89-1.01× | 0.95-1.12× |
| QLFR + the same parts vs QLFR | 22 | **22 / 0** | +24.58 ± 0.81 | +4.8 to +78.6 | 0 / 22 | +0.57 ± 0.04 | +1.26 ± 0.10 | 0.66-1.50× (mean 0.87) | 0.31-0.71× | 0.68-1.75× |
| LAQR-E v6 vs LQ-T2OR + the same parts | 22 | **0 / 0** | -0.17 ± 0.08 | -0.8 to +0.2 | 22 / 0 | -0.96 ± 0.03 | -1.66 ± 0.08 | 0.49-0.72× (mean 0.60) | 0.49-0.72× | 1.32-1.93× |

| Case | LAQR-E v6 | QLFR | QLFR + the same parts | LAQR-E v4 | LQ-T2OR | LQ-T2OR + the same parts |
|---|---|---|---|---|---|---|
| 300 nodes: 40% of the nodes fail | 99.6%, 2.57 s | 78.2%, 2.29 s | 99.8%, 2.78 s | 99.4%, 2.50 s | 71.8%, 3.05 s | 99.9%, 3.75 s |
| 300 nodes: 20% of the nodes fail | 99.6%, 2.52 s | 79.9%, 2.41 s | 99.6%, 2.79 s | 99.7%, 2.41 s | 72.8%, 3.13 s | 100.0%, 3.73 s |
| 300 nodes: 3 of 5 buoys fail | 99.4%, 2.71 s | 79.0%, 2.61 s | 99.1%, 3.11 s | 99.3%, 2.59 s | 70.8%, 3.41 s | 99.9%, 4.19 s |
| 300 nodes: empty region, radius 100 m | 99.9%, 2.35 s | 83.5%, 2.39 s | 99.9%, 2.61 s | 99.8%, 2.30 s | 74.8%, 3.15 s | 99.9%, 3.57 s |
| 300 nodes: empty region, radius 150 m | 99.8%, 2.33 s | 85.1%, 2.37 s | 99.7%, 2.57 s | 99.8%, 2.27 s | 74.6%, 3.16 s | 100.0%, 3.56 s |
| 300 nodes: rough sea, 6 dB | 100.0%, 0.83 s | 95.0%, 0.74 s | 100.0%, 0.90 s | 100.0%, 0.72 s | 93.3%, 1.67 s | 100.0%, 1.38 s |
| 300 nodes: rough sea, 10 dB | 100.0%, 0.61 s | 95.2%, 0.53 s | 100.0%, 0.66 s | 100.0%, 0.56 s | 98.4%, 1.08 s | 100.0%, 0.84 s |
| 300 nodes: depth error 2 m | 99.9%, 2.56 s | 82.3%, 2.50 s | 99.6%, 2.73 s | 99.7%, 2.40 s | 72.6%, 3.18 s | 100.0%, 3.73 s |
| 300 nodes: depth error 10 m | 99.9%, 2.55 s | 82.1%, 2.39 s | 99.7%, 2.70 s | 99.6%, 2.41 s | 72.6%, 3.18 s | 99.7%, 3.69 s |
| 300 nodes: beacon times off by 2 s | 99.7%, 2.65 s | 80.0%, 2.55 s | 99.8%, 2.89 s | 99.6%, 2.51 s | 73.7%, 3.22 s | 99.9%, 3.72 s |
| 300 nodes: beacon times off by 10 s | 99.7%, 3.29 s | 48.8%, 2.38 s | 99.4%, 3.60 s | 99.3%, 3.11 s | 67.8%, 3.34 s | 99.8%, 3.94 s |
| 150 nodes: 20% of the nodes fail | 99.4%, 2.74 s | 66.3%, 1.98 s | 99.3%, 2.84 s | 96.7%, 2.76 s | 69.9%, 2.84 s | 99.8%, 3.85 s |
| 150 nodes: 40% of the nodes fail | 99.0%, 2.86 s | 59.3%, 1.89 s | 98.9%, 2.93 s | 93.9%, 2.89 s | 66.2%, 2.83 s | 99.2%, 4.14 s |
| 150 nodes: 3 of 5 buoys fail | 99.0%, 3.00 s | 65.7%, 2.22 s | 98.3%, 3.25 s | 96.7%, 3.01 s | 66.7%, 3.04 s | 99.7%, 4.30 s |
| 150 nodes: empty region, radius 100 m | 99.6%, 2.66 s | 71.3%, 2.04 s | 99.2%, 2.78 s | 97.8%, 2.65 s | 72.9%, 2.88 s | 99.7%, 3.69 s |
| 150 nodes: empty region, radius 150 m | 99.4%, 2.59 s | 71.1%, 1.98 s | 99.4%, 2.69 s | 97.5%, 2.58 s | 72.9%, 2.85 s | 99.7%, 3.62 s |
| 150 nodes: rough sea, 6 dB | 100.0%, 0.83 s | 94.8%, 0.76 s | 100.0%, 0.86 s | 100.0%, 0.76 s | 94.7%, 1.36 s | 100.0%, 1.17 s |
| 150 nodes: rough sea, 10 dB | 100.0%, 0.61 s | 95.0%, 0.53 s | 100.0%, 0.65 s | 100.0%, 0.57 s | 99.1%, 0.90 s | 100.0%, 0.74 s |
| 150 nodes: depth error 2 m | 99.4%, 2.72 s | 71.2%, 2.11 s | 99.5%, 2.80 s | 97.7%, 2.70 s | 71.8%, 2.85 s | 99.6%, 3.70 s |
| 150 nodes: depth error 10 m | 99.5%, 2.67 s | 70.2%, 2.04 s | 99.2%, 2.82 s | 97.3%, 2.68 s | 71.8%, 2.85 s | 99.6%, 3.68 s |
| 150 nodes: beacon times off by 2 s | 99.5%, 2.80 s | 67.8%, 2.10 s | 99.4%, 2.91 s | 97.3%, 2.76 s | 71.3%, 2.87 s | 99.5%, 3.70 s |
| 150 nodes: beacon times off by 10 s | 99.1%, 3.21 s | 20.4%, 1.62 s | 99.1%, 3.29 s | 93.2%, 3.32 s | 61.3%, 3.00 s | 99.4%, 3.87 s |

## 8. Heavy traffic

| Comparison | Cases | Delivery higher / lower (Holm) | Mean change in delivery (points) | Range over cases | Delay shorter / longer (Holm) | Mean change in delay (s) | Slowest 10% of packets (s) | Energy | Energy per delivered packet | First-node lifetime |
|---|---|---|---|---|---|---|---|---|---|---|
| LAQR-E v6 vs QLFR | 9 | **9 / 0** | +47.84 ± 0.73 | +23.2 to +64.0 | 0 / 9 | +5.94 ± 0.31 | +9.93 ± 0.42 | 0.99-2.83× (mean 1.71) | 0.60-0.80× | 0.35-1.00× |
| LAQR-E v6 vs QLFR + the same parts | 9 | **4 / 1** | +1.27 ± 0.55 | -1.4 to +4.5 | 3 / 1 | -0.39 ± 0.16 | -0.63 ± 0.23 | 0.97-1.03× (mean 1.00) | 0.94-1.05× | 0.95-1.01× |
| LAQR-E v6 vs LAQR-E v4 | 9 | **6 / 0** | +4.72 ± 0.80 | +0.3 to +15.2 | 1 / 5 | +0.79 ± 0.27 | +1.06 ± 0.34 | 1.01-1.08× (mean 1.04) | 0.82-1.06× | 0.92-1.04× |
| QLFR + the same parts vs QLFR | 9 | **9 / 0** | +46.57 ± 0.86 | +24.6 to +64.0 | 0 / 9 | +6.33 ± 0.26 | +10.57 ± 0.37 | 1.02-2.75× (mean 1.70) | 0.58-0.77× | 0.36-0.99× |
| LAQR-E v6 vs LAQR-E v5 | 9 | **7 / 0** | +8.65 ± 0.42 | +0.1 to +20.8 | 8 / 0 | -3.08 ± 0.25 | -3.72 ± 0.31 | 0.84-1.03× (mean 0.95) | 0.77-0.94× | 0.94-1.20× |
| LAQR-E v6 vs no Q-learning: depth and link quality | 9 | **0 / 4** | -1.98 ± 0.56 | -6.0 to +0.9 | 0 / 6 | +0.95 ± 0.16 | +1.33 ± 0.18 | 1.01-1.10× (mean 1.06) | 1.03-1.13× | 0.84-0.93× |

| Case | LAQR-E v6 | QLFR | QLFR + the same parts | LAQR-E v4 | LAQR-E v5 | no Q-learning: depth and link quality |
|---|---|---|---|---|---|---|
| 100 nodes, 20 sources, K = 9 | 81.3%, 7.86 s | 17.3%, 1.95 s | 81.3%, 7.79 s | 66.1%, 7.76 s | 75.9%, 7.78 s | 81.9%, 7.71 s |
| 300 nodes, 15 sources, K = 9 | 99.0%, 5.43 s | 47.2%, 3.17 s | 98.3%, 5.66 s | 97.3%, 5.37 s | 98.9%, 6.06 s | 98.5%, 5.33 s |
| 300 nodes, 20 sources, K = 9 | 95.3%, 7.50 s | 38.7%, 3.38 s | 94.0%, 7.74 s | 92.4%, 7.17 s | 89.1%, 11.39 s | 95.7%, 6.86 s |
| 300 nodes, 20 sources, no fading | 92.6%, 8.41 s | 38.0%, 3.16 s | 91.4%, 8.64 s | 85.8%, 8.79 s | 82.1%, 11.86 s | 95.1%, 7.04 s |
| 300 nodes, 30 sources, K = 9 | 70.1%, 13.31 s | 26.8%, 3.54 s | 69.8%, 13.06 s | 66.7%, 11.44 s | 59.7%, 16.27 s | 74.8%, 11.39 s |
| 300 nodes, 50 sources, K = 9 | 39.2%, 16.92 s | 15.9%, 3.62 s | 40.6%, 16.48 s | 30.5%, 14.91 s | 35.3%, 17.71 s | 43.0%, 16.06 s |
| 500 nodes, 10 sources, K = 9 | 99.8%, 3.82 s | 61.3%, 3.33 s | 99.5%, 4.31 s | 99.5%, 3.63 s | 99.7%, 4.02 s | 98.9%, 4.09 s |
| 500 nodes, 20 sources, K = 9 | 93.2%, 8.69 s | 40.1%, 3.79 s | 88.7%, 10.36 s | 91.4%, 7.14 s | 72.4%, 17.74 s | 94.0%, 7.54 s |
| 500 nodes, 20 sources, no fading | 85.0%, 11.27 s | 39.4%, 3.70 s | 80.5%, 12.60 s | 82.3%, 9.73 s | 64.5%, 18.20 s | 91.0%, 8.57 s |

## 9. v6 without one part

Each row is the version without the part, compared with the complete v6.

### All 6 cases

| Comparison | Cases | Delivery higher / lower (Holm) | Mean change in delivery (points) | Range over cases | Delay shorter / longer (Holm) | Mean change in delay (s) | Slowest 10% of packets (s) | Energy | Energy per delivered packet | First-node lifetime |
|---|---|---|---|---|---|---|---|---|---|---|
| no retries vs LAQR-E v6 | 6 | **0 / 6** | -36.89 ± 1.11 | -55.7 to -21.3 | 6 / 0 | -2.34 ± 0.29 | -4.61 ± 0.43 | 0.45-0.82× (mean 0.66) | 1.01-1.15× | 1.22-2.44× |
| no open retries, no thin-area rule vs LAQR-E v6 | 6 | **0 / 6** | -4.89 ± 1.01 | -10.5 to -0.6 | 2 / 1 | -0.62 ± 0.29 | -1.15 ± 0.43 | 0.81-0.97× (mean 0.92) | 0.86-1.03× | 1.02-1.27× |
| no delivery notices vs LAQR-E v6 | 6 | **0 / 5** | -8.51 ± 0.45 | -34.8 to -0.4 | 0 / 6 | +3.52 ± 0.21 | +5.59 ± 0.34 | 0.98-1.93× (mean 1.63) | 1.58-1.97× | 0.42-1.05× |
| no one-retry limit for nodes that step in vs LAQR-E v6 | 6 | **2 / 1** | -3.17 ± 0.35 | -21.4 to +1.2 | 0 / 1 | +2.13 ± 0.12 | +2.73 ± 0.18 | 1.00-1.02× (mean 1.01) | 1.00-1.31× | 0.98-1.03× |
| no Q-learning: depth and link quality vs LAQR-E v6 | 6 | **0 / 1** | -1.30 ± 0.86 | -7.3 to +0.7 | 1 / 1 | +0.08 ± 0.21 | +0.36 ± 0.42 | 0.94-1.06× (mean 0.97) | 0.94-1.15× | 1.02-1.15× |
| no thin-area rule vs LAQR-E v6 | 6 | **0 / 2** | -0.82 ± 0.23 | -2.1 to +0.1 | 0 / 2 | +0.06 ± 0.09 | +0.11 ± 0.07 | 0.97-1.00× (mean 0.98) | 0.98-1.01× | 1.00-1.04× |
| buoys without a radio link between them vs LAQR-E v6 | 6 | **0 / 1** | -0.80 ± 0.25 | -4.1 to +0.1 | 0 / 1 | +0.32 ± 0.14 | +0.47 ± 0.14 | 1.00-1.04× (mean 1.03) | 1.00-1.09× | 0.96-1.00× |
| delivered packets not named in data vs LAQR-E v6 | 6 | **0 / 1** | -0.92 ± 0.32 | -5.4 to +0.1 | 0 / 2 | +0.36 ± 0.12 | +0.62 ± 0.20 | 1.01-1.03× (mean 1.03) | 1.01-1.10× | 0.97-1.00× |
| no delivered answers vs LAQR-E v6 | 6 | **0 / 0** | +0.09 ± 0.33 | -0.2 to +0.3 | 1 / 0 | -0.06 ± 0.12 | -0.13 ± 0.14 | 0.99-1.01× (mean 1.00) | 0.99-1.01× | 0.98-1.05× |
| buoys do not repeat a notice for late copies vs LAQR-E v6 | 6 | **1 / 1** | -0.17 ± 0.21 | -1.8 to +0.6 | 1 / 1 | +0.09 ± 0.07 | +0.12 ± 0.13 | 0.91-0.98× (mean 0.95) | 0.92-1.00× | 0.98-1.07× |
| shorter waits before a retry vs LAQR-E v6 | 6 | **0 / 2** | -1.39 ± 0.40 | -5.3 to -0.0 | 0 / 0 | -0.11 ± 0.17 | -0.34 ± 0.16 | 0.99-1.05× (mean 1.03) | 1.02-1.08× | 0.94-1.03× |
| discount 0.8 vs LAQR-E v6 | 6 | **0 / 0** | +0.11 ± 0.26 | -1.1 to +1.2 | 3 / 0 | -0.18 ± 0.10 | -0.25 ± 0.14 | 0.96-0.99× (mean 0.97) | 0.96-1.00× | 1.03-1.10× |
| gate of v5 added vs LAQR-E v6 | 6 | **0 / 0** | +0.10 ± 0.50 | -0.4 to +1.1 | 0 / 1 | +0.02 ± 0.15 | +0.15 ± 0.17 | 0.96-0.99× (mean 0.97) | 0.96-0.98× | 0.99-1.05× |
| links learned from data added vs LAQR-E v6 | 6 | **0 / 1** | -0.56 ± 0.39 | -3.7 to +0.1 | 0 / 1 | +0.38 ± 0.17 | +0.55 ± 0.18 | 1.02-1.09× (mean 1.04) | 1.02-1.09× | 0.96-0.99× |

### 5 buoys, 5 and 10 sources

| Comparison | Cases | Delivery higher / lower (Holm) | Mean change in delivery (points) | Range over cases | Delay shorter / longer (Holm) | Mean change in delay (s) | Slowest 10% of packets (s) | Energy | Energy per delivered packet | First-node lifetime |
|---|---|---|---|---|---|---|---|---|---|---|
| no retries vs LAQR-E v6 | 4 | **0 / 4** | -34.05 ± 1.33 | -48.3 to -21.3 | 4 / 0 | -1.42 ± 0.07 | -2.96 ± 0.14 | 0.53-0.82× (mean 0.68) | 1.01-1.08× | 1.22-1.97× |
| no open retries, no thin-area rule vs LAQR-E v6 | 4 | **0 / 4** | -5.36 ± 0.94 | -10.5 to -0.6 | 1 / 1 | -0.04 ± 0.03 | -0.06 ± 0.08 | 0.92-0.97× (mean 0.94) | 0.95-1.03× | 1.02-1.09× |
| no delivery notices vs LAQR-E v6 | 4 | **0 / 3** | -3.56 ± 0.47 | -6.5 to -0.4 | 0 / 4 | +2.31 ± 0.13 | +4.46 ± 0.21 | 1.64-1.80× (mean 1.72) | 1.68-1.92× | 0.46-0.57× |
| no one-retry limit for nodes that step in vs LAQR-E v6 | 4 | **2 / 0** | +0.48 ± 0.19 | -0.1 to +1.2 | 0 / 0 | +0.02 ± 0.05 | +0.05 ± 0.09 | 1.01-1.02× (mean 1.01) | 1.00-1.01× | 0.98-1.01× |
| no Q-learning: depth and link quality vs LAQR-E v6 | 4 | **0 / 0** | -0.29 ± 0.48 | -0.5 to +0.0 | 0 / 0 | +0.02 ± 0.14 | +0.16 ± 0.28 | 0.95-0.96× (mean 0.95) | 0.95-0.96× | 1.10-1.15× |
| no thin-area rule vs LAQR-E v6 | 4 | **0 / 2** | -1.02 ± 0.44 | -2.1 to +0.1 | 0 / 2 | +0.08 ± 0.04 | +0.12 ± 0.05 | 0.97-0.99× (mean 0.98) | 0.98-1.01× | 1.00-1.03× |
| buoys without a radio link between them vs LAQR-E v6 | 4 | **0 / 0** | -0.17 ± 0.27 | -0.3 to +0.1 | 0 / 0 | +0.04 ± 0.04 | +0.10 ± 0.09 | 1.02-1.03× (mean 1.03) | 1.03-1.03× | 0.96-0.99× |
| delivered packets not named in data vs LAQR-E v6 | 4 | **0 / 0** | -0.03 ± 0.34 | -0.3 to +0.1 | 0 / 1 | +0.05 ± 0.06 | +0.20 ± 0.15 | 1.02-1.03× (mean 1.03) | 1.02-1.03× | 0.97-0.98× |
| no delivered answers vs LAQR-E v6 | 4 | **0 / 0** | +0.16 ± 0.44 | -0.0 to +0.3 | 1 / 0 | -0.06 ± 0.04 | -0.08 ± 0.08 | 0.99-1.01× (mean 1.00) | 0.99-1.01× | 0.98-1.03× |
| buoys do not repeat a notice for late copies vs LAQR-E v6 | 4 | **1 / 0** | +0.26 ± 0.18 | -0.1 to +0.6 | 1 / 0 | -0.02 ± 0.03 | -0.03 ± 0.08 | 0.91-0.95× (mean 0.93) | 0.92-0.94× | 1.04-1.07× |
| shorter waits before a retry vs LAQR-E v6 | 4 | **0 / 1** | -0.61 ± 0.29 | -2.2 to -0.0 | 0 / 0 | -0.01 ± 0.04 | -0.14 ± 0.11 | 1.02-1.05× (mean 1.04) | 1.02-1.08× | 0.94-0.96× |
| discount 0.8 vs LAQR-E v6 | 4 | **0 / 0** | +0.14 ± 0.25 | -0.0 to +0.3 | 2 / 0 | -0.04 ± 0.05 | -0.05 ± 0.09 | 0.96-0.98× (mean 0.97) | 0.96-0.98× | 1.03-1.10× |
| gate of v5 added vs LAQR-E v6 | 4 | **0 / 0** | -0.01 ± 0.26 | -0.2 to +0.2 | 0 / 1 | +0.07 ± 0.03 | +0.25 ± 0.10 | 0.97-0.98× (mean 0.97) | 0.97-0.98× | 1.01-1.04× |
| links learned from data added vs LAQR-E v6 | 4 | **0 / 0** | +0.10 ± 0.26 | -0.1 to +0.1 | 0 / 0 | +0.03 ± 0.06 | +0.05 ± 0.11 | 1.02-1.06× (mean 1.04) | 1.02-1.06× | 0.96-0.99× |

### 1 buoy

| Comparison | Cases | Delivery higher / lower (Holm) | Mean change in delivery (points) | Range over cases | Delay shorter / longer (Holm) | Mean change in delay (s) | Slowest 10% of packets (s) | Energy | Energy per delivered packet | First-node lifetime |
|---|---|---|---|---|---|---|---|---|---|---|
| no retries vs LAQR-E v6 | 1 | **0 / 1** | -29.44 ± 2.34 | -29.4 to -29.4 | 1 / 0 | -1.18 ± 0.18 | -2.74 ± 0.44 | 0.75-0.75× (mean 0.75) | 1.07-1.07× | 1.37-1.37× |
| no open retries, no thin-area rule vs LAQR-E v6 | 1 | **0 / 1** | -3.36 ± 1.58 | -3.4 to -3.4 | 0 / 0 | -0.10 ± 0.13 | -0.31 ± 0.38 | 0.94-0.94× (mean 0.94) | 0.97-0.97× | 1.05-1.05× |
| no delivery notices vs LAQR-E v6 | 1 | **0 / 1** | -2.00 ± 0.87 | -2.0 to -2.0 | 0 / 1 | +2.03 ± 0.27 | +3.98 ± 0.43 | 1.93-1.93× (mean 1.93) | 1.97-1.97× | 0.42-0.42× |
| no one-retry limit for nodes that step in vs LAQR-E v6 | 1 | **0 / 0** | +0.40 ± 0.62 | +0.4 to +0.4 | 0 / 0 | +0.05 ± 0.14 | +0.20 ± 0.34 | 1.00-1.00× (mean 1.00) | 1.00-1.00× | 1.03-1.03× |
| no Q-learning: depth and link quality vs LAQR-E v6 | 1 | **0 / 1** | -7.32 ± 3.41 | -7.3 to -7.3 | 0 / 1 | +1.59 ± 0.42 | +3.68 ± 0.91 | 1.06-1.06× (mean 1.06) | 1.15-1.15× | 1.02-1.02× |
| no thin-area rule vs LAQR-E v6 | 1 | **0 / 0** | -0.44 ± 0.64 | -0.4 to -0.4 | 0 / 0 | -0.05 ± 0.07 | -0.03 ± 0.28 | 0.98-0.98× (mean 0.98) | 0.98-0.98× | 1.04-1.04× |
| buoys without a radio link between them vs LAQR-E v6 | 1 | **0 / 0** | +0.00 ± 0.00 | +0.0 to +0.0 | 0 / 0 | +0.00 ± 0.00 | +0.00 ± 0.00 | 1.00-1.00× (mean 1.00) | 1.00-1.00× | 1.00-1.00× |
| delivered packets not named in data vs LAQR-E v6 | 1 | **0 / 0** | +0.00 ± 0.56 | +0.0 to +0.0 | 0 / 0 | +0.02 ± 0.16 | +0.03 ± 0.32 | 1.01-1.01× (mean 1.01) | 1.01-1.01× | 1.00-1.00× |
| no delivered answers vs LAQR-E v6 | 1 | **0 / 0** | +0.08 ± 0.72 | +0.1 to +0.1 | 0 / 0 | -0.11 ± 0.13 | -0.37 ± 0.42 | 1.00-1.00× (mean 1.00) | 1.00-1.00× | 1.05-1.05× |
| buoys do not repeat a notice for late copies vs LAQR-E v6 | 1 | **0 / 0** | -0.24 ± 0.31 | -0.2 to -0.2 | 0 / 0 | -0.01 ± 0.09 | -0.08 ± 0.21 | 0.98-0.98× (mean 0.98) | 0.99-0.99× | 1.03-1.03× |
| shorter waits before a retry vs LAQR-E v6 | 1 | **0 / 1** | -0.60 ± 0.51 | -0.6 to -0.6 | 0 / 0 | -0.10 ± 0.17 | -0.26 ± 0.37 | 1.04-1.04× (mean 1.04) | 1.04-1.04× | 0.97-0.97× |
| discount 0.8 vs LAQR-E v6 | 1 | **0 / 1** | -1.08 ± 0.87 | -1.1 to -1.1 | 0 / 1 | +0.16 ± 0.16 | +0.42 ± 0.41 | 0.99-0.99× (mean 0.99) | 1.00-1.00× | 1.09-1.09× |
| gate of v5 added vs LAQR-E v6 | 1 | **0 / 0** | -0.44 ± 0.51 | -0.4 to -0.4 | 0 / 0 | +0.07 ± 0.13 | +0.13 ± 0.39 | 0.96-0.96× (mean 0.96) | 0.96-0.96× | 1.05-1.05× |
| links learned from data added vs LAQR-E v6 | 1 | **0 / 0** | -0.04 ± 0.44 | -0.0 to -0.0 | 0 / 1 | +0.18 ± 0.15 | +0.27 ± 0.29 | 1.09-1.09× (mean 1.09) | 1.09-1.09× | 0.97-0.97× |

### 500 nodes, 20 sources

| Comparison | Cases | Delivery higher / lower (Holm) | Mean change in delivery (points) | Range over cases | Delay shorter / longer (Holm) | Mean change in delay (s) | Slowest 10% of packets (s) | Energy | Energy per delivered packet | First-node lifetime |
|---|---|---|---|---|---|---|---|---|---|---|
| no retries vs LAQR-E v6 | 1 | **0 / 1** | -55.69 ± 4.58 | -55.7 to -55.7 | 1 / 0 | -7.14 ± 1.73 | -13.06 ± 2.55 | 0.45-0.45× (mean 0.45) | 1.15-1.15× | 2.44-2.44× |
| no open retries, no thin-area rule vs LAQR-E v6 | 1 | **0 / 1** | -4.55 ± 4.18 | -4.6 to -4.6 | 1 / 0 | -3.44 ± 1.68 | -6.31 ± 2.46 | 0.81-0.81× (mean 0.81) | 0.86-0.86× | 1.27-1.27× |
| no delivery notices vs LAQR-E v6 | 1 | **0 / 1** | -34.79 ± 2.43 | -34.8 to -34.8 | 0 / 1 | +9.88 ± 1.45 | +11.74 ± 2.10 | 0.98-0.98× (mean 0.98) | 1.58-1.58× | 1.05-1.05× |
| no one-retry limit for nodes that step in vs LAQR-E v6 | 1 | **0 / 1** | -21.36 ± 2.07 | -21.4 to -21.4 | 0 / 1 | +12.62 ± 0.73 | +15.99 ± 0.82 | 1.00-1.00× (mean 1.00) | 1.31-1.31× | 1.02-1.02× |
| no Q-learning: depth and link quality vs LAQR-E v6 | 1 | **0 / 0** | +0.67 ± 1.11 | +0.7 to +0.7 | 1 / 0 | -1.18 ± 0.48 | -2.16 ± 0.84 | 0.94-0.94× (mean 0.94) | 0.94-0.94× | 1.12-1.12× |
| no thin-area rule vs LAQR-E v6 | 1 | **0 / 0** | -0.43 ± 1.31 | -0.4 to -0.4 | 0 / 0 | +0.10 ± 0.46 | +0.20 ± 0.53 | 1.00-1.00× (mean 1.00) | 1.00-1.00× | 1.00-1.00× |
| buoys without a radio link between them vs LAQR-E v6 | 1 | **0 / 1** | -4.14 ± 2.02 | -4.1 to -4.1 | 0 / 1 | +1.73 ± 0.77 | +2.41 ± 0.78 | 1.04-1.04× (mean 1.04) | 1.09-1.09× | 0.97-0.97× |
| delivered packets not named in data vs LAQR-E v6 | 1 | **0 / 1** | -5.41 ± 2.01 | -5.4 to -5.4 | 0 / 1 | +1.93 ± 0.61 | +2.92 ± 0.67 | 1.03-1.03× (mean 1.03) | 1.10-1.10× | 0.97-0.97× |
| no delivered answers vs LAQR-E v6 | 1 | **0 / 0** | -0.15 ± 1.28 | -0.2 to -0.2 | 0 / 0 | -0.02 ± 0.59 | -0.11 ± 0.58 | 1.00-1.00× (mean 1.00) | 1.00-1.00× | 0.99-0.99× |
| buoys do not repeat a notice for late copies vs LAQR-E v6 | 1 | **0 / 1** | -1.81 ± 1.08 | -1.8 to -1.8 | 0 / 1 | +0.64 ± 0.38 | +0.90 ± 0.48 | 0.97-0.97× (mean 0.97) | 1.00-1.00× | 0.98-0.98× |
| shorter waits before a retry vs LAQR-E v6 | 1 | **0 / 1** | -5.29 ± 2.48 | -5.3 to -5.3 | 0 / 0 | -0.51 ± 1.08 | -1.21 ± 1.18 | 0.99-0.99× (mean 0.99) | 1.05-1.05× | 1.03-1.03× |
| discount 0.8 vs LAQR-E v6 | 1 | **0 / 0** | +1.23 ± 1.29 | +1.2 to +1.2 | 1 / 0 | -1.08 ± 0.56 | -1.70 ± 0.64 | 0.97-0.97× (mean 0.97) | 0.96-0.96× | 1.06-1.06× |
| gate of v5 added vs LAQR-E v6 | 1 | **0 / 0** | +1.11 ± 3.09 | +1.1 to +1.1 | 0 / 0 | -0.26 ± 0.99 | -0.24 ± 1.21 | 0.99-0.99× (mean 0.99) | 0.98-0.98× | 0.99-0.99× |
| links learned from data added vs LAQR-E v6 | 1 | **0 / 1** | -3.72 ± 2.43 | -3.7 to -3.7 | 0 / 1 | +1.99 ± 0.92 | +2.82 ± 0.98 | 1.03-1.03× (mean 1.03) | 1.08-1.08× | 0.97-0.97× |

### 100 nodes

| Comparison | Cases | Delivery higher / lower (Holm) | Mean change in delivery (points) | Range over cases | Delay shorter / longer (Holm) | Mean change in delay (s) | Slowest 10% of packets (s) | Energy | Energy per delivered packet | First-node lifetime |
|---|---|---|---|---|---|---|---|---|---|---|
| no retries vs LAQR-E v6 | 2 | **0 / 2** | -37.04 ± 0.88 | -48.3 to -25.8 | 2 / 0 | -1.67 ± 0.09 | -3.40 ± 0.16 | 0.53-0.75× (mean 0.64) | 1.01-1.08× | 1.38-1.97× |
| no open retries, no thin-area rule vs LAQR-E v6 | 2 | **0 / 2** | -8.94 ± 0.74 | -10.5 to -7.4 | 0 / 1 | +0.02 ± 0.04 | +0.06 ± 0.10 | 0.92-0.93× (mean 0.92) | 1.00-1.03× | 1.06-1.07× |
| no delivery notices vs LAQR-E v6 | 2 | **0 / 2** | -3.72 ± 0.38 | -6.2 to -1.3 | 0 / 2 | +1.19 ± 0.05 | +2.48 ± 0.13 | 1.64-1.65× (mean 1.65) | 1.68-1.75× | 0.55-0.57× |
| no one-retry limit for nodes that step in vs LAQR-E v6 | 2 | **2 / 0** | +0.86 ± 0.24 | +0.5 to +1.2 | 0 / 1 | +0.05 ± 0.03 | +0.09 ± 0.09 | 1.02-1.02× (mean 1.02) | 1.00-1.01× | 0.99-1.01× |
| no Q-learning: depth and link quality vs LAQR-E v6 | 2 | **0 / 0** | -0.17 ± 0.27 | -0.4 to +0.0 | 0 / 0 | -0.03 ± 0.06 | -0.02 ± 0.12 | 0.95-0.96× (mean 0.95) | 0.95-0.96× | 1.10-1.10× |
| no thin-area rule vs LAQR-E v6 | 2 | **0 / 2** | -1.89 ± 0.37 | -2.1 to -1.7 | 0 / 2 | +0.17 ± 0.04 | +0.30 ± 0.10 | 0.97-0.99× (mean 0.98) | 0.98-1.01× | 1.01-1.03× |
| buoys without a radio link between them vs LAQR-E v6 | 2 | **0 / 0** | +0.04 ± 0.25 | -0.1 to +0.1 | 0 / 0 | +0.02 ± 0.03 | +0.02 ± 0.08 | 1.02-1.03× (mean 1.03) | 1.03-1.03× | 0.97-0.99× |
| delivered packets not named in data vs LAQR-E v6 | 2 | **0 / 0** | +0.00 ± 0.24 | -0.1 to +0.1 | 0 / 2 | +0.07 ± 0.03 | +0.15 ± 0.09 | 1.03-1.03× (mean 1.03) | 1.03-1.03× | 0.97-0.97× |
| no delivered answers vs LAQR-E v6 | 2 | **0 / 0** | +0.13 ± 0.31 | +0.0 to +0.3 | 1 / 0 | -0.05 ± 0.03 | -0.14 ± 0.07 | 0.99-1.00× (mean 1.00) | 0.99-1.00× | 1.00-1.02× |
| buoys do not repeat a notice for late copies vs LAQR-E v6 | 2 | **1 / 0** | +0.30 ± 0.22 | +0.1 to +0.6 | 0 / 0 | -0.03 ± 0.03 | -0.09 ± 0.08 | 0.94-0.95× (mean 0.94) | 0.94-0.94× | 1.04-1.04× |
| shorter waits before a retry vs LAQR-E v6 | 2 | **0 / 1** | -1.29 ± 0.29 | -2.2 to -0.4 | 0 / 0 | -0.05 ± 0.04 | -0.29 ± 0.10 | 1.05-1.05× (mean 1.05) | 1.05-1.08× | 0.94-0.95× |
| discount 0.8 vs LAQR-E v6 | 2 | **0 / 0** | +0.21 ± 0.26 | +0.1 to +0.3 | 2 / 0 | -0.07 ± 0.04 | -0.14 ± 0.09 | 0.98-0.98× (mean 0.98) | 0.98-0.98× | 1.03-1.04× |
| gate of v5 added vs LAQR-E v6 | 2 | **0 / 0** | +0.13 ± 0.27 | +0.1 to +0.2 | 0 / 0 | +0.01 ± 0.04 | +0.05 ± 0.08 | 0.97-0.98× (mean 0.98) | 0.97-0.98× | 1.03-1.04× |
| links learned from data added vs LAQR-E v6 | 2 | **0 / 0** | +0.03 ± 0.33 | +0.0 to +0.1 | 0 / 0 | +0.04 ± 0.04 | +0.02 ± 0.08 | 1.02-1.03× (mean 1.02) | 1.02-1.03× | 0.98-0.99× |

## 10. The base paper's own tests

### LAQR-E v6 vs QLFR

| Setting | Node counts | Delivery higher / lower (Holm) | Delivery change (points) | Delay shorter / longer (Holm) | Delay change (s) | Delay ratio | Energy ratio | Lifetime ratio | Energy per delivered packet | Data transmissions per packet |
|---|---|---|---|---|---|---|---|---|---|---|
| k = 0.05 s, v = 3 m/s | 9 | **9 / 0** | +32.36 (+24.0 to +48.2) | 0 / 9 | +0.61 (+0.20 to +1.50) | 1.14-2.47× (mean 1.51) | 0.86-1.31× (mean 0.95) | 0.77-1.15× (mean 1.06) | 0.61-0.67× (mean 0.62) | 0.57-1.83× (mean 0.91) |
| k = 0.01 s, v = 3 m/s | 9 | **9 / 0** | +55.94 (+51.0 to +67.0) | 0 / 9 | +1.25 (+1.00 to +1.93) | 2.00-3.29× (mean 2.33) | 1.14-1.60× (mean 1.24) | 0.62-0.87× (mean 0.81) | 0.40-0.56× (mean 0.52) | 1.28-2.69× (mean 1.70) |
| k = 0.1 s, v = 3 m/s | 9 | **9 / 0** | +22.53 (+16.5 to +38.8) | 1 / 6 | +0.36 (-0.08 to +1.42) | 0.96-2.21× (mean 1.27) | 0.71-1.16× (mean 0.80) | 0.86-1.41× (mean 1.28) | 0.58-0.66× (mean 0.60) | 0.35-1.51× (mean 0.64) |
| k = 0.05 s, v = 1 m/s | 9 | **9 / 0** | +31.45 (+23.4 to +49.9) | 2 / 6 | +0.32 (-0.09 to +1.33) | 0.93-2.33× (mean 1.30) | 0.83-1.33× (mean 0.93) | 0.75-1.17× (mean 1.08) | 0.59-0.64× (mean 0.62) | 0.52-1.91× (mean 0.90) |
| k = 0.05 s, v = 5 m/s | 9 | **9 / 0** | +31.70 (+24.4 to +46.4) | 0 / 9 | +1.06 (+0.77 to +1.76) | 1.53-2.73× (mean 1.84) | 0.89-1.29× (mean 0.98) | 0.77-1.11× (mean 1.03) | 0.60-0.69× (mean 0.65) | 0.60-1.78× (mean 0.92) |

### LAQR-E v6 vs QLFR + the same parts

| Setting | Node counts | Delivery higher / lower (Holm) | Delivery change (points) | Delay shorter / longer (Holm) | Delay change (s) | Delay ratio | Energy ratio | Lifetime ratio | Energy per delivered packet | Data transmissions per packet |
|---|---|---|---|---|---|---|---|---|---|---|
| k = 0.05 s, v = 3 m/s | 9 | **0 / 0** | +0.11 (-0.2 to +0.5) | 4 / 0 | -0.09 (-0.19 to -0.01) | 0.90-1.00× (mean 0.95) | 0.95-1.01× (mean 0.98) | 0.98-1.06× (mean 1.02) | 0.94-1.01× (mean 0.98) | 0.84-1.03× (mean 0.93) |
| k = 0.01 s, v = 3 m/s | 9 | **0 / 0** | +0.03 (-0.1 to +0.2) | 1 / 0 | -0.05 (-0.15 to +0.07) | 0.93-1.03× (mean 0.98) | 0.97-1.01× (mean 0.99) | 0.98-1.02× (mean 1.00) | 0.97-1.01× (mean 0.99) | 0.90-1.03× (mean 0.97) |
| k = 0.1 s, v = 3 m/s | 9 | **0 / 0** | +0.18 (+0.0 to +0.7) | 1 / 0 | -0.07 (-0.15 to +0.03) | 0.93-1.01× (mean 0.97) | 0.94-1.03× (mean 0.97) | 0.96-1.06× (mean 1.03) | 0.94-1.02× (mean 0.97) | 0.81-1.04× (mean 0.91) |
| k = 0.05 s, v = 1 m/s | 9 | **0 / 0** | +0.09 (+0.0 to +0.6) | 8 / 0 | -0.10 (-0.20 to +0.00) | 0.87-1.00× (mean 0.94) | 0.96-1.02× (mean 0.98) | 0.98-1.05× (mean 1.01) | 0.96-1.01× (mean 0.98) | 0.88-1.04× (mean 0.95) |
| k = 0.05 s, v = 5 m/s | 9 | **0 / 0** | +0.12 (-0.2 to +0.5) | 0 / 4 | +0.11 (+0.03 to +0.21) | 1.01-1.10× (mean 1.05) | 0.97-1.01× (mean 0.99) | 0.98-1.03× (mean 1.00) | 0.97-1.01× (mean 0.99) | 0.89-1.02× (mean 0.95) |

### LAQR-E v6 vs LAQR-E v4

| Setting | Node counts | Delivery higher / lower (Holm) | Delivery change (points) | Delay shorter / longer (Holm) | Delay change (s) | Delay ratio | Energy ratio | Lifetime ratio | Energy per delivered packet | Data transmissions per packet |
|---|---|---|---|---|---|---|---|---|---|---|
| k = 0.05 s, v = 3 m/s | 9 | **3 / 0** | +2.15 (-0.0 to +12.3) | 6 / 0 | -0.10 (-0.17 to +0.02) | 0.91-1.01× (mean 0.95) | 0.74-0.99× (mean 0.80) | 1.02-1.37× (mean 1.28) | 0.74-0.85× (mean 0.77) | 0.45-0.94× (mean 0.59) |
| k = 0.01 s, v = 3 m/s | 9 | **5 / 0** | +2.58 (+0.4 to +11.7) | 9 / 0 | -0.18 (-0.24 to -0.05) | 0.90-0.98× (mean 0.92) | 0.77-0.98× (mean 0.81) | 1.02-1.31× (mean 1.24) | 0.76-0.85× (mean 0.79) | 0.49-0.93× (mean 0.61) |
| k = 0.1 s, v = 3 m/s | 9 | **3 / 0** | +2.01 (-0.1 to +11.7) | 0 / 2 | +0.03 (-0.03 to +0.12) | 0.99-1.05× (mean 1.01) | 0.76-1.02× (mean 0.83) | 0.99-1.34× (mean 1.23) | 0.76-0.88× (mean 0.81) | 0.48-0.98× (mean 0.63) |
| k = 0.05 s, v = 1 m/s | 9 | **2 / 0** | +1.12 (+0.0 to +6.1) | 8 / 1 | -0.20 (-0.32 to +0.04) | 0.81-1.02× (mean 0.88) | 0.67-0.93× (mean 0.73) | 1.09-1.52× (mean 1.40) | 0.67-0.87× (mean 0.72) | 0.36-0.84× (mean 0.50) |
| k = 0.05 s, v = 5 m/s | 9 | **3 / 0** | +3.84 (-0.1 to +22.7) | 0 / 2 | +0.06 (-0.05 to +0.16) | 0.98-1.08× (mean 1.03) | 0.79-1.06× (mean 0.85) | 0.96-1.28× (mean 1.20) | 0.78-0.85× (mean 0.81) | 0.51-1.07× (mean 0.66) |

### LAQR-E v6 vs DBR

| Setting | Node counts | Delivery higher / lower (Holm) | Delivery change (points) | Delay shorter / longer (Holm) | Delay change (s) | Delay ratio | Energy ratio | Lifetime ratio | Energy per delivered packet | Data transmissions per packet |
|---|---|---|---|---|---|---|---|---|---|---|
| k = 0.05 s, v = 3 m/s | 9 | **9 / 0** | +33.99 (+30.4 to +41.9) | 0 / 8 | +0.40 (+0.01 to +1.17) | 1.01-1.87× (mean 1.28) | 1.85-2.36× (mean 2.07) | 0.44-0.55× (mean 0.50) | 1.13-1.58× (mean 1.35) | 0.26-1.28× (mean 0.55) |

### LAQR-E v6 vs no Q-learning: depth and link quality

| Setting | Node counts | Delivery higher / lower (Holm) | Delivery change (points) | Delay shorter / longer (Holm) | Delay change (s) | Delay ratio | Energy ratio | Lifetime ratio | Energy per delivered packet | Data transmissions per packet |
|---|---|---|---|---|---|---|---|---|---|---|
| k = 0.05 s, v = 3 m/s | 9 | **0 / 0** | +0.42 (+0.1 to +1.3) | 0 / 0 | +0.02 (-0.08 to +0.11) | 0.96-1.05× (mean 1.01) | 1.03-1.06× (mean 1.04) | 0.94-0.97× (mean 0.96) | 1.02-1.05× (mean 1.04) | 1.05-1.12× (mean 1.08) |

## 11. The base paper's own tests, collisions made rare

### LAQR-E v6 vs QLFR

| Setting | Node counts | Delivery higher / lower (Holm) | Delivery change (points) | Delay shorter / longer (Holm) | Delay change (s) | Delay ratio | Energy ratio | Lifetime ratio | Energy per delivered packet | Data transmissions per packet |
|---|---|---|---|---|---|---|---|---|---|---|
| k = 0.05 s, v = 3 m/s | 9 | **9 / 0** | +4.44 (+1.9 to +5.2) | 0 / 9 | +0.19 (+0.17 to +0.23) | 1.34-1.43× (mean 1.37) | 0.47-0.63× (mean 0.50) | 1.63-2.19× (mean 2.07) | 0.44-0.62× (mean 0.48) | 0.32-0.56× (mean 0.39) |
| k = 0.01 s, v = 3 m/s | 9 | **9 / 0** | +4.68 (+2.7 to +5.2) | 0 / 9 | +0.05 (+0.04 to +0.09) | 1.09-1.20× (mean 1.11) | 0.46-0.73× (mean 0.55) | 1.39-2.24× (mean 1.90) | 0.44-0.71× (mean 0.52) | 0.35-0.68× (mean 0.47) |
| k = 0.1 s, v = 3 m/s | 9 | **9 / 0** | +4.47 (+1.8 to +5.2) | 0 / 9 | +0.34 (+0.32 to +0.37) | 1.58-1.68× (mean 1.61) | 0.46-0.59× (mean 0.49) | 1.74-2.22× (mean 2.11) | 0.44-0.58× (mean 0.47) | 0.31-0.52× (mean 0.36) |
| k = 0.05 s, v = 1 m/s | 9 | **9 / 0** | +4.75 (+4.2 to +5.0) | 0 / 9 | +0.04 (+0.03 to +0.08) | 1.06-1.15× (mean 1.08) | 0.53-0.71× (mean 0.56) | 1.46-1.94× (mean 1.83) | 0.50-0.67× (mean 0.54) | 0.41-0.64× (mean 0.46) |
| k = 0.05 s, v = 5 m/s | 9 | **8 / 0** | +3.87 (-0.4 to +5.0) | 0 / 9 | +0.44 (+0.38 to +0.51) | 1.71-2.06× (mean 1.86) | 0.46-0.59× (mean 0.49) | 1.72-2.28× (mean 2.13) | 0.44-0.60× (mean 0.47) | 0.32-0.54× (mean 0.38) |

### LAQR-E v6 vs QLFR + the same parts

| Setting | Node counts | Delivery higher / lower (Holm) | Delivery change (points) | Delay shorter / longer (Holm) | Delay change (s) | Delay ratio | Energy ratio | Lifetime ratio | Energy per delivered packet | Data transmissions per packet |
|---|---|---|---|---|---|---|---|---|---|---|
| k = 0.05 s, v = 3 m/s | 9 | **0 / 0** | +0.23 (-0.1 to +0.7) | 0 / 2 | +0.02 (-0.01 to +0.05) | 0.99-1.08× (mean 1.04) | 0.90-1.03× (mean 0.93) | 0.97-1.11× (mean 1.07) | 0.90-1.02× (mean 0.93) | 0.78-1.02× (mean 0.86) |
| k = 0.01 s, v = 3 m/s | 9 | **0 / 0** | +0.05 (-0.1 to +0.4) | 0 / 0 | -0.00 (-0.01 to +0.00) | 0.99-1.01× (mean 1.00) | 0.86-1.04× (mean 0.92) | 0.96-1.17× (mean 1.10) | 0.86-1.04× (mean 0.92) | 0.78-1.04× (mean 0.87) |
| k = 0.1 s, v = 3 m/s | 9 | **0 / 0** | +0.27 (+0.0 to +0.7) | 0 / 5 | +0.05 (-0.02 to +0.09) | 0.98-1.12× (mean 1.06) | 0.93-1.01× (mean 0.95) | 0.98-1.08× (mean 1.05) | 0.92-1.00× (mean 0.95) | 0.82-1.00× (mean 0.88) |
| k = 0.05 s, v = 1 m/s | 9 | **1 / 0** | +0.27 (-0.0 to +1.5) | 9 / 0 | -0.03 (-0.04 to -0.02) | 0.92-0.96× (mean 0.95) | 0.93-1.05× (mean 0.95) | 0.96-1.08× (mean 1.05) | 0.92-1.03× (mean 0.95) | 0.81-1.05× (mean 0.89) |
| k = 0.05 s, v = 5 m/s | 9 | **0 / 0** | -0.11 (-0.3 to +0.4) | 0 / 8 | +0.19 (+0.01 to +0.30) | 1.01-1.43× (mean 1.26) | 0.90-1.03× (mean 0.93) | 0.97-1.11× (mean 1.07) | 0.90-1.03× (mean 0.93) | 0.82-1.04× (mean 0.88) |

### LAQR-E v6 vs LAQR-E v4

| Setting | Node counts | Delivery higher / lower (Holm) | Delivery change (points) | Delay shorter / longer (Holm) | Delay change (s) | Delay ratio | Energy ratio | Lifetime ratio | Energy per delivered packet | Data transmissions per packet |
|---|---|---|---|---|---|---|---|---|---|---|
| k = 0.05 s, v = 3 m/s | 9 | **3 / 0** | +0.98 (-0.0 to +6.5) | 0 / 9 | +0.06 (+0.03 to +0.11) | 1.03-1.20× (mean 1.11) | 0.98-1.16× (mean 1.03) | 0.87-1.02× (mean 0.99) | 0.98-1.07× (mean 1.01) | 0.82-1.08× (mean 0.89) |
| k = 0.01 s, v = 3 m/s | 9 | **2 / 0** | +0.67 (-0.1 to +4.9) | 0 / 8 | +0.02 (+0.00 to +0.04) | 1.01-1.08× (mean 1.05) | 0.80-1.11× (mean 0.88) | 0.91-1.27× (mean 1.16) | 0.80-1.05× (mean 0.87) | 0.60-1.03× (mean 0.73) |
| k = 0.1 s, v = 3 m/s | 9 | **2 / 0** | +1.10 (-0.1 to +7.0) | 0 / 8 | +0.09 (+0.01 to +0.14) | 1.01-1.19× (mean 1.11) | 1.01-1.13× (mean 1.04) | 0.88-1.00× (mean 0.96) | 1.01-1.06× (mean 1.03) | 0.88-1.08× (mean 0.94) |
| k = 0.05 s, v = 1 m/s | 9 | **2 / 0** | +0.45 (+0.0 to +2.9) | 1 / 1 | +0.00 (-0.01 to +0.01) | 0.99-1.02× (mean 1.00) | 1.00-1.15× (mean 1.04) | 0.89-1.02× (mean 0.98) | 1.00-1.11× (mean 1.03) | 0.82-1.05× (mean 0.88) |
| k = 0.05 s, v = 5 m/s | 9 | **2 / 1** | +1.74 (-0.4 to +14.2) | 0 / 9 | +0.20 (+0.03 to +0.32) | 1.03-1.49× (mean 1.29) | 0.94-1.17× (mean 1.00) | 0.86-1.07× (mean 1.02) | 0.94-1.04× (mean 0.97) | 0.77-1.13× (mean 0.86) |

### LAQR-E v6 vs DBR

| Setting | Node counts | Delivery higher / lower (Holm) | Delivery change (points) | Delay shorter / longer (Holm) | Delay change (s) | Delay ratio | Energy ratio | Lifetime ratio | Energy per delivered packet | Data transmissions per packet |
|---|---|---|---|---|---|---|---|---|---|---|
| k = 0.05 s, v = 3 m/s | 9 | **0 / 0** | -0.05 (-0.2 to +0.2) | 0 / 8 | +0.09 (-0.01 to +0.17) | 0.99-1.33× (mean 1.17) | 0.16-0.66× (mean 0.29) | 1.58-6.40× (mean 4.44) | 0.16-0.66× (mean 0.29) | 0.05-0.45× (mean 0.15) |

### LAQR-E v6 vs no Q-learning: depth and link quality

| Setting | Node counts | Delivery higher / lower (Holm) | Delivery change (points) | Delay shorter / longer (Holm) | Delay change (s) | Delay ratio | Energy ratio | Lifetime ratio | Energy per delivered packet | Data transmissions per packet |
|---|---|---|---|---|---|---|---|---|---|---|
| k = 0.05 s, v = 3 m/s | 9 | **0 / 0** | +1.76 (+0.6 to +2.8) | 0 / 0 | -0.03 (-0.08 to +0.01) | 0.89-1.02× (mean 0.96) | 1.08-1.16× (mean 1.10) | 0.86-0.93× (mean 0.91) | 1.05-1.12× (mean 1.08) | 1.12-1.20× (mean 1.14) |

## 12. Added baseline: QLFR with up to 3 plain retries (docs/41, section 5)

### Main cases, plain retries

| Comparison | Cases | Delivery higher / lower (Holm) | Mean change in delivery (points) | Range over cases | Delay shorter / longer (Holm) | Mean change in delay (s) | Slowest 10% of packets (s) | Energy | Energy per delivered packet | First-node lifetime |
|---|---|---|---|---|---|---|---|---|---|---|
| LAQR-E v6 vs QLFR + 3 retries | 32 | **32 / 0** | +6.56 ± 0.26 | +4.2 to +19.0 | 29 / 1 | -1.10 ± 0.12 | -2.70 ± 0.26 | 0.47-0.71× (mean 0.55) | 0.45-0.68× | 1.60-2.41× |
| QLFR + 3 retries vs QLFR | 32 | **28 / 0** | +15.08 ± 0.51 | +0.0 to +44.7 | 0 / 29 | +1.34 ± 0.10 | +3.18 ± 0.24 | 1.03-2.26× (mean 1.49) | 0.92-1.38× | 0.40-1.06× |
| LAQR-E v6 vs QLFR + 3 retries, target 99% | 32 | **32 / 0** | +4.61 ± 0.34 | +1.4 to +19.0 | 28 / 2 | -1.39 ± 0.09 | -3.15 ± 0.18 | 0.43-0.64× (mean 0.49) | 0.42-0.57× | 1.60-2.69× |
| QLFR + 3 retries, target 99% vs QLFR + 3 retries | 32 | **21 / 0** | +1.95 ± 0.18 | -0.3 to +3.5 | 0 / 11 | +0.28 ± 0.04 | +0.45 ± 0.11 | 1.00-1.53× (mean 1.14) | 1.00-1.50× | 0.67-1.00× |

### Base paper's setting

### LAQR-E v6 vs QLFR + 3 retries

| Setting | Node counts | Delivery higher / lower (Holm) | Delivery change (points) | Delay shorter / longer (Holm) | Delay change (s) | Delay ratio | Energy ratio | Lifetime ratio | Energy per delivered packet | Data transmissions per packet |
|---|---|---|---|---|---|---|---|---|---|---|
| k = 0.05 s, v = 3 m/s | 9 | **9 / 0** | +5.50 (+4.6 to +9.5) | 9 / 0 | -1.12 (-1.59 to -0.24) | 0.52-0.91× (mean 0.64) | 0.54-0.62× (mean 0.56) | 1.63-1.89× (mean 1.80) | 0.51-0.58× (mean 0.53) | 0.20-0.52× (mean 0.30) |

### QLFR + 3 retries vs QLFR

| Setting | Node counts | Delivery higher / lower (Holm) | Delivery change (points) | Delay shorter / longer (Holm) | Delay change (s) | Delay ratio | Energy ratio | Lifetime ratio | Energy per delivered packet | Data transmissions per packet |
|---|---|---|---|---|---|---|---|---|---|---|
| k = 0.05 s, v = 3 m/s | 9 | **9 / 0** | +26.86 (+19.0 to +38.7) | 0 / 9 | +1.74 (+1.61 to +1.91) | 2.13-2.71× (mean 2.34) | 1.44-2.10× (mean 1.70) | 0.47-0.68× (mean 0.59) | 1.09-1.26× (mean 1.18) | 2.45-3.56× (mean 2.96) |

### Base paper's setting, collisions made rare

### LAQR-E v6 vs QLFR + 3 retries

| Setting | Node counts | Delivery higher / lower (Holm) | Delivery change (points) | Delay shorter / longer (Holm) | Delay change (s) | Delay ratio | Energy ratio | Lifetime ratio | Energy per delivered packet | Data transmissions per packet |
|---|---|---|---|---|---|---|---|---|---|---|
| k = 0.05 s, v = 3 m/s | 9 | **9 / 0** | +4.03 (+0.9 to +4.8) | 0 / 2 | +0.01 (-0.07 to +0.19) | 0.90-1.33× (mean 1.03) | 0.54-0.68× (mean 0.59) | 1.42-1.85× (mean 1.68) | 0.51-0.65× (mean 0.57) | 0.44-0.68× (mean 0.54) |

### QLFR + 3 retries vs QLFR

| Setting | Node counts | Delivery higher / lower (Holm) | Delivery change (points) | Delay shorter / longer (Holm) | Delay change (s) | Delay ratio | Energy ratio | Lifetime ratio | Energy per delivered packet | Data transmissions per packet |
|---|---|---|---|---|---|---|---|---|---|---|
| k = 0.05 s, v = 3 m/s | 9 | **2 / 0** | +0.41 (+0.0 to +1.1) | 0 / 9 | +0.17 (+0.04 to +0.25) | 1.07-1.53× (mean 1.35) | 0.72-1.06× (mean 0.85) | 0.94-1.51× (mean 1.24) | 0.72-1.05× (mean 0.85) | 0.55-1.10× (mean 0.73) |

## 13. QLFR with the delivery target 99% instead of 95% (docs/41, section 5b)

### Base paper's setting, QLFR + 3 retries

### LAQR-E v6 vs QLFR + 3 retries, target 99%

| Setting | Node counts | Delivery higher / lower (Holm) | Delivery change (points) | Delay shorter / longer (Holm) | Delay change (s) | Delay ratio | Energy ratio | Lifetime ratio | Energy per delivered packet | Data transmissions per packet |
|---|---|---|---|---|---|---|---|---|---|---|
| k = 0.05 s, v = 3 m/s | 9 | **9 / 0** | +3.76 (+2.1 to +9.5) | 9 / 0 | -1.35 (-2.01 to -0.24) | 0.46-0.91× (mean 0.60) | 0.48-0.62× (mean 0.52) | 1.63-2.13× (mean 1.97) | 0.47-0.56× (mean 0.49) | 0.14-0.52× (mean 0.24) |

### QLFR + 3 retries, target 99% vs QLFR + 3 retries

| Setting | Node counts | Delivery higher / lower (Holm) | Delivery change (points) | Delay shorter / longer (Holm) | Delay change (s) | Delay ratio | Energy ratio | Lifetime ratio | Energy per delivered packet | Data transmissions per packet |
|---|---|---|---|---|---|---|---|---|---|---|
| k = 0.05 s, v = 3 m/s | 9 | **7 / 0** | +1.74 (+0.0 to +2.9) | 0 / 5 | +0.23 (+0.00 to +0.51) | 1.00-1.16× (mean 1.07) | 1.00-1.15× (mean 1.09) | 0.86-1.00× (mean 0.92) | 1.00-1.12× (mean 1.07) | 1.00-1.67× (mean 1.31) |

### Base paper's setting, collisions made rare, no retries

### LAQR-E v6 vs QLFR, target 99%

| Setting | Node counts | Delivery higher / lower (Holm) | Delivery change (points) | Delay shorter / longer (Holm) | Delay change (s) | Delay ratio | Energy ratio | Lifetime ratio | Energy per delivered packet | Data transmissions per packet |
|---|---|---|---|---|---|---|---|---|---|---|
| k = 0.05 s, v = 3 m/s | 9 | **9 / 0** | +1.49 (+1.3 to +1.8) | 0 / 9 | +0.19 (+0.17 to +0.23) | 1.33-1.43× (mean 1.37) | 0.38-0.61× (mean 0.42) | 1.68-2.83× (mean 2.56) | 0.37-0.60× (mean 0.41) | 0.22-0.54× (mean 0.29) |

### QLFR, target 99% vs QLFR

| Setting | Node counts | Delivery higher / lower (Holm) | Delivery change (points) | Delay shorter / longer (Holm) | Delay change (s) | Delay ratio | Energy ratio | Lifetime ratio | Energy per delivered packet | Data transmissions per packet |
|---|---|---|---|---|---|---|---|---|---|---|
| k = 0.05 s, v = 3 m/s | 9 | **9 / 0** | +2.95 (+0.5 to +3.7) | 0 / 0 | +0.00 (-0.00 to +0.00) | 1.00-1.01× (mean 1.00) | 1.03-1.31× (mean 1.22) | 0.76-0.97× (mean 0.82) | 1.02-1.26× (mean 1.18) | 1.04-1.61× (mean 1.40) |

