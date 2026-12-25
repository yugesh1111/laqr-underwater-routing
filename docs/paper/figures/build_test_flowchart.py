#!/usr/bin/env python3
"""Flowchart of how the settings were chosen and tested (a), and of what happens in one run (b). One column wide, draw.io.

Usage: python3 docs/paper/figures/build_test_flowchart.py
"""
from pathlib import Path

from drawio_fig import Chart

c = Chart()
A, B, w = 105, 316, 170
a = [c.node("end", A, 20, w, 30, "Base paper's QLFR in ns-3", True),
     c.node("box", A, 76, w, 32, "Change the method"),
     c.node("box", A, 140, w, 46, "Development runs:<br>seeds 101–120 only"),
     c.node("if", A, 222, w, 70, "Better overall,<br>costs included?"),
     c.node("box", A, 304, w, 46, "Freeze the settings,<br>then write the pass rules"),
     c.node("box", A, 380, w, 60, "Final runs on seeds never<br>used before; same layouts<br>for every protocol"),
     c.node("if", A, 468, w, 70, "All pass rules<br>met?"),
     c.node("end", A, 550, w, 46, "Report gains and costs;<br>check in second simulator")]
for p, q in zip(a, a[1:]):
    c.edge(p, q)
c.edge(a[3], a[1], "l", "l", ((4, 222), (4, 76)))
c.edge(a[6], a[1], "r", "r", ((206, 468), (206, 76)))
for x, y, t in ((26, 205, "No"), (119, 268, "Yes"), (184, 451, "No"), (119, 515, "Yes")):
    c.label(x, y, t)
b = [c.node("end", B, 20, w, 30, "One run = one seed", True),
     c.node("box", B, 83, w, 46, "Random node positions;<br>values start from depth"),
     c.node("box", B, 156, w, 46, "Nodes send beacons and<br>data, and move"),
     c.node("box", B, 236, w, 60, "Packets heard update links<br>and neighbours' values;<br>Q-values learn from them"),
     c.node("if", B, 326, w, 70, "50 rounds<br>done?"),
     c.node("box", B, 414, w, 60, "Measure delivery, delay,<br>energy and lifetime over<br>all 50 rounds"),
     c.node("end", B, 496, w, 46, "Average over the seeds,<br>with 95% intervals")]
for p, q in zip(b, b[1:]):
    c.edge(p, q)
c.edge(b[4], b[2], "r", "r", ((417, 326), (417, 156)))
c.label(395, 309, "No")
c.label(330, 372, "Yes")
c.label(A, 592, "(a) Choosing and testing", 190)
c.label(B, 592, "(b) One run", 170)
c.save(Path(__file__).resolve().parent / "fig_test_flowchart", "How we tested")
