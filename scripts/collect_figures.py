"""Copy every implementation figure into docs/images/ and write the gallery docs/images/README.md.

The originals stay where the scripts write them (qlfr_repro/figures, ns3_port/results, ns3_port/gui, docs/demo);
re-run this after regenerating any figure. Usage: python3 scripts/collect_figures.py
"""

import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "images"

# (section, source path, caption)
FIGURES = [
    ("1. Base paper (QLFR) re-implemented in Python, paper (digitised) vs ours", None, None),
    (
        "",
        "qlfr_repro/figures/paper_fig6_delay.png",
        "Fig. 6: end-to-end delay vs number of nodes. QLFR is within 0.005–0.022 s of the paper at all 9 densities.",
    ),
    (
        "",
        "qlfr_repro/figures/paper_fig7_lifetime.png",
        "Fig. 7: network lifetime vs nodes. Same trend for QLFR, DBR and EEDBR.",
    ),
    ("", "qlfr_repro/figures/paper_fig8_pdr.png", "Fig. 8: packet delivery ratio vs nodes."),
    ("", "qlfr_repro/figures/paper_fig9_qelar.png", "Fig. 9: QLFR vs QELAR."),
    ("", "qlfr_repro/figures/paper_fig10_delay_k.png", "Fig. 10: delay vs holding-time step k."),
    ("", "qlfr_repro/figures/paper_fig11_pdr_k.png", "Fig. 11: PDR vs k."),
    ("", "qlfr_repro/figures/paper_fig12_energy_k.png", "Fig. 12: energy vs k."),
    ("", "qlfr_repro/figures/paper_fig13_pdr_v.png", "Fig. 13: PDR vs node speed."),
    ("", "qlfr_repro/figures/paper_fig14_delay_v.png", "Fig. 14: delay vs node speed."),
    ("", "qlfr_repro/figures/paper_fig15_energy_v.png", "Fig. 15: energy vs node speed."),
    ("2. Designing LAQR in the Python simulator (no MAC layer)", None, None),
    (
        "",
        "qlfr_repro/figures/ablation.png",
        "Ablation: adaptive lists (AL) carry the gain; Double Q-learning (DQ) does not.",
    ),
    ("", "qlfr_repro/figures/harsh_ablation.png", "Harsh channels (log-normal shadowing 4/8 dB)."),
    (
        "",
        "qlfr_repro/figures/final_protocol.png",
        "LAQR v1 vs QLFR on the paper channel and under shadowing (evaluation seeds).",
    ),
    ("3. ns-3 with a real MAC (collisions)", None, None),
    (
        "",
        "ns3_port/results/ns3_eval.png",
        "QLFR vs LAQR v1, ALOHA: beacon-based estimates miss collisions (−23 to −45 PDR points).",
    ),
    ("", "ns3_port/results/ns3_eval_cw.png", "The same under the carrier-sense MAC (UanMacCw)."),
    (
        "",
        "ns3_port/results/ns3_eval_ca.png",
        "Delivery vs energy, ALOHA: LAQR-CA closes the gap; LAQR-CA+R beats QLFR+R.",
    ),
    ("", "ns3_port/results/ns3_eval_ca_cw.png", "Delivery vs energy, UanMacCw."),
    ("", "ns3_port/results/ns3_sweeps.png", "Mobility, offered load and the estimator against ns-3 ground truth."),
    (
        "",
        "ns3_port/results/ns3_eval_cb.png",
        "LAQR-CB: the bias-corrected estimator against ground truth, and delivery vs energy.",
    ),
    ("4. Visualisation and demo", None, None),
    (
        "",
        "ns3_port/gui/viewer_screenshot.png",
        "Browser replay of three ns-3 runs on the same network (QLFR, LAQR v1, LAQR-CA).",
    ),
    ("", "docs/demo/demo_terminal.png", "Building and running the simulator (frame from the demo video)."),
    (
        "",
        "docs/demo/demo_live.png",
        "Live mode: ns-3 running in real time, drawn in the browser (frame from the demo video).",
    ),
    ("", "docs/demo/vision_board.png", "The vision board."),
    ("5. Historical: first prototype (superseded by section 1)", None, None),
    ("", "qlfr_repro/figures/fig1_pdr.png", "Prototype simulator, PDR (before the paper's full text was available)."),
    ("", "qlfr_repro/figures/fig2_delay_s.png", "Prototype: delay."),
    ("", "qlfr_repro/figures/fig5_lifetime.png", "Prototype: lifetime."),
    ("", "qlfr_repro/figures/fig6_learning.png", "Prototype: learning curve."),
]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    lines = [
        "# Image gallery",
        "",
        "Every figure produced by the project, copied here by `scripts/collect_figures.py`. Each caption names the "
        "experiment; the reports in `docs/` give the numbers.",
        "",
    ]
    missing = []
    for section, src, caption in FIGURES:
        if src is None:
            lines += [f"## {section}", ""]
            continue
        path = ROOT / src
        if not path.exists():
            missing.append(src)
            continue
        dest = src.replace("/", "__")
        shutil.copy2(path, OUT / dest)
        lines += [f"**{caption}**  ", f"Source: `{src}`", "", f"![{caption}]({dest})", ""]
    (OUT / "README.md").write_text("\n".join(lines) + "\n")
    print(f"{len(FIGURES) - len(missing)} entries written to docs/images/")
    if missing:
        print("not found (skipped):", *missing, sep="\n  ")


if __name__ == "__main__":
    main()
