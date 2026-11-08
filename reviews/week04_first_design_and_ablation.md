# Week 4: First design (DQ-EVDR v2) and ablation

## Goal

Turn the gap into a concrete design and measure what each part contributes, so that later claims rest on evidence.

## What we did

We brainstormed in [`docs/02_brainstorming.md`](../docs/02_brainstorming.md) and built **DQ-EVDR v2**: QLFR plus four separately switchable components (`V2_VARIANTS` in `paper_sim.py`).

| Code | Component | Mechanism |
|---|---|---|
| LQ | Learned link quality | Packets carry the sender's sequence number; receivers count gaps to estimate p̂ (ETX-style). The reward adds −w_lq(1 − p̂) |
| DQ | Double Q-learning | Two Q-tables, to reduce the max-operator's overestimation bias |
| AL | Adaptive list length | Each hop uses the smallest L with 1 − Π(1 − p̂) ≥ ρ, replacing QLFR's global L |
| Trap | Void penalty | A learned penalty for neighbours that lead to dead ends |

The ablation covered 9 densities × 10 seeds × 7 variants, which is **630 runs**. Parameters were tuned on separate seeds 100–102 and never on the evaluation seeds 0–9.

## Results ([`docs/03_dqevdr_v2_ablation.md`](../docs/03_dqevdr_v2_ablation.md))

| Variant | PDR | Lifetime (s) | Tx/packet | vs QLFR (P_th = 0.90) |
|---|---|---|---|---|
| QLFR (P_th = 0.90) | 0.900 | 13,865 | 25.0 | — |
| + LQ | 0.898 | 13,494 | 25.7 | neutral |
| + LQ + AL | 0.951 | **22,744** | **14.8** | **+0.051 PDR, 1.68× lifetime** |
| + LQ + DQ + AL | 0.963 | 18,736 | 17.2 | +0.063 PDR, 1.39× lifetime |

**Findings:**
1. **The adaptive list (AL) carries the gain:** +5 PDR points, 1.7× lifetime and 39% fewer transmissions.
2. **Double Q-learning does not do what we hypothesised.** It adds delay, cuts lifetime by 18%, and *raises* the measured value bias. That bias was measured with an "oracle twin", a copy of the learner fed the true link probabilities.

## Problems and fixes (all four were found and fixed during this week)

1. Link estimates from implicit ACKs were biased low (0.63 learned vs 0.86 true). Replaced with sequence-number gaps (0.94 vs 0.93).
2. Mobility counted out-of-range time as losses. Fixed by resetting a link's history when it leaves range.
3. A `searchsorted` bug forced every list to the cap. Fixed and covered by a unit test.
4. The bias diagnostic was confounded by the initial Q-values. Replaced by the oracle twin.

## Next week

Test whether Double Q helps where rewards really are noisy (harsh channels), then finalise the protocol.
