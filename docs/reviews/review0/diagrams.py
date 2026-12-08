"""The Review 0 diagrams as one draw.io file (plan_flowchart.drawio, one page per diagram).

Every arrow is a draw.io connector attached to its source and target box (nothing floats), and every
Yes / No / note label belongs to its arrow. render_drawio.js exports each page to a PNG with draw.io's
drawing engine (mxGraph); the deck builder places each PNG where the diagram sits on its slide.

Plain flowchart style: rectangles for steps, diamonds for decisions, rounded ends for start and stop,
dashed boxes for the parts of a node, black outlines and arrows, Calibri. Light-blue boxes are new in this
project (N1 estimator, N4 delivery notice); a heavy outline marks a QLFR step we changed; everything
else is from QLFR or credited earlier work.

Coordinates are in millions of EMU (1.0 = 1,000,000 EMU); the slide is 12.192 x 6.858, and draw.io
pixels are EMU / 9525, so a draw.io page lines up with the slide.

    python diagrams.py            write plan_flowchart.drawio (deck) and figures.drawio (paper and report),
                                  and check both

figures.drawio holds the same diagrams redrawn at print size in inches, 8 pt text; render_drawio.js --pdf
exports them to diagrams/print/*.pdf, and the paper_*.pdf files are copied to docs/paper/overleaf/figures/.
"""
import os
import re
import xml.dom.minidom
from xml.sax.saxutils import escape

INK = "#000000"
SHADE = "#DDEBF7"  # light blue: new in this project
GROUP = "#595959"
NOTE = "#404040"
FONT = "Calibri"
PX = 1_000_000 / 9525  # draw.io pixels per million EMU
SIDES = {"top": (0.5, 0.0), "bottom": (0.5, 1.0), "left": (0.0, 0.5), "right": (1.0, 0.5)}


def pt(size):
    return round(size * 4 / 3)  # points -> draw.io font size (pixels at 96 dpi)


class Diagram:
    def __init__(self, name, key, px=PX, group_size=11, label_size=10, arrow=6, inset=0):
        """px: draw.io pixels per coordinate unit (PX for slide units; 96 for inches, used by the print
        figures in the paper and report). group_size / label_size: font of group titles and arrow labels."""
        self.name, self.key, self.px = name, key, px
        self.group_size, self.label_size, self.arrow, self.inset = group_size, label_size, arrow, inset
        self.nodes, self.edges, self.texts = {}, [], []

    def node(self, nid, kind, x, y, w, h, text="", shade=False, size=10.5, parent=None, pad=0.0, arc=50,
             thick=False):
        """pad: text margin on each side as a share of the width (keeps text inside a tall diamond);
        arc: roundness of a start / stop box (50 = half-round ends); thick: heavy outline (changed from QLFR)."""
        assert nid not in self.nodes, nid
        self.nodes[nid] = dict(kind=kind, x=x, y=y, w=w, h=h, text=text, shade=shade, size=size, parent=parent,
                               pad=pad, arc=arc, thick=thick)

    def edge(self, src, dst, exit="bottom", entry="top", via=(), label="", at=-0.5, off=(0, 0),
             both=False, dashed=False, straight=False):
        """Connector from src to dst. exit / entry: a side name or an (fx, fy) point on the box.
        via: corner points (absolute). label: text attached to the connector at position `at`
        (-1 = source end, 1 = target end), shifted by `off` pixels."""
        self.edges.append(dict(src=src, dst=dst, exit=SIDES.get(exit, exit), entry=SIDES.get(entry, entry),
                               via=list(via), label=label, at=at, off=off, both=both, dashed=dashed,
                               straight=straight))

    def at_x(self, nid, x, side):
        """Point on the top or bottom side of a box at absolute x."""
        n = self.nodes[nid]
        return ((x - n["x"]) / n["w"], 0.0 if side == "top" else 1.0)

    def text(self, x, y, w, h, s, size=10, italic=False, align="left"):
        self.texts.append(dict(x=x, y=y, w=w, h=h, s=s, size=size, italic=italic, align=align))

    def legend(self, x, y, label, size=10, sw=0.26, sh=0.16, w=3.0):
        self.node(f"legend_{len(self.nodes)}", "swatch", x, y + (0.22 * sw / 0.26 - sh) / 2, sw, sh, shade=True)
        self.text(x + sw * 0.32 / 0.26, y, w, 0.22 * sw / 0.26, label, size=size)


def column(d, items, x_mid, top, bottom):
    """Stack (id, kind, w, h, text, shade, size) centred on x_mid, spread evenly from top to bottom."""
    gap = (bottom - top - sum(it[3] for it in items)) / (len(items) - 1)
    y = top
    for nid, kind, w, h, text, shade, size in items:
        d.node(nid, kind, x_mid - w / 2, y, w, h, text, shade=shade, size=size)
        y += h + gap
    return gap


# ---------------------------------------------------------------- the diagrams
def packet_flowchart():
    """What a sensor does with each packet: the flowchart of Algorithm 1 (methodology slide)."""
    d = Diagram("Per-packet flowchart (Algorithm 1)", "flowchart")
    mid, sw, dw, dh = 7.62, 2.50, 2.60, 0.50
    column(d, [
        ("start", "term", 2.10, 0.34, "Packet to send (own or relayed)", False, 10.5),
        ("d1", "diamond", dw, dh, "Delivery notice already heard?", True, 10),
        ("p1", "rect", sw, 0.44, "Rank neighbours by Q-value;\ntake the shortest list that reaches ρ", False, 10),
        ("p2", "rect", sw, 0.44, "Broadcast; listed nodes wait by rank\nand the first that has it forwards",
         False, 10),
        ("d2", "diamond", dw, dh, "Forward overheard in time?", False, 10),
        ("d3", "diamond", dw, dh, "Delivery notice heard?", True, 10),
        ("p3", "rect", sw, 0.32, "Count a miss for every listed node", True, 10),
        ("d4", "diamond", dw, dh, "Retry left and no buoy listed?", False, 10),
        ("wait", "rect", sw, 0.32, "Wait a random time", False, 10),
    ], mid, 1.17, 6.36)
    bx = 9.30  # right column: where the branches end

    def right_of(nid, new, kind, w, h, text, shade=False, x=bx):
        n = d.nodes[nid]
        d.node(new, kind, x, n["y"] + n["h"] / 2 - h / 2, w, h, text, shade=shade, size=10)

    right_of("d1", "drop", "term", 2.22, 0.34, "Drop the copy")
    right_of("d2", "upd", "rect", 1.36, 0.56, "Update: forwarder 1, better ranks 0", shade=True)
    right_of("d2", "done", "term", 0.72, 0.34, "Hop done", x=10.80)
    right_of("d3", "stop", "term", 2.22, 0.34, "Stop: delivered, no estimate update")
    right_of("d4", "give", "term", 2.22, 0.34, "Give up")
    yes, no = dict(label="Yes", at=-0.35, off=(0, -9)), dict(label="No", at=-0.1, off=(13, 0))
    d.edge("start", "d1")
    d.edge("d1", "drop", "right", "left", **yes)
    d.edge("d1", "p1", **no)
    d.edge("p1", "p2")
    d.edge("p2", "d2")
    d.edge("d2", "upd", "right", "left", **yes)
    d.edge("upd", "done", "right", "left")
    d.edge("d2", "d3", **no)
    d.edge("d3", "stop", "right", "left", **yes)
    d.edge("d3", "p3", **no)
    d.edge("p3", "d4")
    d.edge("d4", "give", "right", "left", label="No", at=-0.35, off=(0, -9))
    d.edge("d4", "wait", label="Yes", at=-0.1, off=(15, 0))
    loop_x = 6.17
    yw = d.nodes["wait"]["y"] + d.nodes["wait"]["h"] / 2
    y1 = d.nodes["p1"]["y"] + d.nodes["p1"]["h"] / 2
    d.edge("wait", "p1", "left", "left", via=[(loop_x, yw), (loop_x, y1)])
    d.legend(bx, 1.20, "New in this project (N1, N4)")
    return d


def compare_flowchart(d=None, x0=0.64, y0=1.12, W=10.91, H=5.26, lw=3.36, gap=0.25, sw=2.60, bw=2.90,
                      top=0.38, size=10, hd=0.46, hr=0.40, ht=0.34, hs=0.30, foot=0.10):
    """QLFR (base paper) and LAQR-E (ours) side by side, step for step: each LAQR-E step sits on the same row
    as the QLFR step it replaces. Shaded: new in this project (N1, N4); heavy outline: changed from QLFR
    (list length per hop, one retry). Slide units by default; free_sonar-style keyword sizes for print."""
    d = d or Diagram("QLFR and LAQR-E side by side", "compare")
    L, R = x0, x0 + lw + gap                      # the two dashed panels
    rw = W - lw - gap
    d.node("gq", "group", L, y0, lw, H, "QLFR (base paper)")
    d.node("gl", "group", R, y0, rw, H, "LAQR-E (ours)")
    # LAQR-E main column, rows spread evenly; QLFR boxes reuse the same rows
    pad = 0.07 * rw
    mid = R + 0.20 * rw + sw / 2
    bx = mid + sw / 2 + 0.04 * rw                  # right column for the branches
    bw = min(bw, R + rw - 0.012 * W - bx)          # keep the branches inside the panel
    br = (lambda t: t) if d.px != 96 else (lambda t: t.replace("\n", " "))  # print: let the text wrap
    gq = column(d, [
        ("start", "term", sw * 0.85, ht, "Packet to send (own or relayed)", False, size),
        ("d1", "diamond", sw, hd, "Delivery notice already heard?", True, size),
        ("p1", "rect", sw, hr, br("Rank neighbours by Q-value;\ntake the shortest list that reaches ρ"), False,
         size),
        ("p2", "rect", sw, hr, br("Broadcast; listed nodes wait by rank\nand the first that has it forwards"),
         False, size),
        ("d2", "diamond", sw, hd, "Forward overheard in time?", False, size),
        ("d3", "diamond", sw, hd, "Delivery notice heard?", True, size),
        ("p3", "rect", sw, hs, "Count a miss for every listed node", True, size),
        ("d4", "diamond", sw, hd, "Retry left and no buoy listed?", False, size),
        ("wait", "rect", sw, hs, "Wait a random time", False, size),
    ], mid, y0 + top, y0 + H - foot)
    d.nodes["p1"]["thick"] = d.nodes["d4"]["thick"] = d.nodes["wait"]["thick"] = True
    if d.px == 96:
        for n in d.nodes.values():
            if n["kind"] == "diamond":
                n["pad"] = 0.17

    def row(nid):
        n = d.nodes[nid]
        return n["y"] + n["h"] / 2

    def right_of(nid, new, kind, w, h, text, shade=False, x=bx):
        d.node(new, kind, x, row(nid) - h / 2, w, h, text, shade=shade, size=size)

    right_of("d1", "drop", "term", bw * 0.75, ht, "Drop the copy")
    right_of("d2", "upd", "rect", bw * 0.52, hr * 1.25, "Update: forwarder 1, better ranks 0", shade=True)
    right_of("d2", "done", "term", bw * 0.36, ht, "Hop done", x=bx + bw * 0.64)
    right_of("d3", "stop", "term", bw * 0.9, ht, "Stop: delivered (no update)")
    right_of("d4", "give", "term", bw * 0.75, ht, "Give up")
    yes, no = dict(label="Yes", at=-0.35, off=(0, -9)), dict(label="No", at=-0.1, off=(13, 0))
    if d.px == 96:
        yes, no = dict(label="Yes", at=-0.3, off=(0, -7)), dict(label="No", at=-0.2, off=(9, 0))
    d.edge("start", "d1")
    d.edge("d1", "drop", "right", "left", **yes)
    d.edge("d1", "p1", **no)
    d.edge("p1", "p2")
    d.edge("p2", "d2")
    d.edge("d2", "upd", "right", "left", **yes)
    d.edge("upd", "done", "right", "left")
    d.edge("d2", "d3", **no)
    d.edge("d3", "stop", "right", "left", **yes)
    d.edge("d3", "p3", **no)
    d.edge("p3", "d4")
    d.edge("d4", "give", "right", "left", label="No", at=no["at"] - 0.15 if d.px == 96 else -0.35,
           off=yes["off"])
    d.edge("d4", "wait", label="Yes", at=no["at"], off=(no["off"][0] + 1, 0))
    loop_x = R + pad * 0.9
    d.edge("wait", "p1", "left", "left", via=[(loop_x, row("wait")), (loop_x, row("p1"))])

    # QLFR column: the same rows, nothing in the rows LAQR-E adds
    qm, qw = L + lw / 2, min(sw, lw * 0.82)
    for nid, kind, src, text in (
            ("qstart", "term", "start", "Packet to send (own or relayed)"),
            ("q1", "rect", "p1", br("Rank neighbours by Q-value;\ntake the first N (one N for all hops)")),
            ("q2", "rect", "p2", br("Broadcast; listed nodes wait by rank\nand the first that has it forwards")),
            ("qdone", "term", "d2", "Hop done: no check, no retry")):
        n = d.nodes[src]
        w = n["w"] if kind == "term" and src == "start" else qw
        d.node(nid, kind, qm - w / 2, row(src) - n["h"] / 2 if kind != "term" or src == "start"
               else row(src) - ht / 2, w, n["h"] if kind != "term" or src == "start" else ht, text, size=size)
    d.edge("qstart", "q1")
    d.edge("q1", "q2")
    d.edge("q2", "qdone")
    note_y = row("d3") - hd / 2
    d.text(L + 0.06 * lw, note_y, lw * 0.88, row("wait") + hs / 2 - note_y,
           "Once per round: Q-values are updated from residual energy and depth, and the sink makes N longer "
           "or shorter for every hop from the delivery ratio it sees.\n\nNo link estimate, no notice, no retry.",
           size=size, italic=True)
    # legend, top right of the LAQR-E panel
    sw_, sh_ = (0.26, 0.16) if d.px != 96 else (0.22, 0.13)
    ly = y0 + 0.04 * (1 if d.px != 96 else 0.5)
    d.legend(bx, ly, "New in this project (N1, N4)", size=size, sw=sw_, sh=sh_, w=bw * 0.9)
    lh = 0.22 * sw_ / 0.26
    d.node("legend_thick", "swatch", bx, ly + lh * 1.15 + (lh - sh_) / 2, sw_, sh_, thick=True)
    d.nodes["legend_thick"]["shade"] = False
    d.text(bx + sw_ * 0.32 / 0.26, ly + lh * 1.15, bw * 0.9, lh, "Changed from QLFR", size=size)
    return d


def architecture(novelty_slide):
    """Parts of a sensor node and a surface buoy, and what passes between them (own slide)."""
    d = Diagram("System architecture", "architecture")
    d.node("sensor", "group", 0.64, 1.22, 7.91, 4.98, "Sensor node (battery powered, on the seabed or drifting)")
    d.node("app", "rect", 0.85, 1.62, 7.50, 0.38, "Application: sensor readings to send to the surface",
           parent="sensor")
    d.node("net", "group", 0.85, 2.27, 7.50, 2.48, "Network layer: LAQR-E", parent="sensor")
    w = 1.56
    g = (7.20 - 4 * w) / 3
    cx = [1.00 + k * (w + g) for k in range(4)]
    row1 = ("Q-learning ranking of neighbours (as in QLFR)", "Per-hop list length to reach target ρ",
            "Holding-time forwarding by rank", "Retry after a random wait")
    row2 = ("Beacons every 2nd round:\nQ-values and counters", "Link estimator from\noverheard forwards (N1)",
            "Duplicate filters (gating, progress memory)", "Notice handler (N4): cancel copies and retries")
    for k in range(4):
        d.node(f"a{k}", "rect", cx[k], 2.66, w, 0.58, row1[k], size=10, parent="net")
        d.node(f"b{k}", "rect", cx[k], 3.92, w, 0.66, row2[k], shade=k in (1, 3), size=10, parent="net")
        d.edge(f"b{k}", f"a{k}", "top", "bottom")
        if k:
            d.edge(f"a{k - 1}", f"a{k}", "right", "left")
    d.node("mac", "rect", 0.85, 5.13, 7.50, 0.36, "MAC: ALOHA or CW (ns-3 UAN module)", parent="sensor")
    d.node("phy", "rect", 0.85, 5.72, 7.50, 0.36, "PHY: acoustic modem, 114 dB source level", parent="sensor")
    xs, xe = cx[2] + w / 2, cx[1] + w / 2
    d.edge("app", "net", d.at_x("app", xs, "bottom"), d.at_x("net", xs, "top"), label="packets", at=0,
           off=(30, 0))
    d.edge("net", "mac", d.at_x("net", xs, "bottom"), d.at_x("mac", xs, "top"), both=True,
           label="send / receive", at=0, off=(48, 0))
    d.edge("mac", "phy", d.at_x("mac", xs, "bottom"), d.at_x("phy", xs, "top"), both=True)
    d.edge("mac", "b1", d.at_x("mac", xe, "top"), "bottom", label="overheard forwards", at=-0.45, off=(62, 0))
    d.node("buoy", "group", 8.85, 1.22, 2.67, 4.23, "Surface buoy (sink, powered)")
    d.node("sink", "rect", 9.05, 1.66, 2.27, 0.60, "Keep the first copy and send it to shore by radio",
           parent="buoy")
    d.node("notice", "rect", 9.05, 3.92, 2.27, 0.66, "Broadcast a 'delivered' notice, 12 dB louder (N4)",
           shade=True, parent="buoy")
    d.node("modem", "rect", 9.05, 4.86, 2.27, 0.36, "Acoustic modem", parent="buoy")
    d.node("chan", "rect", 8.85, 5.67, 2.67, 0.46, "Acoustic channel: Thorp loss, noise, fading fitted to "
                                                   "sea data", size=10)
    d.edge("modem", "sink", "right", "right", via=[(11.42, 5.04), (11.42, 1.96)], label="received",
           at=0, off=(-30, 0))
    d.edge("sink", "notice", label="first copy", at=0, off=(-38, 0))
    d.edge("notice", "modem")
    d.edge("notice", "b3", "left", "right", dashed=True)
    d.edge("phy", "chan", "right", "left", both=True)
    d.edge("chan", "modem", "top", "bottom", both=True)
    d.legend(0.64, 6.27, "New in this project (N1, N4)")
    d.text(3.55, 6.27, 8.0, 0.22, f"Dashed arrow: sent over the acoustic channel.   Other parts: from QLFR or "
                                  f"earlier work, credited on slide {novelty_slide}.", size=10)
    return d


def plan_flowchart():
    """How the work will run (timeline slide)."""
    d = Diagram("How the work will run", "plan")
    steps = [("survey", "term", "Survey 64 papers,\nfind the gaps"),
             ("repro", "rect", "Reproduce QLFR\nin Python and ns-3"),
             ("design", "rect", "Design LAQR-E:\nestimator, lists,\nretry, notice"),
             ("tune", "rect", "Tune on dev\nseeds 101–103,\nthen freeze"),
             ("test", "rect", "Test once on\nunseen seeds 0–9,\n7 baselines")]
    fw, dw, fh, dh = 1.22, 1.65, 0.75, 1.00
    fg = (10.881 - 6 * fw - dw) / 6
    fy = 4.48
    cy = fy + fh / 2
    x = 0.64
    for k, (nid, kind, text) in enumerate(steps):
        d.node(nid, kind, x, fy, fw, fh, text, size=10.5, arc=30)
        if k:
            d.edge(steps[k - 1][0], nid, "right", "left")
        x += fw + fg
    d.node("ok", "diamond", x, cy - dh / 2, dw, dh, "Beats QLFR at the same energy?", size=10, pad=0.2)
    d.edge("test", "ok", "right", "left")
    x += dw + fg
    d.node("write", "term", x, fy, fw, fh, "Write the paper\nand report", size=10.5, arc=30)
    d.edge("ok", "write", "right", "left", label="Yes", at=0, off=(0, -9))
    xd = d.nodes["ok"]["x"] + dw / 2
    x3 = d.nodes["design"]["x"] + fw / 2
    yl = cy + dh / 2 + 0.24
    d.edge("ok", "design", "bottom", "bottom", via=[(xd, yl), (x3, yl)],
           label="No: improve the design, then test again on new seeds", at=0, off=(0, 10))
    return d


def estimator_example(x0, y0, W):
    """Worked example of one overheard forward (estimator slide, right half)."""
    d = Diagram("Estimator example", "estimator")
    d.node("s", "rect", x0 + W / 2 - 1.05, y0 + 0.05, 2.10, 0.46, "Sender S lists 4 candidates", size=11)
    cw, ch, cg = 1.20, 0.92, 0.13
    cx0 = x0 + (W - (4 * cw + 3 * cg)) / 2
    items = ["Rank 1: no forward heard, so it missed (0)", "Rank 2: no forward heard, so it missed (0)",
             "Rank 3: forwards first, so it got it (1)", "Rank 4: cancelled, unknown, left out"]
    for k, text in enumerate(items):
        d.node(f"r{k}", "rect", cx0 + k * (cw + cg), y0 + 1.05, cw, ch, text, size=10.5)
        d.edge("s", f"r{k}")
    return d


def free_sonar(x0, y0, W, size=10, h=0.74, g=0.26, rg=0.30, note=0.40, d=None):
    """Free sonar (N5): the two echoes that give a sender a range at no cost. Two rows of four steps; the
    last column is wider so that each formula stays on one line."""
    d = d or Diagram("Free sonar (N5)", "sonar", inset=5)
    w = (W - 3 * g) / 4.5
    ws = [w, w, w, 1.5 * w]
    rows = [
        [("f0", "Sender $i$ sends the packet at $t_0$, listing $c_0$, $c_1$, $c_2$, ..."),
         ("f1", "Listed node $c_m$ (rank $m$) decodes it and holds it for $k$·$m$"),
         ("f2", "$c_m$ forwards; $i$ hears it at $t_1$ (it listens for this anyway)"),
         ("f3", "Range to $c_m$:\n$d$ = $c$ ($t_1$ − $t_0$ − $k$·$m$ − 2$T$) / 2")],
        [("n0", "The buoy decodes $i$'s copy (buoys have GPS)"),
         ("n1", "1 ms later it sends the delivery notice, naming $i$"),
         ("n2", "$i$ hears the notice at $t_1$"),
         ("n3", "Range to the buoy:\n$d$ = $c$ ($t_1$ − $t_0$ − 1 ms − $T$ − $T_n$) / 2")],
    ]
    for r, row in enumerate(rows):
        x = x0
        for k, (nid, text) in enumerate(row):
            d.node(nid, "rect", x, y0 + r * (h + rg), ws[k], h, text, shade=k == 3, size=size)
            x += ws[k] + g
            if k:
                d.edge(row[k - 1][0], nid, "right", "left")
    d.text(x0, y0 + 2 * h + rg + 0.04, W, note, "$c$: speed of sound (1,500 m/s);  $k$: holding step (0.15 s);  "
           "$T$, $T_n$: airtime of a data packet and of a notice." + ("  " if note < 0.3 else "\n") +
           "No clock synchronisation, no extra packet, no extra byte.", size=size - 1)
    return d


# ---------------------------------------------------------------- print versions (paper and report)
# Same diagrams, redrawn at their printed size in inches (1 unit = 96 draw.io px), 8 pt text, so that
# nothing is scaled when LaTeX places them: the architecture and plan fit the report's 6.69 in text
# width and the paper's 7.16 in; the flowchart and the example fit one paper column (3.5 in).
PRINT = dict(px=96, group_size=8, label_size=7.5, arrow=5, inset=3)  # inset: text margin in px
FS = 8  # box text, points


def architecture_print(tags):
    """tags: True writes N1 / N4 on the new parts (report); False leaves them out (paper)."""
    d = Diagram("Print: system architecture", "architecture_print", **PRINT)
    n1, n4 = (" (N1)", " (N4)") if tags else ("", "")
    d.node("sensor", "group", 0, 0, 4.75, 3.60, "Sensor node (battery powered, on the seabed or drifting)")
    d.node("app", "rect", 0.10, 0.26, 4.55, 0.26, "Application: sensor readings to send to the surface",
           size=FS, parent="sensor")
    d.node("net", "group", 0.10, 0.78, 4.55, 1.76, "Network layer: LAQR-E", parent="sensor")
    w, g = 0.99, 0.12
    cx = [0.22 + k * (w + g) for k in range(4)]
    row1 = ("Q-learning ranking of neighbours (as in QLFR)", "Per-hop list length to reach target ρ",
            "Holding-time forwarding by rank", "One retry after a random wait")
    row2 = ("Beacons every 2nd round; state also in data headers", "Link estimator from overheard forwards" + n1,
            "Duplicate filters (gating, progress memory)", "Notice handler" + n4 + ": cancel copies and retries")
    for k in range(4):
        d.node(f"a{k}", "rect", cx[k], 1.10, w, 0.46, row1[k], size=FS, parent="net")
        d.node(f"b{k}", "rect", cx[k], 1.92, w, 0.50, row2[k], shade=k in (1, 3), size=FS, parent="net")
        d.edge(f"b{k}", f"a{k}", "top", "bottom")
        if k:
            d.edge(f"a{k - 1}", f"a{k}", "right", "left")
    d.node("mac", "rect", 0.10, 2.82, 4.55, 0.24, "MAC: ALOHA or CW (ns-3 UAN module)", size=FS, parent="sensor")
    d.node("phy", "rect", 0.10, 3.26, 4.55, 0.24, "PHY: acoustic modem, 114 dB source level", size=FS,
           parent="sensor")
    xs, xe = cx[2] + w / 2, cx[1] + w / 2
    d.edge("app", "net", d.at_x("app", xs, "bottom"), d.at_x("net", xs, "top"), label="packets", at=0,
           off=(20, 0))
    d.edge("net", "mac", d.at_x("net", xs, "bottom"), d.at_x("mac", xs, "top"), both=True,
           label="send / receive", at=0, off=(32, 0))
    d.edge("mac", "phy", d.at_x("mac", xs, "bottom"), d.at_x("phy", xs, "top"), both=True)
    d.edge("mac", "b1", d.at_x("mac", xe, "top"), "bottom", label="overheard forwards", at=-0.3, off=(45, 0))
    d.node("buoy", "group", 4.90, 0, 1.70, 2.96, "Surface buoy (sink, powered)")
    d.node("sink", "rect", 5.00, 0.30, 1.40, 0.40, "Keep the first copy and send it to shore by radio", size=FS,
           parent="buoy")
    d.node("notice", "rect", 5.00, 1.92, 1.40, 0.50, "Broadcast a 'delivered' notice, 12 dB louder" + n4,
           shade=True, size=FS, parent="buoy")
    d.node("modem", "rect", 5.00, 2.62, 1.40, 0.24, "Acoustic modem", size=FS, parent="buoy")
    d.node("chan", "rect", 4.90, 3.16, 1.70, 0.44, "Acoustic channel: Thorp loss, noise, fading fitted to sea data",
           size=FS)
    d.edge("modem", "sink", "right", "right", via=[(6.50, 2.74), (6.50, 0.50)], label="received", at=0,
           off=(-22, 0))
    d.edge("sink", "notice", label="first copy", at=0, off=(-26, 0))
    d.edge("notice", "modem")
    d.edge("notice", "b3", "left", "right", dashed=True)
    d.edge("phy", "chan", "right", "left", both=True)
    d.edge("chan", "modem", d.at_x("chan", 5.70, "top"), "bottom", both=True)
    d.legend(0, 3.74, "New in this " + ("project" if tags else "paper"), size=FS, sw=0.22, sh=0.13, w=1.6)
    d.text(1.75, 3.74, 4.85, 0.19, "Dashed arrow: sent over the acoustic channel.   Other parts: from QLFR or "
                                   "earlier work.", size=FS)
    return d


def packet_flowchart_print(tags):
    d = Diagram("Print: per-packet flowchart", "flowchart_print", **PRINT)
    x0, sw, bx = 0.18, 1.58, 2.00
    mid = x0 + sw / 2
    column(d, [
        ("start", "term", sw, 0.36, "Packet to send (own or relayed)", False, FS),
        ("d1", "diamond", sw, 0.54, "Delivery notice already heard?", True, FS),
        ("p1", "rect", sw, 0.44, "Rank neighbours by Q-value; take the shortest list that reaches ρ", False, FS),
        ("p2", "rect", sw, 0.44, "Broadcast; listed nodes wait by rank and the first that has it forwards",
         False, FS),
        ("d2", "diamond", sw, 0.54, "Forward overheard in time?", False, FS),
        ("d3", "diamond", sw, 0.54, "Delivery notice heard?", True, FS),
        ("p3", "rect", sw, 0.32, "Count a miss for every listed node", True, FS),
        ("d4", "diamond", sw, 0.54, "Retry left and no buoy listed?", False, FS),
        ("wait", "rect", sw, 0.26, "Wait a random time", False, FS),
    ], mid, 0, 5.24)

    for nid, n in d.nodes.items():
        if n["kind"] == "diamond":
            n["pad"] = 0.18

    def right_of(nid, new, kind, w, h, text, shade=False, x=bx):
        n = d.nodes[nid]
        d.node(new, kind, x, n["y"] + n["h"] / 2 - h / 2, w, h, text, shade=shade, size=FS)

    right_of("d1", "drop", "term", 1.00, 0.26, "Drop the copy")
    right_of("d2", "upd", "rect", 0.82, 0.46, "Update: forwarder 1, better ranks 0", shade=True)
    right_of("d2", "done", "term", 0.38, 0.26, "Done", x=2.97)
    right_of("d3", "stop", "term", 1.35, 0.36, "Stop: delivered, no estimate update")
    right_of("d4", "give", "term", 1.00, 0.26, "Give up")
    yes, no = dict(label="Yes", at=-0.3, off=(0, -7)), dict(label="No", at=-0.2, off=(9, 0))
    d.edge("start", "d1")
    d.edge("d1", "drop", "right", "left", **yes)
    d.edge("d1", "p1", **no)
    d.edge("p1", "p2")
    d.edge("p2", "d2")
    d.edge("d2", "upd", "right", "left", **yes)
    d.edge("upd", "done", "right", "left")
    d.edge("d2", "d3", **no)
    d.edge("d3", "stop", "right", "left", **yes)
    d.edge("d3", "p3", **no)
    d.edge("p3", "d4")
    d.edge("d4", "give", "right", "left", label="No", at=-0.3, off=(0, -7))
    d.edge("d4", "wait", label="Yes", at=-0.2, off=(10, 0))
    loop_x = 0.06
    yw = d.nodes["wait"]["y"] + d.nodes["wait"]["h"] / 2
    y1 = d.nodes["p1"]["y"] + d.nodes["p1"]["h"] / 2
    d.edge("wait", "p1", "left", "left", via=[(loop_x, yw), (loop_x, y1)])
    d.legend(bx, 0.03, "New in this " + ("project" if tags else "paper"), size=FS, sw=0.22, sh=0.13, w=1.07)
    return d


def estimator_example_print(paper):
    """paper: the paper's notation (sender i, candidates c_0..c_3, records y); else the deck's wording."""
    d = Diagram("Print: estimator example", "estimator_print", **PRINT)
    if paper:
        top = "Sender $i$ broadcasts with list ($c_0$, $c_1$, $c_2$, $c_3$)"
        items = ["$c_0$: no forward heard, so it missed: $y$ = 0", "$c_1$: no forward heard, so it missed: $y$ = 0",
                 "$c_2$: forwards first, so it received: $y$ = 1", "$c_3$: suppressed,\nso its outcome\nis censored"]
    else:
        top = "Sender S lists 4 candidates"
        items = ["Rank 1: no forward heard, so it missed (0)", "Rank 2: no forward heard, so it missed (0)",
                 "Rank 3: forwards first, so it got it (1)", "Rank 4:\ncancelled, so\nunknown and\nleft out"]
    W, cw, cg = 3.45, 0.80, 0.0833
    d.node("s", "rect", W / 2 - 1.15, 0, 2.30, 0.28, top, size=FS)
    for k, text in enumerate(items):
        d.node(f"r{k}", "rect", k * (cw + cg), 0.66, cw, 0.66, text, size=FS)
        d.edge("s", f"r{k}")
    return d


def plan_flowchart_print():
    """Two rows (the second runs right to left), so the text stays at 8 pt in the report's width; the
    'No' loop is then one straight arrow back up to the design step."""
    d = Diagram("Print: how the work will run", "plan_print", **PRINT)
    w, g, h = 1.30, 0.42, 0.46
    x = [k * (w + g) for k in range(4)]
    row1 = [("survey", "term", "Survey 64 papers, find the gaps"),
            ("repro", "rect", "Reproduce QLFR in Python and ns-3"),
            ("design", "rect", "Design LAQR-E: estimator, lists, retry, notice"),
            ("tune", "rect", "Tune on dev seeds\n101–103, then freeze")]
    for k, (nid, kind, text) in enumerate(row1):
        d.node(nid, kind, x[k], 0, w, h, text, size=FS, arc=40)
        if k:
            d.edge(row1[k - 1][0], nid, "right", "left")
    dh = 0.80
    cy = 1.00 + dh / 2
    d.node("ok", "diamond", x[2], 1.00, w, dh, "Beats QLFR at the same energy?", size=FS, pad=0.2)
    d.node("test", "rect", x[3], cy - h / 2, w, h, "Test once on unseen\nseeds 0–9 against\n7 baselines", size=FS)
    d.node("write", "term", x[1], cy - h / 2, w, h, "Write the paper and report", size=FS, arc=40)
    d.edge("tune", "test")
    d.edge("test", "ok", "left", "right")
    d.edge("ok", "write", "left", "right", label="Yes", at=0, off=(0, -7))
    d.edge("ok", "design", "top", "bottom", label="No: improve the design,\nthen test again on new seeds", at=0,
           off=(-62, 0))
    return d


def free_sonar_print():
    d = Diagram("Print: free sonar", "sonar_print", **PRINT)
    return free_sonar(0, 0, 6.60, size=FS, h=0.50, g=0.22, rg=0.16, note=0.17, d=d)


def compare_flowchart_print():
    d = Diagram("Print: QLFR and LAQR-E side by side", "compare_print", **PRINT)
    return compare_flowchart(d, x0=0, y0=0, W=6.60, H=5.30, lw=1.85, gap=0.12, sw=1.85, bw=1.70, top=0.42,
                             size=FS, hd=0.56, hr=0.44, ht=0.30, hs=0.27, foot=0.06)


def print_diagrams():
    """Pages of figures.drawio: the paper's three figures, then the report's."""
    ds = [architecture_print(False), packet_flowchart_print(False), estimator_example_print(True),
          architecture_print(True), compare_flowchart_print(), estimator_example_print(False),
          plan_flowchart_print(), free_sonar_print()]
    keys = ["paper_architecture", "paper_flowchart", "paper_estimator", "report_architecture",
            "report_compare", "report_estimator", "report_plan", "report_sonar"]
    for d, k in zip(ds, keys):
        d.key, d.name = k, k.replace("_", ": ", 1).replace("_", " ")
    return ds


# ---------------------------------------------------------------- draw.io file
def _q(s):
    """Attribute text; a newline in a label becomes a line break in draw.io, and $c_0$ / $i$ become an
    italic variable (with a subscript), as in the paper's notation."""
    s = escape(s, {'"': "&quot;"}).replace("\n", "&lt;br&gt;")
    s = re.sub(r"\$(\w)_(\w+)\$", r"&lt;i&gt;\1&lt;/i&gt;&lt;sub&gt;\2&lt;/sub&gt;", s)
    return re.sub(r"\$(\w)\$", r"&lt;i&gt;\1&lt;/i&gt;", s)


def _style(d, n):
    base = f"whiteSpace=wrap;html=1;fontFamily={FONT};fontSize={pt(n['size'])};fontColor={INK};" \
           f"strokeColor={INK};strokeWidth=1;"
    if d.inset and n["kind"] in ("rect", "term") and not n["pad"]:
        m = d.inset * (2 if n["kind"] == "term" else 1)  # rounded ends need more room
        base += f"spacingLeft={m};spacingRight={m};"
    if n["pad"]:
        base += f"spacingLeft={n['pad'] * n['w'] * d.px:.0f};spacingRight={n['pad'] * n['w'] * d.px:.0f};"
    fill = SHADE if n["shade"] else "#FFFFFF"
    if n.get("thick"):
        base = base.replace("strokeWidth=1;", "strokeWidth=2.5;")
    return base + {
        "rect": f"rounded=0;fillColor={fill};",
        "diamond": f"shape=rhombus;perimeter=rhombusPerimeter;fillColor={fill};",
        "term": f"rounded=1;arcSize={n['arc']};fillColor={fill};",
        "swatch": f"rounded=0;fillColor={fill};",
        "group": f"rounded=0;fillColor=none;dashed=1;strokeColor={GROUP};fontColor={GROUP};fontSize={pt(d.group_size)};"
                 "fontStyle=1;verticalAlign=top;align=left;spacingLeft=8;spacingTop=2;container=1;"
                 "collapsible=0;",
    }[n["kind"]]


def page_xml(d):
    PX = d.px
    ids = {nid: f"{d.key}-{nid}" for nid in d.nodes}
    cells = ['<mxCell id="0"/>', '<mxCell id="1" parent="0"/>']

    def depth(nid):
        p = d.nodes[nid]["parent"]
        return 0 if p is None else 1 + depth(p)

    for nid in sorted(d.nodes, key=lambda k: (d.nodes[k]["kind"] != "group", depth(k))):
        n = d.nodes[nid]
        px, py, parent = n["x"], n["y"], "1"
        if n["parent"]:
            p = d.nodes[n["parent"]]
            px, py, parent = n["x"] - p["x"], n["y"] - p["y"], ids[n["parent"]]
        cells.append(f'<mxCell id="{ids[nid]}" value="{_q(n["text"])}" style="{_style(d, n)}" vertex="1" '
                     f'parent="{parent}"><mxGeometry x="{px * PX:.1f}" y="{py * PX:.1f}" '
                     f'width="{n["w"] * PX:.1f}" height="{n["h"] * PX:.1f}" as="geometry"/></mxCell>')
    for k, e in enumerate(d.edges):
        (ex, ey), (nx, ny) = e["exit"], e["entry"]
        st = ("edgeStyle=none;" if e["straight"] else "edgeStyle=orthogonalEdgeStyle;orthogonalLoop=1;") + \
             f"rounded=0;html=1;endArrow=block;endFill=1;endSize={d.arrow};strokeColor={INK};strokeWidth=1;" \
             f"fontFamily={FONT};fontSize={pt(d.label_size)};fontColor={NOTE};labelBackgroundColor=none;" \
             f"exitX={ex:.4f};exitY={ey:.4f};exitDx=0;exitDy=0;entryX={nx:.4f};entryY={ny:.4f};entryDx=0;" \
             "entryDy=0;" + (f"startArrow=block;startFill=1;startSize={d.arrow};" if e["both"] else "") + \
             ("dashed=1;" if e["dashed"] else "")
        pts = "".join(f'<mxPoint x="{x * PX:.1f}" y="{y * PX:.1f}"/>' for x, y in e["via"])
        cells.append(f'<mxCell id="{d.key}-e{k}" value="{_q(e["label"])}" style="{st}" edge="1" parent="1" '
                     f'source="{ids[e["src"]]}" target="{ids[e["dst"]]}">'
                     f'<mxGeometry x="{e["at"]}" relative="1" as="geometry">'
                     + (f'<Array as="points">{pts}</Array>' if pts else "")
                     + f'<mxPoint x="{e["off"][0]}" y="{e["off"][1]}" as="offset"/></mxGeometry></mxCell>')
    for k, t in enumerate(d.texts):
        st = (f"text;html=1;whiteSpace=wrap;fillColor=none;strokeColor=none;fontFamily={FONT};"
              f"fontSize={pt(t['size'])};fontColor={NOTE};align={t['align']};verticalAlign=middle;spacing=0;"
              + ("fontStyle=2;" if t["italic"] else ""))
        cells.append(f'<mxCell id="{d.key}-t{k}" value="{_q(t["s"])}" style="{st}" vertex="1" parent="1">'
                     f'<mxGeometry x="{t["x"] * PX:.1f}" y="{t["y"] * PX:.1f}" width="{t["w"] * PX:.1f}" '
                     f'height="{t["h"] * PX:.1f}" as="geometry"/></mxCell>')
    return (f'<mxGraphModel dx="1280" dy="720" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" '
            f'arrows="1" fold="1" page="1" pageScale="1" pageWidth="1280" pageHeight="720" math="0" shadow="0">'
            f'<root>{"".join(cells)}</root></mxGraphModel>')


def check(d):
    """Every connector is attached at both ends and runs in straight horizontal / vertical pieces; no two
    boxes overlap; every box sits inside its dashed group."""
    for e in d.edges:
        assert e["src"] in d.nodes and e["dst"] in d.nodes, e
        for (fx, fy) in (e["exit"], e["entry"]):
            assert (fx in (0.0, 1.0) and 0 <= fy <= 1) or (fy in (0.0, 1.0) and 0 <= fx <= 1), (d.name, e)
        a, b = d.nodes[e["src"]], d.nodes[e["dst"]]
        p0 = (a["x"] + e["exit"][0] * a["w"], a["y"] + e["exit"][1] * a["h"])
        p1 = (b["x"] + e["entry"][0] * b["w"], b["y"] + e["entry"][1] * b["h"])
        pts = [p0, *e["via"], p1]
        (ex, ey), (nx, ny) = e["exit"], e["entry"]
        q, r = pts[1], pts[-2]
        outward = {(0.5, 1.0): q[1] > p0[1], (0.5, 0.0): q[1] < p0[1], (1.0, 0.5): q[0] > p0[0],
                   (0.0, 0.5): q[0] < p0[0]}
        side = (0.5 if ey in (0.0, 1.0) else ex, ey if ey in (0.0, 1.0) else 0.5)
        assert outward[side], (d.name, e["src"], e["dst"], "arrow leaves into its own box")
        side = (0.5 if ny in (0.0, 1.0) else nx, ny if ny in (0.0, 1.0) else 0.5)
        inward = {(0.5, 1.0): r[1] > p1[1], (0.5, 0.0): r[1] < p1[1], (1.0, 0.5): r[0] > p1[0],
                  (0.0, 0.5): r[0] < p1[0]}
        assert inward[side], (d.name, e["src"], e["dst"], "arrow enters from inside the box")
        straight = all(abs(x1 - x2) < 1e-6 or abs(y1 - y2) < 1e-6 for (x1, y1), (x2, y2) in zip(pts, pts[1:]))
        fan = "estimator" in d.key  # the example's arrows fan out from S (draw.io routes them as a tree)
        assert straight or fan, (d.name, e["src"], e["dst"], "bent segment")
    for nid, n in d.nodes.items():
        if n["parent"]:
            p = d.nodes[n["parent"]]
            assert p["x"] <= n["x"] and n["x"] + n["w"] <= p["x"] + p["w"] and p["y"] <= n["y"] \
                and n["y"] + n["h"] <= p["y"] + p["h"], (d.name, nid, "outside its group")
    boxes = [k for k, n in d.nodes.items() if n["kind"] != "group"]
    for i, a in enumerate(boxes):
        for b in boxes[i + 1:]:
            na, nb = d.nodes[a], d.nodes[b]
            overlap = (na["x"] < nb["x"] + nb["w"] and nb["x"] < na["x"] + na["w"]
                       and na["y"] < nb["y"] + nb["h"] and nb["y"] < na["y"] + na["h"])
            assert not overlap, (d.name, a, b, "boxes overlap")


def write_drawio(diagrams, path):
    for d in diagrams:
        check(d)
    pages = "".join(f'<diagram id="{d.key}" name="{_q(d.name)}">{page_xml(d)}</diagram>' for d in diagrams)
    text = f'<mxfile host="app.diagrams.net" type="device">{pages}</mxfile>\n'
    xml.dom.minidom.parseString(text)  # well-formed
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


# where diagrams sit: the estimator example fills the template's diagram area on the estimator slide
EST_AREA = (6.21792, 1.32588, 5.30352)
SONAR_AREA = (0.64008, 1.32588, 6.90000)  # the free-sonar slide: diagram above the results table
NOVELTY_SLIDE = 12


def all_diagrams():
    return [architecture(NOVELTY_SLIDE), packet_flowchart(), compare_flowchart(), plan_flowchart(),
            estimator_example(*EST_AREA), free_sonar(*SONAR_AREA)]


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "plan_flowchart.drawio")
    ds = all_diagrams()
    write_drawio(ds, out)
    print("wrote", out, "pages:", ", ".join(d.name for d in ds))
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "figures.drawio")
    ds = print_diagrams()
    write_drawio(ds, out)
    print("wrote", out, "pages:", ", ".join(d.name for d in ds))
