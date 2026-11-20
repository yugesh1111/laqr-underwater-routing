# Fading measured on real ocean channels (Underwater Acoustic Channel Library)

Source: Z. Li, M. Chitre, D. A. Cuji, J. Preisig, A. C. Singer, M. Stojanovic, P. van Walree, *Underwater Acoustic Channel Library*, arXiv:2609.03207; data at Zenodo, doi:10.5281/zenodo.21287414; toolbox `pip install uwa-channels` (github.com/uwa-channels/python).

The library holds measured, time-varying channel impulse responses from sea trials. The full set is about 30 GB. We used the three smallest recordings, which cover three very different settings:

| Recording | Where | Range | Carrier | Hydrophones | Length |
|---|---|---|---|---|---|
| black | Mariana Trench (deep, near-vertical) | 8.7 km | 18 kHz | 8 | 37 s |
| red_1 | Singapore (shallow, very short range) | 0.1–0.4 km | 25 kHz | 3 | 48 s |
| blue_1 | North Atlantic (medium depth) | 3–7 km | 13 kHz | 12 | 52 s |

## Method (`scripts/uwa_channel_stats.py` → `ns3_port/results/uwa_channel_stats.json`)

For every hydrophone we compute two gains over time:
- **wideband gain:** the energy summed over all delay taps. This is what a packet sees when the receiver equalises or rake-combines the multipath.
- **strongest-tap gain:** a pessimistic, narrowband-like view.

From each gain we report:
- the Rician K factor, matched by moments, using Var(P)/E[P]² = (1+2K)/(1+K)²;
- the 1% and 10% fade depths;
- the decorrelation time, the lag at which the autocorrelation drops below 0.5.

The library normalises each recording to a fixed average power, so path loss is not measured here; only the fluctuations around the mean are. We take path loss from Thorp's model, as before.

## Results (median over hydrophones; range in brackets)

| Recording | K, wideband | 1% fade | 10% fade | K, strongest tap | Decorrelation |
|---|---|---|---|---|---|
| black | ~3800 (3000–4000), almost no fading | −0.2 dB | −0.1 dB | ~3000 | 4–5 s |
| red_1 | 35 (**9**–38) | −2.3 dB | −1.5 dB | 38 (6–51) | 2.5–3.4 s |
| blue_1 | 39 (25–75) | −2.3 dB | −1.3 dB | 18 (6–25) | 1.1 s |

For comparison, the 1% fade depth is −20 dB under Rayleigh fading (K = 0) and about −8 dB at K = 5.

## What this means for the paper

1. **Our fading scenarios are stress tests, not the typical case.** Every measured hydrophone has K ≥ 9 (wideband) or K ≥ 6 (strongest tap). The K = 5 and Rayleigh scenarios in `12_fading_results.md` are therefore harsher than anything in these three recordings, and LAQR-E's only losses occur in those scenarios (Rayleigh against QLFR+R).
2. **At the measured fading level, LAQR-E is never worse than any baseline.** `run_eval_measured.sh` repeated the full evaluation with K = 9, the lowest value measured, for every protocol on seeds 0–9: 960 runs, written to `results/ns3_eval_measured.csv`. Tables are in `results/ns3_summary_v2.md`, under "Measured-channel fading". With ρ = 0.95:
   - **against QLFR+R:** better on both delivery and energy in 6 of 8 scenarios, and the same delivery at about 0.8× the energy in the other 2;
   - **against QLFR-SR:** higher or the same delivery in all 8, at 0.96–1.03× the energy, except 1 m/s (+5.6 points at 1.14×);
   - **against QLFR:** +4.8 to +19.0 points;
   - **against QLAR:** +34 to +49 points.

   With ρ = 0.995, delivery is 0.81–0.99, the best of all protocols in every scenario.
3. **Fades last seconds.** Gains decorrelate after 1–5 s. A retransmission 0.5–1.5 s later therefore often meets the same fade, while our ns-3 model draws an independent fade for each packet. Under Rayleigh fading the independent draws favour blind retransmission, which is QLFR+R's strength, so time correlation would narrow QLFR+R's Rayleigh margin rather than widen it. Adding correlated (Gauss–Markov) fading to ns-3 is a possible follow-up.
4. **Limits.** These are three links of under a minute each, single point-to-point recordings, so they capture small-scale fading, not slow shadowing. We state this, and keep the 2–4 dB shadowing option (`--shadowDb`) as a sensitivity check.
