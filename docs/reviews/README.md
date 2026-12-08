# Project reviews: week-by-week progress

These posts present the project in the order the work builds on itself, one presentation unit per week. Each post says what the goal was, what was built and run, what came out (every number links to the file it comes from), what went wrong and how it was fixed, and what comes next.

> **Dates.** The engineering for weeks 1–9 was done between 31 Oct and 8 Nov 2026. The git history records the exact dates, and the posts do not claim otherwise. The weeks are presentation units for the review schedule, not a record of when each piece was done.

| Week | Topic | Main artifact | Review |
|---|---|---|---|
| [1](week01_domain_and_scan.md) | Domain, problem and broad literature scan | `literature_survey/scan_verified.md` | Review 1 |
| [2](week02_focused_survey_and_gap.md) | Focused survey of IF ≥ 5 journals, research gap, choice of base paper | `literature_survey/literature_survey_IF5plus.xlsx` | Review 1 |
| [3](week03_base_paper_reimplementation.md) | Re-implementing the base paper (QLFR) and checking it against its figures | `docs/01_base_paper_reimplementation.md` | Review 2 |
| [4](week04_first_design_and_ablation.md) | First design (DQ-EVDR v2) and ablation; Double Q-learning does not help | `docs/03_dqevdr_v2_ablation.md` | Review 2 |
| [5](week05_harsh_channels_and_laqr.md) | Harsh channels, pre-registered tuning, LAQR v1 | `docs/04_…`, `docs/05_…` | Review 3 |
| [6](week06_ns3_port_and_audit.md) | Moving to ns-3 (real MAC, collisions); audit and bias fix | `docs/06_ns3_port.md`, `docs/07_…` | Review 3 |
| [7](week07_collision_aware_estimator.md) | Diagnosing the collision failure; the collision-aware estimator (LAQR-CA) | `docs/08_collision_aware_estimator.md` | Review 4 |
| [8](week08_baselines_and_robustness.md) | DBR baseline, mobility and load sweeps, estimator ground truth | `ns3_port/results/` | Review 4 |
| [9](week09_visualisation_quality_and_plan.md) | Live ns-3 GUI and video, code quality, research dossier and plan | `ns3_port/gui/`, `docs/09_research_dossier.md` | Review 5 |

## The seven reviews

| Review | When | Covers | Status |
|---|---|---|---|
| 1 | Month 1 | Weeks 1–2: problem, survey, gap, base paper | Done |
| 2 | Month 1–2 | Weeks 3–4: base paper reproduced; first design and ablation | Done |
| 3 | Month 2 | Weeks 5–6: LAQR v1; ns-3 port | Ready |
| 4 | Month 3 | Weeks 7–8: LAQR-CA; baselines and robustness | Ready |
| 5 | Month 4 | Week 9, plus the bias-corrected estimator, a stronger baseline and the Python fading run (`docs/09`, Section 6) | Week 9 ready |
| 6 | Month 5 | Paper writing and submission; patent decision | Plan in `docs/09` |
| 7 | Month 6 | Final report, live demo, reproducibility package | Plan in `docs/09` |

## Running everything

See the root [`README.md`](../../README.md), section *Reproduce*, and [`docs/10_runbook.md`](../10_runbook.md).

## Review 0 (current)

Everything for the zeroth review is in [`review0/`](review0/):

| File | What it is |
|---|---|
| `Review0_LAQR-E.pptx` | The deck: 15 slides in the VIT SENSE template's order (the Introduction runs to five top-paper slides with the papers' own figures, then a gaps-and-novelty slide), speaker notes on each (`python3 build_review0_deck.py`) |
| `Review0_speaking_points.pdf` | The speaker notes as a PDF, plus likely questions (written by the same script) |
| `Review0_speech.pdf` | The same notes as a script to read aloud, with each slide's start time (same script) |
| `survey_figures/` | Figures cropped from the five papers' PDFs, used on the survey slides |
| `Review0_Literature_Survey_Report.pdf` | The report (`python3 build_review0_report.py`) |
| `report/` | The report's LaTeX project: `main.tex` and `figures/` |
| `Review0_Report_overleaf.zip` | The same project zipped. Overleaf: New Project, Upload Project, this zip; compiler pdfLaTeX |
