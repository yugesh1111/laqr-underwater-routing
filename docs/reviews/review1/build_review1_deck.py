"""Build the First Review deck: the ns-3 implementation of LAQR-E v4, its tests, and the base paper's own tests.

Input:  ../review0/Review0_LAQR-E.pptx            (VIT SENSE template look: title slide, framed content slide,
                                                   references slide; rebuilt by build_review0_deck.py)
        ../../literature_survey/paper_notes/mac_check.json   (MAC check of the 29 routing papers)
        ../../../ns3_port/results/ns3_summary_v4.md          (LAQR-E v4: every test, docs/36)
        ../../../ns3_port/results/ns3_paper_tests.csv, ns3_summary_paper_tests.md   (the base paper's tests, docs/37)
        ../../../ns3_port/results/ns3_summary_headline20.md, ns3_summary_fair.md    (earlier versions, slide 9)
        ../../../qlfr_repro/paper_digitized.py     (QLFR's curves read from the paper's figures)
        figures/*.png                              (node_types.png: scripts/plot_node_types.py on an ns-3 trace;
                                                   netanim_pair.png, terminal_results.png: stills of the demo recording)
Output: Review1_LAQR-E.pptx (speaker notes on each slide)

Run:  python docs/reviews/review1/build_review1_deck.py   (needs python-pptx and Pillow)
Every number on the slides is read from the files above, or checked against them by an assert.
"""
import copy
import csv
import json
import os
import re
import statistics as st
import sys
from collections import defaultdict

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION, XL_MARKER_STYLE
from pptx.enum.dml import MSO_LINE
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Pt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "review0"))
import build_review0_deck as r0  # noqa: E402  (helpers, bibliography and title)

from build_review0_deck import (  # noqa: E402
    ALT, BLACK, GREY, NAVY, WHITE, add_table, c, new_slide, set_notes, set_text, shape, text_box)

REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
RESULTS = os.path.join(REPO, "ns3_port", "results")
NOTES = os.path.join(REPO, "docs", "literature_survey", "paper_notes")
FIG = os.path.join(HERE, "figures")
SRC = os.path.join(HERE, "..", "review0", "Review0_LAQR-E.pptx")
OUT = os.path.join(HERE, "Review1_LAQR-E.pptx")
sys.path.insert(0, os.path.join(REPO, "qlfr_repro"))
import paper_digitized as PD  # noqa: E402

TEAL = RGBColor(0x0B, 0x72, 0x85)
SLATE = RGBColor(0x8A, 0x94, 0xA0)
GOLD = RGBColor(0xC9, 0x8A, 0x00)
RED = RGBColor(0xC0, 0x39, 0x2B)
GREEN = RGBColor(0xC6, 0xEF, 0xCE)
PALE = RGBColor(0xFF, 0xF2, 0xCC)
SHADE = RGBColor(0xDD, 0xEB, 0xF7)
LIGHT = RGBColor(0xE8, 0xEC, 0xF7)

X0, Y0, W0 = 548640, 1150000, 11094720   # content area under the slide title
NB = "\u2060"   # word joiner: keeps a range such as 1.37–2.08 on one line
r0.BIB.update({
    "DBR-ref": 31,
    "Heidemann": "J. Heidemann, M. Stojanovic, and M. Zorzi, “Underwater sensor networks: applications, advances and "
                 "challenges,” Philosophical Transactions of the Royal Society A, vol. 370, no. 1958, pp. 158–175, 2012.",
})

# The slides in order: key -> title. Slide numbers in the text come from here and are checked at the end.
ORDER = [
    ("title", None),
    ("problem", "Problem Statement"),
    ("solution", "Proposed Solution: LAQR-E v4 and Current Status"),
    ("abbrev", "Abbreviations and Keywords"),
    ("novelty", "Novelties of LAQR-E v4 and the Measured Gain of Each"),
    ("objectives", "Objectives (Review 0) and Their Status"),
    ("survey", "Literature Gap: Collisions in Routing-Paper Simulations"),
    ("arch", "System Architecture of LAQR-E v4: Sensor Node and Buoy"),
    ("stack", "Tech Stack: ns-3.44 Layers and Classes Used"),
    ("mac", "MAC Layer: Why ALOHA, Checked With Carrier Sensing"),
    ("steps", "LAQR-E v4 Algorithm: Steps and Code Functions"),
    ("versions", "Protocol Evolution: LAQR-E (Review 0) to LAQR-E v4"),
    ("params", "Simulation Parameters and Reasons: Our Tests vs QLFR (2021)"),
    ("move", "Node Mobility: Fixed and Moving Nodes, as in QLFR (2021)"),
    ("baselines", "Baseline Protocols: What Each Is and Why It Is Compared"),
    ("reproduce", "Re-implementation Check: Our QLFR vs the Paper's Figures"),
    ("method", "Training and Testing Protocol: No Tuning on Test Data"),
    ("testplan", "Test Plan: What Each Test Checks and Why"),
    ("main", "Main Result: Packet Delivery Ratio, LAQR-E v4 vs QLFR"),
    ("addons", "Gain Attribution: QLFR Given the Same Recovery Add-ons"),
    ("parts", "Ablation Study: Contribution of Each LAQR-E v4 Component"),
    ("learning", "Where Q-Learning Helps: Few Sinks, Short Candidate Lists"),
    ("pt_set", "Base-Paper Tests: QLFR (2021) Settings in ns-3"),
    ("pt_pdr", "Base-Paper Tests: PDR and Throughput vs Number of Nodes"),
    ("pt_cost", "Base-Paper Tests: Delay, Energy and Network Lifetime"),
    ("pt_kv", "Base-Paper Tests: Effect of Holding Step k and Speed v"),
    ("sea", "Measured Sea Channels: 7 Recording Sites Replayed in ns-3"),
    ("claims", "Contributions and Supporting Evidence"),
    ("costs", "Limitations and Trade-offs"),
    ("repro", "Repository, NetAnim Files and How Each Result Is Made"),
    ("journal", "Publication Plan and Journal Readiness"),
    ("demo", "Demonstration: ns-3 Simulation and NetAnim Visualisation"),
    ("timeline", "Project Timeline"),
    ("refs", None),
]
NUM = {k: i + 1 for i, (k, _) in enumerate(ORDER)}


def sl(*keys):
    """'slide 15' or 'slides 19–21' for the given keys."""
    n = sorted(NUM[k] for k in keys)
    return f"slide {n[0]}" if len(n) == 1 else f"slides {n[0]}–{n[-1]}"


# ------------------------------------------------------------------ data
def md_tables(path):
    """Pipe tables in a markdown file: {heading: [rows of all tables under it]} (header rows included)."""
    out, head, rows = {}, None, []
    for ln in open(path, encoding="utf-8"):
        s = ln.strip()
        if s.startswith("#"):
            if rows:
                out[head] = rows
            head, rows = s.lstrip("# ").strip(), []
        elif s.startswith("|") and not set(s) <= set("|-: "):
            rows.append([x.strip().strip("*") for x in s.strip("|").split("|")])
    if rows:
        out[head] = rows
    return out


def md_blocks(path):
    """{heading: [table, ...]}: each table is its own list of rows, header first, '**' removed."""
    out, head, cur = defaultdict(list), None, None
    for ln in open(path, encoding="utf-8"):
        s = ln.strip()
        if s.startswith("#"):
            head, cur = s.lstrip("# ").strip(), None
        elif s.startswith("|"):
            if set(s) <= set("|-: "):
                continue
            if cur is None:
                cur = []
                out[head].append(cur)
            cur.append([x.strip().replace("**", "") for x in s.strip("|").split("|")])
        else:
            cur = None
    return out


def pm(cell):
    """'+14.8 ± 0.6' -> (14.8, 0.6)."""
    a, b = cell.replace("**", "").split("±")
    return float(a), float(b)


def minus(t):
    return t.replace("-", "−")


def dash(t):
    """'0.65-1.14×' -> '0.65–1.14×' (a range, not a minus sign)."""
    return t.replace("-", "–")


def hl(cell):
    """'16 / 0' -> (16, 0)."""
    a, b = cell.split(" / ")
    return int(a), int(b)


def pct(cell):
    """'99.6%, 1.21 s' -> (99.6, 1.21)."""
    a, b = cell.split(",")
    return float(a.strip().rstrip("%")), float(b.strip().rstrip("s").strip())


Q, O, B = "QLFR (base paper)", "LAQR-E v4 (ours)", "DBR"
DRAFT = os.environ.get("DRAFT") == "1"   # layout check before every rerun is in: older QLFR rows stand in, marked on the slides


def paper_tests():
    """Means over seeds per (k, v, protocol, nodes) of the base paper's tests. QLFR's rows come from its rerun with the paper's
    P_th = 0.95 (ns3_paper_tests_qlfr_pth095.csv); the first run (ns3_paper_tests.csv) used 0.90 by mistake."""
    rows = list(csv.DictReader(open(os.path.join(RESULTS, "ns3_paper_tests.csv"))))
    p95 = os.path.join(RESULTS, "ns3_paper_tests_qlfr_pth095.csv")
    new = list(csv.DictReader(open(p95))) if os.path.exists(p95) else []
    if len(new) == 450:
        rows = [r for r in rows if r["protocol"] != Q] + new
    else:
        assert DRAFT, f"QLFR with P_th 0.95: {len(new)} of 450 runs"
    grp = defaultdict(list)
    for r in rows:
        grp[(float(r["k_s"]), float(r["speed_mps"]), r["protocol"], int(r["nodes"]))].append(r)
    keys = ("pdr", "throughput_bps", "delay_s", "energy_J", "lifetime_s", "tx_per_packet", "delivered", "wall_s")
    mean = {g: {k: st.mean(float(r[k]) for r in v) for k in keys} for g, v in grp.items()}
    assert all(len(v) == 10 for v in grp.values()) and len(rows) == 990
    return rows, mean


def short_airtime():
    """Means per (k, v, protocol, nodes) of the base paper's tests with collisions made rare (ns3_paper_tests_short_airtime.csv)."""
    rows = list(csv.DictReader(open(os.path.join(RESULTS, "ns3_paper_tests_short_airtime.csv"))))
    grp = defaultdict(list)
    for r in rows:
        grp[(float(r["k_s"]), float(r["speed_mps"]), r["protocol"], int(r["nodes"]))].append(r)
    assert DRAFT or all(len(v) == 10 for v in grp.values()), "short-airtime runs incomplete"
    return {g: {k: st.mean(float(r[k]) for r in v) for k in ("pdr", "delay_s", "energy_J", "throughput_bps")}
            for g, v in grp.items() if len(v) == 10}


# ------------------------------------------------------------------ slide helpers
def delete_slide(prs, slide):
    lst = prs.slides._sldIdLst
    for sid in list(lst):
        if prs.part.related_part(sid.get(qn("r:id"))) is slide.part:
            prs.part.drop_rel(sid.get(qn("r:id")))
            lst.remove(sid)
            return
    raise KeyError("slide not found")


def chart(slide, kind, x, y, w, h, cats, series, colors, fmt='0.00', labels=True, legend=True, font=12,
          vmin=None, vmax=None, label_pos=None, title=None):
    cd = CategoryChartData()
    cd.categories = cats
    for name, vals in series:
        cd.add_series(name, vals)
    gf = slide.shapes.add_chart(kind, Emu(x), Emu(y), Emu(w), Emu(h), cd)
    ch = gf.chart
    ch.font.size = Pt(font)
    ch.font.name = "Calibri"
    ch.has_legend = legend and len(series) > 1
    if ch.has_legend:
        ch.legend.position = XL_LEGEND_POSITION.BOTTOM
        ch.legend.include_in_layout = False
    if title:
        ch.has_title = True
        ch.chart_title.text_frame.text = title
        ch.chart_title.text_frame.paragraphs[0].runs[0].font.size = Pt(font + 1)
        ch.chart_title.text_frame.paragraphs[0].runs[0].font.bold = True
    plot = ch.plots[0]
    plot.gap_width = 60
    if len(series) > 1:
        plot.overlap = -10
    for s, col in zip(plot.series, colors):
        s.format.fill.solid()
        s.format.fill.fore_color.rgb = col
    if labels:
        plot.has_data_labels = True
        dl = plot.data_labels
        dl.number_format = fmt
        dl.number_format_is_linked = False
        dl.font.size = Pt(font - 2)
        if label_pos:
            dl.position = label_pos
    va = ch.value_axis
    va.has_major_gridlines = True
    va.major_gridlines.format.line.color.rgb = RGBColor(0xDF, 0xE4, 0xEA)
    va.tick_labels.font.size = Pt(font - 1)
    va.tick_labels.number_format = fmt
    va.tick_labels.number_format_is_linked = False
    if vmin is not None:
        va.minimum_scale = vmin
    if vmax is not None:
        va.maximum_scale = vmax
    ch.category_axis.tick_labels.font.size = Pt(font - 1)
    return ch


def line_chart(slide, x, y, w, h, cats, series, title, fmt="0.00", vmin=None, vmax=None, font=11, legend=True):
    """series: (name, values, colour, dashed). Values of None leave a gap."""
    cd = CategoryChartData()
    cd.categories = cats
    for name, vals, _, _ in series:
        cd.add_series(name, vals)
    ch = slide.shapes.add_chart(XL_CHART_TYPE.LINE_MARKERS, Emu(x), Emu(y), Emu(w), Emu(h), cd).chart
    ch.font.size = Pt(font)
    ch.font.name = "Calibri"
    ch.has_title = True
    ch.chart_title.text_frame.text = title
    run = ch.chart_title.text_frame.paragraphs[0].runs[0]
    run.font.size, run.font.bold = Pt(font + 1), True
    ch.has_legend = legend
    if legend:
        ch.legend.position = XL_LEGEND_POSITION.BOTTOM
        ch.legend.include_in_layout = False
        ch.legend.font.size = Pt(font - 1)
    for s, (_, _, col, dashed) in zip(ch.plots[0].series, series):
        s.smooth = False
        s.format.line.color.rgb = col
        s.format.line.width = Pt(1.5 if dashed else 2.25)
        if dashed:
            s.format.line.dash_style = MSO_LINE.DASH
        s.marker.style = XL_MARKER_STYLE.SQUARE if dashed else XL_MARKER_STYLE.CIRCLE
        s.marker.size = 5 if dashed else 6
        s.marker.format.fill.solid()
        s.marker.format.fill.fore_color.rgb = col
        s.marker.format.line.color.rgb = col
    va = ch.value_axis
    va.has_major_gridlines = True
    va.major_gridlines.format.line.color.rgb = RGBColor(0xDF, 0xE4, 0xEA)
    va.tick_labels.font.size = Pt(font - 1)
    va.tick_labels.number_format = fmt
    va.tick_labels.number_format_is_linked = False
    if vmin is not None:
        va.minimum_scale = vmin
    if vmax is not None:
        va.maximum_scale = vmax
    ch.category_axis.tick_labels.font.size = Pt(font - 1)
    return ch


def picture(slide, name, x, y, w=None, h=None, folder=FIG):
    from PIL import Image
    path = os.path.join(folder, name)
    pw, ph = Image.open(path).size
    if w and not h:
        h = int(w * ph / pw)
    elif h and not w:
        w = int(h * pw / ph)
    elif w and h:   # fit inside the box
        s = min(w / pw, h / ph)
        w, h = int(pw * s), int(ph * s)
    pic = slide.shapes.add_picture(path, Emu(x), Emu(y), Emu(w), Emu(h))
    pic.line.color.rgb = RGBColor(0xBF, 0xBF, 0xBF)
    pic.line.width = Pt(0.75)
    pic.name = "Figure: " + name[:-4]
    return pic


def sections(slide, x, y, w, h, items, size=13, head=15):
    """Text in the usual report form: a bold heading, then its paragraphs."""
    tb = slide.shapes.add_textbox(Emu(x), Emu(y), Emu(w), Emu(h))
    tf = tb.text_frame
    tf.word_wrap = True
    first = True
    for heading, paras in items:
        for k, txt in enumerate([heading] + paras):
            p = tf.paragraphs[0] if first else tf.add_paragraph()
            first = False
            p.space_after = Pt(3 if k < len(paras) else 12)
            r = p.add_run()
            r.text = txt
            r.font.size = Pt(head if k == 0 else size)
            r.font.bold = k == 0
            r.font.name = "Arial"
            r.font.color.rgb = NAVY if k == 0 else BLACK
    return tb


def note_box(slide, x, y, w, h, text, size=12, fill=PALE):
    b = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Emu(x), Emu(y), Emu(w), Emu(h))
    b.shadow.inherit = False
    b.fill.solid()
    b.fill.fore_color.rgb = fill
    b.line.color.rgb = RGBColor(0xD9, 0xC2, 0x7A) if fill == PALE else RGBColor(0xBF, 0xBF, 0xBF)
    tf = b.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Emu(110000)
    items = text if isinstance(text, list) else [("", text)]
    for k, (lead, body) in enumerate(items):
        p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
        p.space_after = Pt(3)
        p.alignment = PP_ALIGN.LEFT
        for txt, bold, col in ((lead, True, NAVY), (body, False, BLACK)):
            if txt:
                r = p.add_run()
                r.text = txt + (" " if bold else "")
                r.font.size = Pt(size)
                r.font.bold = bold
                r.font.name = "Calibri"
                r.font.color.rgb = col
    return b


def box(slide, x, y, w, h, text, size=10.5, fill=WHITE, dashed=False, title=False, name=None):
    """A diagram box: plain rectangle (or a dashed group outline with its title at the top left)."""
    b = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Emu(x), Emu(y), Emu(w), Emu(h))
    if dashed:
        b.fill.background()
        b.line.dash_style = MSO_LINE.DASH
        b.line.color.rgb = GREY
    else:
        b.fill.solid()
        b.fill.fore_color.rgb = fill
        b.line.color.rgb = BLACK
    b.line.width = Pt(0.75)
    b.shadow.inherit = False
    tf = b.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Emu(50000)
    tf.margin_top = tf.margin_bottom = Emu(25000)
    tf.vertical_anchor = MSO_ANCHOR.TOP if title else MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT if title else PP_ALIGN.CENTER
    r = p.add_run()
    r.text = text
    r.font.size = Pt(size)
    r.font.name = "Calibri"
    r.font.bold = title
    r.font.color.rgb = GREY if title else BLACK
    if name:
        b.name = name
    return b


def arrow(slide, x1, y1, x2, y2, both=False, dashed=False, label=None, lx=0, ly=0, size=9.5):
    """A straight arrow from (x1, y1) to (x2, y2); label placed at its middle, shifted by (lx, ly)."""
    cn = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Emu(x1), Emu(y1), Emu(x2), Emu(y2))
    cn.line.color.rgb = BLACK
    cn.line.width = Pt(1)
    if dashed:
        cn.line.dash_style = MSO_LINE.DASH
    ln = cn.line._get_or_add_ln()
    for tag, on in (("a:headEnd", both), ("a:tailEnd", True)):
        if on:
            ln.append(ln.makeelement(qn(tag), {"type": "triangle", "w": "med", "len": "med"}))
    if label:
        from PIL import ImageFont
        lw = int(ImageFont.truetype(BODY_FILE, 100).getlength(label) * 12 / 100 * 12700) + 60000
        if lx == "left":
            lx = -lw - 60000
        t = slide.shapes.add_textbox(Emu((x1 + x2) // 2 + lx), Emu((y1 + y2) // 2 + ly), Emu(lw), Emu(230000))
        t.text_frame.margin_left = t.text_frame.margin_right = 0
        r = t.text_frame.paragraphs[0].add_run()
        r.text = label
        r.font.size, r.font.name, r.font.color.rgb = Pt(size), "Calibri", GREY
    return cn


def architecture(s, x, y):
    """LAQR-E v4 on a sensor node and a buoy, drawn with native shapes (shaded: new in this project)."""
    M = 1_000_000
    X = lambda v: x + int(v * M)  # noqa: E731
    Y = lambda v: y + int(v * M)  # noqa: E731
    box(s, X(0), Y(0), int(4.95 * M), int(4.95 * M), "Sensor node (battery; on the floor or in the water)",
        dashed=True, title=True, size=10.5)
    box(s, X(0.1), Y(0.34), int(4.75 * M), int(0.32 * M), "Application: readings to send to the surface")
    box(s, X(0.1), Y(0.92), int(4.75 * M), int(2.52 * M), "Network layer: LAQR-E v4", dashed=True, title=True)
    w, g, x0 = 1.08, 0.1, 0.2
    row1 = [("Q-learning of the remaining time to a buoy", True), ("List of up to 8 candidates, in Q order", False),
            ("Holding-time forwarding by rank (QLFR)", False), ("Up to 3 retries after a random wait", True)]
    row2 = [("Beacons every 2nd round; V also in data headers", False),
            ("Links learned from overheard forwards", True),
            ("Duplicate filters and progress memory", False),
            ("Notice handler: drops delivered copies", True)]
    for k in range(4):
        xa = x0 + k * (w + g)
        box(s, X(xa), Y(1.25), int(w * M), int(0.78 * M), row1[k][0], fill=SHADE if row1[k][1] else WHITE)
        box(s, X(xa), Y(2.42), int(w * M), int(0.98 * M), row2[k][0], size=10, fill=SHADE if row2[k][1] else WHITE)
        arrow(s, X(xa + w / 2), Y(2.42), X(xa + w / 2), Y(2.03))
        if k:
            arrow(s, X(xa - g), Y(1.64), X(xa), Y(1.64))
    box(s, X(0.1), Y(3.7), int(4.75 * M), int(0.3 * M), "MAC: ALOHA or carrier sensing (ns-3 UAN module)")
    box(s, X(0.1), Y(4.25), int(4.75 * M), int(0.5 * M), "PHY: acoustic modem, 20 kbit/s; 114 dB re µPa (123 dB in the "
                                                          "base paper's tests)")
    xm = 0.2 + 2 * (w + g) + w / 2
    arrow(s, X(xm), Y(0.66), X(xm), Y(0.92), label="packets", lx=60000, ly=-120000)
    arrow(s, X(xm), Y(3.44), X(xm), Y(3.7), both=True)
    arrow(s, X(xm), Y(4.0), X(xm), Y(4.25), both=True)
    xb = 0.2 + (w + g) + w / 2
    arrow(s, X(xb), Y(3.7), X(xb), Y(3.40), label="overheard forwards", lx="left", ly=-110000)
    box(s, X(5.1), Y(0), int(1.85 * M), int(3.55 * M), "Buoy (sink node)", dashed=True, title=True)
    box(s, X(5.2), Y(0.4), int(1.65 * M), int(0.72 * M), "Keep the first copy; send it to shore by radio")
    box(s, X(5.2), Y(2.42), int(1.3 * M), int(0.72 * M), "Delivery notice, 12 dB louder, repeats last 3",
        size=10, fill=SHADE)
    box(s, X(5.2), Y(3.2), int(1.65 * M), int(0.28 * M), "Acoustic modem")
    arrow(s, X(5.75), Y(1.12), X(5.75), Y(2.42), label="first copy", lx=50000, ly=-500000)
    arrow(s, X(5.75), Y(3.14), X(5.75), Y(3.2))
    arrow(s, X(6.7), Y(3.2), X(6.7), Y(1.12), label="received", lx=-560000, ly=-180000)
    arrow(s, X(5.2), Y(2.78), X(x0 + 3 * (w + g) + w), Y(2.78), dashed=True)
    box(s, X(5.1), Y(3.85), int(1.85 * M), int(0.9 * M), "Acoustic channel: Thorp loss, noise, fading")
    arrow(s, X(4.85), Y(4.5), X(5.1), Y(4.5), both=True)
    arrow(s, X(6.0), Y(3.48), X(6.0), Y(3.85), both=True)
    leg = box(s, X(0), Y(5.03), int(0.32 * M), int(0.17 * M), "", fill=SHADE)
    leg.name = "Legend swatch"
    t = s.shapes.add_textbox(X(0.38), Y(4.97), int(6.5 * M), int(0.3 * M))
    r = t.text_frame.paragraphs[0].add_run()
    r.text = "Shaded: new in LAQR-E v4.   White: QLFR, ns-3 or Review 0.   Dashed: through water."
    r.font.size, r.font.name = Pt(10.5), "Calibri"


# Two fonts, both shipped with Windows and macOS: Georgia for slide titles and headings, Trebuchet MS for all content.
HEAD = "Georgia"
BODY = "Trebuchet MS"
BODY_PT = 12     # every piece of content: text, boxes, tables, charts
SUB_PT = 14      # headings inside a slide
HEAD_BOLD = "/System/Library/Fonts/Supplemental/Georgia Bold.ttf"
BODY_FILE = "/System/Library/Fonts/Supplemental/Trebuchet MS.ttf"
TITLE_PT = {}


def fit_title(sh, big=24, small=20):
    """Largest title size (pt) at which the title fits on one line of its box, measured with Georgia Bold itself.
    All titles are later set to the smallest of these, so every slide title has the same size."""
    from PIL import ImageFont
    f = ImageFont.truetype(HEAD_BOLD, 100)
    room = sh.width / 12700 * 0.97
    txt = sh.text_frame.text
    size = next((pt for pt in range(big, small - 1, -1) if f.getlength(txt) * pt / 100 <= room), None)
    assert size, f"title too long even at {small} pt: {txt}"
    return size


def est_height(tf, width):
    """Height (EMU) of a text frame wrapped at width, measured with the fonts the frame uses; 5% safety for PowerPoint."""
    from PIL import ImageFont
    files = {(HEAD, True): HEAD_BOLD, (HEAD, False): HEAD_BOLD.replace(" Bold", ""),
             (BODY, False): BODY_FILE, (BODY, True): BODY_FILE.replace(".ttf", " Bold.ttf")}
    room = (width - tf.margin_left - tf.margin_right) / 12700
    total = 0.0
    for p_ in tf.paragraphs:
        words, line_h = [], 0.0
        for r in p_.runs:
            pt = r.font.size.pt if r.font.size else BODY_PT
            f = ImageFont.truetype(files[(r.font.name if r.font.name in (HEAD, BODY) else BODY, bool(r.font.bold))], 1000)
            a, d = f.getmetrics()
            line_h = max(line_h, (a + d) / 1000 * pt)
            words += [(f.getlength(w) * pt / 1000, f.getlength(" ") * pt / 1000) for w in r.text.split(" ")]
        lines, cur = 1, 0.0
        for wl, sp in words:
            if cur and cur + sp + wl > room:
                lines, cur = lines + 1, wl
            else:
                cur += (sp if cur else 0) + wl
        total += lines * (line_h or BODY_PT * 1.16) + (p_.space_after.pt if p_.space_after else 0)
    return int(total * 1.05 * 12700) + tf.margin_top + tf.margin_bottom


def flow(prs):
    """Move each text box that sits under a table down to where the table really ends (rows grow when text wraps),
    then check that nothing reaches the footer."""
    late = []
    for n, sl_ in enumerate(prs.slides, 1):
        for t in [x for x in sl_.shapes if x.has_table]:
            rows = t.table.rows
            bottom = t.top + sum(max(r_.height, max(est_height(c_.text_frame, t.table.columns[j].width)
                                                    for j, c_ in enumerate(r_.cells))) for r_ in rows)
            if bottom > 6440000:
                late.append(f"slide {n}: a table reaches the footer by {(bottom - 6440000) / 914400:.2f} in")
            for x in sl_.shapes:
                if x.has_text_frame and not x.name.startswith("Footer") and x.name not in ("Text 0", "Text 1") \
                        and x.top > t.top and x.left < t.left + t.width and t.left < x.left + x.width:
                    x.top = Emu(max(x.top, bottom + 120000))
        for x in sl_.shapes:
            if x.has_text_frame and x.text_frame.text.strip() and not x.name.startswith("Footer") \
                    and x.name not in ("Text 0",) and n > 1:
                end = x.top + est_height(x.text_frame, x.width)
                if end > 6440000:
                    late.append(f"slide {n}: '{x.text_frame.text[:50]}' reaches the footer by "
                                f"{(end - 6440000) / 914400:.2f} in")
    for m in late:
        print("LAYOUT:", m)
    return late


def typeset(prs):
    """Square corners, and the same type on every slide: titles in Georgia Bold (one size for all), headings inside a
    slide in Georgia Bold, and all content (text, boxes, tables, charts) in Trebuchet MS at BODY_PT. The cover slide keeps
    its own sizes and only gets the fonts."""
    from pptx.opc.constants import RELATIONSHIP_TYPE as RT
    title_pt = min(TITLE_PT.values())

    def square(el):
        for g in el.iter(qn("a:prstGeom")):
            if g.get("prst") in ("roundRect", "round2SameRect", "snipRoundRect"):
                g.set("prst", "rect")
                for av in g.findall(qn("a:avLst")):
                    for gd in list(av):
                        av.remove(gd)

    def faces(el, face):
        for tag in ("a:latin", "a:ea", "a:cs"):
            for f in el.iter(qn(tag)):
                f.set("typeface", face)

    def text(tf, cover, inline_size=None):
        paras = tf.paragraphs
        for i, p_ in enumerate(paras):
            runs = [r for r in p_.runs if r.text.strip()]
            heading = bool(runs) and all(r.font.bold for r in runs) and len(p_.text) <= 90
            for r in p_.runs:
                r.font.name = HEAD if heading else BODY
                if not cover:
                    big = heading and i + 1 < len(paras) and inline_size is None
                    r.font.size = Pt(SUB_PT if big else (inline_size or BODY_PT))

    def shapes(coll):
        for sh in coll:
            if sh.shape_type == 6:   # group
                yield from shapes(sh.shapes)
            else:
                yield sh

    for n, sl_ in enumerate(prs.slides):
        cover = n == 0
        square(sl_._element)
        for sh in shapes(sl_.shapes):
            if sh.name == "Text 1" and not cover:
                for p_ in sh.text_frame.paragraphs:
                    for r in p_.runs:
                        r.font.name, r.font.bold, r.font.size = HEAD, True, Pt(title_pt)
            elif sh.name == "Text 0" or sh.name.startswith("Footer"):
                for p_ in sh.text_frame.paragraphs:
                    for r in p_.runs:
                        r.font.name = BODY
            elif sh.has_text_frame:
                text(sh.text_frame, cover)
            elif sh.has_table:
                for row in sh.table.rows:
                    for cell in row.cells:
                        text(cell.text_frame, cover, inline_size=BODY_PT)
            elif sh.has_chart:
                cs = sh.chart._chartSpace
                faces(cs, BODY)
                for tag in ("a:defRPr", "a:rPr", "a:endParaRPr"):
                    for e in cs.iter(qn(tag)):
                        if e.get("sz"):
                            e.set("sz", str(BODY_PT * 100))
                sh.chart.font.name, sh.chart.font.size = BODY, Pt(BODY_PT)
    for m_ in prs.slide_masters:
        for el in [m_._element] + [lay._element for lay in m_.slide_layouts]:
            square(el)
            faces(el, BODY)
        th = m_.part.part_related_by(RT.THEME)
        blob = th.blob.decode("utf-8")
        blob = re.sub(r'(<a:majorFont>\s*<a:latin typeface=")[^"]*', r"\g<1>" + HEAD, blob)
        blob = re.sub(r'(<a:minorFont>\s*<a:latin typeface=")[^"]*', r"\g<1>" + BODY, blob)
        blob = blob.replace('typeface="Arial"', f'typeface="{BODY}"').replace('typeface="Calibri"', f'typeface="{BODY}"')
        if hasattr(th, "_element"):
            from pptx.oxml import parse_xml
            th._element = parse_xml(blob.encode("utf-8"))
        else:
            th._blob = blob.encode("utf-8")


# ------------------------------------------------------------------ build
def main():
    prs = Presentation(SRC)
    S = list(prs.slides)
    s_title, s_like, s_ref = S[0], S[12], S[-1]
    assert shape(s_like, "Text 1").text_frame.text == "Objectives"
    assert shape(s_ref, "Text 1").text_frame.text.startswith("References")
    old = [s for s in S if s not in (s_title, s_ref)]

    # ---------------- data: LAQR-E v4 (docs/36)
    V = md_blocks(os.path.join(RESULTS, "ns3_summary_v4.md"))
    SEC = {"main": "1. Main cases on unused seeds (350-359)",
           "real": "2. Node types as in real deployments (seeds 340-349)",
           "short": "3. Short candidate lists (10 sources, K = 9, seeds 350-359)",
           "cw": "5. Second MAC: carrier sensing (seeds 330-339)",
           "sea": "6. Fading recorded at sea (seeds 330-339)",
           "scale": "7. 1,000 nodes, and 1 to 10 buoys (seeds 330-339)",
           "buoys": "8. Few buoys: where the Q-learning pays (seeds 360-369)"}

    def summ(sec, comp):
        rows = [r for r in V[SEC[sec]][0][1:] if r[0] == comp]
        assert len(rows) == 1, (sec, comp)
        return rows[0]

    def cases(sec, k=1):
        t = V[SEC[sec]][k]
        return t[0], {r[0]: r for r in t[1:]}

    # The realistic deployments with 3 AUVs (section 2) answered a different question and are left out of this review.
    TESTS = [("main", "Main cases: 1–10 sources, 100–500 nodes, 1–5 m/s", "350–359"),
             ("cw", "Carrier sensing (UanMacCw) instead of ALOHA", "330–339"),
             ("sea", "Fading replayed from 7 sea recording sites", "330–339"),
             ("scale", "1,000 nodes; 300 nodes with 1, 3 or 10 buoys", "330–339"),
             ("buoys", "1 to 3 buoys (test added later, new seeds)", "360–369")]
    # QLFR with the paper's P_th = 0.95 (section 9 of the summary); sections 1-8 used 0.90 by mistake.
    S9 = {"main": "Main cases (seeds 350-359)", "cw": "Carrier sensing (seeds 330-339)",
          "sea": "Fading recorded at sea (seeds 330-339)", "scale": "1,000 nodes, and 1 to 10 buoys (seeds 330-339)",
          "buoys": "1 to 3 buoys (seeds 360-369)"}
    Q95 = "QLFR (published, P_th 0.95)"
    have95 = all(x in V for x in S9.values())
    assert have95 or DRAFT, "section 9 (QLFR with P_th 0.95) is missing from ns3_summary_v4.md"

    def s9(k, comp):
        rows = [r for r in V[S9[k]][0][1:] if r[0] == comp]
        assert len(rows) == 1, (k, comp)
        return rows[0]

    def means9(k):
        t = V[S9[k]][1]
        return t[0], {r[0]: r for r in t[1:]}

    if have95:
        VQ = {k: s9(k, f"LAQR-E v4 vs {Q95}") for k, _, _ in TESTS}
        addq = s9("main", f"QLFR + the same add-ons vs {Q95}")
        TH = {k: s9(k, f"{Q95} vs QLFR (published)") for k in S9}   # what the corrected threshold changed for QLFR
    else:
        VQ = {k: summ(k, "LAQR-E v4 vs QLFR (published)") for k, _, _ in TESTS}
        addq = summ("main", "QLFR + the same add-ons vs QLFR (published)")
        TH = None
    VA = {k: summ(k, "LAQR-E v4 vs QLFR + the same add-ons") for k, _, _ in TESTS}
    VA["short"] = summ("short", "LAQR-E v4 vs QLFR + the same add-ons")
    n_cases = sum(int(r[1]) for r in VQ.values())
    n_up = sum(hl(r[2])[0] for r in VQ.values())
    n_down = sum(hl(r[2])[1] for r in VQ.values())
    gains = [pm(r[3])[0] for r in VQ.values()]
    assert n_cases == 68, n_cases
    v3m, v3b = summ("main", "LAQR-E v4 vs LAQR-E v3"), summ("buoys", "LAQR-E v4 vs LAQR-E v3")
    nq_b = summ("buoys", "LAQR-E v4 vs no Q-learning: fixed depth rule")
    beacon_s = summ("short", "LAQR-E v4 vs links from beacons only")
    # one part removed: the 5 general cases (every sensor in a random walk); the other 4 used the AUV layout
    abl = {r[0].replace(" vs LAQR-E v4", ""): r for r in V["The 5 general cases"][0][1:]}
    assert all(r[1] == "5" for r in abl.values())

    # ---------------- data: the base paper's tests (docs/37)
    vb_g, vb_d = pm(VA["buoys"][3])[0], pm(VA["buoys"][6])[0]
    nd = abl["no delivery notices"]
    nd_g, nd_e, nd_d = pm(nd[3])[0], nd[8].split("mean ")[1].rstrip(")"), pm(nd[6])[0]
    PM = json.load(open(os.path.join(FIG, "paper_mobility.json")))   # scripts/plot_paper_mobility.py on the demo run's trace
    assert (PM["sinks"], PM["sinks_moved"], PM["sources_moved"], PM["relays"], PM["relays_moved"]) == (5, 0, 5, 295, 295)
    assert PM["source_depth_change_m"] == 0 and abs(PM["speed_max_mps"] - 3) < 1e-6

    pt_rows, PT = paper_tests()
    pts = md_blocks(os.path.join(RESULTS, "ns3_summary_paper_tests.md"))["Ours against QLFR, every setting of the paper's tests"][0]
    pts = {r[0]: r for r in pts[1:]}
    assert len(pts) == 5 and all(r[1] == "9 / 0" and r[3] == "0 / 9" for r in pts.values())
    NODES = list(range(100, 501, 50))
    sets = [(0.05, 3.0), (0.01, 3.0), (0.1, 3.0), (0.05, 1.0), (0.05, 5.0)]
    epd = [(PT[(k, v, O, n)]["energy_J"] / PT[(k, v, O, n)]["delivered"]) /
           (PT[(k, v, Q, n)]["energy_J"] / PT[(k, v, Q, n)]["delivered"]) for k, v in sets for n in NODES]
    txr = [PT[(k, v, O, n)]["tx_per_packet"] / PT[(k, v, Q, n)]["tx_per_packet"] for k, v in sets for n in NODES]
    pt_d = [float(r[4]) for r in pts.values()]
    pt_g = [float(r[2].split()[0]) for r in pts.values()]
    pt_e = [float(x) for r in pts.values() for x in r[6].rstrip("x").split("-")]
    pt_l = [float(x) for r in pts.values() for x in r[7].rstrip("x").split("-")]
    pt_t = [float(r[5]) for r in pts.values()]
    hours = sum(float(r["wall_s"]) for r in pt_rows) / 3600

    def ptm(metric, k=0.05, v=3.0, proto=O, scale=1.0):
        return [PT[(k, v, proto, n)][metric] * scale for n in NODES]

    # ---------------- data: earlier versions (slide 9)
    h20 = md_tables(os.path.join(RESULTS, "ns3_summary_headline20.md"))
    old_s = {r[0]: r for r in h20["Summary"][1:]}
    fair = {r[0]: r for r in md_tables(os.path.join(RESULTS, "ns3_summary_fair.md"))["Summary"][1:]}
    mac = json.load(open(os.path.join(NOTES, "mac_check.json")))
    mcount = {cl: sum(1 for v in mac["papers"].values() if v["class"] == cl) for cl in mac["classes"]}
    nmac = len(mac["papers"])
    lines = sum(1 for _ in open(os.path.join(REPO, "ns3_port", "scratch", "laqr-sim", "laqr-sim.cc")))

    # ---------------- slide 1: title
    set_text(shape(s_title, "Text 14"), "First Review  ·  –")
    foot = s_title.shapes.add_textbox(Emu(X0), Emu(6446520), Emu(6000000), Emu(274320))
    foot.name = "Footer: repository"
    foot.text_frame.margin_left = 0
    r_ = foot.text_frame.paragraphs[0].add_run()
    r_.text = "github.com/yugesh1111/laqr-underwater-routing"
    r_.font.size, r_.font.color.rgb = Pt(10), GREY

    slides = []

    def add(key):
        title = dict(ORDER)[key]
        s = new_slide(prs, s_like, title, len(prs.slides._sldIdLst) - 1)
        TITLE_PT[key] = fit_title(shape(s, "Text 1"))
        slides.append((key, s))
        assert NUM[key] == len(slides) + 1, key
        return s

    # ---------------- 2. problem statement (the usual project format: background, existing system, drawbacks, statement)
    s = add("problem")
    q_lo, q_hi = min(ptm("pdr", proto=Q)), max(ptm("pdr", proto=Q))
    sections(s, X0, Y0 + 20000, 6650000, 5000000, [
        ("Background", ["Underwater sensor networks gather readings, such as temperature or pollution, from the sea "
                        "floor and send them hop by hop to buoys (sinks) at the surface " + c("Heidemann") + ". Radio "
                        "does not travel far in water, so the nodes use sound: 1,500 m/s, a few kbit/s and frequent "
                        "losses. Batteries cannot be replaced, and the nodes drift with the currents."]),
        ("Existing system: QLFR, the base paper " + c("QLFR"),
         ["Anypath routing: at each hop the sender names a ranked list of candidate neighbours, and the best-ranked "
          "one that receives the packet forwards it. QLFR (Zhou et al., IEEE IoT-J, 2021) ranks the candidates by "
          "Q-learning, with one list length for every node. It was evaluated in MATLAB without a MAC layer, so "
          "packets never collide."]),
        ("Drawbacks of the existing system",
         [f"1.  Collisions are not modelled. In ns-3 with a real 20 kbit/s acoustic modem, packets collide and QLFR "
          f"delivers {q_lo:.0%}–{q_hi:.0%} ({sl('pt_pdr')}). With collisions made rare, our re-implementation gives "
          f"the paper's own values ({sl('reproduce')}): a difference in test conditions, not an error in the paper.",
          "2.  The same list length at every node: where neighbours are few or links poor, too few candidates lose "
          "packets; where they are many, extra candidates add collisions and use energy."]),
    ], size=13, head=15)
    note_box(s, X0 + 6900000, Y0 + 20000, W0 - 6900000, 2150000, [
        ("Problem statement", ""),
        ("", "Design an anypath routing protocol for underwater acoustic sensor networks that delivers more packets "
             "than QLFR, at least 95% at 300–500 nodes, under real MAC-layer collisions and node movement; implement "
             "it in ns-3 and measure its delay and energy cost against QLFR and recent protocols."),
    ], size=13, fill=LIGHT)
    note_box(s, X0 + 6900000, Y0 + 2350000, W0 - 6900000, 1350000, [
        ("How it is evaluated", ""),
        ("", f"The base paper's own tests (its Table II: 100–500 nodes, k = 0.01–0.1 s, v = 1–5 m/s; "
             f"{sl('pt_set')}) and our own tests, in ns-3.44 with a real MAC; 10 seeds per point, never used for "
             f"tuning ({sl('method')})."),
    ], size=12, fill=WHITE)
    set_notes(s, "Our problem. Underwater sensors send their readings to buoys at the surface. Radio does not work "
                 "under water, so they use sound, which is slow and lossy, and batteries cannot be replaced. The "
                 "existing system, our base paper QLFR from 2021, uses anypath routing: at each hop the sender lists "
                 "ranked candidates and the best one that receives forwards the packet. QLFR learns the ranking by "
                 "Q-learning. It was evaluated without collisions. Our version of QLFR gives the paper's own results "
                 "when collisions are rare; with a real modem, where packets collide, it delivers much less. Our "
                 "problem statement is to deliver more than QLFR, at least 95 percent, with real collisions and moving "
                 "nodes, in ns-3, and to measure what it costs.")

    # ---------------- 3. proposed solution and status
    s = add("solution")
    text_box(s, X0, Y0, 6300000, 5000000, [
        ("LAQR-E v4 (ours)", "keeps QLFR's Q-learning anypath forwarding (each listed neighbour waits by its rank, "
                             "the best receiver forwards) and adds:"),
        ("1. A recovery method:", "up to 3 retries after a random wait; delivery notices from the buoys so nodes "
                                  "drop copies already delivered; beacons only every 2nd round; full candidate lists."),
        ("2. Learned remaining time:", "one Q-learning rule learns each node's time to reach a buoy."),
        ("3. Learned links:", "reception learned from overheard forwards picks the candidates when the list must "
                              "be short."),
        ("Status:", "implemented in ns-3.44; frozen on 20 Dec 2026; tested on seeds never used for tuning, "
                    "against 7 baselines; the base paper's own tests rerun with its settings. The journal draft "
                    "still describes an earlier version."),
    ], size=14.5, space=9)
    note_box(s, 7100000, Y0 + 50000, 4500000, 2950000, [
        ("LAQR-E v4 against QLFR", ""),
        ("Our tests:", f"higher delivery in {n_up} of {n_cases} cases, lower in {n_down}; +{min(gains):.1f} to "
                       f"+{max(gains):.1f} points on average per test ({sl('main')})."),
        ("The base paper's own tests:", f"higher in 45 of 45 settings, +{min(pt_g):.1f} to +{max(pt_g):.1f} points; but "
                                        f"{min(pt_d):.1f}–{max(pt_d):.1f} s slower and {min(pt_e):.2f}–{max(pt_e):.2f}× "
                                        f"the energy ({sl('pt_set', 'pt_kv')})."),
        ("QLFR given the same add-ons:", f"within 1 point with 5 buoys; ours +{pm(VA['buoys'][3])[0]:.1f} points with "
                                         f"1–3 buoys ({sl('addons')})."),
    ], size=12.5)
    note_box(s, 7100000, Y0 + 3150000, 4500000, 1500000, [
        ("QLFR re-implemented faithfully:", f"matches the paper's own figures when collisions are rare "
                                           f"({sl('reproduce')})."),
        ("Which nodes move:", f"as in QLFR's model: 5 sinks fixed, every sensor in a random walk ({sl('move')})."),
        ("Demo:", f"the base paper's test, live in ns-3 and NetAnim ({sl('demo')})."),
    ], size=12, fill=LIGHT)
    set_notes(s, "What we are doing. Our protocol, LAQR-E version 4, keeps QLFR's forwarding and adds a recovery "
                 "method: retries after a random wait, delivery notices from the buoys, and fewer beacons. It also "
                 "learns each node's remaining time to a buoy. It delivers more than QLFR in every case we tested, "
                 "including the base paper's own tests. The cost is delay and energy, and we show that too.")

    # ---------------- 4. abbreviations and keywords
    s = add("abbrev")
    groups = [
        ("Protocols", [
            ("QLFR", "Q-learning-based Localization-Free anypath Routing: the base paper, Zhou et al., 2021"),
            ("LAQR-E", "Link-Aware Q-learning Anypath Routing, Enhanced: ours; v4 = version 4"),
            ("QLFR + add-ons", "QLFR given LAQR-E's recovery parts"),
            ("DBR", "Depth-Based Routing (2008)"),
            ("EEDBR", "Energy-Efficient Depth-Based Routing"),
            ("DVOR", "distance-vector opportunistic routing"),
            ("QELAR", "Q-learning routing for energy and lifetime (2010)"),
            ("QLAR", "Q-Learning-based Link-Aware Routing (2025)"),
            ("LQARP", "Link-Quality-Aware Routing Protocol (2026)"),
            ("LQ-T2OR", "two-time-scale learning routing (2026)"),
            ("PCQR", "Pareto-Constrained Q-learning Routing (2026)")]),
        ("Network and simulator", [
            ("UWSN", "Underwater Wireless Sensor Network"),
            ("Sink, buoy", "surface node that collects packets"),
            ("Source", "node that generates data packets"),
            ("Thorp", "sound absorption in sea water (path loss)"),
            ("ns-3", "network simulator 3 (C++, open source)"),
            ("UAN", "ns-3's Underwater Acoustic Network module"),
            ("NetAnim", "ns-3's animator: replays a run"),
            ("MAC", "Medium Access Control: when a node may send"),
            ("PHY", "physical layer: modem and reception"),
            ("ALOHA, CW", "send at once; listen first, then back off"),
            ("RTS/CTS", "Request To Send / Clear To Send")]),
        ("Method and metrics", [
            ("SINR", "Signal to Interference-plus-Noise Ratio"),
            ("BPSK", "Binary Phase-Shift Keying (modulation)"),
            ("dB re µPa", "sound level relative to 1 micropascal"),
            ("Rayleigh, Rician K", "fading without / with a direct path; K = their power ratio"),
            ("P_th", "QLFR's list threshold: 0.95 in the paper"),
            ("PDR", "Packet Delivery Ratio: delivered / generated"),
            ("Anypath", "send to a ranked list; the best receiver forwards"),
            ("k", "holding step: rank r waits k × r"),
            ("RL, Q-learning", "learning each choice's value; γ = 0.8, α = 0.5"),
            ("Implicit ACK", "the overheard forward acknowledges a packet"),
            ("N1, N2, N4, N5", "our ideas: link learning, losses together, notices, free ranging"),
            ("Holm, seed", "correction for many tests; one random network")]),
    ]
    cw = (W0 - 2 * 150000) // 3
    for g, (head, items) in enumerate(groups):
        t = add_table(s, X0 + g * (cw + 150000), Y0 + 30000, cw, [[head]] + [[f"{a}: {d}"] for a, d in items], [1],
                      size=12, row_h=250000)
        for i in range(1, len(items) + 1):   # the term in bold, then its meaning
            p_ = t.cell(i, 0).text_frame.paragraphs[0]
            term, rest = p_.runs[0].text.split(": ", 1)
            p_.runs[0].text, p_.runs[0].font.bold, p_.runs[0].font.color.rgb = term + ": ", True, NAVY
            r_ = p_.add_run()
            r_.text, r_.font.size, r_.font.color.rgb = rest, Pt(12), BLACK
    set_notes(s, "These are the abbreviations and terms used on the slides. QLFR is the base paper's protocol, "
                 "from 2021. LAQR-E is ours. The other protocols are the baselines we compare against.")

    # ---------------- novelties and the gain of each
    s = add("novelty")

    def gone(key):
        """(delivery change, delay change, energy ratio) when the part is removed from v4: 5 cases, seeds 350-359."""
        r = abl[key]
        return pm(r[3])[0], pm(r[6])[0], r[8].split("mean ")[1].rstrip(")")

    def cells(key):
        g, d, e = gone(key)
        return [f"{g:+.1f}", f"{d:+.2f} s, {e}×"]

    rows = [["Novelty", "Part of LAQR-E v4", "What it does", "Delivery if removed (points)", "Delay, energy if removed"],
            ["1. Recovery method", "Up to 3 retries", "resend when no forward or notice is heard in 0.5 s",
             *cells("no retries")],
            ["", "Random wait before a retry", "wait U(0, 1) s, so a retry does not meet the same collision",
             *cells("no random retry delay")],
            ["", "Retry on the last hop", "the node next to a buoy also resends", *cells("no retry on the last hop")],
            ["", "Delivery notices (N4)", "the buoy announces each delivery; nodes drop copies already delivered",
             *cells("no delivery notices")],
            ["", "Notices repeat the last 3", "a missed notice is heard again later",
             *cells("notices do not repeat earlier deliveries")],
            ["", "Beacons every 2nd round", "half the beacon traffic, so fewer collisions", *cells("beacons every round")],
            ["", "Full candidate lists", "always list up to 8 forwarders, not QLFR's adapted length",
             *cells("lists stop at 95% reliability")],
            ["2. Learned remaining time", "One Q-learning rule", "each node learns its time to reach a buoy",
             f"{pm(abl['no Q-learning: fixed depth rule'][3])[0]:+.1f} (5 buoys); {-pm(nq_b[3])[0]:+.1f} (1–3 buoys)",
             f"{-pm(nq_b[6])[0]:+.2f} s with 1–3 buoys"],
            ["3. Learned links (N1)", "Links from overheard forwards", "picks the forwarders when only 2–6 fit in the list",
             f"{-pm(beacon_s[3])[0]:+.1f} (short lists)", "beacon-based links instead"]]
    add_table(s, X0, Y0 + 30000, W0, rows, [2.0, 2.4, 4.0, 1.5, 1.6], size=12, row_h=290000,
                   fills=[PALE] * 7 + [GREEN, LIGHT])
    together = pm(addq[3])[0]
    text_box(s, X0, Y0 + 4050000, W0, 1100000, [
        ("How the gain is measured:", "each part is removed from v4 alone and the change in delivery is measured in "
                                      "points, paired by seed (5 cases, seeds 350–359; 1–3 buoys: 7 cases, seeds "
                                      "360–369; short lists: 8 cases). Minus: delivery falls without the part."),
        ("Together:", f"the recovery parts given to QLFR raise its delivery by {together:+.1f} points (16 main cases). "
                      "Parts that showed no measurable gain (retry suppression, progress memory, the discount) are "
                      f"listed on {sl('parts')}."),
    ], size=11, space=4)
    set_notes(s, "These are our novelties, each with the gain it gives. We measured each part by removing it from version "
                 "4 alone and comparing on the same seeds. The retries matter most: without them delivery falls by about "
                 f"{-pm(abl['no retries'][3])[0]:.0f} points. The delivery notices save energy and delay. The learned remaining time pays with few buoys, "
                 "and the learned links pay when the candidate list must be short.")

    # ---------------- 3. objectives -> status
    s = add("objectives")
    mc = cases("main")[1]
    v4m = [pct(r[1])[0] for r in mc.values()]
    pt_hi = [PT[(0.05, 3.0, O, n)]["pdr"] * 100 for n in (300, 350, 400, 450, 500)]
    rows = [["#", "Objective (Review 0)", "Result now", "Status"],
            ["O1", "Re-implement QLFR from its paper",
             f"with collisions made rare, matches the paper's own Figs. 6 and 8 ({sl('reproduce')}); its own tests "
             f"rerun in ns-3 with its settings ({sl('pt_set')})", "Done"],
            ["O2", "Link estimate within 0.1 of the truth, no extra packet",
             "bias from about −0.2 to within +0.1 on 7.3 million ns-3 ground-truth samples (Theorem 1)", "Done"],
            ["O3", "≥ 95% delivery at 300–500 nodes, never below QLFR",
             f"v4: {min(v4m):.1f}–{max(v4m):.1f}% in the 16 main cases; {min(pt_hi):.1f}–{max(pt_hi):.1f}% at 300–500 "
             "nodes in the base paper's test; never below QLFR", "Done"],
            ["O4", "Delivery notice saves energy, no delivery loss",
             minus(f"v4 without notices: {nd_g:+.1f} points, {nd_e}× energy, {nd_d:+.2f} s delay"), "Done"],
            ["O5", "Free sonar: ranges < 5 m median error",
             "about 1,700 ranges per run, median error 1.6 m (measured with LAQR-E, before v4)", "Done"],
            ["O6", "Fair comparison: 7 baselines, unseen seeds, real sea channels",
             "7 baselines; QLFR also given all our add-ons; 7 sea recordings; v4 frozen before its test seeds", "Done"],
            ["+", "Second MAC, larger networks, second simulator",
             "v4: carrier sensing and 1,000 nodes done; the second simulator ran only earlier versions", "Partly"]]
    add_table(s, X0, Y0 + 50000, W0, rows, [0.5, 3.9, 6.7, 0.9], size=12.5, row_h=590000,
              fills=[GREEN if r[3] == "Done" else PALE for r in rows[1:]])
    set_notes(s, "These are the six objectives from Review 0, with the result each has now. The delivery target is "
                 "met by version 4. One item is only partly done: the independent second simulator was run with "
                 "earlier versions, not yet with version 4.")

    # ---------------- 4. survey MAC check (unchanged since 19 Dec)
    s = add("survey")
    vals = [mcount[cl] for cl in mac["classes"]]
    # examples per class: survey paper id -> short name (ids as in paper_notes/P<id>.json)
    EX = [("31", "DBR (2008)"), ("18", "DVOR (2019)"), ("9", "CARMA (2019)"), ("5", "QLAR (2025)"), ("19", "PCQR (2026)"),
          ("2", "LQARP (2026)"), ("15", "BGOR (2025)"), ("13", "TR cross-layer (2026)"),
          ("4", "QLFR (2021), base paper"), ("7", "QELAR (2010)"), ("1", "LQ-T2OR (2026)")]
    ex = defaultdict(list)
    for pid, nm in EX:
        ex[mac["papers"][pid]["class"]].append(nm)
    assert [len(ex[cl]) for cl in mac["classes"]] == [5, 3, 3]
    rows = [["How each paper's evaluation treats the MAC layer", "Papers", "Examples"]]
    for cl, v in zip(mac["classes"], vals):
        rows.append([cl.replace("No MAC / collision-free / not reported", "No MAC, collision-free, or not reported")
                     .replace("MAC named, but", "MAC named, but"), f"{v} of {nmac} ({100 * v / nmac:.0f}%)",
                     ", ".join(ex[cl])])
    tb_ = add_table(s, X0, Y0 + 30000, 5350000, rows, [2.3, 1.15, 2.35], size=12, row_h=760000, fills=[None] * 3)
    for i, col in ((1, RGBColor(0xD9, 0xEE, 0xD9)), (3, RGBColor(0xF9, 0xD9, 0xD5))):
        for j in range(3):
            tb_.cell(i, j).fill.solid()
            tb_.cell(i, j).fill.fore_color.rgb = col
    text_box(s, X0, Y0 + 3200000, 5350000, 1800000, [
        ("Method:", f"all {nmac} routing papers of the survey, read one by one; each is classified from its own "
                    "evaluation section, and the quoted evidence is in the Excel file, tab “MAC check (routing papers)”."),
        ("Result:", f"{vals[1] + vals[2]} of {nmac} ({100 * (vals[1] + vals[2]) / nmac:.0f}%) do not simulate "
                    "collisions, including our base paper."),
    ], size=12.5)
    text_box(s, 6100000, Y0, 5500000, 5000000, [
        ("Why it matters, from our own runs:", ""),
        ("1.", "Our first design (LAQR v1, beacon-based link estimates) beat QLFR in a simulator without a MAC. "
               "In ns-3 with ALOHA, the same design delivered 23–45 points less than QLFR: beacons do not collide "
               "the way data does."),
        ("2.", f"QLFR reports 88–98% delivery in MATLAB without a MAC, and our version gives the same when "
               f"collisions are rare ({sl('reproduce')}). With a 20 kbit/s modem, where packets collide, it delivers "
               f"{q_lo:.0%}–{q_hi:.0%} ({sl('pt_pdr')}); PCQR (2026), re-implementing it with CSMA, measured about 0.53 "
               "at 50 nodes " + c("PCQR") + "."),
        ("3.", "So results without a MAC are not comparable: we re-implemented every baseline in the same ns-3 "
               "program, with the same MAC, channel and packet size."),
        ("Wording fixed:", "Review 0 said “most papers test without a MAC layer”. Precisely: 20 of the 29 routing "
                           "papers do not simulate collisions; 9 do."),
    ], size=13, space=7)
    set_notes(s, "Sir asked whether 'most papers have no MAC layer' was a real finding. We re-checked all 29 routing "
                 "papers one by one from their evaluation sections. 20 of 29 do not simulate collisions. It matters: "
                 "QLFR reports about 97 percent delivery without collisions, and our version reproduces that; with a "
                 "real modem in ns-3, where packets collide, the same QLFR delivers much less. This is a difference in "
                 "test conditions, not an error in the paper.")

    # ---------------- 5. architecture (v4)
    s = add("arch")
    architecture(s, X0, Y0)
    text_box(s, 7700000, Y0, 3950000, 5100000, [
        ("Simulator:", "ns-3.44 with its underwater acoustic (UAN) module; one C++ program "
                       f"(ns3_port/scratch/laqr-sim/laqr-sim.cc, {lines:,} lines) runs every protocol."),
        ("Protocols in it:", "LAQR-E v4 and its earlier versions; QLFR, QLFR + retry, QLFR-SR, QLAR, LQ-T2OR, "
                             "LQARP and DBR, each re-implemented from its paper."),
        ("Base paper's settings:", "--rangeCut=150 (no reception beyond R = 150 m) and --pdrTh=0.95 (QLFR's "
                                   "threshold), as in its model."),
        ("Movement:", f"random walk at 1–5 m/s, as in the base paper ({sl('move')})."),
        ("Checks:", "46 of 46 mechanism checks; 54 of 54 checks of ns-3's channel, PHY and energy against "
                    "textbook formulas."),
    ], size=12.5, space=7)
    set_notes(s, "This is version 4 as built. On the sensor: Q-learning of the remaining time to a buoy, a list of "
                 "up to 8 candidates, QLFR's holding-time forwarding, and up to three retries. On the buoy: the "
                 "delivery notice. The shaded boxes are new in this project. Underneath is ns-3's real MAC and "
                 "acoustic modem.")

    # ---------------- 6. ns-3 stack
    s = add("stack")
    rows = [["Layer", "ns-3 class (our setting)", "What it does in the simulation"],
            ["Routing (ours)", "laqr-sim.cc: UpdateQTime, PriorityList, Fire, CheckList, RetryDecide, SendNotice",
             "Q-learning of remaining time, candidate list, holding-time forwarding, link learning, retries, notices"],
            ["MAC", "UanMacAloha (default) or UanMacCw (CW = 10 slots of 20 ms)",
             "ALOHA sends at once; CW listens first and backs off if the channel is busy"],
            ["PHY", "UanPhyGen, UanPhyPerCommonModes; BPSK 20 kbit/s, 40 kHz; 114 dB re µPa (123 dB in the "
                    "base paper's tests)", "decides each reception from SINR: signal vs noise plus every overlapping packet"],
            ["Channel", "UanChannel + UanPropModelThorp (spreading 1.5) + UanNoiseModelDefault",
             "path loss, 1,500 m/s propagation delay, ambient noise; optional hard range R"],
            ["Fading (ours)", "UanPropModelThorpFading: Rayleigh (base paper), Rician K = 9 (our tests), or "
                              "replay of gains measured at sea",
             "per packet and receiver, applied to signal and interference alike"],
            ["Energy", "AcousticModemEnergyModel + BasicEnergySource (2 W TX, 0.5 W RX, 1000 J)",
             "battery drain per transmission and reception; node dies at 0 J"],
            ["Mobility", "random walk at v = 1, 3 or 5 m/s, a new direction every 20 s round (base paper's model)",
             "neighbours change while packets travel"]]
    add_table(s, X0, Y0 + 50000, W0, rows, [1.5, 4.8, 4.7], size=12.5, row_h=600000)
    set_notes(s, "This is how ns-3 is used, from the top. Our routing code sits on ns-3's MAC. The PHY decides "
                 "each packet from its signal-to-interference-plus-noise ratio, so two packets that overlap at a "
                 "receiver can both be lost: that is a collision. Fading and the node types are our additions.")

    # ---------------- 7. how we use the MAC
    s = add("mac")
    cwq, mq = VQ["cw"], VQ["main"]

    def qrange(k):
        """Range of QLFR's delivery (and v4's) over the cases of test k."""
        if have95:
            h_, r_ = means9(k)
            qc = h_.index(Q95)
        else:
            h_, r_ = cases(k)
            qc = h_.index("QLFR (published)")
        q_ = [pct(r[qc])[0] for r in r_.values()]
        o_ = [pct(r[h_.index("LAQR-E v4")])[0] for r in r_.values()]
        return min(q_), max(q_), st.mean(q_), min(o_), max(o_)
    qa, qc_ = qrange("main"), qrange("cw")
    rows = [["ns-3 MAC", "How it works", "QLFR's delivery (16 main cases)", "LAQR-E v4 against QLFR"],
            ["UanMacAloha (default)", "sends as soon as routing hands it a packet; no sensing, no MAC ACK",
             f"{qa[0]:.1f}–{qa[1]:.1f}% (mean {qa[2]:.1f}%)",
             f"higher in {hl(mq[2])[0]} of {mq[1]} cases, lower in {hl(mq[2])[1]}; {pm(mq[3])[0]:+.1f} points"],
            ["UanMacCw (the better MAC)", "listens first; if busy, waits a random number of 20 ms slots (CW = 10)",
             f"{qc_[0]:.1f}–{qc_[1]:.1f}% (mean {qc_[2]:.1f}%)",
             f"higher in {hl(cwq[2])[0]} of {cwq[1]}, lower in {hl(cwq[2])[1]}; {pm(cwq[3])[0]:+.1f} points; "
             "nothing re-tuned"],
            ["UanMacRc (tested, rejected)", "RTS/CTS reservation to one gateway; unicast only", "–",
             "cannot carry broadcast anypath: ns-3 stops with 5 gateways; 0% delivery with 1"]]
    add_table(s, X0, Y0 + 30000, W0, rows, [2.3, 3.6, 2.2, 3.0], size=12, row_h=560000)
    text_box(s, X0, Y0 + 2400000, W0, 2700000, [
        ("Why ALOHA is the default:", ""),
        ("1. Closest to the base paper:", "the paper has no MAC; ALOHA adds collisions and nothing else, no listening "
                                          "or reservation that QLFR's design does not have."),
        ("2. Listening helps less under water:", "sound needs up to 0.1 s to cross 150 m, about four times a packet's 26 ms "
                                                 "on air, so a node often hears the channel free while a packet is "
                                                 "already on its way to it."),
        ("3. The harder case:", "ALOHA has the most collisions, so a gain under ALOHA is not owed to a friendly MAC."),
        ("Checked with the better MAC:", f"with carrier sensing QLFR delivers more ({qc_[2]:.1f}% against "
                                         f"{qa[2]:.1f}% on average), and v4 still delivers more than QLFR in "
                                         f"{hl(cwq[2])[0]} of {cwq[1]} cases."),
        ("Timing:", "our step k = 0.15 s exceeds 26 ms on air plus the 0.126 s largest travel-time difference, so a "
                    f"better-ranked forward is always heard first; the paper's own k is 0.01–0.1 s ({sl('pt_kv')})."),
    ], size=12.5, space=5)
    set_notes(s, "Why ALOHA. The base paper has no MAC at all, so we chose the MAC that adds collisions and nothing else. "
                 "Under water, listening before sending helps less than on radio, because sound is slow: a packet can be "
                 "on its way while the channel still sounds free. ALOHA is also the harder case. To check that the result "
                 "does not depend on this choice, we repeated the main cases with ns-3's carrier-sensing MAC. QLFR does "
                 "better there, as expected, and version 4 still delivers more in every case. ns-3's reservation MAC "
                 "supports one gateway and unicast only, so it cannot carry broadcast anypath routing.")

    # ---------------- 8. v4 step by step
    s = add("steps")
    rows = [["Step", "What happens", "Function in laqr-sim.cc", "From"],
            ["1", "Beacons (every 2nd round) and data headers carry depth, energy and V, the remaining time",
             "SendHello, Receive", "QLFR; sparse: ours"],
            ["2", "Each round: Q(j) = −(0.1 s + k / p_j) + F_j + 0.8 (V_j − F_j), F_j = −depth_j / 250 m/s; "
                  "V ← 0.5 V + 0.5 max_j Q(j)", "UpdateQ, UpdateQTime", "ours"],
            ["3", "Before sending: drop the copy if a buoy already announced it", "Gone, SendNotice", "ours (N4)"],
            ["4", "List up to 8 shallower neighbours in Q order; if more qualify, learned links pick them",
             "PriorityList", "ours"],
            ["5", "Candidates wait k × rank; cancel if a better one is heard", "Fire, HeardAhead", "QLFR"],
            ["6", "Sender hears the first forward: that one received, better ranks missed, lower ranks unknown",
             "CheckList, LearnLink", "ours (N1)"],
            ["7", "No forward or notice in time: retry after U(0, 1) s, up to 3 times, also on the last hop",
             "RetryDecide", "ours (N2)"],
            ["8", "Buoy keeps the first copy and sends a notice repeating its last 3 deliveries", "SendNotice",
             "ours (N4)"]]
    add_table(s, X0, Y0 + 30000, W0, rows, [0.65, 6.45, 2.4, 1.5], size=12, row_h=490000,
              fills=[None, PALE, PALE, PALE, None, PALE, PALE, PALE])
    text_box(s, X0, Y0 + 4560000, W0, 300000, [
        ("", "p_j: link quality from beacons. A node without a candidate uses V = −30 s, so dead ends show in its "
             "neighbours' values. γ = 0.8 and α = 0.5 are QLFR's own values. V travels in QLFR's header field: no "
             "extra bytes."),
    ], size=11)
    set_notes(s, "This maps version 4 to the code. Step 2 is the one Q-learning rule: the value of a node is minus "
                 "the time a packet still needs to reach a buoy, learned from the neighbours' values. Steps 1 and 5 "
                 "come from QLFR. The shaded steps are ours: the notice, the list, learning from the first overheard "
                 "forward, and the retries.")

    # ---------------- 9. versions
    s = add("versions")
    lq = old_s["LAQR-E vs QLFR"]
    ln_ = old_s["LAQR-E+N vs LAQR-E"]
    fm = fair["LAQR-E full vs QLFR + every add-on, no cap"]
    assert fm[2] == "0 / 6" and float(fm[4]) < 0
    rows = [["Version", "What changed", "What the tests showed, and why we moved on"],
            ["LAQR-E (Review 0)", "links learned from overheard forwards (N1); list sized per hop for 95%; 1 retry",
             f"vs QLFR: higher in {hl(lq[4])[0]} of 16 cases, lower in {hl(lq[4])[1]} (seeds 0–19)"],
            ["+ notice", "the buoy announces each delivery; nodes drop those copies (N4)",
             f"higher in {hl(ln_[4])[0]}, lower in {hl(ln_[4])[1]}; energy {ln_[6]}×"],
            ["LAQR-E full (19 Dec)", "a 2nd retry, retry suppression, progress memory",
             f"QLFR given the same add-ons delivered {abs(float(fm[4])):.1f} points more: the learned lists were "
             "not the source of the gain"],
            ["v3 (20 Dec)", "3 retries; retry on the last hop; notices repeat the last 3; order by depth and link; "
                            "dead-end flag; lists always full", "more delivery and 0.21 s less delay than LAQR-E full "
                                                                "with longer lists; but its Q-learning had no effect"],
            ["v4 (20 Dec, frozen)", "one Q-learning rule (remaining time) replaces the depth rule, the dead-end flag "
                                    "and the mixed use of links",
             f"vs v3: {pm(v3m[3])[0]:+.1f} points in the main cases; {pm(v3b[3])[0]:+.1f} points and "
             f"{minus(f'{pm(v3b[6])[0]:+.2f}')} s with 1–3 buoys"]]
    add_table(s, X0, Y0 + 30000, W0, rows, [2.0, 4.5, 4.6], size=12.5, row_h=700000, fills=[None] * 4 + [PALE])
    text_box(s, X0, Y0 + 4350000, W0, 800000, [
        ("Rule we kept:", "every version was chosen on development seeds, frozen, then tested on seeds never used "
                          "before; each step was kept only if it held up there. Version 4 is shown in the rest of "
                          "the deck unless a slide says otherwise."),
    ], size=12.5)
    set_notes(s, "At the last review we showed LAQR-E full. A fair test then showed that QLFR given the same add-ons "
                 "did as well, so the learned lists were not where the gain came from. Version 3 strengthened the "
                 "recovery parts. Version 4 replaced three separate rules by one Q-learning rule. It was frozen on "
                 "20 December before any of its test seeds were run.")

    # ---------------- 10. parameters
    s = add("params")
    rows = [["Parameter", f"Our tests ({sl('main', 'learning')})", f"Base paper's tests ({sl('pt_set', 'pt_kv')})",
             "Why"],
            ["Volume, nodes", "500 m cube, 100–500 nodes; also 1,000 in a 750 m cube", "500 m cube, 100, 150, …, 500",
             "the paper's sizes; 1,000 nodes to check scale"],
            ["Sources / sinks", "1, 2, 5, 10 on the floor / 5 (also 1–3, 10, 11)", "5 / 5 fixed at the surface",
             "the paper does not say where sources are; the floor is the farthest point from the buoys"],
            ["Movement", "every sensor: random walk at 1, 3, 5 m/s", "the same", f"the paper's model ({sl('move')})"],
            ["Modem", "BPSK 20 kbit/s at 40 kHz, 114 dB re µPa", "the same modem at 123 dB re µPa",
             "a typical acoustic modem; at 123 dB, links at 50–150 m are as good as in our Python reproduction of the paper"],
            ["Fading", "Rician K = 9, or none; 7 sea recordings", "Rayleigh",
             f"K = 9 is the harshest fading measured at 7 sea sites ({sl('sea')}); Rayleigh is the paper's model "
             "and harsher still"],
            ["MAC", "ALOHA; also carrier sensing", "ALOHA", f"the paper has none; ALOHA adds only collisions ({sl('mac')})"],
            ["Holding step k", "0.15 s", "0.01, 0.05, 0.1 s", "0.15 s > 26 ms on air + 0.126 s travel-time spread"],
            ["QLFR's P_th", "0.95", "0.95", "the paper's value (Sec. IV-D); 0.90 was used by mistake until 22 Dec, now "
                                            "rerun"],
            ["Energy, packets", "2 W / 0.5 W, 1000 J; 63 bytes, 1 per source per 20 s round, 50 rounds", "the same",
             "power from the paper; battery and packet not given there"],
            ["Learning", "α = 0.5, γ = 0.8", "the same", "γ from the paper; α not given there"],
            ["Seeds", "development 101–110; tests 330–369", "tests 370–379", f"test seeds never used in development "
                                                                            f"({sl('method')})"]]
    add_table(s, X0, Y0 + 30000, W0, rows, [1.45, 3.0, 2.35, 4.2], size=11, row_h=400000)
    set_notes(s, "Two sets of settings, with the reason for each. On the right are the base paper's own settings from its "
                 "Table II, used for its own tests. Our tests differ in three places, each for a stated reason: the "
                 "holding step, because 0.05 seconds is shorter than a packet's airtime plus the spread in travel time; "
                 "the fading, because K = 9 is the harshest fading measured at sea while Rayleigh is harsher than any "
                 "measurement; and the MAC, where we also check carrier sensing. QLFR's threshold is now the paper's 0.95.")

    # ---------------- which nodes move: the base paper's model, used in every test of this review
    s = add("move")
    rows = [["Node type (300-node example)", "Count", "QLFR (2021), Sec. VIII", "Our ns-3 runs (measured in one run)"],
            ["Sinks (surface buoys)", str(PM["sinks"]), "fixed on the surface", f"fixed: {PM['sinks_moved']} of "
                                                                                 f"{PM['sinks']} moved"],
            ["Sources (send data)", str(PM["sources"]), "move like every sensor node; start not stated",
             f"random walk at floor depth: {PM['sources_moved']} of {PM['sources']} moved, depth unchanged"],
            ["Relays (forward only)", str(PM["relays"]), "random walk at speed v",
             f"random walk in 3-D: {PM['relays_moved']} of {PM['relays']} moved"],
            ["Speed v", "", "1, 3 or 5 m/s", f"the same; measured {PM['speed_median_mps']:.2f} m/s at v = 3 m/s"],
            ["Direction", "", "random", f"a new random direction every 20 s round ({PM['updates_per_node']} "
                                        "changes per run)"],
            ["Fixed / moving", f"{PM['sinks'] + PM['sources'] + PM['relays']}", f"{PM['sinks']} fixed, "
                                                                                f"{PM['sources'] + PM['relays']} moving",
             f"the same: {PM['sinks']} fixed, {PM['sources_moved'] + PM['relays_moved']} moving"]]
    add_table(s, X0, Y0 + 30000, 5700000, rows, [1.75, 0.8, 1.7, 2.35], size=12, row_h=500000,
              fills=[None] * 5 + [PALE])
    picture(s, "paper_mobility.png", 6400000, Y0 + 30000, w=5250000)
    text_box(s, 6400000, Y0 + 2450000, 5250000, 2650000, [
        ("Read from ns-3:", "the figure is drawn from ns-3's own position log of the demo run (300 sensor nodes, "
                            "v = 3 m/s, seed 370), not from the settings."),
        ("Correction from Review 0:", "we said no node moves. In every result, as in QLFR's model, all sensor nodes "
                                      "move; only the 5 sinks are fixed."),
        ("Not used in this review:", "an extra test with moored relays and 3 AUVs (20 cases), which answered a "
                                     "different question."),
    ], size=12, space=6)
    set_notes(s, "Which nodes are fixed and which move. In the base paper, only the five sinks on the surface are fixed; "
                 "every sensor node, sources included, moves in a random walk at 1, 3 or 5 metres per second. With 300 "
                 "sensor nodes that is 5 fixed and 300 moving. All our tests in this review use the same model. The "
                 "picture is drawn from ns-3's own position log of one run, and the numbers in the table are measured "
                 "from that log. At Review 0 I said no node moves; that was wrong.")

    # ---------------- 13. baselines and validation
    s = add("baselines")
    rows = [["Baseline", "Source", "What it is", "Why it is compared"],
            ["QLFR", "IEEE IoT-J 2021 " + c("QLFR"), "base paper: Q-learning anypath, one list length",
             "the protocol we improve on"],
            ["QLFR + R", "QLFR + our retry", "QLFR with one retry per hop", "does one retry alone close the gap?"],
            ["QLFR + same add-ons", "QLFR + all of v4's recovery parts", "the strongest fair version of QLFR",
             "separates the gain of the recovery parts from the gain of the learning"],
            ["QLAR", "J. Mar. Sci. Eng. 2025 " + c("QLAR"), "single-path Q-learning, link-aware",
             "recent learning protocol with link quality"],
            ["LQ-T2OR", "IEEE TGCN 2026 " + c("LQ-T2OR"), "two-time-scale learning, opportunistic",
             "the newest learning anypath protocol"],
            ["LQARP", "IEEE IoT-J 2026 " + c("LQARP"), "link-quality-aware single-path RL",
             "recent RL routing in QLFR's journal"],
            ["DBR", "classic depth-based routing " + c("DBR"), "beaconless forwarding toward the surface",
             "the baseline of QLFR's own Figs. 6–8"]]
    add_table(s, X0, Y0 + 30000, 7500000, rows, [1.5, 2.2, 2.4, 2.9], size=11.5, row_h=540000)
    text_box(s, 8250000, Y0, 3400000, 5000000, [
        ("ns-3 set-up validated:", "54 of 54 checks against textbook formulas: Thorp loss, noise, airtime, "
                                   "propagation delay, modem energy, two-node delivery at 11 distances, fading."),
        ("Mechanisms checked:", "46 of 46 checks that each part does what it should."),
        ("QLFR reproduced:", f"matches the paper's own Figs. 6 and 8 when collisions are rare ({sl('reproduce')})."),
        ("Same conditions:", "every protocol runs in the same program with the same MAC, channel, movement and "
                             "63-byte packet."),
        ("Not yet like for like:", "LQ-T2OR has one retry, not all of our add-ons."),
    ], size=12, space=7)
    set_notes(s, "We compare against seven baselines, each for a reason. QLFR is the base paper. QLFR with one retry "
                 "asks whether a single retry is enough. QLFR with all our add-ons separates what the recovery parts "
                 "give from what the learning gives. QLAR, LQ-T2OR and LQARP are recent learning protocols from 2025 "
                 "and 2026, and DBR is the classic baseline of the base paper's own figures.")

    # ---------------- re-implementation check: our QLFR against the paper's own figures
    s = add("reproduce")
    picture(s, "paper_fig8_pdr.png", X0, Y0, w=3300000)
    picture(s, "paper_fig6_delay.png", X0, Y0 + 2560000, w=3300000)
    SA = short_airtime() if os.path.exists(os.path.join(RESULTS, "ns3_paper_tests_short_airtime.csv")) else {}
    have_sa = all((0.05, 3.0, Q, n) in SA for n in NODES)
    assert have_sa or DRAFT, "collisions-rare runs of QLFR missing"
    q_sa = [SA[(0.05, 3.0, Q, n)]["pdr"] if have_sa else float("nan") for n in NODES]
    d_sa = [SA[(0.05, 3.0, Q, n)]["delay_s"] if have_sa else float("nan") for n in NODES]
    b_sa = [SA[(0.05, 3.0, B, n)]["pdr"] if have_sa else float("nan") for n in NODES]
    bd_sa = [SA[(0.05, 3.0, B, n)]["delay_s"] if have_sa else float("nan") for n in NODES]
    rows = [["Nodes", "QLFR paper", "QLFR ours, rare", "QLFR ours, 20 kbit/s", "DBR paper", "DBR ours, rare",
             "Delay paper", "Delay ours, rare"]]
    for i, n in enumerate(NODES):
        rows.append([str(n), f"{PD.FIG8_PDR['qlfr'][i]:.1%}", f"{q_sa[i]:.1%}", f"{ptm('pdr', proto=Q)[i]:.1%}",
                     f"{PD.FIG8_PDR['dbr'][i]:.1%}", f"{b_sa[i]:.1%}",
                     f"{PD.FIG6_DELAY['qlfr'][i]:.2f} s", f"{d_sa[i]:.2f} s"])
    add_table(s, X0 + 3500000, Y0 + 30000, W0 - 3500000, rows, [0.8, 0.95, 1.05, 1.2, 0.95, 1.05, 1.05, 1.05], size=12,
              row_h=255000, fills=[None] * 9)
    dp = [100 * (a - b) for a, b in zip(q_sa, PD.FIG8_PDR["qlfr"])]
    dd = [a - b for a, b in zip(d_sa, PD.FIG6_DELAY["qlfr"])]
    bp = [100 * (a - b) for a, b in zip(b_sa, PD.FIG8_PDR["dbr"])]
    bdd = [a - b for a, b in zip(bd_sa, PD.FIG6_DELAY["dbr"])]
    paper5 = {(0.05, 3.0): PD.FIG8_PDR["qlfr"], (0.01, 3.0): PD.FIG11_PDR_K[0.01], (0.1, 3.0): PD.FIG11_PDR_K[0.1],
              (0.05, 1.0): PD.FIG13_PDR_V[1.0], (0.05, 5.0): PD.FIG13_PDR_V[5.0]}
    have5 = all((k, v, Q, n) in SA for k, v in paper5 for n in NODES)
    assert have5 or DRAFT, "collisions-rare QLFR runs at the paper's other k and v missing"
    gap5 = {kv: st.mean(100 * (SA[(*kv, Q, n)]["pdr"] - pp) for n, pp in zip(NODES, ys)) for kv, ys in paper5.items()} \
        if have5 else {}
    py = list(csv.DictReader(open(os.path.join(REPO, "qlfr_repro", "results", "paper_pth_check.csv"))))
    py95 = [st.mean(float(r["pdr"]) for r in py if float(r["pdr_th"]) == 0.95 and float(r["k"]) == 0.05
                    and float(r["speed"]) == 3 and int(r["nodes"]) == n) for n in NODES]
    text_box(s, X0 + 3500000, Y0 + 3130000, W0 - 3500000, 2000000, [
        ("Left, as printed in the paper:", "its Figs. 8 and 6 (“Proposed” is QLFR), k = 0.05 s, v = 3 m/s; values "
                                           "read by eye (about ±0.01)."),
        ("Rare:", "collisions made rare: the same ns-3 program, settings and seeds, each packet 100× shorter on air at "
                  "the same signal-to-noise ratio; the closest ns-3 comes to the paper's model, which has no MAC."),
        ("Result:", f"QLFR {min(dp):+.1f} to {max(dp):+.1f} points from the paper (mean {st.mean(dp):+.1f}), delay "
                    f"{min(dd):+.2f} to {max(dd):+.2f} s; DBR, the paper's own baseline, mean {st.mean(bp):+.1f} points "
                    f"and {st.mean(bdd):+.2f} s. As in the paper, DBR delivers a little more and QLFR is faster."),
        ("All 5 settings of the paper:", (f"k = 0.01, 0.05, 0.1 s and v = 1, 3, 5 m/s: mean {min(gap5.values()):+.1f} to "
                                          f"{max(gap5.values()):+.1f} points from its Figs. 8, 11 and 13."
                                          if gap5 else "being run.")),
        ("So:", "the lower delivery with a 20 kbit/s modem comes from collisions, which the paper's model does not "
                "include: a difference in test conditions, not an error in the paper."),
    ], size=12, space=3)
    set_notes(s, "Before comparing with QLFR, we checked that our QLFR is the paper's QLFR. On the left are the paper's own "
                 "figures, as printed. In the table, the paper's columns are read from them; next to them is our QLFR, "
                 "and our DBR, in ns-3 with the same settings, but with collisions made rare, as in the paper's model. "
                 "Both agree closely with the paper, and the order is the same: DBR delivers a little more, QLFR is faster. "
                 "With a real 20 kilobit per second modem, packets collide, and QLFR delivers less. That is a "
                 "difference in conditions, not a fault in the paper. We also corrected one setting: QLFR's threshold "
                 "is now the paper's 0.95.")

    # ---------------- training and testing
    s = add("method")
    rows = [["", "Training (development)", "Testing"],
            ["Purpose", "choose v4's design and settings: which parts, how many retries, wait times",
             "measure only; nothing is changed after a test has run"],
            ["Random networks (seeds)", "101–110", "330–369 (our tests), 370–379 (the base paper's tests); none used "
                                                   "in development"],
            ["Settings", "our scenarios", "our scenarios, and the base paper's own Table II settings for its tests"],
            ["Q-values", "learned online during each run from fixed starting values; nothing carried between runs",
             "the same, for QLFR and v4 alike: no pre-trained table"],
            ["Data set", "none: the paper's results come from simulation only (Table II), and so do ours",
             "plus measured sea-channel recordings for one extra test"],
            ["When", "until v4 was frozen on 20 Dec 2026", "after 20 Dec 2026"]]
    add_table(s, X0, Y0 + 30000, W0, rows, [2.0, 4.3, 4.7], size=12, row_h=470000, fills=[None] * 6)
    text_box(s, X0, Y0 + 3450000, W0, 1700000, [
        ("Statistics:", "every protocol gets the same network, movement and packet times for a seed; differences are "
                        "paired by seed, with a 95% confidence interval, and a 'higher' must survive Holm's correction "
                        "over all the cases of a test."),
        ("Two exceptions, stated openly:", "(1) the 1–3 buoy test was added after one buoy stood out on seeds 330–339, "
                                           "so it ran on new seeds 360–369; (2) on 22 Dec QLFR's P_th was corrected to "
                                           "the paper's 0.95 and QLFR rerun on the same test seeds; v4 was not changed."),
        ("Recorded:", "every run is a CSV row with its full command; every number here is read from ns3_port/results "
                      "by a script."),
    ], size=12.5, space=6)
    set_notes(s, "Training and testing are kept apart. In a routing protocol like ours there is no offline training: "
                 "each node learns its Q-values during the run, for QLFR and for ours alike. What we did develop is "
                 "the design of version 4, and that was chosen only on development seeds and frozen on 20 December. "
                 "Every test ran afterwards on seeds never used before. The base paper uses no data set; its results "
                 "come from simulation with the settings of its Table II, and we test with those same settings. We "
                 "state two exceptions openly.")

    # ---------------- test plan: what each test checks and why
    s = add("testplan")

    def hi(k):
        a_, b_ = hl(VQ[k][2])
        return f"higher in {a_} of {VQ[k][1]}, lower in {b_}"
    rows = [["Test", "Question it answers", "Why it is needed", "Seeds", "LAQR-E v4 against QLFR"],
            ["Re-implementation check", "Does our QLFR give the paper's own results?",
             "otherwise every comparison could be unfair to QLFR", "370–379", f"yes, when collisions are rare "
                                                                              f"({sl('reproduce')})"],
            ["The base paper's own tests", "Is v4 better in the paper's own setting (its Figs. 6–15)?",
             "their settings, not ours", "370–379", f"higher in 45 of 45 settings ({sl('pt_pdr', 'pt_kv')})"],
            ["Main cases", "Does it hold over load, size, speed and fading?", "1–10 sources, 100–500 nodes, 1–5 m/s",
             "350–359", hi("main")],
            ["QLFR + the same add-ons", "Is the gain from the recovery parts or from the learning?",
             "separates the two", "330–369", f"{pm(VA['main'][3])[0]:+.1f} points (5 buoys), {vb_g:+.1f} (1–3 buoys)"],
            ["One part removed", "What does each part give?", "measures each novelty", "350–359",
             f"{sl('novelty')} and {sl('parts')}"],
            ["Carrier-sensing MAC", "Does the result depend on ALOHA?", "ALOHA is our choice", "330–339", hi("cw")],
            ["7 sea recordings", "Does it hold on fading measured at sea?", "a fading model may not match the sea",
             "330–339", hi("sea")],
            ["1,000 nodes; 1–10 buoys", "Does it scale? How many buoys?", "deployments differ in size", "330–339",
             hi("scale")],
            ["1–3 buoys", "Where does the Q-learning pay?", "with few buoys, depth alone misleads", "360–369",
             hi("buoys")],
            ["Short lists (2–6)", "Do learned links help when few candidates fit?", "small headers, slow modems",
             "350–359", f"{pm(VA['short'][3])[0]:+.1f} points over QLFR + the same add-ons"]]
    add_table(s, X0, Y0 + 30000, W0, rows, [2.2, 3.3, 2.6, 0.9, 2.6], size=11, row_h=410000,
              fills=[PALE, PALE] + [None] * 8)
    set_notes(s, "This is the test plan: each test, the question it answers, and why we need it. The first two are about "
                 "fairness to the base paper: we check our QLFR against the paper's own figures, and we rerun the paper's "
                 "own tests with its settings. The rest check that the result does not depend on one choice of ours, "
                 "such as the MAC or the fading, and measure where each part of version 4 helps.")

    # ---------------- 15. main result
    s = add("main")
    rows = [["Test", "Seeds", "Cases higher / lower (Holm)", "Delivery (points)", "Delay (s)", "Energy, ours ÷ QLFR",
             "Per delivered packet"]]
    for k, label, seeds in TESTS:
        r = VQ[k]
        a, b = pm(r[3])
        rows.append([label, seeds, r[2], f"{a:+.1f} ± {b:.1f}", minus(f"{pm(r[6])[0]:+.2f}"),
                     dash(r[8]).replace(" (mean", ", mean").rstrip(")"), dash(r[9])])
    rows.append(["The base paper's own tests (5 settings × 9 sizes)", "370–379", "45 / 0",
                 f"+{min(pt_g):.1f} to +{max(pt_g):.1f}", f"+{min(pt_d):.2f} to +{max(pt_d):.2f}",
                 f"{min(pt_e):.2f}–{max(pt_e):.2f}×", f"{min(epd):.2f}–{max(epd):.2f}×"])
    sa_ok = all((0.05, 3.0, p_, n) in SA for p_ in (Q, O) for n in NODES)
    assert sa_ok or DRAFT, "collisions-rare runs of ours and QLFR at k = 0.05 s, 3 m/s missing"
    rare = rare_all = None
    if sa_ok:
        # one line per setting of the paper, under its "### k = ... s, v = ... m/s" heading (report_paper_tests.py)
        RL = {}
        for sec in open(os.path.join(RESULTS, "ns3_summary_paper_tests.md")).read().split("\n### k = ")[1:]:
            kv_ = re.match(r"([\d.]+) s, v = ([\d.]+) m/s", sec)
            m_ = re.search(r"Ours against QLFR, collisions rare: delivery higher / lower at (\d+) / (\d+) of 9 node counts "
                           r"\(Holm\), mean ([+-]\d+\.\d) points; delay ([+-]\d+\.\d+) s", sec)
            if m_:
                RL[(float(kv_[1]), float(kv_[2]))] = (int(m_[1]), int(m_[2]), float(m_[3]), float(m_[4]))
        rare = RL[(0.05, 3.0)]
        assert len(RL) == 5 or DRAFT, "collisions-rare comparison missing at some of the paper's settings"
        kv5 = sorted(RL)
        low_ = sorted((100 * (SA[(k, v, O, n)]["pdr"] - SA[(k, v, Q, n)]["pdr"]), n, k, v) for k, v in kv5 for n in NODES
                      if SA[(k, v, O, n)]["pdr"] < SA[(k, v, Q, n)]["pdr"])
        rare_all = {"up": sum(RL[x][0] for x in kv5), "down": sum(RL[x][1] for x in kv5), "n": 9 * len(kv5),
                    "gain": [min(RL[x][2] for x in kv5), max(RL[x][2] for x in kv5)],
                    "delay": [min(RL[x][3] for x in kv5), max(RL[x][3] for x in kv5)],
                    "low_nodes": sorted({n for _, n, _, _ in low_}), "low": [low_[0][0], low_[-1][0]] if low_ else None}
        e_r = [SA[(k, v, O, n)]["energy_J"] / SA[(k, v, Q, n)]["energy_J"] for k, v in kv5 for n in NODES]
        ed_r = [(SA[(k, v, O, n)]["energy_J"] / SA[(k, v, O, n)]["pdr"]) /
                (SA[(k, v, Q, n)]["energy_J"] / SA[(k, v, Q, n)]["pdr"]) for k, v in kv5 for n in NODES]
        lo_a, lo_b = (minus(f"{x:+.1f}") for x in rare_all["low"])
        # check run after that result (v4 unchanged): 100 nodes with beacons every round instead of every 2nd
        dg_ = defaultdict(list)
        for r in csv.DictReader(open(os.path.join(RESULTS, "ns3_diag_v4_beacons_every_round_n100.csv"))):
            dg_[(float(r["k_s"]), float(r["speed_mps"]))].append(float(r["pdr_every1"]))
        assert sorted(dg_) == kv5 and all(len(v) == 10 for v in dg_.values())
        diag = [100 * (st.mean(dg_[kv]) - SA[(*kv, Q, 100)]["pdr"]) for kv in kv5]
        assert min(diag) > 0
        rare_all["beacons_every_round_100"] = [min(diag), max(diag)]
        rare_sentence = (f"With collisions made rare, as in the paper's model: higher at {rare_all['up']} of {rare_all['n']} "
                         f"settings and sizes, lower at {rare_all['down']}, all at "
                         f"{', '.join(map(str, rare_all['low_nodes']))} nodes, the sparsest network ({lo_a} to {lo_b} "
                         f"points). A check run afterwards: with beacons every round instead of every 2nd, v4 is higher "
                         f"there too ({min(diag):+.1f} to {max(diag):+.1f} points).")
        rows.append([f"The base paper's tests, collisions made rare ({len(kv5)} settings × 9 sizes)", "370–379",
                     f"{rare_all['up']} / {rare_all['down']}", f"{rare_all['gain'][0]:+.1f} to {rare_all['gain'][1]:+.1f}",
                     minus(f"{rare_all['delay'][0]:+.2f} to {rare_all['delay'][1]:+.2f}"),
                     f"{min(e_r):.2f}–{max(e_r):.2f}×", f"{min(ed_r):.2f}–{max(ed_r):.2f}×"])
    add_table(s, X0, Y0 + 30000, W0, rows, [3.55, 0.85, 1.15, 1.3, 1.25, 2.05, 1.25], size=12, row_h=300000,
              fills=[None] * 5 + [PALE, PALE])
    text_box(s, X0, Y0 + 3600000, W0, 1550000, [
        ("Why these tests:", f"each answers one question ({sl('testplan')}); QLFR runs with the paper's own P_th = "
                             f"0.95, and our QLFR was first checked against the paper's figures ({sl('reproduce')})."),
        ("", f"With a real modem: higher delivery in {n_up + 45} of {n_cases + 45} cases and settings, lower in "
             f"{n_down}." + (" " + rare_sentence if rare_all else "") + " Delivery, delay: mean change per test, "
             "95% interval over seeds (base paper's tests: range of the 5 test means)."),
        ("The cost:", f"in our tests delay is {minus(f'{min(pm(r[6])[0] for r in VQ.values()):+.2f}')} to "
                      f"{max(pm(r[6])[0] for r in VQ.values()):+.2f} s on average and energy is lower on average; in "
                      f"the base paper's setting ours is {min(pt_d):.1f}–{max(pt_d):.1f} s slower and uses "
                      f"{min(pt_e):.2f}–{max(pt_e):.2f}× the energy ({sl('pt_cost')})."),
    ], size=12, space=4)
    set_notes(s, f"This is the main table. Version 4 delivers more than the base paper in {n_up} of {n_cases} "
                 "cases in our tests, and in 45 of 45 settings in the base paper's own tests. In our tests the delay "
                 "is about the same and the energy lower on average. In the base paper's setting the cost is "
                 "real: about one to two seconds more delay and 1.4 to 2.1 times the energy, which we show on the "
                 "next slides. With collisions made rare, as in the paper's model, ours is still higher almost "
                 "everywhere; it was lower only at 100 nodes, because its beacons every second round are too few in a "
                 "sparse moving network. With beacons every round it is higher there too; we checked that after "
                 "seeing the result, without changing version 4.")

    # ---------------- 16. same add-ons
    s = add("addons")
    rows = [["v4 against QLFR + the same add-ons", "Cases higher / lower (Holm)", "Delivery (points)",
             "Delay shorter / longer", "Delay (s)", "Energy (mean)"]]
    labels = dict((k, l) for k, l, _ in TESTS)
    labels["short"] = "Short lists of 2, 3, 4 or 6 candidates"
    for k in ("main", "cw", "sea", "scale", "buoys", "short"):
        r = VA[k]
        a, b = pm(r[3])
        rows.append([labels[k], r[2], f"{a:+.1f} ± {b:.1f}", r[5], minus(f"{pm(r[6])[0]:+.2f}"),
                     r[8].split("mean ")[1].rstrip(")") + "×"])
    add_table(s, X0, Y0 + 30000, W0, rows, [4.2, 1.6, 1.5, 1.6, 1.0, 1.2], size=12, row_h=470000,
              fills=[None] * 4 + [PALE, PALE])
    em = [float(VA[k][8].split("mean ")[1].rstrip(")")) for k in ("main", "cw", "sea", "scale", "buoys", "short")]
    text_box(s, X0, Y0 + 3400000, W0, 1750000, [
        ("Why this test:", "the recovery parts could be added to any protocol; this test shows whether the gain comes "
                           "from them or from v4's learning."),
        ("What we found:", f"the add-ons alone lift QLFR by {pm(addq[3])[0]:+.1f} points in the main cases. With 3 or "
                           "more buoys and full lists, v4 and QLFR given the same add-ons differ by less than 1 point: "
                           "the gain over the base paper comes from the recovery parts."),
        ("Where v4 is ahead:", f"with 1–3 buoys ({vb_g:+.1f} points, {minus(f'{vb_d:+.2f}')} s) "
                               f"and with short lists ({pm(VA['short'][3])[0]:+.1f} points); it is also faster in "
                               f"most tests. Energy is {min(em):.2f}–{max(em):.2f}× on average."),
    ], size=12.5, space=5)
    set_notes(s, "This is the question a reviewer will ask: what if QLFR gets the same retries, notices and beacon "
                 "saving? Then, with several buoys and full lists, it is within about one point of ours. So the gain "
                 "comes mainly from the recovery method, and that is now our main claim. The learning pays in two "
                 "places: with one to three buoys, and with short candidate lists.")

    # ---------------- 17. parts
    s = add("parts")
    PARTS = [("no retries", "Up to 3 retries"), ("no delivery notices", "Delivery notices"),
             ("no random retry delay", "Random wait before a retry"), ("beacons every round", "Beacons every 2nd round"),
             ("2 retries instead of 3", "Third retry"), ("lists stop at 95% reliability", "Full lists"),
             ("notices do not repeat earlier deliveries", "Notices repeat deliveries"),
             ("no retry on the last hop", "Retry on the last hop"),
             ("no Q-learning: fixed depth rule", "Q-learning (5 buoys)"),
             ("no retry suppression", "Cancelling needless retries")]
    vals = [-pm(abl[k][3])[0] for k, _ in PARTS]
    assert vals == sorted(vals, reverse=True) and min(vals) > 0, vals
    tiny = {k: pm(abl[k][3])[0] for k in ("no discount", "links from beacons only", "no progress memory")}
    assert all(0 < v < 0.2 for v in tiny.values()), tiny   # removing these raises delivery a little
    # rounded here as on slide 5 and in the text (PowerPoint would round 1.65 up, Python's format rounds it down)
    ch = chart(s, XL_CHART_TYPE.BAR_CLUSTERED, X0, Y0, 6600000, 5050000, [lab for _, lab in PARTS],
               [("Delivery lost (points)", [float(f"{v:.1f}") for v in vals])], [TEAL], fmt="0.0", legend=False, font=11,
               label_pos=XL_LABEL_POSITION.OUTSIDE_END, vmin=0, vmax=18,
               title="Delivery lost when the part is removed (points), 5 cases, seeds 350–359")
    ch.category_axis.reverse_order = True
    for k, v in enumerate(vals):
        p = ch.plots[0].series[0].points[k]
        p.format.fill.solid()
        p.format.fill.fore_color.rgb = RED if v >= 1 else SLATE
    nn = abl["no delivery notices"]
    bb = abl["beacons every round"]
    text_box(s, 7350000, Y0, 4300000, 5050000, [
        ("Largest effect, the retries:", f"without them delivery falls by {-pm(abl['no retries'][3])[0]:.1f} "
                                         f"points, lower in {hl(abl['no retries'][2])[1]} of 5 cases."),
        ("Notices and sparse beacons save energy:", f"without notices {nn[8].split('mean ')[1].rstrip(')')}× the "
                                                    f"energy and {pm(nn[6])[0]:+.2f} s; beacons every round "
                                                    f"{bb[8].split('mean ')[1].rstrip(')')}× the energy."),
        ("Learning, where it pays:", f"with 1–3 buoys, without Q-learning delivery falls by {pm(nq_b[3])[0]:.1f} "
                                     f"points ({hl(nq_b[2])[0]} of {nq_b[1]} cases); with short lists, links from "
                                     f"beacons only lose {pm(beacon_s[3])[0]:.1f} points ({hl(beacon_s[2])[0]} of "
                                     f"{beacon_s[1]}). With 5 buoys and full lists both are below 1 point "
                                     f"({sl('learning')})."),
        ("No loss when removed:", f"the discount ({tiny['no discount']:+.2f} points), links learned from data "
                                  f"({tiny['links from beacons only']:+.2f}) and progress memory "
                                  f"({tiny['no progress memory']:+.2f}, but "
                                  f"{abl['no progress memory'][8].split('mean ')[1].rstrip(')')}× the energy)."),
        ("Not justified:", "the discount 0.8: dropping it gives 1.15 points more with 1–3 buoys. A simpler version "
                           "without it needs new seeds (380 and above) before it can replace v4."),
    ], size=12.5, space=8)
    assert abs(float(summ("buoys", "LAQR-E v4 vs no discount")[3].split()[0]) + 1.15) < 1e-9
    set_notes(s, "We removed one part at a time and measured what is lost. Without retries, delivery drops by "
                 f"{-pm(abl['no retries'][3])[0]:.0f} points: that is by far the largest effect. The notices and the sparse beacons mainly save energy. "
                 "The learning parts show almost nothing with five buoys and full lists, but they matter with few "
                 "buoys and short lists. One part, the discount, is not justified, and a simpler version will drop it.")

    # ---------------- 18. where learning pays
    s = add("learning")
    h, rb = cases("buoys")
    cb = {x: i for i, x in enumerate(h)}
    rows = [["300 nodes unless stated", "v4", "No Q-learning (depth rule)", "QLFR + same add-ons", "QLFR"]]
    if have95:
        h9, r9 = means9("buoys")
    for key, lab in (("300 nodes, 1 buoy", "1 buoy"), ("300 nodes, 2 buoys", "2 buoys"),
                     ("300 nodes, 3 buoys", "3 buoys"), ("500 nodes, 1 buoy", "500 nodes, 1 buoy"),
                     ("500 nodes, 2 buoys", "500 nodes, 2 buoys")):
        r = rb[key]
        qv = pct(r9[key][h9.index(Q95)])[0] if have95 else pct(r[cb["QLFR (published)"]])[0]
        rows.append([lab] + [f"{pct(r[cb[x]])[0]:.1f}%" for x in
                             ("LAQR-E v4", "no Q-learning: fixed depth rule", "QLFR + the same add-ons")] + [f"{qv:.1f}%"])
    add_table(s, X0, Y0 + 30000, 5900000, rows, [2.3, 0.9, 1.5, 1.4, 0.9], size=12, row_h=480000)
    h, rs = cases("short")
    cs = {x: i for i, x in enumerate(h)}
    keys = ["300 nodes, list of 2", "300 nodes, list of 3", "300 nodes, list of 4", "300 nodes, list of 6"]
    chart(s, XL_CHART_TYPE.COLUMN_CLUSTERED, 6750000, Y0, 4900000, 3300000, ["2", "3", "4", "6"],
          [("v4", [pct(rs[k][cs["LAQR-E v4"]])[0] / 100 for k in keys]),
           ("v4, links from beacons only", [pct(rs[k][cs["links from beacons only"]])[0] / 100 for k in keys]),
           ("QLFR + same add-ons", [pct(rs[k][cs["QLFR + the same add-ons"]])[0] / 100 for k in keys])],
          [TEAL, GOLD, SLATE], fmt="0%", font=11, vmin=0, vmax=1, label_pos=XL_LABEL_POSITION.OUTSIDE_END,
          title="Short lists: delivery by list length, 300 nodes, 10 sources")
    text_box(s, X0, Y0 + 3050000, 5900000, 2050000, [
        ("Few buoys:", f"v4 vs QLFR + same add-ons {pm(VA['buoys'][3])[0]:+.1f} points in {hl(VA['buoys'][2])[0]} "
                       f"of {VA['buoys'][1]} cases. Likely reason: with many buoys, up is nearly always toward a buoy, "
                       "so depth is a good guide; with one buoy a shallow node can still be far from it sideways, "
                       "and only a learned remaining time shows that."),
        ("Honest note:", "this test was added after one buoy stood out on seeds 330–339, so it was run on new seeds "
                         "(360–369). One of its 7 cases uses moored relays and 3 AUVs (not in the table)."),
    ], size=12.5, space=6)
    text_box(s, 6750000, Y0 + 3400000, 4900000, 1700000, [
        ("Short lists:", f"links learned from data add {pm(beacon_s[3])[0]:+.1f} points over links from beacons "
                         f"only; v4 vs QLFR + same add-ons {pm(VA['short'][3])[0]:+.1f} points (8 of 8). Useful when "
                         "the header or the modem allows only 2–4 candidates."),
        ("But:", "a short list never delivers the most; full lists of 8 do."),
    ], size=12.5, space=6)
    set_notes(s, "Here the learning pays. With one buoy, version 4 delivers about 94 percent; without its "
                 "Q-learning, or QLFR with the same add-ons, about 86 to 87 percent. The likely reason is that with "
                 "one buoy, going up is not the same as going toward the buoy. On the right, with short lists, the "
                 "links learned from overheard forwards add about 11 points.")

    # ---------------- 19. base paper's tests: settings
    s = add("pt_set")
    rows = [["Setting", "The paper (Table II, Sec. VIII)", "Our ns-3 runs"],
            ["Volume, nodes", "500 m cube, 100–500 nodes", "the same: 100, 150, …, 500"],
            ["Sources, sinks", "5 sources; 5 sinks fixed at the surface", "the same; sources on the floor (the "
                                                                          "paper does not say where)"],
            ["Movement", "every sensor node: random walk at v", "the same; sources stay at floor depth"],
            ["Range, fading", "R = 150 m, Rayleigh", "R = 150 m hard edge; Rayleigh; 123 dB gives link "
                                                     "quality 0.985 / 0.958 / 0.898 at 50 / 100 / 150 m"],
            ["Power, learning", "2 W / 0.5 W; γ = 0.8", "the same"],
            ["Holding step k, speed", "0.01, 0.05, 0.1 s; random walk 1, 3, 5 m/s", "the same"],
            ["QLFR's threshold P_th", "0.95 (Sec. IV-D)", "0.95 (first run used 0.90 by mistake; rerun)"],
            ["MAC", "none (MATLAB, no collisions)", f"ALOHA, real collisions; also with collisions made rare "
                                                    f"({sl('reproduce')})"],
            ["Not given in the paper", "battery, packet, modem, traffic",
             "1000 J; 63 bytes; 20 kbit/s at 40 kHz; 1 packet per source per 20 s round, 50 rounds"]]
    add_table(s, X0, Y0 + 30000, 7300000, rows, [1.7, 2.6, 3.4], size=12, row_h=470000,
              fills=[None] * 6 + [PALE, PALE, PALE])
    note_box(s, 8050000, Y0 + 30000, 3600000, 3000000, [
        ("What was run:", f"{len(pt_rows)} runs: 5 settings (k, v) × 9 node counts × 10 seeds (370–379, never used "
                          "before) for QLFR and v4, and DBR at k = 0.05 s, 3 m/s. QLFR's 450 runs were repeated "
                          "with P_th 0.95; those are shown."),
        ("Computer time:", f"{hours:.1f} h in all, 6 runs at a time."),
        ("Not rerun:", "EEDBR, DVOR (its Figs. 6–8) and QELAR (Fig. 9): not in our ns-3 program."),
    ], size=12.5)
    note_box(s, 8050000, Y0 + 3200000, 3600000, 1800000, [
        ("Checked:", "every run's full command is stored; 6 random runs re-run from it gave identical numbers. The "
                     "range option is off by default and leaves older results byte-identical."),
    ], size=12.5, fill=LIGHT)
    set_notes(s, "To compare fairly, we reran the base paper's own tests with its own settings from "
                 "its Table II: the same volume, node counts, sinks, range, fading, power, holding steps and QLFR "
                 "threshold. The one difference is the MAC: in ns-3 packets really collide with a 20 kilobit per second modem; "
                 "we also ran the test with collisions made rare, as in the paper's model. Where the paper gives no value, "
                 "like the battery or the modem, we used ours and mark it.")

    # ---------------- 20. base paper's tests: delivery and throughput
    s = add("pt_pdr")
    cats = [str(n) for n in NODES]
    wp, wc, gp = 3480000, 3680000, 127000
    text_box(s, X0, Y0 - 30000, wp, 330000, [("The paper [2], as printed:", "")], size=12)
    picture(s, "paper_fig8_pdr.png", X0, Y0 + 300000, w=wp)
    f8 = PD.FIG8_PDR["qlfr"]
    text_box(s, X0, Y0 + 2980000, wp, 1150000, [
        ("", f"Its Fig. 8, MATLAB, no MAC layer; “Proposed” (red) is QLFR: {min(f8[1:]):.1%}–{max(f8[1:]):.1%} from "
             f"150 to 500 nodes. Our QLFR with collisions made rare gives {min(q_sa):.1%}–{max(q_sa):.1%} "
             f"({sl('reproduce')})."),
    ], size=11)
    line_chart(s, X0 + wp + gp, Y0, wc, 4150000, cats,
               [("LAQR-E v4 (ours)", ptm("pdr"), TEAL, False), ("QLFR (base paper)", ptm("pdr", proto=Q), RED, False),
                ("DBR", ptm("pdr", proto=B), SLATE, False)],
               "Ours in ns-3: delivery ratio", fmt="0%", vmin=0.3, vmax=1.0, font=10)
    line_chart(s, X0 + wp + wc + 2 * gp, Y0, wc, 4150000, cats,
               [("LAQR-E v4 (ours)", ptm("throughput_bps"), TEAL, False),
                ("QLFR (base paper)", ptm("throughput_bps", proto=Q), RED, False),
                ("DBR", ptm("throughput_bps", proto=B), SLATE, False)],
               "Ours in ns-3: throughput (bit/s)", fmt="0", vmin=40, vmax=130, font=10)
    r6 = pts["Figs. 6-8 (k = 0.05 s, v = 3 m/s)"]
    assert r6[2].endswith(" points"), r6[2]
    text_box(s, X0, Y0 + 4250000, W0, 900000, [
        ("", f"20 kbit/s modem, k = 0.05 s, 3 m/s, mean of 10 seeds per point. Ours higher at all 9 node counts after Holm "
             f"({r6[2]} on average): ours {min(ptm('pdr')):.1%}–{max(ptm('pdr')):.1%}, QLFR "
             f"{min(ptm('pdr', proto=Q)):.1%}–{max(ptm('pdr', proto=Q)):.1%}, DBR "
             f"{min(ptm('pdr', proto=B)):.1%}–{max(ptm('pdr', proto=B)):.1%}. Throughput = delivered packets × 63 "
             f"bytes × 8 / 1000 s; 126 bit/s is the most possible. Why this test: the paper's own settings, not ours."),
    ], size=11.5)
    set_notes(s, "On the left is the base paper's own Figure 8, as printed: QLFR, marked Proposed, delivers about 97 "
                 "percent, in MATLAB, where packets never collide. Our QLFR with collisions made rare gives nearly the "
                 "same. In the middle, the same test in ns-3 with a real modem: ours in blue reaches 98 to 99.6 percent "
                 "from 200 nodes on; QLFR in red delivers less because packets collide. On the right, throughput: ours "
                 "is close to the 126 bits per second that is the most possible.")

    # ---------------- 21. base paper's tests: cost
    s = add("pt_cost")
    cw, gp, rh = 3610000, 130000, 2420000
    for row, fig in enumerate(("paper_fig6_delay.png", "paper_fig7_lifetime.png")):
        picture(s, fig, X0 + 100000, Y0 + row * (rh + 100000), h=rh - 20000)
    line_chart(s, X0 + cw + gp, Y0, cw, rh, cats,
               [("Ours", ptm("delay_s"), TEAL, False), ("QLFR", ptm("delay_s", proto=Q), RED, False),
                ("DBR", ptm("delay_s", proto=B), SLATE, False)],
               "Ours in ns-3: delay (s), as its Fig. 6", fmt="0.0", vmin=0, font=9)
    line_chart(s, X0 + 2 * (cw + gp), Y0, cw, rh, cats,
               [("Ours", ptm("energy_J", scale=1e-3), TEAL, False), ("QLFR", ptm("energy_J", proto=Q, scale=1e-3), RED, False),
                ("DBR", ptm("energy_J", proto=B, scale=1e-3), SLATE, False)],
               "Ours in ns-3: total energy (kJ)", fmt="0", vmin=0, font=9)
    line_chart(s, X0 + cw + gp, Y0 + rh + 100000, cw, rh, cats,
               [("Ours", ptm("lifetime_s", scale=1 / 3600), TEAL, False),
                ("QLFR", ptm("lifetime_s", proto=Q, scale=1 / 3600), RED, False),
                ("DBR", ptm("lifetime_s", proto=B, scale=1 / 3600), SLATE, False)],
               "Ours in ns-3: lifetime (h), as its Fig. 7", fmt="0", vmin=0, font=9)
    text_box(s, X0 + 2 * (cw + gp), Y0 + rh + 130000, cw, rh, [
        ("Left, the paper [2] as printed:", "its Figs. 6 and 7 (MATLAB, no MAC; “Proposed” is QLFR). The charts are "
                                            "our ns-3 runs, 20 kbit/s modem, 10 seeds per point."),
        ("Our cost, in all 5 settings:", f"{min(pt_d):.2f}{NB}–{NB}{max(pt_d):.2f} s more delay, {min(pt_e):.2f}{NB}–"
                                         f"{NB}{max(pt_e):.2f}× the energy, {min(pt_l):.2f}{NB}–{NB}{max(pt_l):.2f}× the "
                                         f"lifetime: ours sends {min(txr):.1f}{NB}–{NB}{max(txr):.1f}× as many data "
                                         f"transmissions per packet (retries, full lists)."),
        ("Per delivered packet", f"the energy is {min(epd):.2f}{NB}–{NB}{max(epd):.2f}× QLFR's."),
    ], size=10.5, space=4)
    set_notes(s, "On the left are the paper's own Figures 6 and 7, delay and lifetime, as printed. Next to them, the same "
                 "measures from our ns-3 runs. This is our cost, and we show it openly. In the base paper's setting ours "
                 "is one to two seconds slower, uses 1.4 to 2.1 times the energy, and the first battery runs out sooner, "
                 "because it sends two to four and a half times as many copies. Per delivered packet the energy is about "
                 "the same.")

    # ---------------- 22. base paper's tests: k and v
    s = add("pt_kv")
    head, body = ["Ours against QLFR"], [[] for _ in range(7)]
    for key, r in pts.items():
        kv = (float(re.search(r"k = ([\d.]+) s", key).group(1)), float(re.search(r"v = ([\d.]+) m/s", key).group(1)))
        figs = re.search(r"Figs\. ([\d-]+)", key).group(1).replace("-", "–")
        head.append([f"k = {kv[0]:g} s", f"v = {kv[1]:g} m/s", f"Figs. {figs}"])
        for j, val in enumerate([r[1], r[2].replace(" points", ""), "+" + r[5].lstrip("+"), "+" + r[4].lstrip("+"),
                                 dash(r[6]).replace("x", "×"), dash(r[7]).replace("x", "×"), minus(f"{gap5[kv]:+.1f}")]):
            body[j].append(val)
    names = ["Higher / lower (node counts)", "Delivery (points)", "Throughput (bit/s)", "Delay (s)", "Energy (× QLFR)",
             "Lifetime (× QLFR)", "Our QLFR rare − paper"]
    rows = [head] + [[n_] + b_ for n_, b_ in zip(names, body)]
    add_table(s, X0, Y0 + 30000, 7000000, rows, [1.6, 1.0, 1.0, 1.0, 1.0, 1.0], size=12, row_h=300000)
    hp = 2470000
    picture(s, "paper_fig11_pdr_k.png", X0 + 7350000, Y0, h=hp)
    picture(s, "paper_fig13_pdr_v.png", X0 + 7350000, Y0 + hp + 100000, h=hp)
    q01 = ptm("pdr", 0.01, 3.0, proto=Q)
    vg = [float(pts[f"Figs. 13-15, v = {v} m/s (k = 0.05 s)"][2].split()[0]) for v in (1, 5)]
    s01 = [SA[(0.01, 3.0, Q, n)]["pdr"] for n in NODES]
    text_box(s, X0, Y0 + 3200000, 7000000, 1950000, [
        ("Right, the paper [2] as printed:", "its Figs. 11 and 13, QLFR's delivery at each k and v (MATLAB, no MAC). "
                                             "Last row: our QLFR with collisions made rare minus these figures, mean "
                                             "over the 9 node counts."),
        ("Why this test:", "the paper's own sensitivity tests; k sets how long candidates wait, v how fast links change. "
                           "Ours delivers more in all 45 settings, and is slower in every one."),
        ("k = 0.01 s:", f"QLFR delivers {min(q01):.1%}–{max(q01):.1%} with the 20 kbit/s modem but {min(s01):.1%}–"
                        f"{max(s01):.1%} with collisions rare: a 63-byte packet takes 25 ms on air, longer than the "
                        f"10 ms step, so the next candidate starts before it can hear the first."),
        ("Speed 1 to 5 m/s:", f"changes the gain little ({min(vg):+.1f} to {max(vg):+.1f} points)."),
    ], size=11, space=4)
    set_notes(s, "The paper also varies the holding step k and the speed. On the right are its own Figures 11 and 13. "
                 "The last column of the table shows that our QLFR, with collisions made rare, is within about two "
                 "points of those figures at every setting. With the real modem, ours delivers more in all 45 settings. "
                 "The biggest gap is at the shortest step, 0.01 seconds: a packet takes longer on air than the step, so "
                 "candidates cannot hear each other in time.")

    # ---------------- 23. real sea channels
    s = add("sea")
    sq, sa = VQ["sea"], VA["sea"]
    rows = [["Recording site", "Range", "Hydrophones", "Fade depth (1%)", "Fade lasts"],
            ["Singapore (shallow)", "0.1–0.4 km", "3", "−2.3 dB", "4.3 s"], ["Norway", "0.27 km", "64", "−0.5 dB", "2.7 s"],
            ["N. Atlantic", "1 km", "12", "−1.8 dB", "0.65 s"], ["N. Atlantic", "3–7 km", "12", "−2.3 dB", "1.6 s"],
            ["Hawaii", "7 km", "24", "−1.9 dB", "10.7 s"], ["Mariana Trench (deep)", "8.7 km", "8", "−0.2 dB", "6.6 s"],
            ["Japan", "14 km", "21", "−0.4 dB", "11.6 s"]]
    add_table(s, X0, Y0 + 30000, 5900000, rows, [1.85, 0.95, 1.45, 1.3, 1.0], size=12, row_h=430000)
    text_box(s, X0, Y0 + 3750000, 5900000, 1350000, [
        ("A site", "is a sea trial where a transmitter sent known signals to hydrophones (underwater microphones); "
                   "the recording gives each hydrophone's channel gain over time. Rayleigh fading, the paper's model, "
                   "has 1% fades of −20 dB."),
    ], size=11.5)
    text_box(s, 6750000, Y0, 4900000, 5100000, [
        ("Data:", "Underwater Acoustic Channel Library " + c("UWA") + ": measured channel responses from sea trials, "
                  "public on Zenodo; we used 7 of its recordings."),
        ("Why this test:", "the paper and our main tests use a fading model; this checks that the result holds on "
                           "fading measured at sea. It is our own extra test, independent of the paper's tests."),
        ("How:", "each ns-3 link replays one hydrophone's recorded gain from its own start time, so fades last as "
                 "long as they did at sea; 7 sites × 2, 5, 10 sources, seeds 330–339, nothing tuned."),
        ("Result:", f"v4 delivers more than QLFR in {hl(sq[2])[0]} of {sq[1]} cases, {dash(sq[4])} points, at "
                    f"{dash(sq[8]).split(' (')[0]} its energy; against QLFR + the same add-ons {pm(sa[3])[0]:+.1f} "
                    "points, the same picture as with modelled fading."),
        ("Why K = 9 in our tests:", "it is the lowest Rician K, so the harshest fading, of any hydrophone in these "
                                    "recordings (Singapore)."),
    ], size=12.5, space=7)
    set_notes(s, "To check that the result is not an artefact of a fading model, we replayed channels measured at sea. "
                 "Each site is a sea trial where a transmitter sent signals to hydrophones, and the library records the "
                 "channel over time. The data are public. This is our own extra test, separate from the base paper's "
                 "tests. Version 4 delivers more than QLFR at every site and load. The fades at sea are much shallower "
                 "than Rayleigh fading; the harshest we found, K = 9, is the fading we use in our main tests.")

    # ---------------- 24. claims
    s = add("claims")
    nr = abl["no retries"]
    rows = [["Claim", "What it is", "Evidence (seeds never used for tuning)"],
            ["1 (main): the recovery method", "up to 3 retries after a random wait, delivery notices from the buoys, "
                                              "beacons every 2nd round, full lists",
             f"without the retries delivery falls by {-pm(nr[3])[0]:.1f} points; without the notices by "
             f"{-pm(nn[3])[0]:.1f} points, at {nn[8].split('mean ')[1].rstrip(')')}× the energy; the same parts lift "
             f"QLFR by {pm(addq[3])[0]:.1f} points"],
            ["2: learned remaining time", "one Q-learning rule in the header field QLFR already has",
             f"1–3 buoys: {vb_g:+.1f} points and {minus(f'{vb_d:+.2f}')} s "
             f"over QLFR + same add-ons, {hl(VA['buoys'][2])[0]} of {VA['buoys'][1]} cases"],
            ["3 (narrow): links learned from data", "reception learned from the order of overheard forwards (N1, "
                                                    "Theorem 1: never optimistic)",
             f"short lists: {pm(VA['short'][3])[0]:+.1f} points over QLFR + same add-ons; estimate within +0.1 on "
             "7.3 million samples"],
            ["Measured: losses come together (N2)", "a hop fails up to 2.4× more often than independence predicts",
             "why a retry after a random wait works better than more candidates"],
            ["Measured: free sonar (N5)", "the forward a sender waits for gives a range",
             "about 1,700 ranges per run, median error 1.6 m (measured before v4)"]]
    add_table(s, X0, Y0 + 30000, W0, rows, [2.6, 3.9, 4.6], size=12, row_h=640000,
              fills=[PALE, None, None, None, None])
    note_box(s, X0, Y0 + 4050000, W0, 950000, [
        ("We do not claim", "that learning raises delivery in general: with 5 buoys and full lists, v4 and QLFR given "
                            "the same add-ons differ by less than 1 point. Duplicate suppression, overhearing and "
                            "per-hop list sizing as such are prior art."),
    ], size=12.5)
    set_notes(s, "Our claims are now stated around what the tests show. The main claim is the recovery method; it "
                 "is not tied to one routing rule. The second is the learned remaining time, which pays with few "
                 "buoys. The third, narrow, is learning links from overheard forwards for short lists. We also say "
                 "clearly what we do not claim.")

    # ---------------- 25. costs and limitations
    s = add("costs")
    # Ours vs QLFR, measure by measure; the last cell is shaded from dark green (clearly better) to dark red (clearly worse).
    GR = {2: RGBColor(0x9F, 0xD4, 0xA8), 1: RGBColor(0xD6, 0xEE, 0xD9), 0: RGBColor(0xFF, 0xF2, 0xCC),
          -1: RGBColor(0xF8, 0xD7, 0xD3), -2: RGBColor(0xEE, 0xA5, 0x9D)}
    hd_, cs_ = (means9("main") if have95 else cases("main"))
    qcol = hd_.index(Q95 if have95 else "QLFR (published)")
    ocol = hd_.index("LAQR-E v4")
    num_ = lambda cell, k: float(cell.split(",")[k].strip().rstrip("%s").strip())  # noqa: E731
    mq_p = st.mean(num_(r[qcol], 0) for r in cs_.values())
    mo_p = st.mean(num_(r[ocol], 0) for r in cs_.values())
    mq_d = st.mean(num_(r[qcol], 1) for r in cs_.values())
    mo_d = st.mean(num_(r[ocol], 1) for r in cs_.values())
    life_q = [PT[(0.05, 3.0, Q, n)]["lifetime_s"] / 3600 for n in NODES]
    life_o = [PT[(0.05, 3.0, O, n)]["lifetime_s"] / 3600 for n in NODES]
    dq_, do_ = ptm("delay_s", proto=Q), ptm("delay_s")
    vm = VQ["main"]
    rare_txt = (f"{rare_all['gain'][0]:+.1f} to {rare_all['gain'][1]:+.1f} points; higher in {rare_all['up']} of "
                f"{rare_all['n']}, lower in {rare_all['down']}" if rare_all else "being run")
    assert not rare_all or rare_all["low_nodes"] == [100]
    sa_q = [SA[(k, v, Q, n)]["pdr"] for k, v in kv5 for n in NODES] if rare_all else [float("nan")]
    sa_o = [SA[(k, v, O, n)]["pdr"] for k, v in kv5 for n in NODES] if rare_all else [float("nan")]
    allk = [(k, v, n) for k, v in sets for n in NODES]
    rng = lambda xs, f: f"{f(min(xs))}–{f(max(xs))}"  # noqa: E731
    pc1 = lambda x: f"{100 * x:.1f}%"  # noqa: E731
    rows = [["Measure", "Where measured", "QLFR (base paper)", "LAQR-E v4 (ours)", "Ours against QLFR"],
            ["Delivery", f"our tests, {n_cases} cases", f"{mq_p:.1f}%", f"{mo_p:.1f}%",
             f"{pm(vm[3])[0]:+.1f} points; higher in {n_up} of {n_cases}"],
            ["Delivery", "paper's tests, 20 kbit/s modem", rng([PT[(k, v, Q, n)]["pdr"] for k, v, n in allk], pc1),
             rng([PT[(k, v, O, n)]["pdr"] for k, v, n in allk], pc1),
             f"{min(pt_g):+.1f} to {max(pt_g):+.1f} points; higher in 45 of 45"],
            ["Delivery", "paper's tests, collisions rare", rng(sa_q, pc1), rng(sa_o, pc1), rare_txt],
            ["Delivery", "QLFR given our recovery parts", "–", "–",
             f"{pm(VA['main'][3])[0]:+.1f} points (5 buoys); {pm(VA['buoys'][3])[0]:+.1f} (1–3 buoys)"],
            ["Delay", "our tests", f"{mq_d:.2f} s", f"{mo_d:.2f} s", f"{minus(f'{pm(vm[6])[0]:+.2f}')} s"],
            ["Delay", "paper's tests", rng([PT[(k, v, Q, n)]["delay_s"] for k, v, n in allk], lambda x: f"{x:.2f}") + " s",
             rng([PT[(k, v, O, n)]["delay_s"] for k, v, n in allk], lambda x: f"{x:.2f}") + " s",
             f"+{min(pt_d):.2f} to +{max(pt_d):.2f} s"],
            ["Total energy", "our tests", "–", "–", vm[8].replace("-", "–") + " QLFR's"],
            ["Total energy", "paper's tests", "–", "–", f"{min(pt_e):.2f}–{max(pt_e):.2f}× QLFR's"],
            ["Energy per packet", "our tests / paper's tests", "–", "–",
             f"{vm[9].replace('-', '–')} / {min(epd):.2f}–{max(epd):.2f}×"],
            ["Network lifetime", "paper's tests", rng([PT[(k, v, Q, n)]["lifetime_s"] / 3600 for k, v, n in allk],
                                                       lambda x: f"{x:.1f}") + " h",
             rng([PT[(k, v, O, n)]["lifetime_s"] / 3600 for k, v, n in allk], lambda x: f"{x:.1f}") + " h",
             f"{min(pt_l):.2f}–{max(pt_l):.2f}× QLFR's"],
            ["Sends per packet", "paper's tests", "–", "–", f"{min(txr):.1f}–{max(txr):.1f}× QLFR's"],
            ["Design", "parts", "Q-learning + list", f"+ 3 novelties ({sl('novelty')})",
             "more parts; discount 0.8 not yet justified"]]
    grade = [2, 2, 1, 0, -1, -2, 1, -2, 1, -2, -2, -1]
    assert len(grade) == len(rows) - 1
    tb_ = add_table(s, X0, Y0 + 30000, W0, rows, [1.6, 2.75, 1.6, 1.75, 4.1], size=12, row_h=262000,
                    fills=[None] * len(grade))
    for i, g in enumerate(grade, 1):
        tb_.cell(i, 4).fill.solid()
        tb_.cell(i, 4).fill.fore_color.rgb = GR[g]
    text_box(s, X0, Y0 + 4000000, W0, 1150000, [
        ("Read as:", "our tests, means of the 16 main cases; paper's tests, the range over its 45 settings (last "
                     "column: range of the 5 settings' means). Shading: dark green, clearly better, to dark red, "
                     "clearly worse."),
        ("The 4 lower, all at 100 nodes:", (f"beacons every 2nd round are too few when nodes move; every round puts v4 above QLFR there "
                           f"({rare_all['beacons_every_round_100'][0]:+.1f} to {rare_all['beacons_every_round_100'][1]:+.1f} "
                           f"points) but costs energy in dense networks: the beacon rate should follow density."
                           if rare_all else "being run.")),
        ("Not tested with v4:", "failed nodes or buoys, empty areas, rough sea, clock and depth errors, 20–50 sources, "
                                "the second simulator; simulation only."),
    ], size=12, space=2)
    set_notes(s, "We list the costs ourselves. The table compares the base paper's QLFR and our version 4 measure by "
                 "measure; green means ours is better, red means ours is worse. Ours delivers more everywhere. The price "
                 "is delay, and in the base paper's setting also energy and network lifetime, because ours sends more "
                 "copies of each packet. Given the same recovery parts, QLFR comes close with many buoys. One part of "
                 "version 4, the discount, is not justified yet and will be dropped in a simpler version.")

    # ---------------- repository, NetAnim files and how each result is made
    s = add("repro")
    for f_ in ("ns3_port/batch.py", "ns3_port/paper_tests.py", "ns3_port/report_v4.py", "ns3_port/report_paper_tests.py",
               "ns3_port/build_ns3.sh", "ns3_port/check_mechanisms.sh", "ns3_port/validate_ns3.py",
               "ns3_port/gui/paper_demo.sh", "ns3_port/gui/netanim_prepare.py", "ns3_port/gui/setup_netanim.sh",
               "ns3_port/gui/netanim-3.110.patch", "qlfr_repro/paper_digitized.py", "second_sim/README.md",
               "docs/37_base_paper_tests.md", "docs/reviews/review1/build_review1_deck.py"):
        assert os.path.exists(os.path.join(REPO, f_)), f_
    rows = [["Folder or file", "What it holds"],
            ["ns3_port/scratch/laqr-sim/laqr-sim.cc", f"the ns-3 program: LAQR-E v4, QLFR and the other baselines "
                                                       f"({lines:,} lines)"],
            ["ns3_port/batch.py, paper_tests.py", "run every case and seed; one CSV row per run, with its full command"],
            ["ns3_port/results/", "every result CSV; summary tables (ns3_summary_*.md); figures"],
            ["ns3_port/report_v4.py, report_paper_tests.py", "tables with 95% intervals and Holm's correction, and "
                                                             "figures, from the CSVs"],
            ["ns3_port/gui/, run_netanim.sh", "demo and NetAnim: paper_demo.sh, netanim_prepare.py, setup_netanim.sh"],
            ["qlfr_repro/", "Python QLFR without collisions; the paper's figure values (paper_digitized.py)"],
            ["second_sim/, scripts/, data/", "second simulator; analysis scripts; sea-channel sample"],
            ["docs/", "one note per step (01–37); reviews/ builds these slides"]]
    add_table(s, X0, Y0 + 30000, 6300000, rows, [2.85, 3.45], size=12, row_h=440000)
    text_box(s, 7050000, Y0, 4600000, 5100000, [
        ("How a result is made:", ""),
        ("1. Build:", "ns3_port/build_ns3.sh builds ns-3.44 with laqr-sim in its scratch folder."),
        ("2. Run:", "python3 ns3_port/batch.py --set v4_main (or paper_tests.py) runs each case on each seed."),
        ("3. Report:", "report_v4.py and report_paper_tests.py turn the CSVs into tables and figures."),
        ("4. Slides:", "build_review1_deck.py reads those files; asserts check the numbers."),
        ("NetAnim files:", "laqr-sim --anim=run.xml writes ns-3's AnimationInterface file (positions every 1 s, and "
                           "the packets). paper_demo.sh writes qlfr.xml and ours.xml; netanim_prepare.py makes a side "
                           "view; NetAnim 3.110, built by setup_netanim.sh with our patch, plays them. One command does "
                           "it all: bash ns3_port/run_netanim.sh paper."),
        ("Checks:", "46 of 46 mechanism checks; 54 of 54 checks against textbook formulas; 6 random runs, and "
                    "all 32 stored QLFR rows of seed 350, re-run: identical."),
        ("Link:", "github.com/yugesh1111/laqr-underwater-routing (public)"),
    ], size=12, space=5)
    set_notes(s, "This is where everything is. The ns-3 program is one C++ file. Each test set is run by one script that "
                 "writes one CSV row per run, with its full command, and a report script turns the CSVs into the "
                 "tables and figures. The slides are built from those files. For NetAnim, the program writes ns-3's "
                 "animation file; our demo script writes one for QLFR and one for ours, and NetAnim plays them side by "
                 "side.")

    # ---------------- 27. journal
    s = add("journal")
    text_box(s, X0, Y0, 6400000, 5000000, [
        ("Draft:", "28-page manuscript (docs/paper), written for LAQR-E + notice; it must be rewritten around "
                   f"v4's three claims ({sl('claims')})."),
        ("What is ready:", f"v4 frozen and tested on {n_cases} held-out cases and the base paper's 45 settings; two "
                           "MACs, seven sea channels, 1,000 nodes; QLFR checked against the paper's figures; open code."),
        ("Before submission:", "(1) the simpler version, tested on seeds 380 and above; (2) cut the delay and "
                               "energy cost in the base paper's setting, or explain it; (3) LQ-T2OR with the same "
                               "add-ons; (4) rewrite the draft; guide's review; read TSOR (IEEE TWC 2021) and "
                               "SurOpp in full to confirm the novelty."),
        ("Targets:", "Computer Networks (Elsevier), Ad Hoc Networks (Elsevier), IEEE Sensors Journal."),
    ], size=14, space=10)
    note_box(s, 7150000, Y0 + 100000, 4500000, 2900000, [
        ("What a reviewer can check:", ""),
        ("•", "every number traces to a CSV in the repository"),
        ("•", "settings frozen before the test seeds were run"),
        ("•", "costs and losses reported, not hidden"),
        ("•", "the base paper's own tests, with its settings"),
    ], size=13, fill=LIGHT)
    set_notes(s, "The paper is drafted, but for an earlier version, so it must be rewritten around the three claims. "
                 "Before we submit, the delay and energy cost in the base paper's setting must be reduced or "
                 "explained, and the strongest 2026 baseline should get the same add-ons.")

    # ---------------- 28. demo
    s = add("demo")
    picture(s, "netanim_pair.png", X0, Y0, w=6300000)
    picture(s, "terminal_results.png", X0 + 6450000, Y0, w=4640000)
    demo = {r["protocol"]: r for r in pt_rows if r["nodes"] == "300" and r["seed"] == "370" and r["k_s"] == "0.05"
            and float(r["speed_mps"]) == 3}
    dq, do = demo[Q], demo[O]
    assert (dq["delivered"], do["delivered"]) == ("188", "247")
    text_box(s, X0 + 6450000, Y0 + 2900000, 4640000, 2200000, [
        ("Live:", "bash ns3_port/gui/paper_demo.sh runs the base paper's test (300 nodes, k = 0.05 s, 3 m/s, seed "
                  "370) and prints every setting, the results and ns-3's own output lines (MODE=rare: collisions "
                  "rare). bash ns3_port/run_netanim.sh paper replays both runs in NetAnim."),
        ("This run:", f"QLFR {dq['delivered']} of 250 ({float(dq['pdr']):.1%}), {float(dq['throughput_bps']):.1f} bit/s; "
                      f"ours {do['delivered']} of 250 ({float(do['pdr']):.1%}), {float(do['throughput_bps']):.1f} bit/s; "
                      f"delay {float(dq['delay_s']):.2f} vs {float(do['delay_s']):.2f} s."),
        ("Video:", "6 min 34 s with captions (outside the repository): the paper's Table II and Fig. 8, our QLFR "
                   "giving the same with collisions rare, theirs against ours with the real modem, then each of the "
                   "paper's figures beside ours."),
    ], size=11, space=4)
    text_box(s, X0, Y0 + 3780000, 6300000, 1000000, [
        ("NetAnim:", "green dots sensors, red sources on the floor, blue buoys at the surface; lines are packets "
                     "heard. Left QLFR, right ours, same network and packets."),
    ], size=11.5)
    set_notes(s, "Here we run the base paper's test live. The terminal prints every setting, then runs QLFR and "
                 "ours in ns-3 with a clock of the computer time, then the results: 188 of 250 packets for QLFR, 247 "
                 "of 250 for ours. NetAnim then replays both runs side by side. The recorded video is the fallback; it "
                 "first shows the paper's own figure and our QLFR giving the same result, then the comparison.")

    # ---------------- 29. timeline
    s = add("timeline")
    rows = [["Milestone", "Planned in Review 0", "Now"],
            ["Literature survey, base paper, novelty check", "Review 0, Dec 2026", "Done (16 Dec 2026)"],
            ["Full implementation in ns-3, 7 baselines", "Review 2", "Done"],
            ["Held-out evaluation, both MACs, sea channels, 1,000 nodes", "Review 3", "Done (v4: 20 Dec 2026)"],
            ["The base paper's own tests with its settings; demo", "not planned", "Done (21 Dec 2026)"],
            ["Re-implementation check against the paper's figures; P_th corrected", "not planned", "Done (22 Dec 2026)"],
            ["Simpler version; cut the delay and energy cost; beacon rate by density", "not planned", "Next"],
            ["Rewrite the paper; guide's review; submission", "Final review", "After that"],
            ["Reviewer responses, final report", "Final review", "After submission"]]
    add_table(s, X0, Y0 + 30000, W0, rows, [5.2, 2.6, 2.6], size=13.5, row_h=560000,
              fills=[GREEN, GREEN, GREEN, GREEN, GREEN, PALE, None, None])
    set_notes(s, "The implementation and evaluation planned for Reviews 2 and 3 are done. Next is a simpler version "
                 "and cutting the delay and energy cost; then the paper is rewritten and goes to Sir for review.")

    # ---------------- references (reuse the template slide, renumber citations)
    lst = prs.slides._sldIdLst
    ref_el = [sid for sid in lst if prs.part.related_part(sid.get(qn("r:id"))) is s_ref.part][0]
    lst.remove(ref_el)
    lst.append(ref_el)
    for x in old:
        delete_slide(prs, x)
    order = r0.number_citations(prs)
    recs, _, _ = r0.load()
    refs = [f"[{k}] " + (r0.ieee(recs[r0.BIB[n]]) if isinstance(r0.BIB[n], int) else r0.BIB[n])
            for k, n in enumerate(order, 1)]
    rb = shape(s_ref, "Text 2")
    r0.set_bullets(rb, refs, size=10.5, space=3)
    for p in rb.text_frame.paragraphs:
        ppr = p._p.get_or_add_pPr()
        bu = ppr.find(qn("a:buChar"))
        if bu is not None:
            ppr.remove(bu)
            ppr.insert(0, ppr.makeelement(qn("a:buNone"), {}))
        ppr.set("marL", "0")
        ppr.set("indent", "0")
    set_text(shape(s_ref, "Text 3"), "Full survey (64 papers) and the MAC check: literature_survey_v3.xlsx. "
                                     "All results: ns3_port/results/.")
    set_notes(s_ref, "These are the works cited on the slides. Thank you; we are happy to take questions.")
    set_notes(s_title, "Good morning. This is our first review: the ns-3 implementation of our routing protocol, its "
                       "tests, and the base paper's own tests rerun with its settings.")

    FOOT = ("QLFR: Q-learning-based Localization-Free anypath Routing (base paper, Zhou et al., IEEE IoT-J, 2021)   ·   "
            "LAQR-E: Link-Aware Q-learning Anypath Routing, Enhanced (ours)")
    for key, x in slides:
        if key == "abbrev":
            continue
        words = " ".join(sh.text_frame.text for sh in x.shapes if sh.has_text_frame)
        words += " ".join(c_.text for sh in x.shapes if sh.has_table for r_ in sh.table.rows for c_ in r_.cells)
        if "QLFR" in words or "LAQR" in words:
            t = x.shapes.add_textbox(Emu(X0), Emu(6446520), Emu(10800000), Emu(274320))
            t.name = "Footer: full forms"
            t.text_frame.margin_left = 0
            r_ = t.text_frame.paragraphs[0].add_run()
            r_.text = FOOT
            r_.font.size, r_.font.name, r_.font.color.rgb = Pt(9), "Calibri", GREY
    for n, x in enumerate(prs.slides, 1):
        set_text(shape(x, "Text 0"), str(n))
    got = [shape(x, "Text 1").text_frame.text for x in prs.slides]
    want = [t for _, t in ORDER]
    assert len(got) == len(want) and all(w is None or g == w for g, w in zip(got, want)), got
    typeset(prs)
    flow(prs)
    prs.save(OUT)
    # Numbers for the speech, Q&A and guide (Review1_Meeting/build_docs.py), so they match the slides exactly.
    row = lambda r: {"cases": int(r[1]), "up": hl(r[2])[0], "down": hl(r[2])[1], "gain": pm(r[3])[0],  # noqa: E731
                     "delay": pm(r[6])[0], "energy": r[8].replace("-", "–"), "epd": r[9].replace("-", "–")}
    mm = lambda xs, f=1: [round(min(xs) * f, 3), round(max(xs) * f, 3), round(st.mean(xs) * f, 3)]  # noqa: E731
    facts = {"slides": NUM, "have95": have95, "n_up": n_up, "n_down": n_down, "n_cases": n_cases,
             "tests": {k: row(r) for k, r in VQ.items()}, "addons": {k: row(r) for k, r in VA.items()},
             "addq_gain": pm(addq[3])[0], "th_main": row(TH["main"]) if TH else None,
             "ablation": {k: [pm(r[3])[0], r[8]] for k, r in abl.items()},
             "noq_buoys": [-pm(nq_b[3])[0], -pm(nq_b[6])[0]], "beacon_short": -pm(beacon_s[3])[0],
             "pt": {"gain": mm(pt_g), "delay": mm(pt_d), "energy": mm(pt_e), "lifetime": mm(pt_l), "epd": mm(epd),
                    "throughput": mm(pt_t), "hours": round(hours, 1),
                    "q_pdr_20k": mm(ptm("pdr", proto=Q)), "o_pdr_20k": mm(ptm("pdr")), "q01": mm(q01),
                    "q01_rare": mm(s01)},
             "repro": {"q_rare": mm(q_sa), "q_paper": mm(PD.FIG8_PDR["qlfr"]), "gap": mm(dp), "delay_gap": mm(dd),
                       "dbr_gap": mm(bp), "dbr_delay_gap": mm(bdd), "python": mm(py95),
                       "gap5": [min(gap5.values()), max(gap5.values())] if gap5 else None} if have_sa else None,
             "rare": list(rare) if rare else None, "rare_all": rare_all,
             "mac_papers": nmac, "mac_classes": mcount, "code_lines": lines,
             "demo": {"qlfr": int(dq["delivered"]), "ours": int(do["delivered"])}}
    with open(os.path.join(HERE, "deck_facts.json"), "w") as f:
        json.dump(facts, f, indent=1)
    print("wrote", OUT, len(prs.slides), "slides; references:", len(order))


if __name__ == "__main__":
    main()
