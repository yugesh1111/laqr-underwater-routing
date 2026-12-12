# Distinctive features and functions

What this project contains, what is distinctive about it, and the function or command for each part. Results are stated as measured, including the ones that did not come out in our favour.

## 1. Protocols (what is ours)

| Protocol | What it does | Status |
|---|---|---|
| **QLFR** | Base paper (Zhou, Cao, Xiang, IEEE IoTJ 2021): Q-learning anypath routing with a global candidate-list length | Re-implemented faithfully |
| **LAQR v1** | QLFR + a link-quality reward term + **per-hop candidate lists sized to a reliability target ρ**; link quality from beacon sequence gaps | Ours. +6.9 PDR points and 1.47× lifetime over QLFR in a collision-free fading channel; −23 to −45 PDR points under real MAC collisions |
| **LAQR-CA** | Link quality from **rank-attributed implicit ACKs**: the first overheard forwarder received the packet, better-ranked candidates did not, worse-ranked ones are censored. Zero extra packets | Ours. Closes the collision gap (+22 to +45 points over v1) and matches QLFR |
| **LAQR-CB** | LAQR-CA + **bias correction**: divides out the sender's overhearing rate, measured at zero overhead from the transmission counter in neighbours' beacons | Ours. Estimator bias falls from −0.17…−0.22 to +0.02…+0.10 against ns-3 ground truth |
| **LAQR-E** | LAQR-CA (ρ = 0.95) + routing state in data headers + beacons every 2nd round + learned link survival g(age) + one implicit-ACK retransmission | **Ours, final. Never worse than QLFR or QLFR+R in delivery or energy in 32 comparisons; first-node lifetime 0.80–0.82× QLFR under heavy load (eval and fresh seeds); better on both in 23; 7–32% less energy per delivered packet in all 32. See docs/08e**. **LAQR-E+S** (lifetime-first: skip a beacon after sending data) narrows the heavy-load lifetime gap to 2–9% for up to 4 points of delivery |
| **+R** | One implicit-ACK retransmission when no forward is heard; also given to QLFR for fairness | Ours. LAQR-CA+R beats QLFR+R by +2.2 to +4.0 points |
| DBR | Classic depth-based routing baseline | Re-implemented |

## 2. Honest results summary (ns-3, evaluation seeds 0–9)

| Comparison | Result |
|---|---|
| LAQR-CA vs QLFR (ALOHA and UanMacCw, 100–500 nodes) | Equal delivery and energy (no significant difference) |
| LAQR-CA+R vs QLFR+R (UanMacCw; mobility 1–5 m/s) | +2.2 to +4.0 PDR points, at 4–13% more energy |
| LAQR-CB vs QLFR, light load (2 sources) | **+5.8 PDR points (significant)**, 1.13× energy |
| LAQR-CB vs QLFR, heavy load (5–10 sources) | −2.5 to −4.1 PDR points, 0.94–0.97× energy |
| LAQR-CA vs DBR | +43 to +55 PDR points (DBR uses a third of the energy) |
| Raw estimator vs ground truth (2.6–5 M samples) | −0.17 to −0.22 bias, mostly forwards the sender missed |
| Corrected estimator vs ground truth | +0.02 to +0.10 bias |
| **Loss correlation (new measurement)** | A whole hop fails 0.8× (1 source), 1.2× (2), 2.0× (5) and **2.4× (10 sources)** as often as independent per-candidate losses predict. `run_correlation.sh` produces this from ns-3 ground truth |
| **Trade-off curves (new)** | QLFR at every fixed list length L = 1…8 vs LAQR-CB across ρ: see `ns3_summary_frontier.md` and paper Section V |
| Key insight | Accurate per-neighbour estimates are not enough: under collisions, candidates fail **together**, so any independence-based list rule cannot beat a well-chosen global length. A correlation-aware rule is the next research step |

No protocol dominates QLFR on both delivery and energy in the collision-bound ns-3 setting. The contribution is the estimation method, its validation against ground truth, and the measured trade-offs.

## 3. Simulators and their functions

### ns-3 program: `ns3_port/scratch/laqr-sim/laqr-sim.cc`

| Function / option | Purpose |
|---|---|
| `--protocol=qlfr\|laqr\|dbr` | Choose the routing protocol |
| `--ackMode=0\|3\|4` | Estimator: beacon (LAQR v1), rank-attributed (LAQR-CA), bias-corrected (LAQR-CB) |
| `--rho`, `--retx`, `--mac=aloha\|cw` | Reliability target, retransmission, MAC protocol |
| `--nodes`, `--sources`, `--speed`, `--dataJitter`, `--seed` | Scenario: density, offered load, mobility, traffic pattern, seed |
| `--trace=f.csv` | Event log for the GUI |
| `--anim=f.xml` | NetAnim animation |
| `--realtime=1` | Run in wall-clock time, for the live view |
| `--calib=1` | Two-node range calibration |
| `CheckList()` | Rank attribution of implicit ACKs; ground-truth logging of the estimator |
| `LearnOverhearing()`, `Overhearing()` | LAQR-CB overhearing-rate estimate from beacon counters |
| `PriorityList()`, `Peff()` | Per-hop list sizing to target ρ |
| stderr diagnostics | `estMean` / `estCorr` / `trueMean`: raw, corrected and true reception per run; `hopMiss` / `hopPredRule` / `hopPredTrue`: hop-level failure vs independent prediction |
| `--fixedL=N` | QLFR with a fixed global list length, for trade-off curves |
| `--ackMode=5`, `--lambda`, `--coord` | Development rules: LAQR-CC (correlation-calibrated), LAQR-MU (marginal utility), LAQR-CO (coordinated sets). Off by default; screened in `docs/08c` |
| `scratch/laqr-validate` + `validate_ns3.py` | **Technical validation of ns-3** against first-principles formulas: 40/40 checks (path loss, delay, noise, airtime, energy, link curve, timing budget) |

### Python simulator: `qlfr_repro/`

`uwsim/paper_sim.py` implements the faithful QLFR (Eqs. 5–8, 15–22, 33–40), DBR, EEDBR, DVOR, QELAR, and the LAQR / DQ-EVDR variants. The scripts reproduce the paper's Figs. 6–15, the ablation, harsh channels, tuning, evaluation and fresh-seed confirmation.

## 4. Visualisation

| Tool | What it shows |
|---|---|
| `ns3_port/gui/live.py` | **Live**: ns-3 runs in real time; the browser draws every transmission as a ring expanding at 1,500 m/s |
| `ns3_port/gui/viewer.html` | Replay with play/pause, speed, depth or top view, time scrubber and live counters |
| `docs/demo/laqr_demo.mp4`, `docs/demo/laqr_simulation.mp4` | 3-minute walk-through video and the 85 s replay of QLFR, LAQR-E and LAQR-E + notices (`ns3_port/gui/ns3_simulation.mp4`: the older 68 s replay) |
| `ns3_port/gui/laqr_ca_netanim.xml` | ns-3's official NetAnim animation |
| `docs/vision_board.html` | The project on one page |

## 5. Reproducibility and quality

- **Seeds:** development seeds (tuning) are kept separate from evaluation seeds 0–9, plus fresh confirmation seeds 200–209.
- **Regression test:** `ns3_port/regression_test.sh` re-runs 13 configurations (including four from the final LAQR-E evaluation) and requires exact equality with the committed results.
- **Tests and linting:** 11 Python unit tests; `ruff` lint and format; ns-3's clang-format style; no compiler warnings.
- **Reports:** every summary table is produced by a script, byte-identical to the committed file.
- **Links:** `scripts/check_links.py` verifies every documentation link.

## 6. Literature

| Asset | Status |
|---|---|
| `docs/literature_survey/literature_survey_IF5plus.xlsx` | 50 papers from IF ≥ 5 journals, colour-graded; **50/50 verified against Crossref** (a checker that caught 4/4 planted errors) |
| `docs/literature_survey/scan_verified.md` | 125 of 155 broad-scan papers verified with publisher metadata |
| `docs/paper/overleaf/refs.bib` | 36 references; every DOI entry generated from Crossref |
| `docs/literature_survey/sota_search/` | Reproducible state-of-the-art and patent searches |

## 7. Documents

- `docs/README.md` (index)
- `docs/INSTALL.md` (laptop install)
- `docs/10_runbook.md`
- `docs/09_research_dossier.md` (novelty, journals, patent)
- `docs/reviews/` (week 1–9 posts)
- `docs/paper/` (LaTeX sources)
- reports 01–10

## 8. Paper

`docs/paper/laqr_paper.pdf` (compiled) and `docs/paper/laqr_paper_overleaf.zip` (upload to Overleaf). It has:

- five contributions;
- full results with tables and figures;
- a discussion, limitations and conclusion.

## 9. Still open

- **GitHub:** access was revoked. To use GitHub again:
  1. Push `main` to a new or restored account (see the package README).
  2. Make `main` the default branch.
  3. Delete `claude/nice-lamport-w2ykc7`.
- **Research next steps:**
  - a correlation-aware list rule;
  - a recent learning-based baseline re-implemented under the same MAC;
  - a third MAC protocol.
