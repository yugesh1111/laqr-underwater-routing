"""The Review 0 diagrams, drawn once and rendered twice: into the deck (python-pptx shapes) and into
plan_flowchart.drawio (one draw.io page per diagram), so both always match.

Plain flowchart style: rectangles for steps, diamonds for decisions, rounded ends for start and stop,
dashed boxes for the parts of a node, black outlines and arrows, one font. Shaded boxes are new in this
project (N1 estimator, N4 delivery notice); everything else is from QLFR or credited earlier work.

Coordinates are in millions of EMU (1.0 = 1,000,000 EMU, about 1.09 in); the slide is 12.192 x 6.858.
Run `python diagrams.py` to write plan_flowchart.drawio on its own.
"""
import os
from xml.sax.saxutils import escape

INK = "000000"
SHADE = "DDEBF7"  # light blue: new in this project
GROUP = "595959"
LABEL = "404040"
FONT = "Calibri"


class Diagram:
    def __init__(self, name):
        self.name, self.nodes, self.edges, self.labels = name, {}, [], []

    def node(self, nid, kind, x, y, w, h, text, shade=False, size=10.5):
        self.nodes[nid] = dict(kind=kind, x=x, y=y, w=w, h=h, text=text, shade=shade, size=size)

    def port(self, nid, side):
        n = self.nodes[nid]
        return {"top": (n["x"] + n["w"] / 2, n["y"]), "bottom": (n["x"] + n["w"] / 2, n["y"] + n["h"]),
                "left": (n["x"], n["y"] + n["h"] / 2), "right": (n["x"] + n["w"], n["y"] + n["h"] / 2)}[side]

    def edge(self, a, sa, b, sb, via=(), both=False, dashed=False):
        """Arrow from node a (side sa) to node b (side sb) through the given corner points."""
        self.line([self.port(a, sa), *via, self.port(b, sb)], both=both, dashed=dashed, name=f"{a} to {b}")

    def line(self, pts, both=False, dashed=False, name="arrow"):
        """Arrow through explicit points (for arrows that start or end on a dashed box's border)."""
        self.edges.append(dict(pts=list(pts), both=both, dashed=dashed, name=name))

    def label(self, x, y, w, h, text, size=9.5, italic=False, align="l"):
        self.labels.append(dict(x=x, y=y, w=w, h=h, text=text, size=size, italic=italic, align=align))


def column(d, items, x_mid, top, bottom):
    """Stack (id, kind, w, h, text, shade, size) centred on x_mid, spread evenly from top to bottom."""
    gap = (bottom - top - sum(it[3] for it in items)) / (len(items) - 1)
    y = top
    for nid, kind, w, h, text, shade, size in items:
        d.node(nid, kind, x_mid - w / 2, y, w, h, text, shade=shade, size=size)
        y += h + gap


# ---------------------------------------------------------------- the diagrams
def packet_flowchart():
    """What a sensor does with each packet (methodology slide, right half)."""
    d = Diagram("Per-packet flowchart")
    mid, sw, dw = 7.60, 2.40, 2.50
    column(d, [
        ("start", "term", 2.00, 0.36, "Packet to send (own or relayed)", False, 10.5),
        ("d1", "diamond", dw, 0.58, "Notice already heard?", True, 10),
        ("p1", "rect", sw, 0.46, "Rank neighbours by Q-value; take the shortest list that reaches ρ", False, 10.5),
        ("p2", "rect", sw, 0.46, "Broadcast; listed nodes wait by rank, the first that has it forwards", False,
         10.5),
        ("d2", "diamond", dw, 0.58, "Forward overheard in time?", False, 10),
        ("d3", "diamond", dw, 0.58, "Delivery notice heard?", True, 10),
        ("p3", "rect", sw, 0.36, "Count a miss for every listed node", True, 10.5),
        ("d4", "diamond", 1.90, 0.50, "Retry left?", False, 10),
    ], mid, 1.16, 6.38)
    bx = 9.25  # right column, where the Yes branches end

    def right_of(nid, new, kind, w, h, text, shade=False, x=bx):
        n = d.nodes[nid]
        d.node(new, kind, x, n["y"] + n["h"] / 2 - h / 2, w, h, text, shade=shade, size=10)

    right_of("d1", "drop", "term", 2.27, 0.36, "Drop the copy")
    right_of("d2", "upd", "rect", 1.38, 0.58, "Update estimates: forwarder 1, better ranks 0", shade=True)
    right_of("d2", "done", "term", 0.78, 0.36, "Hop done", x=10.74)
    right_of("d3", "stop", "term", 2.27, 0.36, "Stop: delivered, no estimate update")
    right_of("d4", "give", "term", 2.27, 0.36, "Give up")
    chain = ["start", "d1", "p1", "p2", "d2", "d3", "p3", "d4"]
    for a, b in zip(chain, chain[1:]):
        d.edge(a, "bottom", b, "top")
    for a, b in (("d1", "drop"), ("d2", "upd"), ("upd", "done"), ("d3", "stop"), ("d4", "give")):
        d.edge(a, "right", b, "left")
    loop_x = 6.15
    _, y4 = d.port("d4", "left")
    _, y1 = d.port("p1", "left")
    d.edge("d4", "left", "p1", "left", via=[(loop_x, y4), (loop_x, y1)])
    for nid in ("d1", "d2", "d3", "d4"):
        n = d.nodes[nid]
        cx, cy = n["x"] + n["w"] / 2, n["y"] + n["h"] / 2
        if nid == "d4":
            d.label(n["x"] + n["w"] + 0.05, cy - 0.20, 0.3, 0.18, "No")
            d.label(n["x"] - 0.34, cy - 0.20, 0.3, 0.18, "Yes")
        else:
            d.label(n["x"] + n["w"] + 0.07, cy - 0.20, 0.3, 0.18, "Yes")
            d.label(cx + 0.07, n["y"] + n["h"] + 0.01, 0.3, 0.18, "No")
    d.label(bx, 1.16, 2.27, 0.36, "Shaded: new in this project (N1 estimator, N4 notice)", italic=True)
    return d


def architecture():
    """Parts of a sensor node and a surface buoy, and what passes between them (own slide)."""
    d = Diagram("System architecture")
    d.node("sensor", "group", 0.64, 1.22, 7.91, 5.03, "Sensor node (battery powered, on the seabed or drifting)")
    d.node("app", "rect", 0.85, 1.62, 7.50, 0.38, "Application: sensor readings to send to the surface")
    d.node("net", "group", 0.85, 2.27, 7.50, 2.48, "Network layer: LAQR-E")
    w = 1.56
    g = (7.20 - 4 * w) / 3
    cx = [1.00 + k * (w + g) for k in range(4)]
    row1 = ("Q-learning ranking of neighbours (as in QLFR)", "Per-hop list length to reach target ρ",
            "Holding-time forwarding by rank", "Retry after a random timeout (1 or 2 tries)")
    row2 = ("Beacons every 2nd round (Q-values, counters)", "Link estimator from overheard forwards (N1)",
            "Duplicate filters (gating, progress memory)", "Notice handler (N4): cancel copies and retries")
    for k in range(4):
        d.node(f"a{k}", "rect", cx[k], 2.66, w, 0.58, row1[k], size=10)
        d.node(f"b{k}", "rect", cx[k], 3.92, w, 0.66, row2[k], shade=k in (1, 3), size=10)
        d.edge(f"b{k}", "top", f"a{k}", "bottom")
        if k:
            d.edge(f"a{k - 1}", "right", f"a{k}", "left")
    d.node("mac", "rect", 0.85, 5.13, 7.50, 0.36, "MAC: ALOHA or CW (ns-3 UAN module)")
    d.node("phy", "rect", 0.85, 5.77, 7.50, 0.36, "PHY: acoustic modem, 114 dB source level")
    xs = cx[2] + w / 2
    xe = cx[1] + w / 2
    d.line([(xs, 2.00), (xs, 2.27)], name="app to network")
    d.line([(xs, 4.75), (xs, 5.13)], both=True, name="network to MAC")
    d.line([(xs, 5.49), (xs, 5.77)], both=True, name="MAC to PHY")
    d.line([(xe, 5.13), (xe, 4.58)], name="MAC to estimator")
    d.label(xs + 0.08, 2.04, 1.6, 0.20, "packets")
    d.label(xs + 0.08, 4.84, 1.4, 0.20, "send / receive")
    d.label(xe + 0.08, 4.84, 1.6, 0.20, "overheard forwards")
    d.node("buoy", "group", 8.85, 1.22, 2.67, 4.23, "Surface buoy (sink, powered)")
    d.node("sink", "rect", 9.05, 1.66, 2.27, 0.60, "Keep the first copy, send it to shore by radio")
    d.node("notice", "rect", 9.05, 3.92, 2.27, 0.66, "Broadcast a 'delivered' notice, 12 dB louder (N4)",
           shade=True)
    d.node("modem", "rect", 9.05, 4.86, 2.27, 0.36, "Acoustic modem")
    d.node("chan", "rect", 8.85, 5.72, 2.67, 0.46, "Acoustic channel: Thorp loss, noise, fading fitted to sea data",
           size=10)
    d.edge("modem", "right", "sink", "right", via=[(11.42, 5.04), (11.42, 1.96)])
    d.edge("sink", "bottom", "notice", "top")
    d.edge("notice", "bottom", "modem", "top")
    d.line([(9.05, 4.25), (cx[3] + w, 4.25)], dashed=True, name="notice to notice handler")
    d.line([(8.35, 5.95), (8.85, 5.95)], both=True, name="PHY to channel")
    d.line([(10.185, 5.72), (10.185, 5.22)], both=True, name="channel to modem")
    d.label(9.10, 3.00, 1.02, 0.20, "first copy", align="r")
    d.label(0.64, 6.31, 10.6, 0.22, "Shaded: new in this project (N1, N4). Dashed arrow: sent over the acoustic "
                                    "channel. Other boxes: from QLFR or earlier work, credited on slide 10.",
            italic=True)
    return d


def plan_flowchart():
    """How the work will run (timeline slide)."""
    d = Diagram("How the work will run")
    steps = [("survey", "term", "Survey 64 papers, find the gaps"),
             ("repro", "rect", "Reproduce QLFR in Python and ns-3"),
             ("design", "rect", "Design LAQR-E: estimator, lists, retry, notice"),
             ("tune", "rect", "Tune on dev seeds 101–103, then freeze"),
             ("test", "rect", "Test once on unseen seeds 0–9 against 7 baselines")]
    fw, dw, fh, dh = 1.25, 1.45, 0.75, 1.00
    fg = (10.881 - 6 * fw - dw) / 6
    fy = 4.48
    cy = fy + fh / 2
    x = 0.64
    for k, (nid, kind, text) in enumerate(steps):
        d.node(nid, kind, x, fy, fw, fh, text, size=10)
        if k:
            d.edge(steps[k - 1][0], "right", nid, "left")
        x += fw + fg
    d.node("ok", "diamond", x, cy - dh / 2, dw, dh, "Beats QLFR at the same energy?", size=9.5)
    d.edge("test", "right", "ok", "left")
    x += dw + fg
    d.node("write", "term", x, fy, fw, fh, "Write the paper and report", size=10)
    d.edge("ok", "right", "write", "left")
    xd = d.nodes["ok"]["x"] + dw / 2
    x3 = d.nodes["design"]["x"] + fw / 2
    yl = cy + dh / 2 + 0.23
    d.edge("ok", "bottom", "design", "bottom", via=[(xd, yl), (x3, yl)])
    d.label(xd + dw / 2 + 0.05, cy - 0.24, 0.35, 0.2, "Yes", size=10)
    d.label(xd + 0.07, cy + dh / 2 + 0.01, 0.35, 0.2, "No", size=10)
    d.label(x3 + 0.15, yl + 0.03, xd - x3 - 0.3, 0.22, "improve the design, then test again on new seeds",
            italic=True, align="c")
    return d


def estimator_example(x0, y0, W):
    """Worked example of one overheard forward (estimator slide, right half)."""
    d = Diagram("Estimator example")
    d.node("s", "rect", x0 + 1.75, y0 + 0.05, 1.80, 0.48, "Sender S lists 4 candidates", size=11)
    cw, ch, cg = 1.20, 0.90, 0.13
    cx0 = x0 + (W - (4 * cw + 3 * cg)) / 2
    cy = y0 + 1.15
    items = ["Rank 1: no forward heard, so it missed (0)", "Rank 2: no forward heard, so it missed (0)",
             "Rank 3: forwards first, so it got it (1)", "Rank 4: cancelled, unknown, left out"]
    sx, sy = d.port("s", "bottom")
    for k, text in enumerate(items):
        x = cx0 + k * (cw + cg)
        d.node(f"r{k}", "rect", x, cy, cw, ch, text, size=10.5)
        d.line([(sx, sy), (x + cw / 2, cy)], name=f"S to rank {k + 1}")
    return d


# ---------------------------------------------------------------- PowerPoint
def to_slide(d, slide):
    from pptx.dml.color import RGBColor
    from pptx.enum.dml import MSO_LINE_DASH_STYLE
    from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
    from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
    from pptx.oxml.ns import qn
    from pptx.util import Emu, Pt

    def M(v):
        return Emu(int(round(v * 1_000_000)))

    kinds = {"rect": MSO_SHAPE.RECTANGLE, "diamond": MSO_SHAPE.DIAMOND, "term": MSO_SHAPE.ROUNDED_RECTANGLE,
             "group": MSO_SHAPE.RECTANGLE}

    def write(tf, s, size, italic=False, bold=False, align=PP_ALIGN.CENTER, color=INK):
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.alignment = align
        r = p.add_run()
        r.text = s
        r.font.size = Pt(size)
        r.font.italic = italic
        r.font.bold = bold
        r.font.name = FONT
        r.font.color.rgb = RGBColor.from_string(color)

    for nid, n in d.nodes.items():
        sh = slide.shapes.add_shape(kinds[n["kind"]], M(n["x"]), M(n["y"]), M(n["w"]), M(n["h"]))
        sh.name = f"{d.name}: {nid}"
        sh.shadow.inherit = False
        sh.line.width = Pt(1)
        if n["kind"] == "term":
            sh.adjustments[0] = 0.5
        tf = sh.text_frame
        tf.margin_left = tf.margin_right = M(0.05)
        tf.margin_top = tf.margin_bottom = M(0.02)
        if n["kind"] == "group":
            sh.fill.background()
            sh.line.color.rgb = RGBColor.from_string(GROUP)
            sh.line.dash_style = MSO_LINE_DASH_STYLE.DASH
            tf.vertical_anchor = MSO_ANCHOR.TOP
            tf.margin_left = M(0.10)
            tf.margin_top = M(0.04)
            write(tf, n["text"], 11, bold=True, align=PP_ALIGN.LEFT, color=GROUP)
        else:
            sh.line.color.rgb = RGBColor.from_string(INK)
            sh.fill.solid()
            sh.fill.fore_color.rgb = RGBColor.from_string(SHADE if n["shade"] else "FFFFFF")
            tf.vertical_anchor = MSO_ANCHOR.MIDDLE
            if n["kind"] == "diamond":
                tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
            write(tf, n["text"], n["size"])
    for e in d.edges:
        segs = list(zip(e["pts"], e["pts"][1:]))
        for k, ((x1, y1), (x2, y2)) in enumerate(segs):
            con = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, M(x1), M(y1), M(x2), M(y2))
            con.name = f"{d.name}: {e['name']}"
            con.line.color.rgb = RGBColor.from_string(INK)
            con.line.width = Pt(1)
            if e["dashed"]:
                con.line.dash_style = MSO_LINE_DASH_STYLE.DASH
            ln = con.line._get_or_add_ln()
            if e["both"] and k == 0:
                ln.append(ln.makeelement(qn("a:headEnd"), {"type": "triangle", "w": "med", "len": "med"}))
            if k == len(segs) - 1:
                ln.append(ln.makeelement(qn("a:tailEnd"), {"type": "triangle", "w": "med", "len": "med"}))
    for lb in d.labels:
        tb = slide.shapes.add_textbox(M(lb["x"]), M(lb["y"]), M(lb["w"]), M(lb["h"]))
        tb.name = f"{d.name}: label"
        tf = tb.text_frame
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        al = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[lb["align"]]
        write(tf, lb["text"], lb["size"], italic=lb["italic"], align=al, color=LABEL)


# ---------------------------------------------------------------- draw.io
PX = 1_000_000 / 9525  # draw.io pixels per million EMU (96 dpi)


def _q(s):
    return escape(s, {'"': "&quot;"})


def to_drawio(diagrams, path):
    pages = []
    for k, d in enumerate(diagrams):
        cells, n = ['<mxCell id="0"/><mxCell id="1" parent="0"/>'], 0
        base = f"whiteSpace=wrap;html=1;fontFamily={FONT};strokeColor=#{INK};fontColor=#{INK};strokeWidth=1;"
        for nd in d.nodes.values():
            n += 1
            fill = f"#{SHADE}" if nd["shade"] else "#FFFFFF"
            st = {"rect": f"rounded=0;fillColor={fill};",
                  "diamond": f"rhombus;fillColor={fill};",
                  "term": f"rounded=1;arcSize=50;fillColor={fill};",
                  "group": f"rounded=0;fillColor=none;dashed=1;strokeColor=#{GROUP};fontColor=#{GROUP};"
                           "verticalAlign=top;align=left;spacingLeft=8;fontStyle=1;"}[nd["kind"]]
            fs = 15 if nd["kind"] == "group" else round(nd["size"] * 4 / 3)
            cells.append(f'<mxCell id="v{n}" value="{_q(nd["text"])}" style="{base}{st}fontSize={fs};" '
                         f'vertex="1" parent="1"><mxGeometry x="{nd["x"] * PX:.1f}" y="{nd["y"] * PX:.1f}" '
                         f'width="{nd["w"] * PX:.1f}" height="{nd["h"] * PX:.1f}" as="geometry"/></mxCell>')
        for e in d.edges:
            n += 1
            (x1, y1), (x2, y2) = e["pts"][0], e["pts"][-1]
            way = "".join(f'<mxPoint x="{x * PX:.1f}" y="{y * PX:.1f}"/>' for x, y in e["pts"][1:-1])
            st = (f"endArrow=block;endFill=1;html=1;rounded=0;edgeStyle=none;strokeColor=#{INK};strokeWidth=1;"
                  + ("startArrow=block;startFill=1;" if e["both"] else "") + ("dashed=1;" if e["dashed"] else ""))
            cells.append(f'<mxCell id="e{n}" value="" style="{st}" edge="1" parent="1">'
                         f'<mxGeometry relative="1" as="geometry">'
                         f'<mxPoint x="{x1 * PX:.1f}" y="{y1 * PX:.1f}" as="sourcePoint"/>'
                         f'<mxPoint x="{x2 * PX:.1f}" y="{y2 * PX:.1f}" as="targetPoint"/>'
                         + (f'<Array as="points">{way}</Array>' if way else "") + "</mxGeometry></mxCell>")
        for lb in d.labels:
            n += 1
            align = {"l": "left", "c": "center", "r": "right"}[lb["align"]]
            st = (f"text;html=1;whiteSpace=wrap;fontFamily={FONT};fontColor=#{LABEL};"
                  f"fontSize={round(lb['size'] * 4 / 3)};align={align};verticalAlign=top;spacing=0;"
                  + ("fontStyle=2;" if lb["italic"] else ""))
            cells.append(f'<mxCell id="t{n}" value="{_q(lb["text"])}" style="{st}" vertex="1" parent="1">'
                         f'<mxGeometry x="{lb["x"] * PX:.1f}" y="{lb["y"] * PX:.1f}" width="{lb["w"] * PX:.1f}" '
                         f'height="{lb["h"] * PX:.1f}" as="geometry"/></mxCell>')
        pages.append(f'<diagram id="d{k}" name="{_q(d.name)}"><mxGraphModel grid="1" gridSize="10" '
                     f'guides="1" tooltips="1" connect="1" arrows="1" page="1" pageScale="1" pageWidth="1280" '
                     f'pageHeight="720" math="0" shadow="0"><root>{"".join(cells)}</root></mxGraphModel></diagram>')
    with open(path, "w", encoding="utf-8") as f:
        f.write('<mxfile host="app.diagrams.net">' + "".join(pages) + "</mxfile>\n")


def all_diagrams():
    return [architecture(), packet_flowchart(), plan_flowchart()]


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "plan_flowchart.drawio")
    to_drawio(all_diagrams(), out)
    print("wrote", out)
