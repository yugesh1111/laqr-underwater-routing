# Week 5: Harsh channels, pre-registered tuning, and LAQR v1

## Goal

Give Double Q-learning a fair chance, choose the final design with a pre-registered rule, and confirm it on seeds that no earlier step had used.

## What we did

1. **Harsh-channel ablation** ([`docs/04_harsh_channel_ablation.md`](../docs/04_harsh_channel_ablation.md)):
   - log-normal shadowing at σ = 4 and 8 dB;
   - 1,200 runs, plus a 250-run control.
2. **The control experiment.** Is Double Q's gain under noise just a smoother link estimate? We gave the *single* estimator a slower EWMA rate (β = 0.1 and 0.05) instead of a second Q-table.
3. **Pre-registered tuning** on seeds 100–104 (`tune_final.py`). The rule:
   - keep only configurations with ΔPDR ≥ −0.005 versus QLFR on every channel;
   - among those, choose the longest lifetime.
4. **Evaluation** on seeds 0–9, then **confirmation** on fresh seeds 200–209.

## Results

**Control (σ = 8 dB):**

| Variant | PDR | Lifetime (s) |
|---|---|---|
| + LQ + AL, β = 0.2 | 0.868 | 26,560 |
| + LQ + AL, β = 0.05 | **0.899** | 22,979 |
| + LQ + DQ + AL, β = 0.2 | 0.889 | 22,431 |

A single estimator with slower smoothing matches or beats Double Q. So **Double Q-learning was dropped**, and this is reported as a negative result.

**The final protocol, LAQR v1:** QLFR + LQ + AL, β = 0.05, ρ = 0.99. Paired results on fresh seeds 200–209 ([`docs/05_final_protocol_LAQR.md`](../docs/05_final_protocol_LAQR.md)):

| σ (dB) | vs QLFR (P_th = 0.90) | vs QLFR (P_th = 0.97) |
|---|---|---|
| 0 | **+0.069 PDR, 1.47× lifetime** | +0.010 PDR, 2.68× lifetime |
| 4 | **+0.052 PDR, 1.70× lifetime** | −0.012 PDR, 2.93× lifetime |
| 8 | +0.009 PDR, 2.19× lifetime | −0.049 PDR, 3.51× lifetime |

## Problems and fixes, reported openly

The pre-registered choice (ρ = 0.98) **violated the PDR rule** on the evaluation seeds at σ = 8 dB (−0.020 ± 0.010). We revised it to the runner-up, ρ = 0.99. Because that choice was made after seeing evaluation data, it was confirmed on fresh seeds 200–209.

## Next week

Every result so far comes from a simulator **without a MAC layer**, so transmissions never collide. Move to ns-3, where they do.
