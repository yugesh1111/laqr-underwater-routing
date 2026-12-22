# The base paper's own tests, rerun in ns-3 (21 Dec 2026)

The tests of Sec. VIII of the base paper (QLFR, Zhou, Cao and Xiang, IEEE Internet of Things Journal 8(10), 2021), with its own settings, run in ns-3.44 with QLFR, our LAQR-E v4 and DBR. Made by `paper_tests.py` (runs) and `report_paper_tests.py` (this file and the figures in `results/paper_tests/`). Each value is the mean of 10 seeds (370-379); ± is the 95% confidence interval. In the figures, the grey curves are the paper's own QLFR values, read by eye from its figures (simulated in MATLAB without a MAC), drawn only for delivery and delay, the two metrics in the same units; next to them, where run, is our QLFR with collisions made rare (last section), which matches them.

QLFR's PDR threshold P_th is the paper's 0.95 (Sec. IV-D). The first run of these tests used 0.90 by mistake; QLFR was rerun with 0.95 on the same seeds (ns3_paper_tests_qlfr_pth095.csv) and those rows are used here. Of the 450 QLFR runs, 444 give exactly the same delivery with either threshold: with collisions, QLFR's delivery stays below both, so its list grows to the longest allowed either way.

Runs: 990 ({'LAQR-E v4 (ours)': 450, 'QLFR (base paper)': 450, 'DBR': 90}), seeds 370-379, computer time 4.55 h in total.

## Settings

| Setting | Value | From |
|---|---|---|
| area_m | 500 | the paper (Table II, Sec. VIII-A) |
| sources | 5 | the paper (Table II, Sec. VIII-A) |
| sinks | 5 | the paper (Table II, Sec. VIII-A) |
| range_m | 150 | the paper (Table II, Sec. VIII-A) |
| sound_mps | 1500 | the paper (Table II, Sec. VIII-A) |
| fading | Rayleigh | the paper (Table II, Sec. VIII-A) |
| psi_t_W | 2 | the paper (Table II, Sec. VIII-A) |
| psi_r_W | 0.5 | the paper (Table II, Sec. VIII-A) |
| gamma | 0.8 | the paper (Table II, Sec. VIII-A) |
| mobility | random walk | the paper (Table II, Sec. VIII-A) |
| alpha | 0.5 | ours, not given in the paper |
| e_ini_J | 1000 | ours, not given in the paper |
| pdr_threshold | 0.9 | ours, not given in the paper |
| list_start | 3 | ours, not given in the paper |
| list_max | 8 | ours, not given in the paper |
| packet_bytes | 63 | ours, not given in the paper |
| hello_bytes | 30 | ours, not given in the paper |
| rate_bps | 20000 | ours, not given in the paper |
| carrier_Hz | 40000 | ours, not given in the paper |
| bandwidth_Hz | 20000 | ours, not given in the paper |
| source_level_dB | 123 | ours, not given in the paper |
| mac | ALOHA | ours, not given in the paper |
| rounds | 50 | ours, not given in the paper |
| round_s | 20 | ours, not given in the paper |
| send_spread_s | 3.5 | ours, not given in the paper |
| nodes | 100, 150, ..., 500 | the paper |
| k_s (holding-time step) | 0.01, 0.05, 0.1 | the paper |
| speed_mps | 1, 3, 5 | the paper |

Not rerun: Fig. 9 (QLFR against QELAR), because QELAR is not in our ns-3 program; EEDBR and DVOR of Figs. 6-8 for the same reason. Each run's full command is in the column `command` of the CSV file.

## Ours against QLFR, every setting of the paper's tests

Higher / lower: node counts (of 9) where the paired difference over 10 seeds is significant after Holm correction.

| Test | Delivery higher / lower | Mean delivery change | Delay shorter / longer | Mean delay change (s) | Throughput change (bit/s) | Energy ratio | Lifetime ratio |
|---|---|---|---|---|---|---|---|
| Figs. 6-8 (k = 0.05 s, v = 3 m/s) | **9 / 0** | +28.9 points | 0 / 9 | +1.22 | +36.4 | 1.51-1.74x | 0.56-0.63x |
| Figs. 10-12, k = 0.01 s (v = 3 m/s) | **9 / 0** | +51.6 points | 0 / 9 | +1.86 | +65.1 | 1.72-2.08x | 0.47-0.56x |
| Figs. 10-12, k = 0.1 s (v = 3 m/s) | **9 / 0** | +19.4 points | 0 / 9 | +0.98 | +24.4 | 1.37-1.61x | 0.60-0.70x |
| Figs. 13-15, v = 1 m/s (k = 0.05 s) | **9 / 0** | +29.1 points | 0 / 9 | +1.06 | +36.7 | 1.52-1.95x | 0.50-0.62x |
| Figs. 13-15, v = 5 m/s (k = 0.05 s) | **9 / 0** | +26.4 points | 0 / 9 | +1.44 | +33.3 | 1.48-1.61x | 0.61-0.65x |

### Packet delivery ratio, Figs. 6-8 (k = 0.05 s, v = 3 m/s)

| Nodes | QLFR (base paper) | LAQR-E v4 (ours) | DBR | Ours - QLFR | Holm p |
|---|---|---|---|---|---|
| 100 | 41.8% | 76.6% | 49.44% | +34.8 ± 3.5 points | < 0.001 |
| 150 | 56.2% | 91.2% | 60.12% | +35.0 ± 2.1 points | < 0.001 |
| 200 | 67.0% | 97.4% | 65.28% | +30.4 ± 1.9 points | < 0.001 |
| 250 | 69.2% | 98.6% | 67.68% | +29.3 ± 2.0 points | < 0.001 |
| 300 | 69.6% | 98.7% | 69.88% | +29.2 ± 2.9 points | < 0.001 |
| 350 | 73.1% | 99.3% | 68.64% | +26.2 ± 1.9 points | < 0.001 |
| 400 | 73.7% | 99.2% | 69.56% | +25.6 ± 2.4 points | < 0.001 |
| 450 | 73.6% | 99.6% | 67.32% | +26.0 ± 1.7 points | < 0.001 |
| 500 | 76.1% | 99.6% | 66.88% | +23.4 ± 1.5 points | < 0.001 |

### Throughput (bit/s), Figs. 6-8 (k = 0.05 s, v = 3 m/s)

| Nodes | QLFR (base paper) | LAQR-E v4 (ours) | DBR | Ours - QLFR | Holm p |
|---|---|---|---|---|---|
| 100 | 52.72 | 96.57 | 62.30 | +43.85 ± 4.37 | < 0.001 |
| 150 | 70.86 | 114.96 | 75.75 | +44.10 ± 2.65 | < 0.001 |
| 200 | 84.42 | 122.72 | 82.25 | +38.30 ± 2.40 | < 0.001 |
| 250 | 87.24 | 124.19 | 85.28 | +36.94 ± 2.53 | < 0.001 |
| 300 | 87.65 | 124.39 | 88.05 | +36.74 ± 3.71 | < 0.001 |
| 350 | 92.13 | 125.14 | 86.49 | +33.01 ± 2.38 | < 0.001 |
| 400 | 92.84 | 125.04 | 87.65 | +32.20 ± 3.01 | < 0.001 |
| 450 | 92.74 | 125.50 | 84.82 | +32.76 ± 2.11 | < 0.001 |
| 500 | 95.91 | 125.45 | 84.27 | +29.53 ± 1.85 | < 0.001 |

### Average end-to-end delay (s), Figs. 6-8 (k = 0.05 s, v = 3 m/s)

| Nodes | QLFR (base paper) | LAQR-E v4 (ours) | DBR | Ours - QLFR | Holm p |
|---|---|---|---|---|---|
| 100 | 1.00 | 2.82 | 1.37 | +1.83 ± 0.12 | < 0.001 |
| 150 | 1.15 | 2.71 | 1.41 | +1.55 ± 0.14 | < 0.001 |
| 200 | 1.22 | 2.60 | 1.44 | +1.38 ± 0.07 | < 0.001 |
| 250 | 1.29 | 2.50 | 1.49 | +1.21 ± 0.12 | < 0.001 |
| 300 | 1.35 | 2.53 | 1.52 | +1.18 ± 0.20 | < 0.001 |
| 350 | 1.38 | 2.43 | 1.56 | +1.05 ± 0.06 | < 0.001 |
| 400 | 1.40 | 2.34 | 1.59 | +0.94 ± 0.10 | < 0.001 |
| 450 | 1.44 | 2.43 | 1.61 | +0.99 ± 0.07 | < 0.001 |
| 500 | 1.44 | 2.34 | 1.65 | +0.90 ± 0.04 | < 0.001 |

### Network lifetime (h), Figs. 6-8 (k = 0.05 s, v = 3 m/s)

| Nodes | QLFR (base paper) | LAQR-E v4 (ours) | DBR | Ours - QLFR | Holm p |
|---|---|---|---|---|---|
| 100 | 7.1 | 4.0 | 11.18 | -3.06 ± 0.14 | < 0.001 |
| 150 | 5.3 | 3.0 | 9.31 | -2.29 ± 0.14 | < 0.001 |
| 200 | 4.4 | 2.5 | 8.56 | -1.90 ± 0.08 | < 0.001 |
| 250 | 4.1 | 2.4 | 8.38 | -1.68 ± 0.08 | < 0.001 |
| 300 | 3.8 | 2.3 | 8.28 | -1.52 ± 0.07 | < 0.001 |
| 350 | 3.6 | 2.2 | 8.41 | -1.39 ± 0.06 | < 0.001 |
| 400 | 3.6 | 2.3 | 8.55 | -1.35 ± 0.06 | < 0.001 |
| 450 | 3.5 | 2.2 | 8.72 | -1.32 ± 0.06 | < 0.001 |
| 500 | 3.4 | 2.2 | 8.90 | -1.27 ± 0.05 | < 0.001 |

### Total energy consumption (kJ), Figs. 6-8 (k = 0.05 s, v = 3 m/s)

| Nodes | QLFR (base paper) | LAQR-E v4 (ours) | DBR | Ours - QLFR | Holm p |
|---|---|---|---|---|---|
| 100 | 3.2 | 5.5 | 1.96 | +2.31 ± 0.23 | < 0.001 |
| 150 | 6.3 | 11.0 | 3.54 | +4.69 ± 0.26 | < 0.001 |
| 200 | 10.2 | 17.1 | 5.16 | +6.97 ± 0.25 | < 0.001 |
| 250 | 13.8 | 22.5 | 6.61 | +8.68 ± 0.36 | < 0.001 |
| 300 | 17.7 | 28.1 | 7.96 | +10.39 ± 0.52 | < 0.001 |
| 350 | 21.6 | 33.7 | 9.10 | +12.07 ± 0.33 | < 0.001 |
| 400 | 25.3 | 38.4 | 10.22 | +13.13 ± 0.31 | < 0.001 |
| 450 | 29.1 | 44.2 | 11.30 | +15.06 ± 0.48 | < 0.001 |
| 500 | 32.9 | 49.6 | 12.32 | +16.71 ± 0.52 | < 0.001 |

### Computer time per run (s), Figs. 6-8 (k = 0.05 s, v = 3 m/s)

| Nodes | QLFR (base paper) | LAQR-E v4 (ours) | DBR | Ours - QLFR | Holm p |
|---|---|---|---|---|---|
| 100 | 1.6 | 1.7 | 0.65 | +0.14 ± 0.13 | 0.137 |
| 150 | 3.7 | 4.2 | 1.51 | +0.48 ± 0.32 | 0.050 |
| 200 | 6.8 | 7.4 | 2.82 | +0.56 ± 0.44 | 0.088 |
| 250 | 10.8 | 10.5 | 4.48 | -0.30 ± 0.79 | 0.414 |
| 300 | 15.6 | 14.9 | 6.89 | -0.71 ± 1.01 | 0.294 |
| 350 | 20.9 | 19.4 | 9.43 | -1.49 ± 1.53 | 0.167 |
| 400 | 27.9 | 23.7 | 12.77 | -4.21 ± 1.60 | 0.002 |
| 450 | 35.5 | 30.1 | 16.56 | -5.42 ± 1.89 | 0.001 |
| 500 | 42.8 | 35.8 | 21.28 | -7.06 ± 2.76 | 0.002 |

### Figs. 10-12, k = 0.01 s (v = 3 m/s)

| Nodes | Delivery QLFR | Delivery ours | Delay QLFR (s) | Delay ours (s) | Throughput QLFR | Throughput ours | Energy QLFR (kJ) | Energy ours (kJ) |
|---|---|---|---|---|---|---|---|---|
| 100 | 23.8% | 75.1% | 0.84 | 3.00 | 30.0 | 94.7 | 2.8 | 5.5 |
| 150 | 31.6% | 91.2% | 0.90 | 3.07 | 39.9 | 114.9 | 5.3 | 11.0 |
| 200 | 41.9% | 95.5% | 0.93 | 2.83 | 52.8 | 120.4 | 8.3 | 16.3 |
| 250 | 44.3% | 97.7% | 0.96 | 2.78 | 55.8 | 123.1 | 11.3 | 21.4 |
| 300 | 46.2% | 98.2% | 0.96 | 2.88 | 58.2 | 123.7 | 14.4 | 26.5 |
| 350 | 48.1% | 98.8% | 0.98 | 2.74 | 60.6 | 124.5 | 17.7 | 31.5 |
| 400 | 49.5% | 98.8% | 0.99 | 2.67 | 62.3 | 124.5 | 20.7 | 36.3 |
| 450 | 50.8% | 98.5% | 1.00 | 2.69 | 64.0 | 124.1 | 24.1 | 41.3 |
| 500 | 51.6% | 98.7% | 1.00 | 2.62 | 65.0 | 124.4 | 26.9 | 46.2 |

### Figs. 10-12, k = 0.1 s (v = 3 m/s)

| Nodes | Delivery QLFR | Delivery ours | Delay QLFR (s) | Delay ours (s) | Throughput QLFR | Throughput ours | Energy QLFR (kJ) | Energy ours (kJ) |
|---|---|---|---|---|---|---|---|---|
| 100 | 52.8% | 76.9% | 1.19 | 2.85 | 66.5 | 96.9 | 3.4 | 5.4 |
| 150 | 65.3% | 93.0% | 1.37 | 2.86 | 82.3 | 117.1 | 7.0 | 11.3 |
| 200 | 75.9% | 98.3% | 1.55 | 2.67 | 95.7 | 123.8 | 11.3 | 17.8 |
| 250 | 80.0% | 99.1% | 1.62 | 2.61 | 100.7 | 124.9 | 15.7 | 23.5 |
| 300 | 81.7% | 99.3% | 1.75 | 2.59 | 103.0 | 125.1 | 20.2 | 29.4 |
| 350 | 82.1% | 99.6% | 1.79 | 2.58 | 103.4 | 125.5 | 24.5 | 35.7 |
| 400 | 84.1% | 99.8% | 1.80 | 2.48 | 106.0 | 125.7 | 29.1 | 40.8 |
| 450 | 84.2% | 99.7% | 1.85 | 2.54 | 106.1 | 125.6 | 33.4 | 46.4 |
| 500 | 84.9% | 99.8% | 1.86 | 2.43 | 107.0 | 125.8 | 37.7 | 51.7 |

### Figs. 13-15, v = 1 m/s (k = 0.05 s)

| Nodes | Delivery QLFR | Delivery ours | Delay QLFR (s) | Delay ours (s) | Throughput QLFR | Throughput ours | Energy QLFR (kJ) | Energy ours (kJ) |
|---|---|---|---|---|---|---|---|---|
| 100 | 43.1% | 87.3% | 0.98 | 2.66 | 54.3 | 110.0 | 3.2 | 6.2 |
| 150 | 58.9% | 95.6% | 1.11 | 2.49 | 74.2 | 120.5 | 6.3 | 11.8 |
| 200 | 68.0% | 98.2% | 1.19 | 2.39 | 85.6 | 123.8 | 10.1 | 17.7 |
| 250 | 71.1% | 99.4% | 1.25 | 2.33 | 89.6 | 125.3 | 13.8 | 23.4 |
| 300 | 72.9% | 99.5% | 1.30 | 2.33 | 91.9 | 125.3 | 17.7 | 29.2 |
| 350 | 74.8% | 99.5% | 1.31 | 2.19 | 94.2 | 125.3 | 21.6 | 34.2 |
| 400 | 77.0% | 100.0% | 1.34 | 2.15 | 97.1 | 126.0 | 25.4 | 39.4 |
| 450 | 74.5% | 99.7% | 1.37 | 2.14 | 93.8 | 125.6 | 29.0 | 44.6 |
| 500 | 76.7% | 99.8% | 1.39 | 2.09 | 96.6 | 125.8 | 32.8 | 50.0 |

### Figs. 13-15, v = 5 m/s (k = 0.05 s)

| Nodes | Delivery QLFR | Delivery ours | Delay QLFR (s) | Delay ours (s) | Throughput QLFR | Throughput ours | Energy QLFR (kJ) | Energy ours (kJ) |
|---|---|---|---|---|---|---|---|---|
| 100 | 43.4% | 67.4% | 1.01 | 2.90 | 54.6 | 84.9 | 3.3 | 5.0 |
| 150 | 56.8% | 87.6% | 1.16 | 2.96 | 71.5 | 110.4 | 6.4 | 10.3 |
| 200 | 66.3% | 95.0% | 1.23 | 2.76 | 83.5 | 119.8 | 10.1 | 16.1 |
| 250 | 69.8% | 97.2% | 1.30 | 2.76 | 88.0 | 122.5 | 13.9 | 21.8 |
| 300 | 69.3% | 97.4% | 1.36 | 2.73 | 87.3 | 122.8 | 17.7 | 27.4 |
| 350 | 73.2% | 98.3% | 1.39 | 2.69 | 92.2 | 123.9 | 21.7 | 33.1 |
| 400 | 74.1% | 98.4% | 1.41 | 2.61 | 93.4 | 124.0 | 25.4 | 38.1 |
| 450 | 73.6% | 98.4% | 1.45 | 2.67 | 92.7 | 123.9 | 29.3 | 43.4 |
| 500 | 74.6% | 98.7% | 1.44 | 2.61 | 94.0 | 124.3 | 33.0 | 48.9 |

## Collisions made rare: our QLFR against the paper's own figures

Same program, settings and seeds, with `--rateBps=2000000 --bwHz=2000000 --txPowerDb=143`: each packet is 100 times shorter on air (0.25 ms instead of 25 ms), and the band 100 times wider, which adds 20 dB of noise (ns-3 integrates the noise over the band), offset by 20 dB more power. The signal-to-noise ratio, and so every link's quality, stay the same; only overlaps between packets become 100 times rarer. This is the closest ns-3 comes to the paper's MATLAB model, which has no MAC.

Runs: 990 ({'LAQR-E v4 (ours)': 450, 'QLFR (base paper)': 450, 'DBR': 90}).

### k = 0.05 s, v = 3 m/s

| Nodes | QLFR, paper | QLFR, collisions rare | QLFR, 20 kbit/s modem | Ours, collisions rare | DBR, collisions rare | Delay QLFR, paper (s) | Delay QLFR, collisions rare (s) | Delay ours, collisions rare (s) |
|---|---|---|---|---|---|---|---|---|
| 100 | 90.5% | 93.0% | 41.8% | 87.0% | 94.6% | 0.510 | 0.548 | 0.772 |
| 150 | 96.8% | 94.5% | 56.2% | 97.1% | 98.8% | 0.460 | 0.520 | 0.681 |
| 200 | 97.3% | 94.8% | 67.0% | 99.6% | 99.8% | 0.455 | 0.497 | 0.638 |
| 250 | 97.5% | 94.6% | 69.2% | 99.8% | 99.8% | 0.450 | 0.493 | 0.627 |
| 300 | 97.3% | 94.8% | 69.6% | 100.0% | 100.0% | 0.445 | 0.500 | 0.616 |
| 350 | 97.3% | 94.7% | 73.1% | 100.0% | 100.0% | 0.440 | 0.486 | 0.574 |
| 400 | 97.3% | 94.6% | 73.7% | 100.0% | 100.0% | 0.445 | 0.480 | 0.578 |
| 450 | 96.8% | 94.6% | 73.6% | 99.9% | 100.0% | 0.445 | 0.482 | 0.563 |
| 500 | 97.0% | 94.6% | 76.1% | 100.0% | 100.0% | 0.440 | 0.479 | 0.559 |

QLFR, collisions rare, minus the paper: delivery -2.9 to +2.5 points (mean -1.9); delay +0.035 to +0.060 s (mean +0.044).

DBR, the paper's own baseline, collisions rare, minus the paper's DBR (Figs. 8 and 6): delivery +0.0 to +6.1 points (mean +1.0); delay -0.022 to +0.078 s (mean +0.008). Paper's DBR delivery: 88.5%, 97.0%, 99.0%, 99.5%, 100.0%, 100.0%, 100.0%, 100.0%, 100.0%; delay: 0.72, 0.65, 0.62, 0.59, 0.56, 0.56, 0.54, 0.52, 0.51 s.

Ours against QLFR, collisions rare: delivery higher / lower at 8 / 1 of 9 node counts (Holm), mean +3.6 points; delay +0.12 s on average.

### k = 0.01 s, v = 3 m/s

| Nodes | QLFR, paper | QLFR, collisions rare | QLFR, 20 kbit/s modem | Ours, collisions rare | DBR, collisions rare | Delay QLFR, paper (s) | Delay QLFR, collisions rare (s) | Delay ours, collisions rare (s) |
|---|---|---|---|---|---|---|---|---|
| 100 | 89.5% | 93.5% | 23.8% | 91.2% | - | 0.450 | 0.478 | 0.569 |
| 150 | 96.5% | 94.8% | 31.6% | 98.0% | - | 0.430 | 0.455 | 0.498 |
| 200 | 98.0% | 95.1% | 41.9% | 99.7% | - | 0.415 | 0.437 | 0.465 |
| 250 | 98.1% | 94.9% | 44.3% | 100.0% | - | 0.410 | 0.437 | 0.459 |
| 300 | 98.6% | 95.0% | 46.2% | 100.0% | - | 0.405 | 0.438 | 0.454 |
| 350 | 98.4% | 94.8% | 48.1% | 100.0% | - | 0.400 | 0.432 | 0.442 |
| 400 | 98.1% | 94.7% | 49.5% | 100.0% | - | 0.405 | 0.428 | 0.437 |
| 450 | 98.1% | 95.0% | 50.8% | 100.0% | - | 0.400 | 0.429 | 0.433 |
| 500 | 98.3% | 95.0% | 51.6% | 100.0% | - | 0.400 | 0.424 | 0.429 |

QLFR, collisions rare, minus the paper: delivery -3.6 to +4.0 points (mean -2.3); delay +0.022 to +0.033 s (mean +0.027).

Ours against QLFR, collisions rare: delivery higher / lower at 8 / 1 of 9 node counts (Holm), mean +4.0 points; delay +0.03 s on average.

### k = 0.1 s, v = 3 m/s

| Nodes | QLFR, paper | QLFR, collisions rare | QLFR, 20 kbit/s modem | Ours, collisions rare | DBR, collisions rare | Delay QLFR, paper (s) | Delay QLFR, collisions rare (s) | Delay ours, collisions rare (s) |
|---|---|---|---|---|---|---|---|---|
| 100 | 90.0% | 91.3% | 52.8% | 84.2% | - | 0.530 | 0.610 | 0.981 |
| 150 | 94.7% | 94.8% | 65.3% | 95.9% | - | 0.495 | 0.581 | 0.886 |
| 200 | 95.2% | 94.9% | 75.9% | 99.4% | - | 0.480 | 0.544 | 0.849 |
| 250 | 96.1% | 94.8% | 80.0% | 99.8% | - | 0.480 | 0.538 | 0.831 |
| 300 | 96.2% | 94.4% | 81.7% | 99.9% | - | 0.475 | 0.548 | 0.798 |
| 350 | 96.1% | 95.2% | 82.1% | 100.0% | - | 0.460 | 0.534 | 0.738 |
| 400 | 96.1% | 94.8% | 84.1% | 100.0% | - | 0.465 | 0.520 | 0.734 |
| 450 | 96.2% | 94.8% | 84.2% | 100.0% | - | 0.455 | 0.526 | 0.714 |
| 500 | 95.9% | 94.9% | 84.9% | 100.0% | - | 0.475 | 0.516 | 0.705 |

QLFR, collisions rare, minus the paper: delivery -1.8 to +1.3 points (mean -0.7); delay +0.041 to +0.086 s (mean +0.067).

Ours against QLFR, collisions rare: delivery higher / lower at 7 / 1 of 9 node counts (Holm), mean +3.2 points; delay +0.26 s on average.

### k = 0.05 s, v = 1 m/s

| Nodes | QLFR, paper | QLFR, collisions rare | QLFR, 20 kbit/s modem | Ours, collisions rare | DBR, collisions rare | Delay QLFR, paper (s) | Delay QLFR, collisions rare (s) | Delay ours, collisions rare (s) |
|---|---|---|---|---|---|---|---|---|
| 100 | 88.2% | 93.8% | 43.1% | 95.6% | - | 0.520 | 0.518 | 0.591 |
| 150 | 95.8% | 94.9% | 58.9% | 99.2% | - | 0.465 | 0.488 | 0.535 |
| 200 | 97.6% | 94.5% | 68.0% | 99.2% | - | 0.455 | 0.464 | 0.502 |
| 250 | 97.7% | 94.9% | 71.1% | 100.0% | - | 0.440 | 0.455 | 0.496 |
| 300 | 97.7% | 95.0% | 72.9% | 100.0% | - | 0.440 | 0.462 | 0.499 |
| 350 | 97.6% | 95.2% | 74.8% | 100.0% | - | 0.435 | 0.451 | 0.484 |
| 400 | 97.7% | 95.0% | 77.0% | 100.0% | - | 0.435 | 0.447 | 0.480 |
| 450 | 97.4% | 94.9% | 74.5% | 100.0% | - | 0.430 | 0.451 | 0.480 |
| 500 | 97.3% | 94.9% | 76.7% | 100.0% | - | 0.430 | 0.442 | 0.473 |

QLFR, collisions rare, minus the paper: delivery -3.1 to +5.6 points (mean -1.5); delay -0.002 to +0.023 s (mean +0.014).

Ours against QLFR, collisions rare: delivery higher / lower at 9 / 0 of 9 node counts (Holm), mean +4.5 points; delay +0.04 s on average.

### k = 0.05 s, v = 5 m/s

| Nodes | QLFR, paper | QLFR, collisions rare | QLFR, 20 kbit/s modem | Ours, collisions rare | DBR, collisions rare | Delay QLFR, paper (s) | Delay QLFR, collisions rare (s) | Delay ours, collisions rare (s) |
|---|---|---|---|---|---|---|---|---|
| 100 | 92.5% | 91.7% | 43.4% | 80.3% | - | 0.490 | 0.555 | 0.946 |
| 150 | 96.5% | 95.0% | 56.8% | 95.6% | - | 0.455 | 0.533 | 0.842 |
| 200 | 97.0% | 94.7% | 66.3% | 98.6% | - | 0.450 | 0.510 | 0.773 |
| 250 | 97.0% | 95.1% | 69.8% | 99.5% | - | 0.450 | 0.501 | 0.747 |
| 300 | 97.0% | 95.0% | 69.3% | 99.5% | - | 0.450 | 0.508 | 0.723 |
| 350 | 97.0% | 94.9% | 73.2% | 99.7% | - | 0.440 | 0.493 | 0.684 |
| 400 | 97.0% | 95.0% | 74.1% | 99.8% | - | 0.440 | 0.486 | 0.658 |
| 450 | 96.7% | 95.0% | 73.6% | 99.6% | - | 0.445 | 0.484 | 0.645 |
| 500 | 97.0% | 94.8% | 74.6% | 99.5% | - | 0.440 | 0.476 | 0.635 |

QLFR, collisions rare, minus the paper: delivery -2.3 to -0.8 points (mean -1.8); delay +0.036 to +0.078 s (mean +0.054).

Ours against QLFR, collisions rare: delivery higher / lower at 7 / 1 of 9 node counts (Holm), mean +2.4 points; delay +0.23 s on average.

Figures: `results/paper_tests/`.
