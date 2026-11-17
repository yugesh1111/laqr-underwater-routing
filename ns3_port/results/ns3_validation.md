# ns-3 technical validation

Each value ns-3 computes (`scratch/laqr-validate`, the same models and settings as `laqr-sim`) is compared with an independent calculation written from the textbook formulas in `validate_ns3.py`:

- Thorp absorption in dB/km (Stojanovic 2007);
- practical spreading, k = 1.5;
- the Coates ambient-noise spectrum (wind 1 m/s, shipping 0);
- BPSK bit error 0.5 erfc(√(Eb/N0));
- the energy model's P·t.

**40 of 40 checks pass.**

| Check | ns-3 | Expected | Tolerance | Result |
|---|---|---|---|---|
| Path loss at 10 m | 15.129 dB | 15.129 dB | ±0.002 | PASS |
| Propagation delay at 10 m | 0.00666667 s | 0.00666667 s | ±6.66667e-08 | PASS |
| Path loss at 50 m | 26.1297 dB | 26.1297 dB | ±0.002 | PASS |
| Propagation delay at 50 m | 0.0333333 s | 0.0333333 s | ±3.33333e-07 | PASS |
| Path loss at 100 m | 31.2904 dB | 31.2904 dB | ±0.002 | PASS |
| Propagation delay at 100 m | 0.0666667 s | 0.0666667 s | ±6.66667e-07 | PASS |
| Path loss at 150 m | 34.5769 dB | 34.5769 dB | ±0.002 | PASS |
| Propagation delay at 150 m | 0.1 s | 0.1 s | ±1e-06 | PASS |
| Path loss at 175 m | 35.9037 dB | 35.9037 dB | ±0.002 | PASS |
| Propagation delay at 175 m | 0.116667 s | 0.116667 s | ±1.16667e-06 | PASS |
| Path loss at 200 m | 37.0962 dB | 37.0962 dB | ±0.002 | PASS |
| Propagation delay at 200 m | 0.133333 s | 0.133333 s | ±1.33333e-06 | PASS |
| Path loss at 500 m | 46.9365 dB | 46.9365 dB | ±0.002 | PASS |
| Propagation delay at 500 m | 0.333333 s | 0.333333 s | ±3.33333e-06 | PASS |
| Path loss at 1000 m | 57.9038 dB | 57.9038 dB | ±0.002 | PASS |
| Propagation delay at 1000 m | 0.666667 s | 0.666667 s | ±6.66667e-06 | PASS |
| Path loss at 5000 m | 120.004 dB | 120.004 dB | ±0.002 | PASS |
| Propagation delay at 5000 m | 3.33333 s | 3.33333 s | ±3.33333e-05 | PASS |
| Noise PSD at 1 kHz | 51.6811 dB/Hz | 51.6811 dB/Hz | ±0.001 | PASS |
| Noise PSD at 10 kHz | 36.8219 dB/Hz | 36.8219 dB/Hz | ±0.001 | PASS |
| Noise PSD at 30 kHz | 27.9313 dB/Hz | 27.9313 dB/Hz | ±0.001 | PASS |
| Noise PSD at 40 kHz | 25.8922 dB/Hz | 25.8922 dB/Hz | ±0.001 | PASS |
| Noise PSD at 50 kHz | 24.7267 dB/Hz | 24.7267 dB/Hz | ±0.001 | PASS |
| Noise PSD at 100 kHz | 25.7004 dB/Hz | 25.7004 dB/Hz | ±0.001 | PASS |
| Bytes on the air (63 payload + 3 MAC header) | 66 | 66 | ±0 | PASS |
| Reception time at 150 m (propagation + airtime) | 0.1264 s | 0.1264 s | ±1e-06 | PASS |
| Link delivery at 50 m (SNR 18.97 dB) | 1 | 1 | ±0.02 | PASS |
| Link delivery at 100 m (SNR 13.81 dB) | 1 | 1 | ±0.02 | PASS |
| Link delivery at 125 m (SNR 12.03 dB) | 1 | 0.999996 | ±0.02 | PASS |
| Link delivery at 140 m (SNR 11.10 dB) | 1 | 0.999898 | ±0.02 | PASS |
| Link delivery at 150 m (SNR 10.52 dB) | 1 | 0.999459 | ±0.02 | PASS |
| Link delivery at 160 m (SNR 9.97 dB) | 0 | 0 | ±0.02 | PASS |
| Link delivery at 170 m (SNR 9.45 dB) | 0 | 0 | ±0.02 | PASS |
| Link delivery at 175 m (SNR 9.19 dB) | 0 | 0 | ±0.02 | PASS |
| Link delivery at 180 m (SNR 8.95 dB) | 0 | 0 | ±0.02 | PASS |
| Link delivery at 200 m (SNR 8.00 dB) | 0 | 0 | ±0.02 | PASS |
| Link delivery at 250 m (SNR 5.90 dB) | 0 | 0 | ±0.02 | PASS |
| Energy, sender, 100 packets | 5.28 J | 5.28 J | ±1e-06 | PASS |
| Energy, receiver, 100 packets | 1.32 J | 1.32 J | ±1e-06 | PASS |
| Protocol timing budget and cutoff |  |  |  | PASS |

## Derived protocol constraints

- Predicted link cutoff (SNR = 10 dB): **159.5 m**, against QLFR's nominal range R = 150 m.
- Data packet on the air: 66 bytes, airtime 26.4 ms. The LAQR header (30 + 4L bytes, L ≤ 8) fits in the 63-byte payload, so every data packet has the same length.
- Holding-time step k = 0.15 s must exceed airtime + the largest propagation-delay difference between candidates (R/c = 0.100 s): 0.1264 s. Margin +0.0236 s, so a better-ranked forward is always heard before a worse-ranked candidate starts.
- Implicit-ACK window after the last holding time: 0.5 s, against the worst case 2(R/c + airtime) = 0.2528 s.

## What the model does not include

The UAN channel in ns-3 has no small-scale fading and no multipath: a link is either above the receive threshold and nearly error-free, or absent. Losses in `laqr-sim` therefore come from collisions (interference in the SINR), half-duplex conflicts, mobility and range, not from fading. This is why the paper studies fading separately in the Python simulator, and it is stated as a limitation.
