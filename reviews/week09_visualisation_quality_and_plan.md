# Week 9: Live ns-3 visualisation, code quality, and the plan for the paper

## Goal

Make the simulation visible for the reviews, make the code base clean and provably reproducible, and fix the plan for the remaining months.

## 1. Seeing ns-3

ns-3 has no GUI of its own. We built four ways to watch it ([`ns3_port/gui/README.md`](../ns3_port/gui/README.md)):

| Mode | How | What it shows |
|---|---|---|
| **Live** | `python3 ns3_port/gui/live.py --ns3 ~/ns-3` | ns-3 runs QLFR, LAQR v1 and LAQR-CA in its real-time scheduler (`RealtimeSimulatorImpl`, one simulated second per real second). The browser draws each transmission at the moment ns-3 simulates it. |
| **Video** | `ns3_port/gui/ns3_simulation.mp4` (68 s) | The same three protocols, with the data phase in slow motion |
| **Replay** | `ns3_port/gui/viewer.html` | Interactive: play, speed, depth or top view, time scrubber, live counters |
| **NetAnim** | `ns3_port/gui/laqr_ca_netanim.xml` | ns-3's official animator, recorded through `AnimationInterface` |

Checked:
- The live view was tested end to end: transmissions climbed from 78 to 194 while simulated time ran from 4.7 s to 11.2 s.
- Writing the trace does not change any simulation result.

## 2. Code quality and reproducibility

**ns-3 simulator (`laqr-sim.cc`):**
- Removed an unadopted experiment (`ackMode` 1/2) and ad-hoc debug counters.
- Fixed a latent wait-time underflow for empty lists.
- Rewrote the file header to match what the code does.
- Formatted with ns-3's clang-format style.
- Compiles with no warnings.

**Regression test (`ns3_port/regression_test.sh`):** 9 configurations, covering every protocol, both MACs and both traffic patterns, must reproduce the committed CSV rows exactly. **9/9 pass.**

**Python:**
- `ruff check`: all checks pass (pyflakes, pycodestyle, bugbear). `ruff format` applied to everything.
- Dead code removed. The two experiment scripts now separate running from summarising.

**A reproducibility gap was found and fixed.** Two summary tables had been produced by throwaway code and appended by hand. Re-running the report scripts would have silently deleted them, and also the fresh-seed confirmation. The report scripts now regenerate every section, and the outputs are byte-identical to the committed files.

**Python results unchanged:**
- 11/11 tests pass.
- Re-run simulations, including the code path where dead code was removed, match the committed CSVs exactly.

## 3. Literature survey, triple-checked

- **Excel sheet:** 50/50 rows match Crossref. A negative control with 4 planted errors: 4/4 caught.
- **Broad scan:** 125/155 entries verified with corrected metadata, 1 wrong link removed, 29 marked "do not cite".

## 4. Vision and plan

- [`docs/vision_board.html`](../docs/vision_board.html): the project on one page.
- [`docs/09_research_dossier.md`](../docs/09_research_dossier.md): state of the art, honest novelty, publication and patent position.
- [`docs/10_runbook.md`](../docs/10_runbook.md): set up, verify, reproduce, demo, extend.
- [`paper/00_paper_outline.md`](../paper/00_paper_outline.md): the paper, section by section, with the source of every number.

## Next (Review 5, month 4)

The research-depth items that separate a strong journal paper from a combination of known features (`docs/09`, Section 6.1):
1. A formal model of the rank-censored estimator, with its bias derived and checked against the ns-3 ground truth from week 8.
2. Re-implementing at least one strong 2024–2026 RL opportunistic router from its paper as an additional baseline.
3. LAQR-CA in the Python fading channel, to show one mechanism working in both regimes.
