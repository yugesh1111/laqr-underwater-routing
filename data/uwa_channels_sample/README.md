# Sample of the Underwater Acoustic Channel Library (measured sea-trial channels)

This folder holds a small sample of **real, measured** underwater acoustic channels. We used them to calibrate the fading in our ns-3 simulations (see [`docs/13_measured_channels.md`](../../docs/13_measured_channels.md)).

## Source and licence

- **Dataset:** Underwater Acoustic Channel Library, Zenodo, doi:[10.5281/zenodo.21287414](https://doi.org/10.5281/zenodo.21287414) (about 30 GB in total). Licence: **CC BY 4.0**.
- **Paper:** Z. Li, M. Chitre, D. A. Cuji, J. Preisig, A. C. Singer, M. Stojanovic, P. van Walree, "Underwater Acoustic Channel Library," [arXiv:2609.03207](https://arxiv.org/abs/2609.03207).
- **Toolbox:** `pip install uwa-channels`. Source code: [github.com/uwa-channels](https://github.com/uwa-channels) ([Python](https://github.com/uwa-channels/python), [MATLAB](https://github.com/uwa-channels/matlab)).

The files below are excerpts and derived quantities from seven recordings in that dataset. Please cite the paper and the Zenodo record above if you reuse them.

## Recordings used

| Code | Where | Range | Carrier | Hydrophones | Length |
|---|---|---|---|---|---|
| black | Mariana Trench (deep, near-vertical link) | 8.7 km | 18 kHz | 8 | 37 s |
| red_1 | Singapore (shallow, very short range) | 0.1–0.4 km | 25 kHz | 3 | 48 s |
| blue_1 | North Atlantic (medium depth) | 3–7 km | 13 kHz | 12 | 52 s |
| green | Norway | 0.27 km | 6 kHz | 64 | 51 s |
| purple_5 | North Atlantic | 1 km | 12.5 kHz | 12 | 53 s |
| yellow_4 | Hawaii | 7 km | 13 kHz | 24 | 52 s |
| pink_3 | Japan | 14 km | 6 kHz | 21 | 57 s |

## Files in this sample

| File | What it is |
|---|---|
| `black_wideband_gain.csv`, `red_1_wideband_gain.csv`, `blue_1_wideband_gain.csv` | Channel gain over time for each hydrophone: impulse-response energy summed over all delay taps, divided by its mean. This is the fading a packet sees. Column 1 is time in seconds. |
| `green_`, `purple_5_`, `yellow_4_`, `pink_3_wideband_gain.csv` | The same gain series for the four other recordings (`scripts/uwa_gain_series.py`). With the three above, these are the 7 channels `laqr-sim --fadeTrace` replays (`ns3_port/run_eval_trace.sh`). |
| `toa_peak_minus_first.csv` | Detection lateness: strongest impulse-response tap minus the first tap within 10 dB of it, per snapshot and hydrophone (`scripts/uwa_toa_spread.py`). Used for the timing errors of free sonar ([`docs/31_free_sonar.md`](../../docs/31_free_sonar.md)). |
| `black_cir_first2s.npz` | The first 2 s of the raw complex impulse response from black, hydrophone 1. Arrays: `h` (time × delay taps), `fs_time`, `fs_delay`, `fc`. |
| `black_noise.mat`, `red_noise.mat`, `blue_noise.mat` | Measured ambient-noise statistics, copied unchanged from the dataset. Read them with `uwa_channels.load_noise`. |

## What we measured from it

Measured from the gain series in this folder by `scripts/uwa_gain_stats.py` (output: `ns3_port/results/uwa_gain_stats.json`); medians over hydrophones. Decorrelation time: first lag where the autocorrelation of the gain falls below 1/e (below 0.5 in brackets, the threshold of `scripts/uwa_channel_stats.py`).

| Recording | Rician K (lowest hydrophone) | Deepest 1% fade | Decorrelation time |
|---|---|---|---|
| red_1 | 35 (9) | −2.3 dB | 4.3 s (3.4 s) |
| green | 3,392 (1,574) | −0.5 dB | 2.7 s (2.0 s) |
| purple_5 | 57 (43) | −1.8 dB | 0.65 s (0.49 s) |
| blue_1 | 39 (25) | −2.3 dB | 1.6 s (1.1 s) |
| yellow_4 | 33 (17) | −1.9 dB | 10.7 s (8.4 s) |
| black | 3,842 (3,054) | −0.2 dB | 6.6 s (5.1 s) |
| pink_3 | 868 (207) | −0.4 dB | 11.6 s (9.3 s) |

For comparison, Rayleigh fading (K = 0) gives a 1% fade of −20 dB. Real channels in this sample are much milder than the "Rayleigh" stress test, so our main ns-3 fading run uses K = 9, the lowest value measured.

## Reproduce with the full files

```bash
pip install uwa-channels
# download black.mat, red_1.mat, blue_1.mat from https://doi.org/10.5281/zenodo.21287414
python3 scripts/uwa_channel_stats.py black.mat red_1.mat blue_1.mat
```

The table above needs no download: `python3 scripts/uwa_gain_stats.py` reads the gain CSVs in this folder.
