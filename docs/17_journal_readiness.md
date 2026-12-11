# Is the work solid enough for a journal? (23 Nov 2026)

Written after re-checking everything on a second machine (macOS), before touching the paper further.

## 1. What was re-verified today, and how

| Item | How it was checked | Result |
|---|---|---|
| Everything listed in the previous session's summary is in the repository | File-by-file inventory against `origin/main` (98 commits) | All present |
| Main results reproduce on another machine | macOS re-run of LAQR-E, QLFR+R and QLFR-SR on evaluation, fresh and K = 5 seeds (`ns3_port/report_platform.py`) | Mean delivery differs by 0.40 points (max 2.1); 41/48 delivery and 40/48 energy verdicts identical; **no new losses**; every difference is a borderline same ↔ higher |
| Simulator physics | `validate_ns3.py` on the macOS build | 54/54 |
| Theorem 1 | Monte Carlo, 200 random configurations | PASS (max 3.44 SE) |
| Base-paper reproduction code | `pytest` in `qlfr_repro/` | 11/11 |
| Literature | 84 links opened; 50 survey rows re-verified against Crossref | 75/75 DOIs live; 50/50 rows match; 1 broken free-PDF link replaced (`docs/literature_survey/link_check_2026-11-23.md`) |
| Bit-for-bit regression on macOS | `regression_test.sh` | Fails by design: libc++ and libstdc++ draw different random numbers from the same seed, and sort ties differ. Statistical reproduction (row 2) is what a journal requires; the paper names the platform. |

## 2. What is solid

1. **Method and evidence chain.** The failure of beacon estimates, the rank-attributed estimator, its theorem, ground truth on 7.3 M samples, and the closed gap all hold up and reproduce.
2. **Evaluation discipline.** Settings are fixed on development seeds, then evaluated on held-out and fresh seeds, paired by seed, with Holm correction. Baselines are strengthened (QLFR+R, QLFR-SR); the 2025 competitor is tuned in its favour; channels are calibrated on measured sea-trial data. This is stronger than most papers in this area.
3. **Honesty.** Costs and negative results are reported (delay, first-node lifetime, rules that failed, the artefact that was caught).
4. **The 23 Nov mechanism results.** The common-mode floor, the partial independence of a retry and spurious-retry suppression explain where the gain comes from. They are a contribution in their own right, measured with ground truth and confirmed on frozen seeds.

## 3. What a reviewer can still attack (ranked)

| # | Weak point | Severity | What closes it |
|---|---|---|---|
| 1 | **LQ-T2OR and LQARP (2026) not implemented.** Our novelty claim against them rests on their abstracts. | High for IEEE IoTJ / TGCN; medium for Computer Networks | Get the two PDFs (college IEEE login), confirm how they measure link quality, implement both in ns-3 |
| 2 | **Per-hop sizing never beats the best fixed list length**; against QLFR-SR, LAQR-E buys 3–7 points of delivery with more energy in about half the scenarios | Medium | Frame the paper around the estimator, the measured floor and the retry mechanism (done in Sec. L); or turn the floor into a rule that stops adding candidates (next experiment, development seeds first) |
| 3 | ~~Fading is independent per packet, while the measured channels stay correlated for 1–5 s~~ **Closed 10 Dec 2026** | ~~Medium~~ | Done: seven sea channels replayed in time and K = 9 fades lasting 1 s and 5 s, held out; the ranking holds ([doc 32](32_measured_channel_replay.md)) |
| 4 | Simulation only | Low (standard in this field) | Stated; measured channels used for calibration |
| 5 | 63-byte packets; first-node lifetime under heavy load | Low | Stated; suppression already helps lifetime by up to 1.14× |

### Update, same day: ablation (`docs/19_ablation_and_metrics.md`)

Point 2 is now partly answered. At the measured fading level (K = 9):
- removing the estimator costs LAQR-E 47 points;
- with everything else equal, per-hop lists beat QLFR's global list by 2.9 points (significant in 5 of 8 scenarios) at equal energy.

The overhead table (`docs/18_overhead_and_complexity.md`) shows the estimator adds no packets or bytes. Half-node lifetime is 1.07× QLFR's, and 1.20× with retry suppression.

## 4. Verdict

- **Computer Networks, Ad Hoc Networks, IEEE Sensors Journal:** the work is solid enough now. Points 2–5 are handled by framing and stated limitations.
- **IEEE IoTJ / TGCN:** not yet. Point 1 is required, and point 2 would make it much stronger.
- **Do not** rewrite the paper's storyline before point 1 is settled. Their full text decides how the novelty paragraph must be worded.

### Update, same day: realistic modem energy and payload (`docs/21_energy_realism.md`)

Point 5 is answered. With EvoLogics S2CM-HS power figures and a 64-byte payload, the ranking holds, and LAQR-E beats QLFR by 11–19 points at 0.76–0.88× energy in every profile. With longer packets, though, plain LAQR-E's lead over QLFR-SR shrinks to under 1 point; LAQR-E with retry suppression keeps +3.2–3.8 at 0.85–0.96× energy. Suppression should therefore be part of the proposed protocol.

### Update, 24 Nov: mobility, density, holes and heavy failures (`docs/22_ocean_current_mobility.md`, `docs/23_sparse_holes_failures.md`)

- The ranking does not depend on the mobility model. Under the meandering-current model, LAQR-E beats QLFR-SR by 5–6 points at 300 nodes, as it does under the random walk and Gauss-Markov. QLAR still trails by 21–49 points.
- **New limitation, stated openly:** the per-hop list gain over QLFR-SR needs about 150 nodes or more in the 500 m cube. At 60–100 nodes, LAQR-E ties QLFR-SR, and suppression saves 4–8% energy at equal delivery.
- After heavy failures (30–50% of sensors, or 3 of 5 sinks), LAQR-E is as resilient as QLFR-SR and far ahead of QLFR and QLAR.
- A 200 m hole costs every protocol about the same; none has void recovery.

### Update, 24 Nov: second theorem (`docs/24_second_theorem.md`)

Theorem 2 derives the loss floor, the retry's ability to break it, and the retry's excess failure from one two-state model with persistence κ. It passes Monte Carlo (3.1 SE). In ns-3, κ = 0.43–0.50 across protocols and loads, and on held-out seeds the model predicts retry failure with half the error of an independent or a fully persistent retry. It under-predicts at short lists (link-level persistence is not modelled); that is stated in the paper.

### Update, 24 Nov: submission package (`docs/submission/`)

The paper now contains the reviewer-item results (Sec. VI-M: ablation, overhead, warm-up, failures, real modem power, mobility, density and holes) and updated limitations; it is 18 pages. Cover letter, highlights, declarations and a table-by-table reproduction map are drafted. **Six author decisions block submission** (`docs/submission/README.md`): the code link in the paper does not resolve and the repository is private; the author list; the generative-AI declaration; the patent clock; LQ-T2OR/LQARP for IEEE venues; suggested reviewers.

### Update, 10 Dec: fades that last (`docs/32_measured_channel_replay.md`)

Point 3 is closed. Each link now replays the gain recorded at sea at seven sites (1,050 runs), and K = 9 fades can last 1 s or 5 s (300 runs). Held-out seeds, frozen configurations:
- our protocols deliver more in 82 of 84 replay cells (79 after Holm) and less in none;
- LAQR-E + notice beats QLFR + 1 retry at every site and load, +4.1 to +11.0 points at 0.56–0.72× energy;
- lasting fades change delivery by at most 2 points; what a retry buys QLFR shrinks slightly (+17.0 against +19.0 points at 10 sources, intervals overlap).

