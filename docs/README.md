# Documentation: everything to read, check and edit

| I want to… | Open |
|---|---|
| Understand the project in 5 minutes | [`00_vision_board.md`](00_vision_board.md) ([illustrated version](vision_board.html)) |
| Install and run it on my laptop | [`INSTALL.md`](INSTALL.md) |
| Watch how it was installed, built and run | [`demo/`](demo/README.md): **`laqr_demo.mp4`** (3 min: fresh clone, build, regression, runs, replay, results) |
| See every figure | [`images/`](images/README.md): gallery with captions |
| Read or edit the paper | [`paper/`](paper/README.md): Overleaf project, zip, compiled PDF |
| Use the literature survey | [`literature_survey/`](literature_survey/): **`literature_survey_IF5plus.xlsx`** and the verified scan |
| Follow the work week by week; Review 0 deck and report | [`reviews/`](reviews/README.md) |
| Reproduce a result | [`10_runbook.md`](10_runbook.md) |

## Technical reports (in the order the work was done)

| # | Report | One line |
|---|---|---|
| 01 | [Base paper re-implementation](01_base_paper_reimplementation.md) | QLFR rebuilt in Python and compared with the paper's figures |
| 02 | [Brainstorming](02_brainstorming.md) | Historical: the first design ideas |
| 03 | [DQ-EVDR v2 ablation](03_dqevdr_v2_ablation.md) | Adaptive lists carry the gain; Double Q-learning does not |
| 04 | [Harsh-channel ablation](04_harsh_channel_ablation.md) | Double Q's benefit equals estimator smoothing |
| 05 | [LAQR v1](05_final_protocol_LAQR.md) | Final design in the collision-free Python channel |
| 06 | [ns-3 port](06_ns3_port.md) | With a real MAC, beacon estimates fail (−23 to −45 PDR points) |
| 07 | [Audit](07_audit_and_novelty.md) | Every error found and fixed |
| 08 | [LAQR-CA](08_collision_aware_estimator.md) | Rank-attributed estimator closes the gap |
| 08b | [LAQR-CB](08b_bias_corrected_estimator.md) | Bias correction from beacon counters, trade-off curves, loss correlation |
| 08d | [LAQR-E, first version](08d_laqr_e_beating_the_base_paper.md) | Beats QLFR in 7 of 8 scenarios; lost at 5 m/s. Superseded by 08e |
| 08e | [**Final LAQR-E: beating the base paper**](08e_final_laqr_e.md) | Never worse in delivery or energy in 32 comparisons (shorter first-node lifetime under heavy load), held-out and fresh seeds; 7–32% less energy per delivered packet in all |
| 08c | [Model development and ns-3 validation](08c_model_development_and_validation.md) | ns-3 checked against first principles (40/40); three further list rules screened |
| 09 | [Research dossier](09_research_dossier.md) | State of the art, novelty, publication and patent position |
| 10 | [Runbook](10_runbook.md) | Set up, verify, reproduce, demo, extend |
| 33 | [Journal plan](33_journal_plan.md) | The 20 steps toward a journal article and where each stands |
| 34 | [LAQR-E full and where the delay goes](34_full_variant_and_delay.md) | QLFR with the same add-ons delivers as much as LAQR-E full |
| 35 | [LAQR-E v3](35_v3_strict_light_shortlists.md) | Strict retry limit, less delay, light traffic repaired; learned links pay off with short lists only |
| 36 | [**LAQR-E v4, node types and the reframed claim**](36_deployment_and_reframing.md) | Which nodes move, 3 vehicles with their speed, every part tested; learning pays with few buoys and with short lists |
| 37 | [**The base paper's own tests**](37_base_paper_tests.md) | Its Figs. 6-15 with its settings, 990 runs: ours delivers more in 45 of 45 settings, but is slower and uses more energy |

## Folder map

```
docs/
├── README.md                  this page
├── INSTALL.md                 laptop installation (Windows/WSL2, Ubuntu, macOS)
├── 00_vision_board.md, vision_board.html
├── 01_… 10_ reports
├── demo/                      demo video, the real terminal transcripts it shows, and the scripts that build it
├── images/                    every implementation figure + gallery (regenerate: python3 scripts/collect_figures.py)
├── literature_survey/         Excel survey (50 IF ≥ 5 papers, Crossref-verified), 155-entry scan, audits, searches
├── paper/
│   ├── overleaf/              main.tex, sections/, refs.bib, figures/  ← upload to Overleaf or compile locally
│   ├── laqr_paper_overleaf.zip   the same project, zipped for Overleaf
│   ├── laqr_paper.pdf         compiled manuscript
│   ├── journal/               journal version (IEEEtran, 10 pages): main.tex, sections/, make_tables.py, main.pdf
│   ├── make_figures.py, build_bib.py
│   └── 00_paper_outline.md, 02_related_work.md
└── reviews/                   week-by-week progress posts and the seven-review plan
```
