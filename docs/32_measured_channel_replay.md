# Measured channels replayed in time, and fades that last (Dec 2026)

**Short version.** Until now every fading run in ns-3 drew a new, independent fade for every packet. Sea channels do not behave like that: a fade lasts 0.65–11.6 s, so a retry 0.5–1.5 s later often meets the same fade. We closed that gap in two ways.

1. **Replay** (`--fadeTrace`): each link replays the gain recorded at sea, from its own hydrophone and time offset, at seven sites of the Underwater Acoustic Channel Library.
2. **Lasting fades at the worst measured level** (`--fadeCorrS=Tc`): Rician K = 9, the lowest K at any hydrophone, but each fade lasts Tc seconds (Tc = 1 s and 5 s).

Configurations are the frozen held-out ones (seeds 0–9). Nothing was tuned on these runs.

**Result.** Nothing changes. Over 1,350 new runs:
- **Replay, seven sites × 2/5/10 sources × 4 comparisons = 84 cells.** Our protocols deliver more in 82 and never less (79 after Holm correction within each comparison; the three lost are LAQR-E vs QLFR + 1 retry at 10 sources). LAQR-E + notice beats QLFR + 1 retry at every site and load: +4.1 to +11.0 points at 0.56–0.72× sensor energy.
- **Replay delivers almost exactly what iid K = 9 delivers** (−1.4 to +1.9 points per protocol). The recorded fades are slow but shallow, and K = 9 is already harsher than all but one hydrophone.
- **K = 9 fades lasting 1 s or 5 s** change delivery by at most 2 points against iid K = 9, and the ranking does not move. LAQR-E + notice beats QLFR + 1 retry in all 9 cells (3 channels × 3 loads): +4.5 to +7.8 points at 0.56–0.66× energy.
- **What a retry buys shrinks a little when fades last.** For QLFR + 1 retry over QLFR at Tc = 5 s it is +4.4 and +17.0 points at 5 and 10 sources, against +5.3 and +19.0 with iid fades. The intervals overlap. Under load most losses are collisions, and a collision does not last.

This closes weak point 3 of doc 17 ("fading is independent per packet").

## 1. What the seven recordings look like

Gain = impulse-response energy summed over delay, divided by its mean, per hydrophone (`data/uwa_channels_sample/*_wideband_gain.csv`). Statistics by `scripts/uwa_gain_stats.py` → `ns3_port/results/uwa_gain_stats.json`. Medians over hydrophones.

| Site | Where, range | Hydrophones | Rician K (lowest hydrophone) | Deepest 1% fade | Fade duration (1/e decorrelation) |
|---|---|---|---|---|---|
| red_1 | Singapore, 0.1–0.4 km | 3 | 35 (9) | −2.3 dB | 4.3 s |
| green | Norway, 0.27 km | 64 | 3,392 (1,574) | −0.5 dB | 2.7 s |
| purple_5 | N. Atlantic, 1 km | 12 | 57 (43) | −1.8 dB | 0.65 s |
| blue_1 | N. Atlantic, 3–7 km | 12 | 39 (25) | −2.3 dB | 1.6 s |
| yellow_4 | Hawaii, 7 km | 24 | 33 (17) | −1.9 dB | 10.7 s |
| black | Mariana Trench, 8.7 km | 8 | 3,842 (3,054) | −0.2 dB | 6.6 s |
| pink_3 | Japan, 14 km | 21 | 868 (207) | −0.4 dB | 11.6 s |

Two things follow:
- **Fades are shallow.** The deepest 1% is at most 2.3 dB below the mean. Under Rayleigh fading it is 20 dB, and at K = 9 about 6.7 dB.
- **Fades are slow.** Every site keeps its fade for longer than our retry timeout (0.5 s plus a random 0–1 s). So per-packet independent fading overstates what a retry buys.

## 2. How the two channel models work in ns-3

**Replay (`--fadeTrace=<site>_wideband_gain.csv`).**
- Each link (both directions share it) gets one hydrophone column and one start offset, from a hash of the two node ids and the seed.
- The received power is scaled by the recorded gain at that offset plus the simulation time. It wraps at the end of the 37–57 s recording.
- Fades therefore last exactly as long as they did at sea, and a retry meets whatever the recording shows half a second later.
- The 2026 baselines' link model samples the same recording (fixed sample, separate random stream).

**Lasting fades (`--fadingK=9 --fadeCorrS=Tc`).**
- Each link's scattered component follows a Gauss-Markov process: x(t+Δt) = r·x(t) + √(1−r²)·w, with r = exp(−Δt/Tc). The LOS part is fixed, so the marginal stays Rician K = 9.
- Both directions share it. A link starts from the stationary distribution.
- Check (numpy, same model): estimated K = 9.1 / 8.4, and the gain's autocorrelation falls to 1/e at 1.0 s / 5.1 s for Tc = 1 s / 5 s. So Tc is the fade duration in the table above.
- With `--fadeCorrS=0` (default) the code path is unchanged: the new binary gives byte-identical output to the old one on K = 9, no-fading and replay runs.

## 3. Replay results (seven sites, 300 nodes, 3 m/s, seeds 0–9)

Full tables: [`ns3_port/results/ns3_summary_trace.md`](../ns3_port/results/ns3_summary_trace.md). Run: `ns3_port/run_eval_trace.sh` (1,050 runs), report: `ns3_port/report_trace.py`.

Paired by seed per site; ΔPDR in points (range over the seven sites), energy = sensor energy ratio; "significant" = the 95% t interval excludes zero.

| Comparison | 2 sources | 5 sources | 10 sources |
|---|---|---|---|
| LAQR-E + notice vs QLFR | +4.8 to +7.3 at 0.62–0.64× (7/7) | +9.4 to +13.5 at 0.70–0.75× (7/7) | +25.3 to +28.6 at 0.97–1.06× (7/7) |
| LAQR-E + notice vs QLFR + 1 retry | +4.1 to +6.9 at 0.56–0.70× (7/7) | +5.8 to +8.0 at 0.63–0.71× (7/7) | +7.2 to +11.0 at 0.66–0.72× (7/7) |
| LAQR-E vs QLFR + 1 retry | +5.0 to +8.0 at 0.68–0.86× (7/7) | +3.6 to +5.7 at 0.83–0.96× (7/7) | +0.1 to +2.5 at 0.80–0.86× (5/7) |
| LAQR-E + memory + 2 retries + notice vs QLFR + 1 retry | +6.1 to +7.1 at 0.55–0.68× (7/7) | +7.4 to +9.0 at 0.61–0.66× (7/7) | +13.2 to +16.5 at 0.70–0.78× (7/7) |

(7/7) = significantly higher delivery at 7 of 7 sites. No cell has significantly lower delivery.

**Replay against iid K = 9** (same scenario and seeds; mean over sites, points):

| Protocol | 2 sources | 5 sources | 10 sources |
|---|---|---|---|
| QLFR | +0.2 | +1.1 | −0.2 |
| QLFR + 1 retry | +0.1 | +0.8 | −1.4 |
| LAQR-E | +0.8 | +1.3 | +0.3 |
| LAQR-E + notice | +0.3 | +1.1 | +1.9 |
| LAQR-E + memory + 2 retries + notice | +0.2 | +0.9 | +0.7 |

- **Sites hardly differ.** QLFR delivers 0.891–0.901 (2 sources), 0.842–0.858 (5) and 0.607–0.620 (10) across all seven, from a shallow harbour at 0.27 km to 14 km off Japan.
- **The weakest site is Singapore (red_1)**, which has the one hydrophone with K = 9. Even there every LAQR-E variant gains on QLFR + 1 retry except plain LAQR-E at 10 sources (+0.1 ± 1.2, a tie at 0.80× energy).

## 4. Lasting fades at K = 9

Full tables: [`ns3_port/results/ns3_summary_corr.md`](../ns3_port/results/ns3_summary_corr.md). Run: `ns3_port/run_eval_corr.sh` (300 runs), report: `ns3_port/report_corr.py`. The iid K = 9 rows are the held-out runs already reported (`ns3_eval_measured.csv`, `ns3_eval_notice.csv`).

| Comparison (ΔPDR points, energy) | iid | Tc = 1 s | Tc = 5 s |
|---|---|---|---|
| QLFR + 1 retry vs QLFR, 5 sources | +5.3 ± 1.2, 1.18× | +6.0 ± 1.8, 1.17× | +4.4 ± 1.7, 1.17× |
| QLFR + 1 retry vs QLFR, 10 sources | +19.0 ± 2.0, 1.50× | +19.0 ± 1.7, 1.49× | +17.0 ± 1.6, 1.47× |
| LAQR-E + notice vs QLFR + 1 retry, 2 / 5 / 10 sources | +5.8 / +6.4 / +6.1 at 0.59 / 0.63 / 0.66× | +4.5 / +5.1 / +6.3 at 0.57 / 0.62 / 0.64× | +4.7 / +5.1 / +7.8 at 0.56 / 0.60 / 0.65× |
| LAQR-E vs QLFR + 1 retry, 2 / 5 / 10 sources | +6.1 / +4.2 / +0.0 | +5.2 / +4.0 / −1.0 | +6.6 / +3.2 / +0.5 |
| LAQR-E + memory + 2 retries + notice vs QLFR + 1 retry, 2 / 5 / 10 sources | +6.5 / +8.1 / +13.4 | +5.9 / +8.1 / +13.0 | +5.7 / +7.7 / +14.0 |

Every notice comparison is significant in every cell; plain LAQR-E vs QLFR + 1 retry at 10 sources is a tie under all three channels, at 0.78–0.79× energy.

**Lasting fades against iid**, same protocol, paired by seed: 26 of 30 cells are within ±1.5 points and not significant. The four significant ones are all gains, all at Tc = 5 s: QLFR (+1.8 and +2.0 at 5 and 10 sources), QLFR + 1 retry at 5 sources (+0.8), LAQR-E + notice at 10 sources (+1.7). A lasting fade also means a lasting good link, which QLFR's learned link values can track.

## 5. What this changes in the paper

- **Limitation removed:** "fading is drawn independently per packet" (Discussion). Replaced by the two checks above.
- **New subsection** after free sonar: *Measured channels replayed in time*, with the summary table of Section 3 and the lasting-fade result.
- **Calibration bullet** (Introduction): seven sites, replayed, not three recordings.
- **Weak point 3 of doc 17:** closed.

## 6. Limits

- Seven recordings of under a minute each, one hydrophone per link. They show small-scale fading, not slow shadowing over hours.
- The replayed gain is wideband energy: it assumes the receiver combines the multipath. A receiver that locks onto one arrival sees deeper fades (see doc 13, strongest-tap gain).
- Links are assigned recordings at random. Nearby links at sea would fade together; here they fade independently.
- The Gauss-Markov model has one time scale. Real gain series mix several (doc 13).
