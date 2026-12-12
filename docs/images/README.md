# Image gallery

Every figure produced by the project, copied here by `scripts/collect_figures.py`. Each caption names the experiment; the reports in `docs/` give the numbers.

## 1. Base paper (QLFR) re-implemented in Python, paper (digitised) vs ours

**Fig. 6: end-to-end delay vs number of nodes. QLFR is within 0.005–0.022 s of the paper at all 9 densities.**  
Source: `qlfr_repro/figures/paper_fig6_delay.png`

![Fig. 6: end-to-end delay vs number of nodes. QLFR is within 0.005–0.022 s of the paper at all 9 densities.](qlfr_repro__figures__paper_fig6_delay.png)

**Fig. 7: network lifetime vs nodes. Same trend for QLFR, DBR and EEDBR.**  
Source: `qlfr_repro/figures/paper_fig7_lifetime.png`

![Fig. 7: network lifetime vs nodes. Same trend for QLFR, DBR and EEDBR.](qlfr_repro__figures__paper_fig7_lifetime.png)

**Fig. 8: packet delivery ratio vs nodes.**  
Source: `qlfr_repro/figures/paper_fig8_pdr.png`

![Fig. 8: packet delivery ratio vs nodes.](qlfr_repro__figures__paper_fig8_pdr.png)

**Fig. 9: QLFR vs QELAR.**  
Source: `qlfr_repro/figures/paper_fig9_qelar.png`

![Fig. 9: QLFR vs QELAR.](qlfr_repro__figures__paper_fig9_qelar.png)

**Fig. 10: delay vs holding-time step k.**  
Source: `qlfr_repro/figures/paper_fig10_delay_k.png`

![Fig. 10: delay vs holding-time step k.](qlfr_repro__figures__paper_fig10_delay_k.png)

**Fig. 11: PDR vs k.**  
Source: `qlfr_repro/figures/paper_fig11_pdr_k.png`

![Fig. 11: PDR vs k.](qlfr_repro__figures__paper_fig11_pdr_k.png)

**Fig. 12: energy vs k.**  
Source: `qlfr_repro/figures/paper_fig12_energy_k.png`

![Fig. 12: energy vs k.](qlfr_repro__figures__paper_fig12_energy_k.png)

**Fig. 13: PDR vs node speed.**  
Source: `qlfr_repro/figures/paper_fig13_pdr_v.png`

![Fig. 13: PDR vs node speed.](qlfr_repro__figures__paper_fig13_pdr_v.png)

**Fig. 14: delay vs node speed.**  
Source: `qlfr_repro/figures/paper_fig14_delay_v.png`

![Fig. 14: delay vs node speed.](qlfr_repro__figures__paper_fig14_delay_v.png)

**Fig. 15: energy vs node speed.**  
Source: `qlfr_repro/figures/paper_fig15_energy_v.png`

![Fig. 15: energy vs node speed.](qlfr_repro__figures__paper_fig15_energy_v.png)

## 2. Designing LAQR in the Python simulator (no MAC layer)

**Ablation: adaptive lists (AL) carry the gain; Double Q-learning (DQ) does not.**  
Source: `qlfr_repro/figures/ablation.png`

![Ablation: adaptive lists (AL) carry the gain; Double Q-learning (DQ) does not.](qlfr_repro__figures__ablation.png)

**Harsh channels (log-normal shadowing 4/8 dB).**  
Source: `qlfr_repro/figures/harsh_ablation.png`

![Harsh channels (log-normal shadowing 4/8 dB).](qlfr_repro__figures__harsh_ablation.png)

**LAQR v1 vs QLFR on the paper channel and under shadowing (evaluation seeds).**  
Source: `qlfr_repro/figures/final_protocol.png`

![LAQR v1 vs QLFR on the paper channel and under shadowing (evaluation seeds).](qlfr_repro__figures__final_protocol.png)

## 3. ns-3 with a real MAC (collisions)

**QLFR vs LAQR v1, ALOHA: beacon-based estimates miss collisions (−23 to −45 PDR points).**  
Source: `ns3_port/results/ns3_eval.png`

![QLFR vs LAQR v1, ALOHA: beacon-based estimates miss collisions (−23 to −45 PDR points).](ns3_port__results__ns3_eval.png)

**The same under the carrier-sense MAC (UanMacCw).**  
Source: `ns3_port/results/ns3_eval_cw.png`

![The same under the carrier-sense MAC (UanMacCw).](ns3_port__results__ns3_eval_cw.png)

**Delivery vs energy, ALOHA: LAQR-CA closes the gap; LAQR-CA+R beats QLFR+R.**  
Source: `ns3_port/results/ns3_eval_ca.png`

![Delivery vs energy, ALOHA: LAQR-CA closes the gap; LAQR-CA+R beats QLFR+R.](ns3_port__results__ns3_eval_ca.png)

**Delivery vs energy, UanMacCw.**  
Source: `ns3_port/results/ns3_eval_ca_cw.png`

![Delivery vs energy, UanMacCw.](ns3_port__results__ns3_eval_ca_cw.png)

**Mobility, offered load and the estimator against ns-3 ground truth.**  
Source: `ns3_port/results/ns3_sweeps.png`

![Mobility, offered load and the estimator against ns-3 ground truth.](ns3_port__results__ns3_sweeps.png)

**LAQR-CB: the bias-corrected estimator against ground truth, and delivery vs energy.**  
Source: `ns3_port/results/ns3_eval_cb.png`

![LAQR-CB: the bias-corrected estimator against ground truth, and delivery vs energy.](ns3_port__results__ns3_eval_cb.png)

## 4. Visualisation and demo

**Browser replay of three ns-3 runs on the same network (QLFR, LAQR v1, LAQR-CA).**  
Source: `ns3_port/gui/viewer_screenshot.png`

![Browser replay of three ns-3 runs on the same network (QLFR, LAQR v1, LAQR-CA).](ns3_port__gui__viewer_screenshot.png)

**Building and running the simulator (frame from the demo video).**  
Source: `docs/demo/old/demo_terminal.png`

![Building and running the simulator (frame from the demo video).](docs__demo__demo_terminal.png)

**Live mode: ns-3 running in real time, drawn in the browser (frame from the demo video).**  
Source: `docs/demo/old/demo_live.png`

![Live mode: ns-3 running in real time, drawn in the browser (frame from the demo video).](docs__demo__demo_live.png)

**The vision board.**  
Source: `docs/demo/vision_board.png`

![The vision board.](docs__demo__vision_board.png)

## 5. Historical: first prototype (superseded by section 1)

**Prototype simulator, PDR (before the paper's full text was available).**  
Source: `qlfr_repro/figures/fig1_pdr.png`

![Prototype simulator, PDR (before the paper's full text was available).](qlfr_repro__figures__fig1_pdr.png)

**Prototype: delay.**  
Source: `qlfr_repro/figures/fig2_delay_s.png`

![Prototype: delay.](qlfr_repro__figures__fig2_delay_s.png)

**Prototype: lifetime.**  
Source: `qlfr_repro/figures/fig5_lifetime.png`

![Prototype: lifetime.](qlfr_repro__figures__fig5_lifetime.png)

**Prototype: learning curve.**  
Source: `qlfr_repro/figures/fig6_learning.png`

![Prototype: learning curve.](qlfr_repro__figures__fig6_learning.png)

