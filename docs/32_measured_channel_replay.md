# Measured channels replayed in time, and fades that last (Dec 2026)

**Short version.** Until now every fading run in ns-3 drew a new, independent fade for every packet. Sea channels do not behave like that: a fade lasts 0.65–11.6 s, so a retry 0.5–1.5 s later often meets the same fade. We closed that gap in two ways.

1. **Replay** (`--fadeTrace`): each link replays the gain recorded at sea, from its own hydrophone and time offset, at seven sites of the Underwater Acoustic Channel Library.
2. **Lasting fades at the worst measured level** (`--fadeCorrS=Tc`): Rician K = 9, the lowest K at any hydrophone, but each fade lasts Tc seconds (Tc = 1 s and 5 s).

Configurations are the frozen held-out ones (seeds 0–9). Nothing was tuned on these runs.

**Status (10 Dec 2026):** 5 sources done at all seven sites; 10 and 2 sources and the lasting-fade runs are in progress. Sections 3–5 are filled in as they finish.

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

5 sources, all seven sites:
- LAQR-E + notice vs QLFR: +9.4 to +13.5 points of delivery at 0.70–0.75× sensor energy; significant at 7 of 7 sites.
- LAQR-E + notice vs QLFR + 1 retry: +5.8 to +8.0 points at 0.63–0.71× energy; 7 of 7.
- Replay against iid K = 9: every protocol delivers 0.8–1.3 points more under replay. The recorded fades are shallower than K = 9, and their length does not hurt.

10 and 2 sources: in progress.

## 4. Lasting fades at K = 9

Full tables: [`ns3_port/results/ns3_summary_corr.md`](../ns3_port/results/ns3_summary_corr.md). Run: `ns3_port/run_eval_corr.sh` (300 runs), report: `ns3_port/report_corr.py`. The iid K = 9 rows are the held-out runs already reported (`ns3_eval_measured.csv`, `ns3_eval_notice.csv`).

In progress.

## 5. What this changes in the paper

To be written once Sections 3 and 4 are complete.

## 6. Limits

- Seven recordings of under a minute each, one hydrophone per link. They show small-scale fading, not slow shadowing over hours.
- The replayed gain is wideband energy: it assumes the receiver combines the multipath. A receiver that locks onto one arrival sees deeper fades (see doc 13, strongest-tap gain).
- Links are assigned recordings at random. Nearby links at sea would fade together; here they fade independently.
- The Gauss-Markov model has one time scale. Real gain series mix several (doc 13).
