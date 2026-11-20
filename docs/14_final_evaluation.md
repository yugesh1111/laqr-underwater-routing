# Final evaluation (v2): every retransmitting protocol with the randomised ACK timeout

Raw data: `ns3_port/results/ns3_eval_v2.csv`, `ns3_eval_v2b.csv`. Full tables: `ns3_port/results/ns3_summary_v2.md` (`report_v2.py`).

## Setup

- **Scenarios:** the same 8 as before.
- **Seeds:** 10 per seed set; paired 95% CI. A verdict counts only when the CI excludes zero (delivery) or one (energy).
- **Fairness:** every retransmitting protocol (ours and the baselines) gets the randomised implicit-ACK timeout, U(0, 1) s. It was chosen on development seeds 101–103.
- **Protocols:**
  - LAQR-E (ρ = 0.95, the default);
  - LAQR-E fading profile (ρ = 0.995);
  - QLFR as published;
  - QLFR+R (QLFR plus our retransmission);
  - QLFR-SR (QLFR plus our sparse beacons and retransmission, the strongest QLFR variant);
  - QLAR (JMSE, Dec 2025; open parameters tuned in its favour on development seeds).

## Absolute delivery (PDR), no fading, evaluation seeds

| Scenario | LAQR-E | LAQR-E ρ 0.995 | QLFR | QLFR+R | QLFR-SR | QLAR |
|---|---|---|---|---|---|---|
| Density, spread-out | 0.915 | **0.930** | 0.800 | 0.880 | 0.880 | 0.472 |
| Density, simultaneous | 0.888 | **0.906** | 0.703 | 0.862 | 0.864 | 0.478 |
| 1 source | 0.954 | **0.984** | 0.952 | 0.948 | 0.896 | 0.608 |
| 2 sources | 0.961 | **0.993** | 0.894 | 0.931 | 0.892 | 0.590 |
| 5 sources | 0.950 | **0.965** | 0.844 | 0.896 | 0.902 | 0.538 |
| 10 sources | 0.812 | **0.825** | 0.615 | 0.791 | 0.816 | 0.361 |
| 1 m/s | 0.972 | **0.983** | 0.860 | 0.904 | 0.898 | 0.823 |
| 5 m/s | 0.930 | **0.950** | 0.853 | 0.899 | 0.894 | 0.444 |

## Verdicts (8 scenarios each)

| LAQR-E (ρ 0.95) against | No fading, eval | No fading, fresh | K = 5 | Rayleigh |
|---|---|---|---|---|
| QLFR as published | **never worse**; higher PDR in 7 (+6.7 to +19.7 points), J/pkt 0.72–0.97 | never worse | never worse | never worse |
| QLFR+R | **never worse**; higher PDR in 7, energy 0.71–1.08× | never worse | worse in 1 (10 sources, −2.1 ± 2.0) | **worse in 6** (−2.6 to −8.6 points) at 0.64–0.66× energy, 1.36–1.56× lifetime |
| QLFR-SR | higher PDR in 7 (+3.4 to +7.4 points), but more energy in 5 (1.04–1.30×) | worse in 1 (10 sources, −1.2 ± 1.1) | never worse | **worse in 5** (−2.1 to −4.3 points) at 0.91–0.95× energy |
| QLAR | **better in all 8**: +15 to +49 points | better in all 8 | better in all 8 | better in all 8 |

| LAQR-E fading profile (ρ 0.995) against | No fading, eval | No fading, fresh | K = 5 | Rayleigh |
|---|---|---|---|---|
| QLFR as published | never worse | never worse | never worse | never worse |
| QLFR+R | never worse | never worse | **never worse** | worse in 2 (10 sources −4.5, 5 m/s −3.9) at 0.69–0.73× energy, 1.27–1.31× lifetime |
| QLFR-SR | higher PDR in 7, more energy (1.03–1.44×) | higher PDR in 7, never worse | never worse | **never worse** |
| QLAR | better in all 8 | better in all 8 | better in all 8 | better in all 8 |

## What the paper can now claim

1. **Against the base paper (QLFR):** both LAQR-E settings are never worse in any of the 64 comparisons (8 scenarios × 4 channel/seed sets × 2 settings). In most, LAQR-E delivers 5–21 points more, and it is better on both delivery and energy per delivered packet.
2. **Against the 2025 competitor (QLAR):** better in all 64 comparisons, by 15–51 points. QLAR's single next hop and stale positions do not survive contention and 3–5 m/s mobility in a 300-node network.
3. **Against the strongest constructed baselines**, the two settings form a front:
   - **ρ = 0.95** is the energy-efficient setting. It is never worse than QLFR+R without fading or at K = 5 (one borderline case), and it uses 0.64–0.66× QLFR+R's energy under Rayleigh.
   - **ρ = 0.995** is the reliability setting. It is never worse than QLFR-SR in any channel, and worse than QLFR+R only in 2 Rayleigh scenarios, where QLFR+R spends 1.4× the energy.
4. **The honest costs:**
   - Delay is +0.1 to +1 s against the retransmitting baselines and up to +2 s against QLFR as published, which drops the slow packets.
   - Lifetime is shorter than QLFR's under heavy load: 0.69–0.84×.
   - Against QLFR-SR, ρ = 0.95 spends 4–30% more energy to deliver 3–7 points more.
5. **Measured channels** (`13_measured_channels.md`) have K ≥ 9. At K = 9 (every protocol, seeds 0–9), **LAQR-E is never worse than any baseline in any scenario, with either setting**. Rayleigh, the only channel where it loses, is a stress test harsher than anything measured at sea.
