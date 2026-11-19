# LAQR-E under fading and collisions (ns-3)

## Setup

- **Channel:** per-packet, per-receiver Rician block fading (factor K) on top of Thorp path loss, ambient noise and ALOHA collisions. Validated against Monte-Carlo link probabilities: `validate_ns3.py`, 54/54 checks.
- **Scenarios:** the same 8 as the main evaluation.
- **Seed sets:**
  - K = 5 (moderate, line-of-sight-dominated): evaluation seeds 0–9 and fresh seeds 200–209;
  - Rayleigh (K = 0, the harshest case): evaluation seeds 0–9.
- **Variants:**
  - LAQR-E with ρ = 0.95, frozen without fading;
  - LAQR-E with ρ = 0.99, chosen for fading on development seeds 101–103 only.
- **Baselines:**
  - QLFR as published;
  - QLFR+R (the same retransmission);
  - QLFR-SR (the same sparse beacons and retransmission; the strongest).
- **Runs:** 2,400. Raw data: `ns3_port/results/ns3_eval_fading.csv`. Full tables: `ns3_port/results/ns3_summary_fading.md`.

These runs predate the randomised implicit-ACK timeout. The re-evaluation with it (`run_eval_v2.sh`) repeats K = 5 for every retransmitting protocol.

## Results: 8 scenarios, paired 95% CI

| Against | K = 5, eval seeds | K = 5, fresh seeds | Rayleigh |
|---|---|---|---|
| QLFR as published | **Better in all 16** (both ρ): higher delivery, less energy per delivered packet | **Better in all 16** | **Better or same-delivery-less-energy in all 16** |
| QLFR+R | ρ 0.99: better on both in 6, same delivery with less energy in 2 | ρ 0.99: better in 6, same in 1, **worse in 1** | **Worse in 5 of 8** (ρ 0.99), by 2.4–6.7 points, at 0.64–0.67× its energy and 1.4–1.5× its lifetime |
| QLFR-SR (strongest) | ρ 0.99: higher delivery in 6 (+1 to +2 points; energy within ±2%), no significant difference in 2 | ρ 0.99: never worse | ρ 0.99: worse in 3 (−0.8 to −1.3 points), same in 4, better in 1 |

## What this means

1. **Fading does not remove LAQR-E's advantage over the base paper.** Even under Rayleigh fading, every comparison with QLFR as published is a win.
2. **Under moderate fading (K = 5), ρ = 0.99 is never worse than any baseline on fresh seeds except one scenario against QLFR+R**, and it usually delivers more.
3. **Under Rayleigh fading, per-hop lists lose their delivery edge.** QLFR+R delivers up to 6.7 points more, but spends 1.5× the energy, because it beacons every round. Against QLFR-SR, which has the same beacon budget, the difference is within ±1.3 points.

   Why: with independent per-packet fades, a link's reliability in one transmission says little about the next. A list sized to a reliability target from *learned* per-link probabilities is then no better than a fixed-length list, and the extra beacons are what buy the delivery.
4. **Open improvement:** a fade-aware list rule, for example adding candidates when the learned link estimates are noisy (high variance between consecutive samples). Development seeds first.

## Follow-up on development seeds (random retry delay on for every protocol)

**A stricter reliability target:** `ns3_fade_dev.csv`, `ns3_rho_dev.csv`.

- **Rayleigh, 5 sources:** ρ = 0.995 lifts LAQR-E from 0.853 to 0.899.
  - That equals QLFR+R (0.899), at 0.71× its energy.
  - It is +2.8 points over QLFR-SR (0.871), at about the same energy.
- **Rayleigh, 10 sources:** the best setting reaches 0.785, against 0.807 for QLFR+R (at 1.44× energy) and 0.748 for QLFR-SR.
- **K = 5:** ρ = 0.995 is the best of all variants: 0.951 at 5 sources, 0.835 at 10.
- **Without fading:** ρ = 0.995 adds only +0.4 to +1.7 points over ρ = 0.95, at 4–11% more energy and a 5–13% shorter lifetime.

**Self-tuning ρ (negative result).** Each node steered log10(1−ρ) toward a target rate of failed hops, using its own implicit ACKs.
- The nodes settled at almost the same ρ with and without fading (0.967 against 0.968). Failed hops are dominated by collisions and missed overhearing in every channel, so this signal cannot detect fading.
- Under Rayleigh it delivered 0.82–0.84, against 0.899 with a fixed ρ = 0.995. It is not adopted.

**Decision.** ρ is a deployment setting with measured guidance:
- ρ = 0.95 (default) for benign channels, best for energy and lifetime;
- ρ = 0.995 ("fading profile") for channels with deep fades.

Both are evaluated on held-out and fresh seeds by `run_eval_v2.sh` and `run_eval_v2b.sh`.
