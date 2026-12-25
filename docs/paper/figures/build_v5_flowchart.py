#!/usr/bin/env python3
"""Write the flowchart of LAQR-E v5 as an editable draw.io file and export it (black and white, 7.2 in wide, 8 pt text).

Usage: python3 docs/paper/figures/build_v5_flowchart.py     needs the draw.io app (command: drawio)
"""
import html
import subprocess
from pathlib import Path

OUT = Path(__file__).resolve().parent / "fig_v5_flowchart"
FONT = "fontFamily=Times New Roman;fontSize=12;fontColor=#000000;"
BOX = "rounded=0;whiteSpace=wrap;html=1;strokeColor=#000000;fillColor=#FFFFFF;strokeWidth=1;spacing=3;" + FONT
STYLE = {"box": BOX, "end": BOX.replace("fillColor=#FFFFFF", "fillColor=#E8E8E8"),
         "if": "rhombus;" + BOX.replace("spacing=3", "spacing=0"),
         "text": "text;html=1;align=center;verticalAlign=middle;strokeColor=none;fillColor=none;" + FONT}
LINE = "edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeColor=#000000;strokeWidth=1;endArrow=block;endFill=1;endSize=5;" + FONT
cells, n = [], [1]


def new():
    n[0] += 1
    return f"c{n[0]}"


def node(kind, cx, cy, w, h, text, bold=False):
    i = new()
    t = html.escape(f"<b>{text}</b>" if bold else text)
    cells.append(f'<mxCell id="{i}" value="{t}" style="{STYLE[kind]}" vertex="1" parent="1">'
                 f'<mxGeometry x="{cx - w / 2}" y="{cy - h / 2}" width="{w}" height="{h}" as="geometry"/></mxCell>')
    return i


SIDE = {"t": (0.5, 0), "b": (0.5, 1), "l": (0, 0.5), "r": (1, 0.5)}


def edge(a, b, out="b", into="t", via=()):
    (x1, y1), (x2, y2) = SIDE[out], SIDE[into]
    pts = "".join(f'<mxPoint x="{x}" y="{y}"/>' for x, y in via)
    pts = f'<Array as="points">{pts}</Array>' if pts else ""
    cells.append(f'<mxCell id="{new()}" style="{LINE}exitX={x1};exitY={y1};entryX={x2};entryY={y2};exitDx=0;exitDy=0;entryDx=0;entryDy=0;" '
                 f'edge="1" parent="1" source="{a}" target="{b}"><mxGeometry relative="1" as="geometry">{pts}</mxGeometry></mxCell>')


def label(x, y, text):
    node("text", x, y, 30, 16, text)


# (a) sending
A, w = 105, 176
a0 = node("end", A, 25, w, 28, "Packet to send", True)
a1 = node("box", A, 90, w, 54, "List up to 6 shallower neighbours, least expected time to a buoy first")
a2 = node("if", A, 182, w, 92, "Thin area,<br>empty list, or third<br>or fourth copy?")
a3 = node("box", A, 268, w, 32, "Mark the copy as open")
a4 = node("box", A, 332, w, 44, "Send it, naming 2 packets known to be delivered")
a5 = node("box", A, 404, w, 44, "Wait for the listed time slots and a random time")
a6 = node("if", A, 500, w, 100, "Heard a listed or<br>shallower node send it, or<br>delivery known?")
a7 = node("if", A, 606, 150, 72, "Fourth copy?")
a8 = node("end", A, 682, w, 28, "Stop", True)
for p, q in ((a0, a1), (a1, a2), (a2, a3), (a3, a4), (a4, a5), (a5, a6), (a6, a7), (a7, a8)):
    edge(p, q)
edge(a2, a4, "l", "l", ((5, 182), (5, 332)))
edge(a6, a8, "l", "l", ((5, 500), (5, 682)))
edge(a7, a1, "r", "r", ((203, 606), (203, 90)))
for x, y, t in ((119, 238, "Yes"), (13, 172, "No"), (119, 560, "No"), (13, 490, "Yes"), (119, 652, "Yes"), (191, 597, "No")):
    label(x, y, t)

# (b) receiving
L, M, R = 294, 470, 652
b0 = node("end", M, 25, 170, 28, "Data copy from node s", True)
b1 = node("box", M, 82, 170, 44, "Update neighbour table and delivered packets")
b2 = node("if", M, 152, 150, 56, "Buoy?")
b3 = node("if", M, 232, 150, 64, "Known to be<br>delivered?")
b4 = node("if", M, 326, 172, 92, "Sent it before, or<br>heard it from a node<br>shallower than s?")
b5 = node("if", M, 420, 150, 60, "In the list?")
b6 = node("if", M, 518, 178, 96, "First copy, more than<br>2 better-ranked nodes<br>hidden, area not thin?")
b7 = node("box", M, 606, 150, 32, "Hold: rank × k")
b8 = node("if", M, 682, 160, 72, "Heard again<br>during the hold?")
b9 = node("end", M, 756, 170, 28, "Send it: part (a)", True)
e2 = node("end", R, 152, 134, 58, "Send a notice; for late copies at most every 0.5 s")
e3 = node("end", R, 232, 134, 32, "If listed, send a notice")
e4 = node("end", R, 326, 134, 28, "Drop")
c5 = node("if", R, 420, 150, 116, "Open copy,<br>s deeper than me, no<br>other sender<br>heard?")
c7 = node("box", R, 606, 134, 44, "Hold until after the listed slots")
g6 = node("end", L, 518, 116, 44, "Leave it to the others until s retries")
g8 = node("box", L, 682, 116, 44, "Cancel the hold; use the new copy")
for p, q in ((b0, b1), (b1, b2), (b2, b3), (b3, b4), (b4, b5), (b5, b6), (b6, b7), (b7, b8), (b8, b9), (c5, c7)):
    edge(p, q)
for p, q in ((b2, e2), (b3, e3), (b4, e4), (b5, c5)):
    edge(p, q, "r", "l")
edge(c5, e4, "t", "b")
edge(b6, g6, "l", "r")
edge(b8, g8, "l", "r")
edge(c7, b8, "b", "r", ((R, 682),))
edge(g8, b1, "l", "l", ((222, 682), (222, 82)))
for x, y, t in ((561, 143, "Yes"), (482, 190, "No"), (561, 223, "Yes"), (482, 273, "No"), (569, 317, "Yes"), (482, 381, "No"),
                (558, 411, "No"), (485, 459, "Yes"), (664, 351, "No"), (667, 489, "Yes"), (367, 509, "Yes"), (482, 577, "No"),
                (371, 673, "Yes"), (482, 729, "No")):
    label(x, y, t)
node("text", A, 800, 190, 18, "(a) Sending a packet")
node("text", M, 800, 240, 18, "(b) Receiving a data packet")

xml = ('<mxfile host="drawio"><diagram name="LAQR-E v5"><mxGraphModel grid="0" page="0" math="0" shadow="0"><root>'
       '<mxCell id="0"/><mxCell id="1" parent="0"/>' + "".join(cells) + "</root></mxGraphModel></diagram></mxfile>")
OUT.with_suffix(".drawio").write_text(xml)
for fmt, extra in (("pdf", ["--crop"]), ("svg", []), ("png", ["--scale", "4"])):
    subprocess.run(["drawio", "--export", "--format", fmt, "--border", "2", *extra, "--output", str(OUT.with_suffix("." + fmt)),
                    str(OUT.with_suffix(".drawio"))], check=True, capture_output=True)
