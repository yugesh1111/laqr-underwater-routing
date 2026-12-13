# Reproducing every table in the paper

**Build:**
- ns-3.44 with the UAN module and `ns3_port/scratch/laqr-sim/laqr-sim.cc`; see `docs/INSTALL.md` and `ns3_port/build_ns3.sh`.
- On macOS with Python ≥ 3.13, `./ns3` fails. Build with plain CMake + Ninja (`docs/16_conditional_estimator_test.md`, "Mac build").

**Run pattern:**
- Every run script is `./run_X.sh <ns3_dir> <jobs>`. It writes a CSV to `ns3_port/results/`.
- Every report is `python3 report_X.py` (standard library or pandas). It writes `results/ns3_summary_X.md`.
- **Exact reproduction:** `ns3_port/regression_test.sh` reproduces 13 reference configurations bit for bit on Linux (libstdc++). On macOS (libc++) the same seeds draw different random numbers, so results agree statistically, not exactly (`results/ns3_platform_check.md`).

| Paper table | What it shows | Run script | Raw data (`ns3_port/results/`) | Report → summary |
|---|---|---|---|---|
| `tab:params` | Simulation parameters | — (constants in `laqr-sim.cc` and `run_eval.sh`) | — | — |
| `tab:related` | Comparison with the closest protocols | — (from the full texts; notes in `docs/literature_survey/paper_notes/P01–P15.json`, `docs/baselines/lqarp_lqt2or_notes.md`) | — | — |
| `tab:main` | ns-3 baselines and LAQR-CA/CB, 100–500 nodes | `run_eval.sh` (tags `ca`, `cb`, `cw`, ...), `run_cb_eval.sh` | `ns3_eval*.csv` | `report.py`, `report_ca.py`, `report_cb.py` → `ns3_summary.md`, `_ca`, `_cb` |
| `tab:corr` | Hop failure vs independent prediction | `run_correlation.sh` | `ns3_correlation.csv` | `report_frontier.py` → `ns3_summary_frontier.md` |
| `tab:frontier` | Against QLFR's fixed-length curve | `run_frontier.sh`, `run_load_sweep.sh` | `ns3_frontier.csv`, `ns3_load_sweep.csv` | `report_frontier.py` → `ns3_summary_frontier.md` |
| `tab:laqre`, `tab:laqres` | LAQR-E / LAQR-E+S against QLFR and QLFR+R | `run_eval_er.sh`, `run_eval_er_cw.sh`, `run_stress_er.sh`, `run_eval_es.sh` | `ns3_eval_er*.csv`, `ns3_stress_er.csv`, `ns3_eval_es.csv` | `report_er.py`, `report_es.py` → `ns3_summary_er.md`, `_es` |
| `tab:final` | Final evaluation: QLAR, QLFR-SR, fading, measured channels | `run_eval_er.sh`, `run_eval_h2r.sh`, `run_eval_fading.sh`, `run_eval_measured.sh` | `ns3_eval_er.csv`, `ns3_eval_h2r.csv`, `ns3_eval_fading.csv`, `ns3_eval_measured.csv` | `report_er.py`, `report_fading.py` → `ns3_summary_er.md`, `_fading` |
| `tab:floor` | Common-mode floor by list length | `run_mixture.sh` | `ns3_mixture_dev.csv` | `report_mixture.py` |
| Sec. VI-L A (conditional rates) | Rank-attributed records against conditional and marginal ground truth | `run_conditional.sh` | `ns3_conditional_dev.csv` | `report_conditional.py` |
| `tab:retry` | Retry after a truly failed first attempt | `run_retry.sh` | `ns3_retry_dev.csv` | `report_retry.py` |
| `tab:supp` | Frozen evaluation of retry suppression | `run_suppress_dev.sh` (development), `run_eval_suppress.sh` | `ns3_suppress_dev.csv`, `ns3_eval_suppress.csv` | `report_suppress.py`, `report_eval_suppress.py` → `ns3_summary_suppress.md` |
| `tab:ablation` (+ Sec. VI-M B) | Ablation, delay percentiles, half-node lifetime, Jain fairness | `run_ablation_final.sh` | `ns3_ablation_final.csv` | `report_ablation.py` → `ns3_summary_ablation.md`; overhead: `docs/18_overhead_and_complexity.md` |
| Sec. VI-M C | Warm-up and heavy failures | `run_learning.sh`, `run_sparse.sh` (`s_*` rows) | `ns3_learning.csv`, `ns3_sparse.csv` | `report_learning.py`, `report_mobility_sparse.py` → `ns3_summary_learning.md`, `_sparse` |
| `tab:energy` | Real modem power and payload | `run_energy_realism.sh` (+ ablation rows as reference) | `ns3_energy_realism.csv` | `report_energy_realism.py` → `ns3_summary_energy_realism.md` |
| `tab:stress` (+ Sec. VI-M E) | Mobility models; density and holes | `run_mobility.sh`, `run_sparse.sh` (`d*` rows) | `ns3_mobility.csv`, `ns3_sparse.csv` | `report_mobility_sparse.py` → `ns3_summary_mobility.md`, `_sparse` |
| Theorem 1 check | Monte Carlo of the estimator's mean | — | — | `scripts/check_estimator_theorem.py` |
| Theorem 2 check | Monte Carlo + held-out ns-3 test | — | `ns3_retry_dev.csv` | `scripts/check_floor_theorem.py` |
| Validation (54 checks) | ns-3 physics against first principles | — | `ns3_validation_raw.csv` | `validate_ns3.py` → `ns3_validation.md` |
| 20-seed headline (journal `tab:main`) | LAQR-E+N against every baseline, seeds 0–19, Holm over 16 cases | `run_eval_st.sh` (`SET=ext`, `SET=ext2026`; seeds 0–9 are the stored runs) | `ns3_eval_ext.csv`, `ns3_eval_ext2026.csv` + stored seed 0–9 files | `report_headline20.py` → `ns3_summary_headline20.md`; `docs/paper/journal/make_tables.py` → `sections/tab_main.tex` |
| Equal energy, 20 seeds (`fig:noticefront`) | LAQR-E+N against the hull of 24 QLFR configurations, seeds 0–19 | `run_notice_frontier_eval.sh` (`OUT=results/ns3_notice_frontier_ext.csv SEEDS="10 19" QLFR_NOTICE=0`) | `ns3_notice_frontier_eval.csv`, `ns3_notice_frontier_ext.csv`, `ns3_eval_ext.csv` | `report_notice_frontier.py eval20` → `ns3_notice_frontier_eval20.md`; `make_figures.py notice_frontier` |
| Carrier sensing (journal step 8, `sec:cw`) | Seven protocols under `UanMacCw`, seeds 0–9, Holm over 16 cases | `run_eval_st.sh` (`SET=cw`; current `laqr-sim.cc`, which keeps a buffered notice at +12 dB) | `ns3_eval_notice_cw.csv` | `report_cw.py` → `ns3_summary_cw.md` |
| Larger networks (journal step 11, `sec:scale`) | 1,000 nodes / 11 sinks; 300 nodes with 1, 3, 10 sinks; seeds 0–9 | `run_eval_scale.sh` (current `laqr-sim.cc`, which has `--area`) | `ns3_eval_scale.csv` + stored 5-sink load rows | `report_scale.py` → `ns3_summary_scale.md` |
| Second simulator (journal step 10) | Key comparison in an independent simulator | `second_sim/run.sh` | `second_sim/results/sim2_eval.csv` | `second_sim/report.py` → `second_sim/results/sim2_summary_eval.md` |

**Seeds:**
- Development: 101–110 (all settings chosen here).
- Evaluation: 0–9; extended to 0–19 for the headline comparisons. Fresh: 200–209.
- Learning curves and heavy failures: 0–19.

**Platforms:** every section was run on Linux (GCC, libstdc++). Sections VI-L and VI-M were first run on macOS (Clang, libc++); those runs are kept in `results/macos/`. To report them, pass the macOS CSV to the reports that take a file name (`report_eval_suppress.py`, `report_suppress.py`, `report_mixture.py`, `report_retry.py`, `report_conditional.py`), and set `LAQR_RESULTS=<repo>/ns3_port/results/macos` for the others (`report_ablation.py`, `report_energy_realism.py`, `report_mobility_sparse.py`, `report_learning.py`, `scripts/check_floor_theorem.py`). On Linux, the 1,440 runs without suppression in `ns3_eval_suppress.csv` are bit-identical to the matching rows of `ns3_eval_v2.csv`.

The rows for `tab:main` to `tab:final` were compiled from docs 08b–14 and the report scripts' headers. Run them once on a clean machine before the artefact is published.
