#!/usr/bin/env python3
"""Write the flowchart of LAQR-E v6 (docs/39) as an editable draw.io file and export it (black and white, 7.2 in wide, 8 pt text).

Usage: python3 docs/paper/figures/build_v6_flowchart.py     needs the draw.io app (command: drawio)
"""
from pathlib import Path

from drawio_fig import Chart

c = Chart()

# (a) sending
A, w = 105, 176
a0 = c.node("end", A, 25, w, 28, "Packet to send", True)
a1 = c.node("box", A, 90, w, 54, "List up to 6 shallower neighbours, least expected time to a buoy first")
a2 = c.node("if", A, 182, w, 92, "Thin area,<br>empty list, or third<br>or fourth copy?")
a3 = c.node("box", A, 268, w, 32, "Mark the copy as open")
a4 = c.node("box", A, 332, w, 44, "Send it, naming 2 packets known to be delivered")
a5 = c.node("box", A, 402, w, 44, "Wait for the listed time slots and a random time")
a6 = c.node("if", A, 496, w, 100, "Heard a listed or<br>shallower node send it, or<br>delivery known?")
a7 = c.node("if", A, 610, 168, 88, "Sent 4 copies, or<br>2 after stepping<br>in?")
a8 = c.node("end", A, 694, w, 28, "Stop", True)
for p, q in ((a0, a1), (a1, a2), (a2, a3), (a3, a4), (a4, a5), (a5, a6), (a6, a7), (a7, a8)):
    c.edge(p, q)
c.edge(a2, a4, "l", "l", ((3, 182), (3, 332)))
c.edge(a6, a8, "l", "l", ((3, 496), (3, 694)))
c.edge(a7, a1, "r", "r", ((209, 610), (209, 90)))
for x, y, t in ((121, 240, "Yes"), (13, 170, "No"), (121, 556, "No"), (13, 484, "Yes"), (121, 667, "Yes"), (197, 600, "No")):
    c.label(x, y, t, 20)

# (b) receiving
L, M, R = 294, 470, 652
b0 = c.node("end", M, 25, 170, 28, "Data copy from node s", True)
b1 = c.node("box", M, 90, 170, 44, "Update neighbour table and delivered packets")
b2 = c.node("if", M, 170, 150, 60, "Buoy?")
b3 = c.node("if", M, 260, 150, 66, "Known to be<br>delivered?")
b4 = c.node("if", M, 366, 172, 92, "Sent it before, or<br>heard it from a node<br>shallower than s?")
b5 = c.node("if", M, 470, 150, 60, "In the list?")
b7 = c.node("box", M, 546, 150, 32, "Hold: rank × k")
b8 = c.node("if", M, 620, 160, 72, "Heard again<br>during the hold?")
b9 = c.node("end", M, 694, 170, 28, "Send it: part (a)", True)
e2 = c.node("end", R, 170, 134, 58, "Send a notice; for late copies at most every 0.5 s")
e3 = c.node("end", R, 260, 134, 32, "If listed, send a notice")
e4 = c.node("end", R, 366, 134, 28, "Drop")
c5 = c.node("if", R, 470, 150, 82, "Open copy, and<br>s deeper than<br>me?")
c7 = c.node("box", R, 560, 134, 44, "Step in: hold until after the listed slots")
g8 = c.node("box", L, 620, 116, 44, "Cancel the hold; use the new copy")
for p, q in ((b0, b1), (b1, b2), (b2, b3), (b3, b4), (b4, b5), (b5, b7), (b7, b8), (b8, b9), (c5, c7)):
    c.edge(p, q)
for p, q in ((b2, e2), (b3, e3), (b4, e4), (b5, c5)):
    c.edge(p, q, "r", "l")
c.edge(c5, e4, "t", "b")
c.edge(b8, g8, "l", "r")
c.edge(c7, b8, "b", "r", ((R, 620),))
c.edge(g8, b1, "l", "l", ((226, 620), (226, 90)))
for x, y, t in ((563, 161, "Yes"), (482, 212, "No"), (563, 251, "Yes"), (482, 305, "No"), (571, 357, "Yes"), (482, 425, "No"),
                (559, 461, "No"), (485, 513, "Yes"), (664, 405, "No"), (667, 524, "Yes"), (371, 611, "Yes"), (482, 667, "No")):
    c.label(x, y, t, 20)
c.node("text", A, 736, 190, 18, "(a) Sending a packet")
c.node("text", M, 736, 240, 18, "(b) Receiving a data packet")
c.save(Path(__file__).resolve().parent / "fig_v6_flowchart", "LAQR-E v6")
