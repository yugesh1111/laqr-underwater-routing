# Python simulator: QLFR re-implementation, LAQR and ablations

Base paper: Y. Zhou, T. Cao, W. Xiang, "Anypath Routing Protocol Design via Q-Learning for Underwater Sensor Networks," *IEEE Internet of Things Journal*, 8(10), 8173–8190, 2021. doi:10.1109/JIOT.2020.3042901 (full text: arXiv:2002.09623v1, read in full).

This simulator has **no MAC layer**: transmissions never collide, and links fail only through the paper's Rayleigh/BPSK model (Eq. 16–22), optionally with log-normal shadowing. For collision effects, see the ns-3 port in `../ns3_port/`.

## Layout

| Path | Contents |
|---|---|
| `uwsim/paper_sim.py` | Paper-faithful QLFR (Eq. 5–8, 15–22, 33–40; Table II), baselines DBR, EEDBR, DVOR and QELAR, and our variants (`V2_VARIANTS`: LQ, DQ, AL, Trap; LAQR = `lq_al`) |
| `uwsim/` (other files) | Earlier generic simulator core (channel, energy, topology, event engine), kept for its tests |
| `paper_experiments.py`, `paper_plots.py`, `paper_sensitivity.py`, `paper_digitized.py` | Reproduce the paper's Figs. 6–15 and compare against values read from its plots → `results/paper_comparison.md` |
| `tune_v2.py`, `ablation.py`, `ablation_report.py` | DQ-EVDR v2 tuning (seeds 100–102) and ablation (seeds 0–9) → `../docs/03_dqevdr_v2_ablation.md` |
| `harsh_ablation.py`, `harsh_control.py`, `harsh_report.py` | Shadowing (σ = 4/8 dB) ablation and the smoothing control → `../docs/04_harsh_channel_ablation.md` |
| `tune_final.py`, `final_eval.py`, `final_report.py`, `confirm_final.py` | Final LAQR tuning (seeds 100–104), evaluation (seeds 0–9) and fresh-seed confirmation (seeds 200–209) → `../docs/05_final_protocol_LAQR.md` |
| `results/`, `figures/` | All CSV results, Markdown summaries and figures |
| `tests/` | Unit tests (11) |

## Run

```bash
python3 -m pytest -q tests          # 11 tests
python3 paper_experiments.py        # paper reproduction
python3 ablation.py && python3 ablation_report.py
python3 harsh_ablation.py && python3 harsh_report.py
python3 tune_final.py && python3 final_eval.py && python3 final_report.py && python3 confirm_final.py
```

Seeds are fixed in every script, so the results are reproducible.
