# ns-3 technical validation

Each value ns-3 computes (`scratch/laqr-validate`, the same models and settings as `laqr-sim`) is compared with an independent calculation written from the textbook formulas in `validate_ns3.py`:

- Thorp absorption in dB/km (Stojanovic 2007);
- practical spreading, k = 1.5;
- the Coates ambient-noise spectrum (wind 1 m/s, shipping 0);
- BPSK bit error 0.5 erfc(√(Eb/N0));
- the energy model's P·t;
- per-packet Rician / Rayleigh fading (`--fadingK`), against the exact delivery probability computed by Monte Carlo over the fading distribution (tolerance: 3 binomial standard deviations for 400 packets).

**54 of 54 checks pass.**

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
| Faded link delivery at 50 m (Rayleigh) | 0.87 | 0.879938 | ±0.0487551 | PASS |
| Faded link delivery at 100 m (Rayleigh) | 0.66 | 0.658229 | ±0.0711455 | PASS |
| Faded link delivery at 125 m (Rayleigh) | 0.5325 | 0.532623 | ±0.0748402 | PASS |
| Faded link delivery at 150 m (Rayleigh) | 0.3875 | 0.408839 | ±0.0737429 | PASS |
| Faded link delivery at 175 m (Rayleigh) | 0.305 | 0.297337 | ±0.0685629 | PASS |
| Faded link delivery at 200 m (Rayleigh) | 0.1975 | 0.20326 | ±0.0603636 | PASS |
| Faded link delivery at 250 m (Rayleigh) | 0.0825 | 0.0761345 | ±0.039782 | PASS |
| Faded link delivery at 50 m (Rician K = 5) | 0.9825 | 0.9857 | ±0.0178088 | PASS |
| Faded link delivery at 100 m (Rician K = 5) | 0.8675 | 0.868278 | ±0.0507283 | PASS |
| Faded link delivery at 125 m (Rician K = 5) | 0.7225 | 0.722557 | ±0.0671606 | PASS |
| Faded link delivery at 150 m (Rician K = 5) | 0.5325 | 0.522186 | ±0.0749261 | PASS |
| Faded link delivery at 175 m (Rician K = 5) | 0.33 | 0.309349 | ±0.0693338 | PASS |
| Faded link delivery at 200 m (Rician K = 5) | 0.1575 | 0.142324 | ±0.0524073 | PASS |
| Faded link delivery at 250 m (Rician K = 5) | 0.01 | 0.0114301 | ±0.0159448 | PASS |
| Protocol timing budget and cutoff |  |  |  | PASS |

## Derived protocol constraints

- Predicted link cutoff (SNR = 10 dB): **159.5 m**, against QLFR's nominal range R = 150 m.
- Data packet on the air: 66 bytes, airtime 26.4 ms. The LAQR header (30 + 4L bytes, L ≤ 8) fits in the 63-byte payload, so every data packet has the same length.
- Holding-time step k = 0.15 s must exceed airtime + the largest propagation-delay difference between candidates (R/c = 0.100 s): 0.1264 s. Margin +0.0236 s, so a better-ranked forward is always heard before a worse-ranked candidate starts.
- Implicit-ACK window after the last holding time: 0.5 s, against the worst case 2(R/c + airtime) = 0.2528 s.

## Fading

ns-3's UAN channel has no small-scale fading of its own: a link is either above the receive threshold and nearly error-free, or absent. `laqr-sim` therefore adds an optional per-packet, per-receiver block fade (Rician factor K, `--fadingK`; Rayleigh at K = 0) and per-link log-normal shadowing (`--shadowDb`) on top of Thorp. The PHY uses the same faded power for the packet's own SINR and as interference, so fading and collisions act together. With both options off, results are unchanged (regression test).
