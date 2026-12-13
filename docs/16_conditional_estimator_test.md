# Conditional-estimator test (23 Nov 2026)

> **Linux rerun (13 Dec 2026).** The numbers below are from the first run, on macOS; that data is now in `ns3_port/results/macos/`. The paper uses the Linux rerun of the same scripts (`ns3_port/results/`). On Linux: common-mode floor π = 0, 0.026, 0.086, 0.132 for 1/2/5/10 sources; 47–76% of retries unneeded; a retry under load fails 1.24–1.52× as often as an independent attempt. Conditional table: `python3 ns3_port/report_conditional.py` (marginal − conditional gap 0.07–0.21; observed/conditional still 2.0–2.3 for CA under load). Frozen suppression evaluation: suppression never lowers delivery (LAQR-E 4/0, QLFR+R 3/0, QLFR-SR 3/0), LAQR-E's energy falls in 24/24 comparisons (0.90–0.97×); LAQR-E vs QLFR-SR is 14/0 without it, 13/0 with it on both sides, 14/3 if only QLFR-SR has it.

Raw data: `ns3_port/results/ns3_conditional_dev.csv` (`ns3_port/run_conditional.sh`). Development seeds 101–105 only; no evaluation seed was used and nothing was tuned.

## Question

With perfect overhearing (q = 1), the rank-attributed records for candidate c_r do not converge to its marginal reception rate. They converge to

  P(c_r receives | every better-ranked candidate failed).

This follows from the proof of Theorem 1 without the independence assumption: successes occur at rate P(A_0ᶜ…A_{r−1}ᶜ, A_r) and records at rate P(A_0ᶜ…A_{r−1}ᶜ).

Two hypotheses follow:

- **H1.** Under collision-correlated losses, this conditional rate is clearly below the marginal rate. Part of the raw estimator's 0.17–0.22 "bias" against the marginal ground truth is then correlation, not overhearing loss.
- **H2.** A product of per-link conditional rates predicts hop failure, where the product of marginals underestimates it by up to 2.4× (`correlation_result.tex`). If so, the estimator would be correlation-aware for free, and dividing by the marginal overhearing rate (LAQR-CB) would discard that information.

## Setup

- The same setting as `run_correlation.sh`: 300 nodes, spread-out traffic, ALOHA, ρ = 0.999, 1/2/5/10 sources.
- Both estimators: LAQR-CA (`--ackMode=3`, raw) and LAQR-CB (`--ackMode=4`, divided by q̂).
- 5 seeds per cell; 95% t-intervals.
- **New diagnostic counters only.** No random draws, no change to any protocol decision. The output was verified identical to the unmodified binary on all 13 regression configurations (same machine).

Hop failure is the probability that no listed candidate decodes the packet; it is counted on lists without a sink. Each prediction is a mean, over hops, of Π(1 − p_j):

| Column | p_j used for each listed link |
|---|---|
| marg | the link's true marginal reception rate |
| cond | the link's true rate, counted only when every better-ranked candidate truly failed |
| raw | the CA estimate (scaled beacon estimate until the link has enough data samples, as in the list rule) |
| CB | the CA estimate divided by q̂ |

## Results

| Est. | Sources | PDR | Hop failure observed | Pred. marg | Pred. cond | Pred. raw | Pred. CB | Observed / marg | Observed / cond | Marg − cond at rank ≥ 1 |
|---|---|---|---|---|---|---|---|---|---|---|
| CA | 1 | 1.000 | 0.067 | 0.107 | 0.114 | 0.063 | 0.063 | 0.63 ± 0.06 | 0.59 ± 0.05 | 0.063 ± 0.018 |
| CA | 2 | 0.954 | 0.097 | 0.075 | 0.082 | 0.126 | 0.126 | 1.31 ± 0.20 | 1.19 ± 0.16 | 0.157 ± 0.018 |
| CA | 5 | 0.842 | 0.157 | 0.071 | 0.079 | 0.243 | 0.243 | 2.20 ± 0.18 | 1.98 ± 0.16 | 0.203 ± 0.005 |
| CA | 10 | 0.637 | 0.198 | 0.079 | 0.088 | 0.320 | 0.320 | 2.53 ± 0.15 | 2.27 ± 0.13 | 0.202 ± 0.007 |
| CB | 1 | 1.000 | 0.069 | 0.108 | 0.115 | 0.064 | 0.064 | 0.64 ± 0.09 | 0.60 ± 0.08 | 0.066 ± 0.026 |
| CB | 2 | 0.960 | 0.098 | 0.077 | 0.086 | 0.129 | 0.122 | 1.27 ± 0.10 | 1.15 ± 0.10 | 0.149 ± 0.009 |
| CB | 5 | 0.797 | 0.156 | 0.078 | 0.086 | 0.234 | 0.203 | 1.99 ± 0.13 | 1.81 ± 0.12 | 0.200 ± 0.006 |
| CB | 10 | 0.610 | 0.208 | 0.090 | 0.098 | 0.321 | 0.264 | 2.32 ± 0.11 | 2.12 ± 0.10 | 0.204 ± 0.003 |

Other quantities (CA; CB is within 0.005):

- Received-but-forward-missed records are 16–20% of all records.
- False-positive records (`fpOther`, success recorded without a direct reception) are 5–7.5%.
- Mean list length is 3.9 / 4.8 / 5.3 / 5.5 for 1 / 2 / 5 / 10 sources.

## Verdict

**H1 is confirmed.**
- At ranks ≥ 1, given that every better-ranked candidate failed, a candidate is 0.06 (1 source) to 0.20 (5–10 sources) less likely to receive than its own marginal rate. The gap grows with load, as collisions do.
- So the quantity the estimator targets is not the marginal ground truth the paper compares it against. Part of the reported 0.17–0.22 "bias" is this correlation gap.
- Overhearing loss is still large: 16–20% of records are receptions whose forward the sender missed.

**H2 is rejected.**
- Per-link conditional rates barely improve the hop-failure prediction. Observed / predicted falls only from 2.2 to 2.0 (5 sources) and from 2.5 to 2.3 (10 sources).
- Losses are common-mode per packet: one interfering transmission corrupts the copy at several candidates at once. Conditioning deepens down the list, so P(c₂ fails | c₀, c₁ failed) ≫ P(c₁ fails | c₀ failed). A rate pooled per link cannot represent this, so no per-link quantity, conditional or marginal, restores the product rule.

**Why CA beats CB at load (unchanged).**
- Both estimate-based products are pessimistic: CA predicts 0.24 against 0.157 observed (5 sources), CB 0.20.
- The cause is overhearing loss, plus censored, rarely sampled candidates whose fallback estimate is low. This pessimism outweighs the correlation that marginals miss.
- CB's correction makes it less pessimistic, so it names shorter lists (5.1 against 5.3) and delivers 4.5 points less at 5 sources. Observed hop failure is the same for both (0.156 against 0.157).
- The paper's explanation, that CA's pessimism happens to compensate for correlation, stands. It is a regime coincidence, not a property of the estimator.

## Consequences

1. **Theorem 1 can be generalised** (a short corollary, no new assumption):
   - Without independence, at q = 1, the estimate converges to the prefix-conditional reception rate.
   - The paper should say that this, not the marginal, is what the records measure. It should also compare against conditional ground truth, not only marginal.
2. **The correlation-aware rule must be hop-level, not link-level.**
   - A natural model is a common-mode mixture: P(hop fails) = π + (1 − π) Π(1 − p_j), with π the per-sender probability that a copy is lost to a shared interference event.
   - π is identifiable from the "no forward heard" rate, the same observable LAQR-CC used. LAQR-CC's power-law exponent θ cannot represent an additive floor, so it learned θ ≈ 1.
   - **Next experiment:** fit π offline from these runs, check that the mixture predicts observed hop failure within its CI, and only then implement it as a list rule.
3. **Reproducibility gap found on the way.**
   - On macOS (clang, libc++) all 13 regression configurations differ from the committed Linux (libstdc++) results, by 0.004–0.02 PDR.
   - `std::uniform_real_distribution`, `std::normal_distribution` and `std::gamma_distribution` are implementation-defined; only the `mt19937` stream is portable.
   - "Bit-for-bit reproducible" holds only on the same standard library. **Fix:** replace the three distributions with portable implementations (re-running every result), or state the platform in the paper.

## Follow-up: the common-mode mixture (23 Nov 2026)

Raw data: `ns3_port/results/ns3_mixture_dev.csv` (`ns3_port/run_mixture.sh`).
- Same setting as above, development seeds 101–110 (10 seeds).
- Diagnostic counters only. Output was again verified identical to the unmodified binary on all 13 regression configurations, before and after rebuilding at the new path.

**Model:** P(hop fails) = π + (1 − π) Π(1 − p_j). π is the probability that a copy is lost to an interference event shared by the whole list.

### 1. The model form fits

**Method.**
- π is fitted on seeds 101–105, using each link's true marginal rate (LAQR-CB).
- It is tested on seeds 106–110, bucketed by list length L.
- Observed values carry 95% binomial intervals.

| L | 5 sources: observed | independent | mixture (π = 0.084) | 10 sources: observed | independent | mixture (π = 0.130) |
|---|---|---|---|---|---|---|
| 1 | 0.458 ± 0.021 | 0.476 | 0.520 | 0.482 ± 0.018 | 0.502 | 0.566 |
| 2 | 0.295 ± 0.018 | 0.248 | 0.312 | 0.345 ± 0.015 | 0.274 | 0.368 |
| 3 | 0.219 ± 0.012 | 0.127 | 0.201 | 0.283 ± 0.012 | 0.148 | 0.259 |
| 4 | 0.179 ± 0.013 | 0.071 | 0.149 | 0.224 ± 0.011 | 0.093 | 0.210 |
| 5 | 0.142 ± 0.011 | 0.039 | 0.120 | 0.183 ± 0.010 | 0.053 | 0.176 |
| 6 | 0.123 ± 0.010 | 0.022 | 0.105 | 0.155 ± 0.009 | 0.032 | 0.157 |
| 7 | 0.099 ± 0.010 | 0.012 | 0.095 | 0.142 ± 0.009 | 0.021 | 0.148 |
| 8 | 0.106 ± 0.006 | 0.008 | 0.092 | 0.151 ± 0.005 | 0.013 | 0.141 |

**Result.**
- Independence predicts that failure falls geometrically with L, to about 0.01 at L = 8. Instead, observed failure **floors** at 0.10 (5 sources) and 0.15 (10 sources).
- On held-out seeds, the one-parameter mixture tracks the observed curve within about 0.02–0.03 for L ≥ 3, where independence is off by up to 12×.
- The fitted floor grows with load: π = 0, 0.023, 0.084 and 0.130 for 1, 2, 5 and 10 sources. At 1 source there is no common-mode loss.
- At L = 1–2 the mixture overpredicts by 0.02–0.08. Short lists occur at nodes whose few candidates are better than average, which the pooled fit does not capture.

### 2. π cannot be learned online on top of the current estimates

- The online learner used only observables: the "no forward heard" rate, the overhearing rate of the expected first forwarder, and the rule's own Π(1 − p̂). It learned **π ≈ 0** (0.002–0.009), so it predicted no better than the independent rule.
- The reason is the same one that defeated LAQR-CC (θ ≈ 1). The rule's estimates are pessimistic: they predict 0.25 against 0.16 observed at 5 sources for CA, and 0.21 for CB. The observed failure is therefore *below* the independent prediction, and the excess that π should explain is negative and clamped to 0.
- **The estimator's pessimism hides the floor.** Any calibration of the form "observed minus independent prediction" is unidentifiable while p̂ is biased low.
- **Identifiable alternative, not yet tested:** use the *shape* of failure against L. π is the asymptote at long lists, and the per-link scale is the decay rate. Both can be fitted per sender from "no forward heard" rates bucketed by list length, without trusting the level of p̂.

### 3. What this explains

- **Spatial diversity saturates at π; time diversity does not.**
  - Above about 5–6 candidates, extra candidates buy almost nothing under load. From L = 6 to 8, failure moves 0.123 → 0.106 at 5 sources and 0.155 → 0.151 at 10, against the 0.022 → 0.008 that independence promises.
  - At ρ = 0.999 the target is infeasible on almost every hop, so the rule runs at the cap (mean list 5.1–5.5). That cap costs holding-time delay and duplicates.
- **Hypothesis (tested in the next section):** a retransmission is a new draw of the interference process, so it escapes the floor that more candidates cannot. If it were a fully independent draw, a floor π = 0.13 would become about π² ≈ 0.017 after one retry. This would explain why most of LAQR-E's gain over QLFR comes from the single retransmission (+R), and why QLFR-SR, which copies it, closes most of the gap (`15_vulnerability_audit.md`, point 3).

## Follow-up: does a retry escape the floor? (23 Nov 2026)

Raw data: `ns3_port/results/ns3_retry_dev.csv` (`ns3_port/run_retry.sh`). Tables: `ns3_port/report_retry.py`.
- Development seeds 101–110, 300 nodes, spread-out traffic, ALOHA.
- Two configurations, each with one retransmission:
  - **cb:** LAQR-CB, ρ = 0.999, beacons every round;
  - **e:** LAQR-E as evaluated (ρ = 0.95, sparse beacons, age model, U(0, 1) s randomised ACK timeout).
- Diagnostic counters only. Output identical to the unmodified binary on all 13 regression configurations, three of which retransmit.

**Method.**
- For every first attempt that **truly** failed (no listed candidate decoded it, per ns-3 ground truth) and was retried, record whether the retry truly failed. A retry counts as a success only if a listed candidate decoded *the retry*: receivers that already held the packet before the retry are excluded.
- **Independent expectation:** the failure rate of first attempts in the same run at the same list length. This is what a fresh, independent draw would give.

| Config | Sources | PDR | First attempt fails | Retry fails, given first truly failed | Independent expectation | Ratio | Hop fails after both | Retries that were unnecessary |
|---|---|---|---|---|---|---|---|---|
| cb | 1 | 1.000 | 0.086 | 0.268 ± 0.039 | 0.134 | 2.11 ± 0.48 | 0.023 | 74% |
| cb | 2 | 0.992 | 0.132 | 0.334 ± 0.025 | 0.198 | 1.70 ± 0.16 | 0.044 | 69% |
| cb | 5 | 0.910 | 0.241 | 0.449 ± 0.011 | 0.292 | 1.54 ± 0.04 | 0.108 | 57% |
| cb | 10 | 0.744 | 0.324 | 0.504 ± 0.007 | 0.364 | 1.38 ± 0.02 | 0.163 | 50% |
| e | 1 | 0.966 | 0.105 | 0.401 ± 0.059 | 0.048 | 9.9 ± 4.4 | 0.042 | 53% |
| e | 2 | 0.981 | 0.122 | 0.350 ± 0.021 | 0.103 | 3.5 ± 0.4 | 0.043 | 59% |
| e | 5 | 0.946 | 0.223 | 0.360 ± 0.015 | 0.243 | 1.49 ± 0.07 | 0.080 | 57% |
| e | 10 | 0.823 | 0.338 | 0.439 ± 0.009 | 0.352 | 1.25 ± 0.02 | 0.148 | 47% |

"Unnecessary" means a listed candidate had decoded the first attempt, but the sender missed its forward. Intervals are 95% t-intervals over the 10 seeds.

### Verdict

1. **The π² prediction is wrong.** Given that the first attempt truly failed, the retry fails 0.36–0.50 of the time under load (5–10 sources), not about π. Failures persist over the 1–2 s retry delay: a retry fails 1.25–1.54× more often than an independent draw at the same list length, and the excess is significant in every cell.
2. **The retry is still the strongest lever under load.**
   - Within a run, one retry cuts hop failure from 0.24 to 0.11 (cb, 5 sources), from 0.32 to 0.16 (cb, 10), from 0.22 to 0.08 (e, 5) and from 0.34 to 0.15 (e, 10).
   - It also breaks through the spatial floor. At L = 8 with 5 sources, the first attempt fails 0.18 and its retry 0.31, so both fail together 0.056. That is about half of the no-retry floor (0.106), even though the retries add traffic.
   - So time diversity is **partial, not independent**, but list length and retransmission are still not interchangeable.
3. **There are two kinds of failure.**
   - At low load (1–2 sources), the retry fails 2–10× more often than an independent draw: when no candidate is reachable, re-broadcasting to a similar list a second later rarely helps. These failures are geometric (drift, weak links) and persist.
   - Under load, most failures are interference and mostly transient (ratio 1.25–1.5).
   - A rule should treat the two differently: retry under load; under geometric failure, change the list or wait for a beacon.
4. **New cost finding: about half the retransmissions are unnecessary.** In 47–74% of retries, a listed candidate had already decoded the first attempt, and the sender simply missed its forward (q < 1). Each such retry is a duplicate: wasted energy and extra load that raises everyone's collision rate. It is the largest single energy lever found so far. Suppressing even part of it attacks LAQR-E's two reported costs, energy against QLFR-SR and first-node lifetime under load.

### What the paper can now say

- The per-hop rule is bounded by a measured common-mode floor π, which grows with load (0 to 0.13). Spatial diversity stops paying above about 5–6 candidates.
- One retry is a partially independent draw (failure ratio 1.25–1.5 under load), so it breaks the floor. This is the mechanism behind the retransmission's large share of LAQR-E's gain.
- About half the retries are spurious, caused by missed overhearing.

### Next experiments

1. **Spurious-retry suppression.** Done; see the next section.
2. **Load-aware stopping rule:** stop adding candidates when (1 − π)·ΔΠ is below a threshold, with π learned from the shape of the "no forward heard" rate against list length (Section 2 above).
3. **Retry delay:** test whether a longer or randomised retry delay lowers the 1.25–1.5 ratio, given that the measured channels decorrelate over 1–5 s.

## Follow-up: suppressing spurious retries (23 Nov 2026, development seeds only)

Raw data: `ns3_port/results/ns3_suppress_dev.csv` (`ns3_port/run_suppress_dev.sh`). Tables: `ns3_port/report_suppress.py`.

### Rule (`--retxSuppress`, off by default)

- A pending retransmission is cancelled when the sender has overheard a **shallower** node transmit the same packet. The data header already carries the transmitter's depth, so this needs no extra bytes or packets.
- Such a transmission proves the packet has already moved closer to the sinks. So suppression can never cancel the only copy below the sender.
- Transmissions from deeper nodes, such as the sender's own upstream retrying, are ignored.
- **Mode 1** checks at the usual retry time. **Mode 2** defers the decision by `--suppressWait` seconds (0.5 or 1.0 s), to give a duplicate or downstream forward time to be overheard.
- With the flag off, output is identical to the unmodified binary on all 13 regression configurations.

### Screen

- LAQR-E exactly as in the final evaluation (`run_eval_v2.sh` settings, including the U(0, 1) s randomised ACK timeout).
- The 16 final-evaluation scenarios, no fading, development seeds 101–110.
- Paired against LAQR-E without suppression. A delivery verdict counts only when the 95% interval of the paired difference excludes zero; energy uses the paired ratio and excludes one.

| Variant | Delivery worse / better (of 16) | Energy lower / higher (of 16) | Energy ratio range | First-node lifetime ratio | Retries sent | Spurious retries removed |
|---|---|---|---|---|---|---|
| Mode 1 | 1 / 1 | 15 / 0 | 0.87–0.98 | 1.03–1.19 | 0.50–0.93× | 8–51% |
| **Mode 2, 0.5 s** | **0 / 7** | **14 / 0** | 0.88–1.02 | 0.98–1.15 | 0.46–0.86× | 14–53% |
| Mode 2, 1.0 s | 0 / 12 | 11 / 2 | 0.91–1.05 | 0.93–1.10 | 0.49–0.83× | 14–51% |

- Mode 1's one delivery loss is 200 nodes, simultaneous traffic: −1.4 ± 1.1 points.
- Mode 2 at 0.5 s gains +1.3 to +4.0 points where it gains (e.g. 10 sources +4.0 ± 1.6; 100 nodes simultaneous +3.8 ± 1.9; 400 nodes +1.5 to +1.8).
- Delay changes by −0.22 to +0.17 s, lower in most scenarios.
- Full per-scenario tables: `python3 ns3_port/report_suppress.py`.

### Reading

- **About half the retries are removed** at 300–500 nodes, with **no delivery loss** in mode 2. Energy falls 5–12% in most scenarios, and first-node lifetime rises up to 15%. These are LAQR-E's two reported costs.
- **Delivery improves as well.** Every cancelled duplicate is one transmission fewer to collide with. That matches the retry test: under load, failures are mostly interference.
- **A longer deferral (1.0 s) buys more delivery but gives back energy and delay** at 100 nodes and at 10 sources, where retries that are really needed are late. **0.5 s is the balanced setting.**
- **About half the spurious retries remain.** In those cases the sender hears no shallower transmission at all within the window; its first candidate's forward is simply out of its range.

### Status and next step

- **Development seeds only.** Mode 2 with 0.5 s is the candidate. Nothing here may go in the paper until it is **frozen and re-run on the evaluation seeds (0–9), the fresh seeds (200–209) and K = 5**, paired against LAQR-E, QLFR-SR and QLFR+R, with the same Holm-corrected statistics as `14_final_evaluation.md`.
- The decisive check is the comparison with QLFR-SR. LAQR-E currently spends 1.04–1.30× QLFR-SR's energy in 5 of 8 scenarios. A 5–12% saving at no delivery cost could close several of those gaps.
- **Fairness:** the rule is protocol-agnostic. QLFR+R and QLFR-SR also retransmit, so the frozen evaluation should offer it to them too, as the randomised ACK timeout was.

## Frozen evaluation of retry suppression (23 Nov 2026)

Raw data: `ns3_port/results/ns3_eval_suppress.csv` (`ns3_port/run_eval_suppress.sh`, 2,880 runs). Tables: `ns3_port/results/ns3_summary_suppress.md` (`report_eval_suppress.py`).

### Setup

- **Frozen** on development seeds 101–110: `--retxSuppress=2 --suppressWait=0.5`. Nothing was tuned on the seeds below.
- **Seed sets:** evaluation 0–9 (no fading), fresh 200–209 (no fading), Rician K = 5 (seeds 0–9).
- **Scenarios:** the 8 final-evaluation scenarios.
- **Protocols:** every retransmitting protocol is run with and without the rule, because it is protocol-agnostic: LAQR-E, QLFR+R and QLFR-SR, giving 6 variants.
- **Platform:** all rows come from one binary on one platform (macOS), so no comparison mixes standard libraries.
- **Statistics:** paired by seed; a delivery verdict uses a two-sided paired t-test, Holm-corrected within its family. Family A has 72 comparisons, family B 192. Energy verdicts use the paired ratio's 95% CI.

### A. What the rule does to each protocol (24 comparisons each)

| Protocol | Retries sent | Delivery: higher / lower | Energy lower / higher | Energy ratio | First-node lifetime | Delay change |
|---|---|---|---|---|---|---|
| LAQR-E | 0.62× | 2 / **0** | **24 / 0** | 0.90–0.98× | 0.99–1.14× | −0.21 to +0.18 s |
| QLFR+R | 0.64× | 4 / **0** | 18 / 0 | 0.87–1.00× | 0.98–1.20× | −0.31 to +0.08 s |
| QLFR-SR | 0.63× | 4 / **0** | 21 / 0 | 0.86–0.98× | 0.99–1.18× | −0.16 to +0.05 s |

- **Confirmed on held-out seeds.** The rule never lowers delivery after Holm correction, for any protocol.
- It cuts energy in every one of LAQR-E's 24 comparisons, by 2–10%. It also raises delivery significantly where traffic is heaviest: LAQR-E +1.4 points with simultaneous traffic, and +4.9 ± 1.1 at 10 sources on fresh seeds.
- About 37% of all retries are cancelled.
- **It is a generic fix, not an LAQR-E advantage.** The baselines gain about as much as LAQR-E does.

### B. LAQR-E against the strongest baselines (24 comparisons each)

| Comparison | Delivery: higher / lower | Energy lower / higher |
|---|---|---|
| LAQR-E vs QLFR-SR (as in the paper) | 17 / 0 | 6 / 11 |
| LAQR-E vs QLFR-SR + suppression | 15 / **2** | 2 / 17 |
| **LAQR-E + suppression vs QLFR-SR + suppression (fair)** | **16 / 0** | 8 / 11 |
| LAQR-E + suppression vs QLFR-SR (paper’s baseline) | 18 / 0 | 15 / 3 |
| LAQR-E + suppression vs QLFR+R + suppression | 14 / 0 | 19 / 0 |

- **Fairness matters.** If only the baselines got the rule, unsuppressed LAQR-E would lose at 10 sources (−4.6 ± 1.6 points on evaluation seeds, −4.5 ± 1.2 on fresh). With the rule on both sides, LAQR-E is never worse in delivery.
- **The relative picture against QLFR-SR does not change.** LAQR-E still delivers more in two thirds of the comparisons and still spends more energy in about half. For example, with the rule on both sides at 1 m/s, LAQR-E delivers +7.0 to +8.4 points for 1.2–1.5× the energy. The per-hop lists' energy cost against QLFR-SR remains the open weakness.
- **Against QLFR+R** (beacons every round, as in QLFR), suppressed LAQR-E is never worse in delivery and never costlier in energy (14 higher, 19 lower energy, 0 losses).

### What can go in the paper

1. **A protocol-agnostic contribution.** Overhearing a shallower node send the packet cancels a pending implicit-ACK retry. It needs zero overhead, cannot cancel the only copy below the sender, and on held-out seeds saves 2–14% energy for every retransmitting protocol without ever lowering delivery.
2. **The mechanism behind it:** 47–74% of retries are spurious because the sender missed the forward (q < 1).
3. **Comparisons give the rule to every protocol** or to none, as was done for the randomised ACK timeout. The paper's main tables can stay as they are (no suppression), with this as an add-on section.
4. **Caveat:** these runs are on macOS. The paper's existing numbers are Linux runs, so the add-on section reports its own baselines from this file and never mixes the two.

## Building on macOS

`./ns3` fails under Python 3.15 (argparse). Configure ns-3 with CMake directly:

```bash
cd ns-3
cmake -S . -B cmake-cache -G Ninja -DCMAKE_BUILD_TYPE=Release -DNS3_EXAMPLES=OFF -DNS3_TESTS=OFF \
  "-DNS3_ENABLED_MODULES=core;network;mobility;energy;uan;propagation;netanim"
cmake --build cmake-cache -j 10
```

Then set `DYLD_LIBRARY_PATH=<ns-3>/build/lib` (macOS) when running the scripts.
