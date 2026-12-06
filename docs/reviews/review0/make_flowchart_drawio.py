"""Write plan_flowchart.drawio: the two flowcharts of the Review 0 deck as an editable draw.io file.

Page 1, "How the work will run" (slide 14); page 2, "LAQR-E, per packet" (slide 7). Open it in draw.io
(app.diagrams.net or the desktop app) to edit or export. Run: python make_flowchart_drawio.py
"""
import os
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
LIGHT, NAVY, GREEN, GREY = "#E8ECF7", "#1D2F82", "#C6EFCE", "#595959"
BOX = (f"rounded=1;whiteSpace=wrap;html=1;fillColor={{fill}};strokeColor={NAVY};fontColor={NAVY};"
       "fontFamily=Calibri;fontSize=13;arcSize=12;")
DIAMOND = (f"rhombus;whiteSpace=wrap;html=1;fillColor={GREEN};strokeColor={NAVY};fontColor={NAVY};"
           "fontFamily=Calibri;fontSize=11;fontStyle=1;")
EDGE = f"endArrow=block;endFill=1;html=1;strokeColor={NAVY};strokeWidth=1.5;fontFamily=Calibri;fontSize=11;"
LOOP = EDGE + "edgeStyle=orthogonalEdgeStyle;rounded=0;fontStyle=2;fontColor=" + GREY + ";"


def label(title, sub):
    return escape(f"<b>{title}</b><br><font style=\"font-size:10px\" color=\"{GREY}\">{sub}</font>", {'"': "&quot;"})


class Page:
    def __init__(self, name):
        self.name, self.cells, self.n = name, [], 2

    def node(self, value, style, x, y, w, h):
        self.n += 1
        self.cells.append(f'<mxCell id="n{self.n}" value="{value}" style="{style}" vertex="1" parent="1">'
                          f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
        return f"n{self.n}"

    def edge(self, a, b, style=EDGE, text="", points=(), exit=None, entry=None):
        self.n += 1
        s = style
        if exit:
            s += f"exitX={exit[0]};exitY={exit[1]};exitDx=0;exitDy=0;"
        if entry:
            s += f"entryX={entry[0]};entryY={entry[1]};entryDx=0;entryDy=0;"
        pts = "".join(f'<mxPoint x="{x}" y="{y}"/>' for x, y in points)
        arr = f'<Array as="points">{pts}</Array>' if pts else ""
        self.cells.append(f'<mxCell id="e{self.n}" value="{escape(text)}" style="{s}" edge="1" parent="1" '
                          f'source="{a}" target="{b}"><mxGeometry relative="1" as="geometry">{arr}</mxGeometry>'
                          "</mxCell>")

    def xml(self, k):
        body = '<mxCell id="0"/><mxCell id="1" parent="0"/>' + "".join(self.cells)
        return (f'<diagram id="p{k}" name="{escape(self.name)}"><mxGraphModel dx="1200" dy="700" grid="1" '
                f'gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" '
                f'pageWidth="1169" pageHeight="827" math="0" shadow="0"><root>{body}</root></mxGraphModel>'
                "</diagram>")


def plan():
    p = Page("How the work will run")
    steps = [("Survey", "64 papers, gaps G1–G3"), ("Reproduce QLFR", "Python and ns-3"),
             ("Design LAQR-E", "estimator, lists, retry, notice"), ("Tune, then freeze", "dev seeds 101–103"),
             ("Test once", "unseen seeds 0–9, 7 baselines")]
    w, h, gap, y = 130, 70, 30, 60
    ids, x = [], 20
    for t, s in steps:
        ids.append(p.node(label(t, s), BOX.format(fill=LIGHT), x, y, w, h))
        x += w + gap
    d = p.node("Beats QLFR at the same energy?", DIAMOND, x, y - 15, 150, 100)
    x += 150 + gap
    end = p.node(label("Write up", "paper, report, code"), BOX.format(fill=LIGHT), x, y, w, h)
    for a, b in zip(ids + [d], ids[1:] + [d, end]):
        p.edge(a, b, text="yes" if b == end else "")
    design_cx = 20 + 2 * (w + gap) + w / 2
    p.edge(d, ids[2], LOOP, "no: improve the design and test again on new seeds",
           points=[(x - gap - 75, y + h + 45), (design_cx, y + h + 45)], exit=(0.5, 1), entry=(0.5, 1))
    return p


def per_packet():
    p = Page("LAQR-E, per packet")
    steps = [("Packet to forward", "node holds a data packet", LIGHT),
             ("Q-learning ranks neighbours", "shallower neighbours, by Q-value (as in QLFR)", LIGHT),
             ("Choose the list length (M3)", "shortest list that reaches the target ρ", GREEN),
             ("Broadcast, candidates wait by rank", "first receiver forwards (M4 limits duplicates)", LIGHT),
             ("Overhear the first forward (M2)", "above it: missed, it: got it, below: unknown", GREEN),
             ("Update each neighbour's estimate", "if no forward is heard, retry once", LIGHT),
             ("Packet reaches a buoy (M5)", "buoy broadcasts 'delivered'; sensors drop their copies", GREEN)]
    w, h, gap, x = 340, 52, 22, 40
    ids = [p.node(label(t, s), BOX.format(fill=f), x, 30 + k * (h + gap), w, h) for k, (t, s, f) in enumerate(steps)]
    for a, b in zip(ids, ids[1:]):
        p.edge(a, b)
    y5, y2 = 30 + 5 * (h + gap) + h / 2, 30 + 2 * (h + gap) + h / 2
    p.edge(ids[5], ids[2], LOOP + f"strokeColor=#37863C;fontColor=#37863C;", "learned estimates feed the next list",
           points=[(x + w + 50, y5), (x + w + 50, y2)], exit=(1, 0.5), entry=(1, 0.5))
    return p


pages = [plan(), per_packet()]
xml = '<mxfile host="app.diagrams.net">' + "".join(pg.xml(k) for k, pg in enumerate(pages)) + "</mxfile>\n"
out = os.path.join(HERE, "plan_flowchart.drawio")
open(out, "w", encoding="utf-8").write(xml)
print("wrote", out)
