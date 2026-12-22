# Runbook: set up, verify, reproduce, demo and extend

This document lets anyone, on a fresh machine, rebuild the whole project, check that it still produces the committed results, run the demos and extend the work. Every command here was run before this document was written.

## 1. Requirements (simulation only, no hardware)

| Item | Version used | Needed for |
|---|---|---|
| Ubuntu 22.04/24.04, or Windows with WSL2 Ubuntu | 24.04 | everything |
| g++, cmake, ninja-build, git | g++ 13.3, cmake 3.28, ninja 1.11 | building ns-3 |
| Python 3 + `requirements.txt` | Python 3.13 | Python simulator, reports, survey tools |
| A web browser | any | live GUI, replay, vision board |
| Node.js + Playwright, ffmpeg *(optional)* | Node 22, ffmpeg 6.1 | re-rendering the video |
| NetAnim *(optional)* | Qt 6 | ns-3's own animator; `bash ns3_port/gui/setup_netanim.sh` builds it, `bash ns3_port/run_netanim.sh paper` opens QLFR and v4 in the base paper's test |

```bash
sudo apt update && sudo apt install -y g++ cmake ninja-build git python3 python3-pip
pip install -r requirements.txt
```

## 2. Build ns-3 and the simulator (about 10–15 min, once)

```bash
bash ns3_port/build_ns3.sh ~/ns-3
```

This clones ns-3.44 into `~/ns-3`, enables the modules we use (core, network, mobility, energy, uan, propagation, netanim), links `ns3_port/scratch/laqr-sim` into ns-3's `scratch/` folder and builds it. The program is then at `~/ns-3/build/scratch/laqr-sim/ns3.44-laqr-sim`.

## 3. Verify that everything still matches the committed results (about 5 min)

```bash
python3 -m pytest -q qlfr_repro/tests            # 11 tests
ns3_port/regression_test.sh ~/ns-3               # 13 ns-3 configurations must match the result CSVs exactly
python3 ns3_port/validate_ns3.py --ns3 ~/ns-3           # ns-3 models vs first-principles formulas: 40/40 checks must pass
ruff check . && ruff format --check .            # code style
python3 scripts/verify_survey.py                 # 50/50 survey rows against Crossref (needs internet)
```

Expected output:
- `11 passed`
- `passed 9, failed 0`
- `All checks passed!`
- `Rows needing attention: 0`

If the regression test fails after you change the simulator, your change altered results. Either it was meant to (re-run the evaluations and say so in the docs) or it is a bug.

## 4. Reproduce the results

| Result | Command | Time on 4 cores | Output |
|---|---|---|---|
| Base-paper reproduction (doc 01) | `cd qlfr_repro && python3 paper_experiments.py && python3 paper_plots.py` | about 20 min | `results/paper_comparison.md`, `figures/paper_*.png` |
| DQ-EVDR v2 ablation (doc 03) | `cd qlfr_repro && python3 ablation.py && python3 ablation_report.py` | about 10 min | `results/ablation_summary.md` |
| Harsh channels (doc 04) | `cd qlfr_repro && python3 harsh_ablation.py && python3 harsh_control.py && python3 harsh_report.py` | about 30 min | `results/harsh_summary.md` |
| LAQR v1 final (doc 05) | `cd qlfr_repro && python3 tune_final.py && python3 final_eval.py && python3 confirm_final.py && python3 final_report.py` | about 40 min | `results/final_summary.md` |
| ns-3: QLFR vs LAQR (doc 06) | `ns3_port/run_eval.sh ~/ns-3 4` and `ns3_port/run_eval.sh ~/ns-3 4 cw --mac=cw --maxAttempts=400` | about 1 h each | `results/ns3_eval*.csv` |
| ns-3: LAQR-CA (doc 08) | `PROTOS_FILE=ns3_port/variants_ca.txt ns3_port/run_eval.sh ~/ns-3 4 ca` (add `ca_cw --mac=cw --maxAttempts=400` for UanMacCw) | about 1.5 h each | `results/ns3_eval_ca*.csv` |
| ns-3: DBR, mobility, estimator ground truth | `ns3_port/run_sweeps.sh ~/ns-3 4` | about 2 h | `ns3_eval_dbr.csv`, `ns3_speed_sweep.csv`, `ns3_estimator_truth.csv` |
| ns-3: offered load | `ns3_port/run_load_sweep.sh ~/ns-3 4` | about 1.5 h | `ns3_load_sweep.csv` |
| ns-3: final LAQR-E (doc 08e) | `ns3_port/run_eval_er.sh ~/ns-3 4`, then `run_eval_er_cw.sh` and `run_stress_er.sh`; `ns3_port/check_mechanisms.sh ~/ns-3` | about 1.5 h, 3 h, 1 h | `ns3_eval_er.csv`, `ns3_eval_er_cw.csv`, `ns3_stress_er.csv`; `python3 ns3_port/report_er.py` → `ns3_summary_er.md` |
| ns-3: lifetime study and strongest baseline (doc 08e §5–6) | `run_drain_dev.sh`, `run_life_dev.sh`, `run_supp_dev.sh` (development seeds); `run_eval_h2r.sh` (QLFR + sparse beacons + retransmission); `run_eval_es.sh` (LAQR-E+S) | about 1 h each | `python3 ns3_port/report_er.py`, `python3 ns3_port/report_es.py` → `ns3_summary_es.md` |
| ns-3 tables and figures | `python3 ns3_port/report.py`, `report.py cw`, `report_ca.py`, `report_ca.py cw`, `report_sweeps.py` | seconds | `results/ns3_summary*.md`, `*.png` |
| ns-3: fades that last (doc 32) | `ns3_port/run_eval_trace.sh ~/ns-3 4` (seven sea channels replayed), `ns3_port/run_eval_corr.sh ~/ns-3 4` (K = 9, fades lasting 1 s and 5 s); `python3 scripts/uwa_gain_stats.py` | about 6 h, 2 h; seconds | `ns3_eval_trace.csv`, `ns3_eval_corr.csv`; `python3 ns3_port/report_trace.py`, `report_corr.py` → `ns3_summary_trace.md`, `ns3_summary_corr.md` |
| Survey spreadsheet | `python3 scripts/build_lit_xlsx.py` | seconds | `docs/literature_survey/literature_survey_IF5plus.xlsx` |

**Seeds:**
- Tuning: 100–104 (Python) and 101–103 (ns-3).
- Evaluation: 0–9.
- Fresh confirmation: 200–209.

Never tune on evaluation seeds.

## 5. Demo in a review

```bash
python3 ns3_port/gui/live.py --ns3 ~/ns-3 --rounds 1      # 20-second live run, opens the browser
python3 ns3_port/gui/live.py --ns3 ~/ns-3                 # full 6-round live run (2 minutes)
```

Backups that need no ns-3:
- `ns3_port/gui/ns3_simulation.mp4` (video);
- `ns3_port/gui/viewer.html` (replay);
- `docs/vision_board.html` (project overview).

Point out the three panels: QLFR (base paper), LAQR v1 (our first version), and **LAQR-CA (our protocol)**.

## 6. Simulator command-line reference (`ns3.44-laqr-sim --help` lists all)

| Option | Meaning | Default |
|---|---|---|
| `--protocol=qlfr\|laqr\|dbr` | routing protocol | qlfr |
| `--ackMode=3` | LAQR-CA collision-aware estimator (with `--protocol=laqr`) | 0 |
| `--rho` | LAQR per-hop reliability target | 0.99 (LAQR-CA uses 0.9999) |
| `--retx=N` | implicit-ACK retransmissions, any protocol | 0 |
| `--mac=aloha\|cw` | MAC: ALOHA or carrier sense (`rc` only demonstrates that UanMacRc can't be used) | aloha |
| `--nodes`, `--sources`, `--speed`, `--rounds`, `--seed` | scenario | 100, 5, 3 m/s, 50, 1 |
| `--dataJitter` | spread of source start times: 3.5 s spread out, 0.5 s simultaneous | 3.5 |
| `--trace=f.csv`, `--anim=f.xml`, `--realtime=1` | GUI outputs, NetAnim, wall-clock pacing | off |
| `--calib=1` | two-node range calibration | off |
| `--fadingK=K` | Rician fading, drawn afresh per packet (−1 = none) | −1 |
| `--fadeCorrS=Tc` | with `--fadingK`: fades last Tc seconds (Gauss-Markov, same marginal K) | 0 (per packet) |
| `--fadeTrace=f.csv` | replay a measured gain series per link (`data/uwa_channels_sample/*_wideband_gain.csv`) | off |

## 7. Extending the work: where things live

| To change | Edit |
|---|---|
| A routing rule (list size, reward, holding time) | `LaqrSim::PriorityList`, `UpdateQ`, `Receive` in `laqr-sim.cc` |
| The estimator | `LaqrSim::CheckList` and `Peff` |
| A new protocol | add a branch on `P.protocol` in `SendData`/`Receive`, and a line in a variants file for `run_eval.sh` |
| A new experiment | copy `run_load_sweep.sh`; keep tuning seeds separate from evaluation seeds |
| A new GUI panel | `ns3_port/gui/build_viewer.py` (`LABELS`) and `live.py` (`PROTOCOLS`) |

Conventions:
- C++ follows ns-3's clang-format: `clang-format --style=file:~/ns-3/.clang-format -i laqr-sim.cc`.
- Python passes `ruff check` and `ruff format` (`ruff.toml`).
- After any change, run section 3. If results change on purpose, re-run the affected evaluations and update the docs.

## 8. Troubleshooting

| Symptom | Fix |
|---|---|
| `error while loading shared libraries: libns3.44-…` | `export LD_LIBRARY_PATH=~/ns-3/build/lib` (the scripts set this) |
| `simulator not found` from `live.py` | build first (section 2), or pass `--ns3 /your/ns-3/path` |
| Live page stays empty | the real-time run takes 6 s per round before any data appears; check the terminal for errors |
| A sweep CSV has duplicate or empty rows | an earlier run was interrupted; `report_sweeps.py` removes empty rows and deduplicates identical repeats |
| NetAnim shows no depth | NetAnim draws x–y only (top view); `ns3_port/run_netanim.sh` opens a side view with depth |
