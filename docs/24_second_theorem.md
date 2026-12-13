# Theorem 2: loss floor and partial time diversity (24 Nov 2026; reviewer item 7)

> **Linux rerun (13 Dec 2026).** The numbers below are from the first run, on macOS; that data is now in `ns3_port/results/macos/`. The paper uses the Linux rerun of the same scripts (`ns3_port/results/`). On Linux (π = 0.086 and 0.132): κ = 0.38–0.48; held-out weighted error 0.03–0.08 against 0.08–0.15 (independent retry) and 0.12–0.20 (persistent); within 0.02 for L ≥ 7 with LAQR-CB; under-predicts by up to 0.16 at L ≤ 3 and over-predicts by up to 0.09 at L = 5–7 with LAQR-E; floor after one retry about 0.03 (5 sources) and 0.06 (10 sources). `scripts/check_floor_theorem.py` now prints the per-L residuals.

Check: `scripts/check_floor_theorem.py` (Monte Carlo + ns-3 held-out test). Paper: Sec. L (`docs/paper/overleaf/sections/retry_mechanism.tex`), between parts B and C; one sentence added to contribution 6 in the introduction.

## Why a second theorem

Theorem 1 explains the estimator. The mechanism results of 23 Nov (doc 16) were empirical:
- hop failure floors at π however many candidates are listed;
- one retry breaks the floor;
- yet a retry fails 1.25–1.54× as often as an independent attempt.

Theorem 2 derives all three from one model, and gives a usable stopping rule for list length.

## Model

- Each attempt sees a shared channel state:
  - **blocked** with probability π: every listed candidate misses the copy, e.g. an interference burst;
  - **clear**: candidate c decodes independently with probability p_c.
- The retry is blocked with probability κ, given that the first attempt was (π ≤ κ ≤ 1).
  - κ = π means the retry is an independent draw.
  - κ = 1 means the blocking always persists.

## Statement

With Q = Π_c (1 − p_c):

1. **Floor.** F₁ = π + (1 − π)Q ≥ π for every list. Adding candidate L+1 lowers F₁ by exactly p_{L+1}(F₁ − π).
   - The gain is proportional to the distance above the floor.
   - A target ρ is infeasible by list length alone whenever π ≥ 1 − ρ.
2. **A retry breaks the floor.** F₂ = πκ + 2π(1 − κ)Q + (1 − 2π + πκ)Q², which tends to πκ < π as Q → 0 whenever κ < 1.
3. **Excess correlation.** F₂ − F₁² = π(κ − π)(1 − Q)² ≥ 0. So a retry fails 1 + π(κ − π)(1 − Q)²/F₁² times as often as an independent attempt.

The proof is in the paper and takes three lines: stationarity of the two-state chain, then direct expansion.

## Checks

**Monte Carlo** (200 random configurations, 400,000 hops each, all three parts): worst deviation 3.07 standard errors, **PASS**. The algebraic identity in part 3 holds to 10⁻¹².

**ns-3, held out.**
- π is the mixture fit from doc 16: 0.084 at 5 sources, 0.130 at 10.
- κ is fitted on seeds 101–105 of `ns3_retry_dev.csv`.
- The model predicts P(retry fails | first truly failed) per list length on seeds 106–110.

| Config | Sources | Fitted κ | Error: fitted model | Error: independent retry (κ = π) | Error: persistent (κ = 1) |
|---|---|---|---|---|---|
| LAQR-CB | 5 | 0.43 | **0.075** | 0.156 | 0.129 |
| LAQR-CB | 10 | 0.44 | **0.069** | 0.141 | 0.115 |
| LAQR-E | 5 | 0.43 | **0.050** | 0.113 | 0.179 |
| LAQR-E | 10 | 0.50 | **0.028** | 0.087 | 0.127 |

Errors are weighted mean absolute errors.

## Reading

- **κ is a stable channel property:** 0.43–0.50 across both protocols and both loads. A blocked attempt's interference persists into the retry (1–2 s later) a bit under half the time.
- **The fitted model halves the prediction error of both extremes,** independent and fully persistent.
- **Where it fits:** long lists, which is the floor regime that matters. With LAQR-CB it is within 0.02 for L ≥ 7.
- **Where it does not:**
  - It under-predicts by up to 0.15 at L ≤ 3. Those failures come from weak or drifting links that persist, which the model does not represent; it makes only the shared state persistent. This is the low-load "geometric failure" regime of doc 16.
  - It over-predicts by up to 0.11 at L = 5–7 with LAQR-E, whose lists are re-ranked between attempts.
- **Consequence:** under load, the floor after one retry is about πκ ≈ 0.04 (5 sources) and 0.06 (10 sources), half the no-retry floor. This is the quantitative reason the retransmission carries most of the gain.
- **A usable rule, not yet implemented:** stop adding candidates once p_{L+1}(F₁ − π) falls below the cost of a candidate. This is the "turn the floor into a stopping rule" item from doc 17, point 2. It needs a per-sender estimate of π, which doc 16 shows cannot be learned from the level of p̂, only from the shape of failure against L. Future work: development seeds first.

## Limits, stated in the paper

- A two-state shared channel. Link-level persistence is not modelled, so the model under-predicts at short lists.
- κ and π are fitted offline, not learned online.
