# Week 3: Re-implementing the base paper (QLFR)

## Goal

Build a faithful re-implementation of QLFR and show that it reproduces the paper's results. Everything we propose later is compared against this.

## What we did

1. **Python simulator** (`qlfr_repro/uwsim/paper_sim.py`), following the full text of arXiv:2002.09623:
   - QLFR's reward (Eq. 5–7), Q-update (Eq. 8), holding time (Eq. 15) and overhearing suppression (Alg. 1);
   - the multipath-suppression scheme (Sec. IV-D);
   - the channel model (Eq. 16–22) and energy model (Eq. 33–40);
   - Table II settings: 500 m cube, 100–500 nodes, 5 sources on the floor, 5 sinks at the surface, R = 150 m, k = 0.05 s, v = 3 m/s.
2. **Baselines:** DBR, EEDBR, DVOR and QELAR.
3. **Reproduced the paper's Figs. 6–15** (`paper_experiments.py`, `paper_plots.py`) and compared them numerically against values read off the published plots (`paper_digitized.py`, ±2–5% reading error).
4. **Unit tests:** 11, all passing (`python3 -m pytest -q qlfr_repro/tests`).

## Results

| Paper figure | Agreement |
|---|---|
| Fig. 6: end-to-end delay vs nodes | **QLFR within 0.005–0.022 s of the paper at all 9 densities**; DBR within 0.06 s |
| Fig. 10: delay vs k | Same ordering; within 0.005–0.04 s |
| Fig. 7: lifetime | Same trend for QLFR, DBR and EEDBR; QLFR rises 1.36× (paper: 2.36×) |
| Fig. 8: PDR | QLFR below DBR and EEDBR, as in the paper, but at 0.90 rather than 0.97 (doc 01, Section 6) |

Full tables are in [`docs/01_base_paper_reimplementation.md`](../docs/01_base_paper_reimplementation.md) and `qlfr_repro/results/paper_comparison.md`.

## Problems and fixes

- **Unreported constants.** Some constants the paper doesn't report (initial list length, list cap, P_th) had to be assumed or calibrated. They are listed in doc 01, Section 4.
- **An ordering we don't reproduce.** Our approximate DVOR has *lower* delay than QLFR, while the paper shows QLFR lowest. DVOR's own paper wasn't available, so it is an approximation. This is stated openly in doc 01, not hidden.

## Next week

Design improvements on top of QLFR and test each one separately.
