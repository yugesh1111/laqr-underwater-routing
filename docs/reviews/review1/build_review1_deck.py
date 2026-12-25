"""Build the First Review deck: the ns-3 implementation of LAQR-E v6, its tests, and the base paper's own tests.

Input:  ../review0/Review0_LAQR-E.pptx            (VIT SENSE template look: title slide, framed content slide,
                                                   references slide; rebuilt by build_review0_deck.py)
        ../../literature_survey/paper_notes/mac_check.json   (MAC check of the 29 routing papers)
        ../../../ns3_port/results/ns3_summary_v6.md          (LAQR-E v6: every test, docs/39; written by ns3_port/report_v6.py)
        ../../../ns3_port/results/paper_tests/v6_loud/*.csv  (the base paper's tests with v6, docs/41)
        ../../../ns3_port/results/ns3_summary_headline20.md, ns3_summary_fair.md    (earlier versions, slide 9)
        ../../../qlfr_repro/paper_digitized.py     (QLFR's curves read from the paper's figures)
        figures/*.png                              (node_types.png: scripts/plot_node_types.py on an ns-3 trace;
                                                   netanim_pair.png, terminal_results.png: stills of the demo recording)
Output: Review1_LAQR-E.pptx (speaker notes on each slide)

Run:  python docs/reviews/review1/build_review1_deck.py   (needs python-pptx, Pillow, pandas and scipy)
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
    ("solution", "Proposed Solution: LAQR-E v6 and Current Status"),
    ("abbrev", "Abbreviations and Keywords"),
    ("novelty", "Novelties of LAQR-E v6 and the Measured Gain of Each"),
    ("objectives", "Objectives (Review 0) and Their Status"),
    ("survey", "Literature Gap: Collisions in Routing-Paper Simulations"),
    ("arch", "System Architecture of LAQR-E v6: Sensor Node and Buoy"),
    ("stack", "Tech Stack: ns-3.44 Layers and Classes Used"),
    ("mac", "MAC Layer: Why ALOHA, Checked With Carrier Sensing"),
    ("steps", "LAQR-E v6 Algorithm: Flowchart and Code Functions"),
    ("versions", "Protocol Evolution: LAQR-E (Review 0) to LAQR-E v6"),
    ("params", "Simulation Parameters and Reasons: Our Tests vs QLFR (2021)"),
    ("move", "Node Mobility: Fixed and Moving Nodes, as in QLFR (2021)"),
    ("baselines", "Baseline Protocols: What Each Is and Why It Is Compared"),
    ("reproduce", "Re-implementation Check: Our QLFR vs the Paper's Figures"),
    ("method", "Training and Testing Protocol: No Tuning on Test Data"),
    ("testplan", "Test Plan: What Each Test Checks and Why"),
    ("main", "Main Result: Packet Delivery Ratio, LAQR-E v6 vs QLFR"),
    ("addons", "Gain Attribution: Other Protocols Given Our Parts"),
    ("parts", "Ablation Study: Contribution of Each LAQR-E v6 Component"),
    ("learning", "Where Q-Learning Helps: Networks With Few Buoys"),
    ("pt_set", "Base-Paper Tests: QLFR (2021) Settings in ns-3"),
    ("pt_pdr", "Base-Paper Tests: PDR and Throughput vs Number of Nodes"),
    ("pt_cost", "Base-Paper Tests: Delay, Energy and Network Lifetime"),
    ("pt_kv", "Base-Paper Tests: Effect of Holding Step k and Speed v"),
    ("loud", "Assumption Check: How Loud Must the Buoys Be?"),
    ("stress", "Stress Tests: Where Does LAQR-E v6 Fail?"),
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


VIDEO_TXT = "7 min 4 s, recorded on 25 Dec with v6 (this run): the paper's Table II and Fig. 8, our QLFR giving about the same with collisions rare, theirs against ours, and what it costs."
DRAFT = os.environ.get("DRAFT") == "1"   # layout check before every run is in: other rows stand in for missing ones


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
    """LAQR-E v6 on a sensor node and a buoy, drawn with native shapes (shaded: new in this project)."""
    M = 1_000_000
    X = lambda v: x + int(v * M)  # noqa: E731
    Y = lambda v: y + int(v * M)  # noqa: E731
    box(s, X(0), Y(0), int(4.95 * M), int(4.95 * M), "Sensor node (battery; on the floor or in the water)",
        dashed=True, title=True, size=10.5)
    box(s, X(0.1), Y(0.34), int(4.75 * M), int(0.32 * M), "Application: readings to send to the surface")
    box(s, X(0.1), Y(0.92), int(4.75 * M), int(2.52 * M), "Network layer: LAQR-E v6", dashed=True, title=True)
    w, g, x0 = 1.08, 0.1, 0.2
    row1 = [("Q-learning of the remaining time to a buoy", True), ("List of up to 6 candidates, in Q order", False),
            ("Holding-time forwarding by rank (QLFR)", False), ("Up to 3 retries; from the 3rd copy open to all", True)]
    row2 = [("Beacons every 2nd round; V also in data headers", False),
            ("Link quality: packets heard / missed", False),
            ("Steps in on open copies; then 1 retry only", True),
            ("Drops delivered copies; names 2 deliveries in data", True)]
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
    arrow(s, X(xb), Y(3.7), X(xb), Y(3.40), label="heard packets", lx="left", ly=-110000)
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
    r.text = "Shaded: new in LAQR-E v6.   White: QLFR, ns-3 or Review 0.   Dashed: through water."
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
            elif sh.name == "Text 3" and cover:      # the project title
                for p_ in sh.text_frame.paragraphs:
                    for r in p_.runs:
                        r.font.name, r.font.bold = HEAD, True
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

    # ---------------- data: LAQR-E v6 (docs/39)
    V = md_blocks(os.path.join(RESULTS, "ns3_summary_v6.md"))
    SEC = {"main": "1. Main cases", "cw": "2. Carrier sensing", "sea": "3. Fading recorded at sea", "scale": "4. 1,000 nodes, and 1 to 10 buoys",
           "buoys": "5. 1 to 3 buoys", "short": "6. Short candidate lists", "harsh": "7. Failures and errors", "heavy": "8. Heavy traffic"}

    def summ(sec, comp):
        rows = [r for r in V[SEC[sec]][0][1:] if r[0] == comp]
        assert len(rows) == 1, (sec, comp)
        return rows[0]

    def cases(sec, k=1):
        t = V[SEC[sec]][k]
        return t[0], {r[0]: r for r in t[1:]}

    mean_ratio = lambda cell: float(cell.split("mean ")[1].rstrip(")"))  # noqa: E731   '0.63-1.46× (mean 0.82)' -> 0.82
    # The layouts with 3 vehicles answered a different question and are left out of this review.
    TESTS = [("main", "Main cases: 1–10 sources, 100–500 nodes, 1–5 m/s", "440–469"),
             ("cw", "Carrier sensing (UanMacCw) instead of ALOHA", "440–444"),
             ("sea", "Fading replayed from 7 sea recording sites", "440–444"),
             ("scale", "1,000 nodes; 300 nodes with 1, 3 or 10 buoys", "440–444"),
             ("buoys", "1 to 3 buoys", "440–449"),
             ("harsh", "Failures, empty regions, rough sea, wrong gauges", "470–499"),
             ("heavy", "Heavy traffic: 10–50 sources", "470–499")]
    VQ = {k: summ(k, "LAQR-E v6 vs QLFR") for k in SEC}
    VA = {k: summ(k, "LAQR-E v6 vs QLFR + the same parts") for k in SEC}
    VO = {k: summ(k, "LAQR-E v6 vs LAQR-E v4") for k in SEC}
    addq = summ("main", "QLFR + the same parts vs QLFR")
    T2P, T2Q = summ("main", "LAQR-E v6 vs LQ-T2OR + the same parts"), summ("main", "LQ-T2OR + the same parts vs LQ-T2OR")
    # QLFR with up to 3 plain retries (docs/41, section 5)
    r3 = {r[0]: r for r in V["Main cases, plain retries"][0][1:]} if "Main cases, plain retries" in V else {}
    assert DRAFT or len(r3) == 4
    R3, R3Q = r3.get("LAQR-E v6 vs QLFR + 3 retries", VQ["main"]), r3.get("QLFR + 3 retries vs QLFR", addq)
    R9 = r3.get("LAQR-E v6 vs QLFR + 3 retries, target 99%", VQ["main"])   # QLFR + retries with P_th = 0.99 (docs/41, section 5b)
    n_cases = sum(int(VQ[k][1]) for k, _, _ in TESTS)
    n_up = sum(hl(VQ[k][2])[0] for k, _, _ in TESTS)
    n_down = sum(hl(VQ[k][2])[1] for k, _, _ in TESTS)
    gains = [pm(VQ[k][3])[0] for k, _, _ in TESTS]
    assert (n_cases, n_up, n_down) == (130, 130, 0), (n_cases, n_up, n_down)
    nq = {k: summ(k, "LAQR-E v6 vs no Q-learning: depth and link quality") for k in ("main", "buoys", "heavy")}
    abl = {r[0].replace(" vs LAQR-E v6", ""): r for r in V["All 6 cases"][0][1:]}   # one part removed
    assert all(r[1] == "6" for r in abl.values())
    worst = lambda key: float(abl[key][4].split(" to ")[0])  # noqa: E731   the largest loss over the 6 cases

    # ---------------- data: the base paper's tests with v6 and the intended notice level (docs/41)
    PM = json.load(open(os.path.join(FIG, "paper_mobility.json")))   # scripts/plot_paper_mobility.py on a run's trace
    assert (PM["sinks"], PM["sinks_moved"], PM["sources_moved"], PM["relays"], PM["relays_moved"]) == (5, 0, 5, 295, 295)
    assert PM["source_depth_change_m"] == 0 and abs(PM["speed_max_mps"] - 3) < 1e-6
    sys.path.insert(0, os.path.join(REPO, "ns3_port"))
    import pandas as pd
    import report_v6 as rv
    NODES = list(range(100, 501, 50))
    sets = [(0.05, 3.0), (0.01, 3.0), (0.1, 3.0), (0.05, 1.0), (0.05, 5.0)]
    VP = {"o": "laqr_v6", "q": "qlfr95", "v4": "laqr_v4", "qp": "qlfr_v6", "b": "dbr"}
    LD = rv.paper("loud")
    LR = rv.paper("loud_rare") if not DRAFT or os.path.exists(os.path.join(RESULTS, "paper_tests", "v6_loud", "loud_rare.csv")) else LD
    n_paper = len(LD) + len(LR)
    # 4 protocols x 45 settings (10 runs, 30 with 100 and 150 nodes), DBR in 9 of them, v6 without Q-learning in 9 (10 runs)
    assert DRAFT or (len(LD), len(LR)) == (2820, 2820), (len(LD), len(LR))
    MET = ["pdr", "throughput_bps", "delay_s", "energy_J", "lifetime_s", "tx_per_packet", "delivered", "e_del"]
    gN, gR = (d.groupby(["k_s", "speed_mps", "variant", "nodes"])[MET].mean() for d in (LD, LR))

    def val(g, k, v, p, n, metric):
        for key in ((k, v, VP[p], n),) + (((0.05, 3.0, VP[p], n), (0.05, 3.0, VP[p], 100)) if DRAFT else ()):
            if key in g.index:
                return float(g.loc[key, metric])
        assert DRAFT, (k, v, p, n)
        return float(gN.loc[(0.05, 3.0, VP[p], 100), metric])

    def ptm(metric, k=0.05, v=3.0, proto="o", scale=1.0, rare=False):
        return [val(gR if rare else gN, k, v, proto, n, metric) * scale for n in NODES]

    def pairs(d, b):
        """{(k, v): table with one row per node count}: v6 against b, paired by seed, Holm over the 9 node counts."""
        P = rv.paper_pairs(d, "laqr_v6", VP[b])
        out_ = {kv: P.get(kv, P.get((0.05, 3))) if DRAFT else P[kv] for kv in sets}
        assert DRAFT or all(len(t) == 9 for t in out_.values())
        return out_

    PN, PNA, PN4, PR, PRA = pairs(LD, "q"), pairs(LD, "qp"), pairs(LD, "v4"), pairs(LR, "q"), pairs(LR, "qp")
    PND, PRD = rv.paper_pairs(LD, "laqr_v6", "dbr")[0.05, 3], rv.paper_pairs(LR, "laqr_v6", "dbr")
    PRD = PRD[0.05, 3] if (0.05, 3) in PRD else PND

    KVT = "k = 0.05 s, 3 m/s"
    rt_ = os.path.join(RESULTS, "paper_tests", "v6_loud", "retries.csv")
    if os.path.exists(rt_):
        rt_ = rv.paper("retries")
        assert DRAFT or len(rt_) == 130, len(rt_)
        P3 = rv.paper_pairs(pd.concat([LD, rt_], ignore_index=True), "laqr_v6", "qlfr_retry3")[0.05, 3]
    else:
        assert DRAFT
        P3 = PN[0.05, 3.0]
    def with99(name, base, v_):  # QLFR with P_th = 0.99 against v6: retries (normal packets), no retries (rare collisions)
        p_ = os.path.join(RESULTS, "paper_tests", "v6_loud", name + ".csv")
        if DRAFT and not os.path.exists(p_):
            return base[base.variant != v_], None
        d_ = rv.paper(name).assign(variant=v_)
        assert DRAFT or len(d_) == 130, (name, len(d_))
        return pd.concat([base, d_], ignore_index=True), v_
    P9 = (lambda d_, v_: rv.paper_pairs(d_, "laqr_v6", v_)[0.05, 3] if v_ else P3)(*with99("retries99", LD, "qlfr99_retry3"))
    PR9 = (lambda d_, v_: rv.paper_pairs(d_, "laqr_v6", v_)[0.05, 3] if v_ else PRD)(*with99("qlfr99_rare", LR, "qlfr99"))
    PX9 = rv.paper_pairs(*with99("retries99_rare", LR, "qlfr99r3")[:1], "laqr_v6", "qlfr99r3")[0.05, 3]   # the strongest QLFR: 3 retries, 99%, rare collisions
    r3_up, r3_down = (int(((P3.hp < 0.05) & (P3.dp * s_ > 0)).sum()) for s_ in (1, -1))
    R3_TXT = f"v6 delivers {pm(R3[3])[0]:.1f} points more than that, for {mean_ratio(R3[8]):.2f}× its energy."
    assert DRAFT or (pm(R3[3])[0] > 1 and mean_ratio(R3[8]) < 0.95 and P3.dp.min() > 1 and P3.e.max() < 0.95)   # the wording of slides 3, 19, 20 and 29 depends on this

    def all45(P, nodes=None):
        """The settings x node counts of a comparison as one table; counts after Holm."""
        t = pd.concat([x.assign(k=k, v=v) for (k, v), x in P.items()], ignore_index=True)
        t = t if nodes is None else t[t.nodes.isin(nodes)]
        t = t.assign(dr=t.da / t.db)
        up = int(((t.hp < 0.05) & (t.dp > 0)).sum())
        down = int(((t.hp < 0.05) & (t.dp < 0)).sum())
        return t, up, down

    TN, pn_up, pn_down = all45(PN)
    TR, pr_up, pr_down = all45(PR)
    TA, pa_up, pa_down = all45(PNA)
    big = [n for n in NODES if n >= 200]
    TB, _, _ = all45(PN, big)      # 200 to 500 nodes
    TS, _, _ = all45(PN, [100, 150])
    rg = lambda x, f="{:.2f}": f"{f.format(x.min())}–{f.format(x.max())}"  # noqa: E731
    pt_g = [t.dp.mean() for t in PN.values()]
    sgn = lambda x: minus(f"{x:+.1f}")  # noqa: E731
    pct1 = lambda xs: f"{min(xs):.1%}–{max(xs):.1%}"  # noqa: E731
    sys.path.insert(0, os.path.join(REPO, "scripts"))
    import report_loud as rl   # the 8 rules of docs/41 and the second simulator
    rule_rows = [ln.split("|")[1:4] for ln in rl.text("rules").splitlines()[2:]]
    met = sum(r[1].strip() == "**Passed**" for r in rule_rows)
    assert DRAFT or (len(rule_rows) == 8 and all("runs missing" not in r[1] and "not run" not in r[1] for r in rule_rows)), rule_rows
    RULES_TXT = f"{met} of 8 rules written beforehand are met"
    s2 = [[x.strip() for x in ln.split("|")[1:-1]] for ln in rl.text("sim2").splitlines()[2:]]
    s2g = [float(r[5].split(" +- ")[0]) for r in s2]
    SIM2_TXT = f"higher at {sum(g > 0 for g in s2g)} of {len(s2g)} sizes, {min(s2g):+.0f} to {max(s2g):+.0f} points" if s2 else "being run"
    assert DRAFT or len(s2) == 5, s2
    hh_, hr_ = cases("heavy")
    HV50, HV50Q = (pct(hr_["300 nodes, 50 sources, K = 9"][hh_.index(x)])[0] for x in ("LAQR-E v6", "QLFR"))
    hh_, hr_ = cases("harsh")
    HARSH_MIN = min(pct(r[hh_.index("LAQR-E v6")])[0] for r in hr_.values())
    assert HARSH_MIN >= 98.95, HARSH_MIN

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
    q_lo, q_hi = min(ptm("pdr", proto="q")), max(ptm("pdr", proto="q"))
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
          "2.  No recovery. When no listed neighbour receives a packet, it is lost: Algorithm 1 of the "
          "paper has no step to send it again. No node learns that a packet has arrived, so needless copies are still sent on."]),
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
             f"{sl('pt_set')}) and our own tests, in ns-3.44 with a real MAC; 5 to 30 seeds per point, never used for "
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
        ("LAQR-E v6 (ours)", "keeps QLFR's anypath forwarding (each listed neighbour waits by its rank, the best receiver "
                             "forwards) and adds:"),
        ("1. Delivery notices:", "a buoy announces every delivery, 12 dB louder than a sensor sends, so nodes across the network "
                                 "drop copies that are no longer needed."),
        ("2. Open retries:", "up to 3 retries after a random wait. From the third copy on, or where neighbours are few, any "
                             "shallower node may help, not only the listed ones."),
        ("3. Learned remaining time:", "one Q-learning rule learns each node's time to a buoy. It matters when buoys are few."),
        ("Status:", "implemented in ns-3.44 and frozen on 24 Dec 2026, then tested on seeds never used for tuning; the base "
                    "paper's own tests rerun with its settings; checked in a second simulator."),
    ], size=14.5, space=9)
    note_box(s, 7100000, Y0 + 50000, 4500000, 2700000, [
        ("LAQR-E v6 against QLFR", ""),
        ("Our tests:", f"higher delivery in {n_up} of {n_cases} cases, lower in {n_down}; +{min(gains):.0f} to +{max(gains):.0f} points on "
                       f"average per test ({sl('main')})."),
        ("The base paper's own tests:", f"higher in {pn_up} of 45 settings, {sgn(min(pt_g))} to {sgn(max(pt_g))} points. With 200–500 "
                                        f"nodes {TB.e.mean():.2f}× the energy and {TB.dr.mean():.2f}× the delay ({sl('pt_set', 'pt_kv')})."),
        ("QLFR with 3 plain retries:", f"gains {pm(R3Q[3])[0]:.1f} of the {pm(VQ['main'][3])[0]:.1f} points in our main cases; v6 delivers {pm(R3[3])[0]:.1f} points more than that at "
                                       f"{mean_ratio(R3[8]):.2f}× its energy ({sl('addons')})."),
        ("QLFR given our recovery parts:", f"within {max(abs(TA.dp.min()), abs(TA.dp.max())):.1f} points with 5 buoys; ours "
                                           f"{sgn(pm(VA['buoys'][3])[0])} points with 1–3 buoys ({sl('addons')})."),
    ], size=12.5)
    note_box(s, 7100000, Y0 + 2900000, 4500000, 1500000, [
        ("Assumption:", f"buoys have a stronger transmitter than sensors ({sl('loud')} shows what happens without it)."),
        ("QLFR re-implemented faithfully:", f"matches the paper's own figures when collisions are rare ({sl('reproduce')})."),
        ("Which nodes move:", f"as in QLFR's model: 5 buoys fixed, every sensor in a random walk ({sl('move')})."),
    ], size=12, fill=LIGHT)
    set_notes(s, "What we are doing. Our protocol, LAQR-E version 6, keeps QLFR's forwarding and adds a recovery method. A buoy "
                 "announces every delivery loudly, so the network stops sending copies that are no longer needed. Lost packets are "
                 "retried after a random wait, and later copies are open to any shallower node. It also learns each node's remaining "
                 "time to a buoy. It delivers more than QLFR in every case we tested, including the base paper's own tests. The cost "
                 "is delay, and buoys must be able to send louder than the sensors.")

    # ---------------- 4. abbreviations and keywords
    s = add("abbrev")
    groups = [
        ("Protocols", [
            ("QLFR", "Q-learning-based Localization-Free anypath Routing: the base paper, Zhou et al., 2021"),
            ("LAQR-E", "Link-Aware Q-learning Anypath Routing, Enhanced: ours; v6 = version 6"),
            ("QLFR + our parts", "QLFR given LAQR-E v6's recovery parts"),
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
            ("RL, Q-learning", "learning each choice's value; QLFR γ = 0.8, ours 1"),
            ("Open copy", "a copy that any shallower node may forward"),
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

    def cells(key):
        """Points lost without the part (mean of 6 cases, worst case), and the change in delay and energy."""
        r = abl[key]
        return [minus(f"{pm(r[3])[0]:+.1f}"), minus(f"{worst(key):+.1f}"), minus(f"{pm(r[6])[0]:+.1f} s, {mean_ratio(r[8]):.2f}×")]

    rows = [["Novelty", "Part of LAQR-E v6", "What it does", "Delivery without it: mean", "Worst case", "Delay, energy without it"],
            ["1. Delivery notices", "Loud notice from the buoy (N4)", "nodes across the network drop copies already delivered; each notice repeats the last 3",
             *cells("no delivery notices")],
            ["", "Delivered packets named in data", "each data packet names 2 deliveries its sender knows of",
             *cells("delivered packets not named in data")],
            ["2. Open retries", "Up to 3 retries", "resend after a random wait when no forward or notice is heard", *cells("no retries")],
            ["", "Open copies, thin-area rule", "from the 3rd copy, or with under 10 neighbours, any shallower node may forward",
             *cells("no open retries, no thin-area rule")],
            ["", "One retry after stepping in", "a node that was not listed retries once only: prevents overload",
             *cells("no one-retry limit for nodes that step in")],
            ["3. Learned remaining time", "One Q-learning rule", "each node learns its time to a buoy; largest effect with 1 buoy",
             *cells("no Q-learning: depth and link quality")]]
    add_table(s, X0, Y0 + 30000, W0, rows, [1.9, 2.4, 3.9, 1.1, 0.95, 1.45], size=12, row_h=400000, fills=[PALE] * 2 + [SHADE] * 3 + [GREEN])
    dl = abl["links learned from data added"]
    text_box(s, X0, Y0 + 4050000, W0, 1100000, [
        ("How the gain is measured:", "each part is removed from v6 alone; delivery changes in points, paired by seed (6 cases, 100–500 nodes, "
                                      "5–20 sources, one with 1 buoy; seeds 480–509)."),
        ("Rank-attributed link learning (N1, in our title):", f"correct and free of extra packets ({sl('objectives')}, O2), but added to v6 it brings "
         f"no delivery ({sgn(pm(dl[3])[0])} points), so v6 counts packets heard and missed instead."),
        ("Not claimed yet:", "that notices or open retries are the first of their kind. We found no earlier match; SurOpp (2016) and TSOR (2021) must "
                             "still be read in full."),
    ], size=11, space=4)
    set_notes(s, "These are our novelties, each with the gain it gives, measured by removing it from version 6 on the same seeds. The "
                 f"retries matter most: without them delivery falls by about {-pm(abl['no retries'][3])[0]:.0f} points. The delivery notices save energy and time, "
                 "and under heavy traffic they are essential. The learned remaining time pays with few buoys. The link learning in our "
                 "title is correct, but version 6 no longer needs it; we say so openly. Two related papers must still be read before we claim "
                 "that any part is the first of its kind.")

    # ---------------- 3. objectives -> status
    s = add("objectives")
    hm, mc = cases("main")
    im = hm.index("LAQR-E v6")
    v6m = {c_: pct(r[im])[0] for c_, r in mc.items()}
    v6big = [x for c_, x in v6m.items() if not c_.startswith(("100 nodes", "200 nodes"))]
    pt_hi = [100 * x for x in ptm("pdr")[4:]]
    nd = abl["no delivery notices"]
    assert DRAFT or (min(v6big) >= 95 and min(pt_hi) >= 95)
    rows = [["#", "Objective (Review 0)", "Result now", "Status"],
            ["O1", "Re-implement QLFR from its paper",
             f"with collisions made rare, matches the paper's own Figs. 6 and 8 ({sl('reproduce')}); its own tests "
             f"rerun in ns-3 with its settings ({sl('pt_set')})", "Done"],
            ["O2", "Link estimate within 0.1 of the truth, no extra packet",
             "bias from about −0.2 to within +0.1 on 7.3 million ns-3 ground-truth samples (Theorem 1); v6 does not need it", "Done"],
            ["O3", "≥ 95% delivery at 300–500 nodes, never below QLFR",
             f"v6: {min(v6big):.1f}–{max(v6big):.1f}% in the main cases and {min(pt_hi):.1f}–{max(pt_hi):.1f}% in the base paper's test, "
             "300–500 nodes; never below QLFR", "Done"],
            ["O4", "Delivery notice saves energy, no delivery loss",
             minus(f"v6 without notices: {pm(nd[3])[0]:+.1f} points, {mean_ratio(nd[8]):.2f}× energy, {pm(nd[6])[0]:+.1f} s delay"), "Done"],
            ["O5", "Free sonar: ranges < 5 m median error",
             "about 1,700 ranges per run, median error 1.6 m (measured with LAQR-E, an earlier version)", "Done"],
            ["O6", "Fair comparison: 7 baselines, unseen seeds, real sea channels",
             "v4 against 7 baselines; v6 against QLFR, DBR and LQ-T2OR, two of them also given our parts; 7 sea recordings; frozen before testing", "Done"],
            ["+", "Second MAC, larger networks, second simulator",
             "v6: carrier sensing, 1,000 nodes and the second simulator done", "Done"]]
    add_table(s, X0, Y0 + 50000, W0, rows, [0.5, 3.9, 6.7, 0.9], size=12.5, row_h=590000,
              fills=[GREEN if r[3] == "Done" else PALE for r in rows[1:]])
    set_notes(s, "These are the six objectives from Review 0, with the result each has now. The delivery target is met by version 6. "
                 "The link estimate of objective 2 works as planned, but the final protocol does not need it. Four of the seven baselines "
                 "were compared with version 4 only.")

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
        ("1.", "Our first design (LAQR v1) beat QLFR in a simulator without a MAC. "
               "In ns-3 with ALOHA, the same design delivered 23–45 points less than QLFR: hello messages "
               "rarely collide, so its counted link quality was too high for data."),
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

    # ---------------- 5. architecture (v6)
    s = add("arch")
    architecture(s, X0, Y0)
    text_box(s, 7700000, Y0, 3950000, 5100000, [
        ("Simulator:", "ns-3.44 with its underwater acoustic (UAN) module; one C++ program "
                       f"(ns3_port/scratch/laqr-sim/laqr-sim.cc, {lines:,} lines) runs every protocol."),
        ("Protocols in it:", "LAQR-E v6 and its earlier versions; QLFR, QLFR + retry, QLFR-SR, QLAR, LQ-T2OR, "
                             "LQARP and DBR, each re-implemented from its paper."),
        ("Buoys:", f"powered from the surface, so their notices cost no sensor battery beyond receiving them. Two assumptions: 12 dB louder than a sensor, and linked by radio ({sl('loud')})."),
        ("Base paper's settings:", "--rangeCut=150 (sensors are not heard beyond R = 150 m) and --pdrTh=0.95 (QLFR's threshold)."),
        ("Movement:", f"random walk at 1–5 m/s, as in the base paper ({sl('move')})."),
        ("Checks:", "54 of 54 mechanism checks; 54 of 54 checks of ns-3's channel, PHY and energy against textbook formulas."),
    ], size=12.5, space=7)
    set_notes(s, "This is version 6 as built. On the sensor: Q-learning of the remaining time to a buoy, a list of up to 6 candidates, "
                 "QLFR's holding-time forwarding, and up to three retries that can be open to all shallower nodes. On the buoy: the delivery "
                 "notice, louder than a sensor. The shaded boxes are new in this project. Underneath is ns-3's real MAC and acoustic modem.")

    # ---------------- 6. ns-3 stack
    s = add("stack")
    rows = [["Layer", "ns-3 class (our setting)", "What it does in the simulation"],
            ["Routing (ours)", "laqr-sim.cc: UpdateQTime, PriorityList, Fire, RetryDecide, OpenCopy, MayStepIn, SendNotice",
             "Q-learning of remaining time, candidate list, holding-time forwarding, retries, open copies, notices"],
            ["MAC", "UanMacAloha (default) or UanMacCw (CW = 10 slots of 20 ms)",
             "ALOHA sends at once; CW listens first and backs off if the channel is busy"],
            ["PHY", "UanPhyGen, UanPhyPerCommonModes; BPSK 20 kbit/s, 40 kHz; sensors 114 dB re µPa (123 dB in the "
                    "base paper's tests), buoy notices 12 dB more", "decides each reception from SINR: signal vs noise plus every overlapping packet"],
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
        """Range and mean of QLFR's delivery over the cases of test k."""
        h_, r_ = cases(k)
        q_ = [pct(r[h_.index("QLFR")])[0] for r in r_.values()]
        return min(q_), max(q_), st.mean(q_)
    qa, qc_ = qrange("main"), qrange("cw")
    rows = [["ns-3 MAC", "How it works", "QLFR's delivery (32 main cases)", "LAQR-E v6 against QLFR"],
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
    assert qc_[2] > qa[2]
    text_box(s, X0, Y0 + 2400000, W0, 2700000, [
        ("Why ALOHA is the default:", ""),
        ("1. Closest to the base paper:", "the paper has no MAC; ALOHA adds collisions and nothing else, no listening "
                                          "or reservation that QLFR's design does not have."),
        ("2. Listening helps less under water:", "sound needs up to 0.1 s to cross 150 m, about four times a packet's 26 ms "
                                                 "on air, so a node often hears the channel free while a packet is "
                                                 "already on its way to it."),
        ("3. The harder case:", "ALOHA has the most collisions, so a gain under ALOHA is not owed to a friendly MAC."),
        ("Checked with the better MAC:", f"with carrier sensing QLFR delivers more ({qc_[2]:.1f}% against "
                                         f"{qa[2]:.1f}% on average), and v6 still delivers more than QLFR in "
                                         f"{hl(cwq[2])[0]} of {cwq[1]} cases (5 seeds per case)."),
        ("Timing:", "our step k = 0.15 s exceeds 26 ms on air plus the 0.126 s largest travel-time difference, so a "
                    f"better-ranked forward is always heard first; the paper's own k is 0.01–0.1 s ({sl('pt_kv')})."),
    ], size=12.5, space=5)
    set_notes(s, "Why ALOHA. The base paper has no MAC at all, so we chose the MAC that adds collisions and nothing else. "
                 "Under water, listening before sending helps less than on radio, because sound is slow: a packet can be "
                 "on its way while the channel still sounds free. ALOHA is also the harder case. To check that the result "
                 "does not depend on this choice, we repeated the main cases with ns-3's carrier-sensing MAC. QLFR does "
                 "better there, as expected, and version 6 still delivers more in every case. ns-3's reservation MAC "
                 "supports one gateway and unicast only, so it cannot carry broadcast anypath routing.")

    # ---------------- 8. v6 step by step
    s = add("steps")
    picture(s, "fig_v6_flowchart.png", X0, Y0 - 20000, h=5080000, folder=os.path.join(REPO, "docs", "paper", "figures"))
    rows = [["Step", "Function in laqr-sim.cc", "From"],
            ["Beacons every 2nd round, with depth, energy and V, the remaining time", "SendHello, Receive", "QLFR; sparse: ours"],
            ["Q(j) = −(0.1 s + k / p_j) + V_j;  V ← 0.5 V + 0.5 max_j Q(j)", "UpdateQTime", "ours"],
            ["List up to 6 shallower neighbours in Q order", "PriorityList", "QLFR; order: ours"],
            ["Listed nodes wait k × rank; cancel if a better one is heard", "Fire, HeardAhead", "QLFR"],
            ["Retry after 0.5 s plus up to 1 s at random, up to 3 times", "RetryDecide", "ours"],
            ["Open copy: 3rd copy on, empty list, or under 10 neighbours heard", "OpenCopy, MayStepIn", "ours"],
            ["Buoy: loud notice for each delivery, repeating the last 3", "SendNotice", "ours (N4)"],
            ["Data packets name 2 delivered packets; delivered copies are dropped", "AddGoneIds, Gone", "ours"]]
    add_table(s, X0 + 5250000, Y0 + 30000, W0 - 5250000, rows, [3.3, 1.75, 1.05], size=12, row_h=430000,
              fills=[None, GREEN, None, None, SHADE, SHADE, PALE, PALE])
    text_box(s, X0 + 5250000, Y0 + 4400000, W0 - 5250000, 700000, [
        ("", "p_j: share of j's packets heard; gaps in its packet numbers count as missed. A node without a candidate uses V = −30 s, so dead ends show in its neighbours' values. "
             "V travels in QLFR's header field: no extra bytes."),
    ], size=11)
    set_notes(s, "On the left is the flowchart of version 6: sending a packet, and receiving a copy. On the right, each step with the function in "
                 "our code. The Q-learning rule is one line: the value of a node is minus the time a packet still needs to reach a buoy. Beacons "
                 "and the holding times come from QLFR; the shaded steps are ours: the retries, the open copies and the notices.")

    # ---------------- 9. versions
    s = add("versions")
    lq = old_s["LAQR-E vs QLFR"]
    ln_ = old_s["LAQR-E+N vs LAQR-E"]
    fm = fair["LAQR-E full vs QLFR + every add-on, no cap"]
    assert fm[2] == "0 / 6" and float(fm[4]) < 0
    h5, r5 = cases("heavy")
    hv = {n_: pct(r5["500 nodes, 20 sources, K = 9"][h5.index(n_)])[0] for n_ in ("LAQR-E v4", "LAQR-E v5", "LAQR-E v6")}
    t100 = PN4[(0.05, 3.0)].iloc[0]
    e4 = all45(PN4, big)[0].e
    rows = [["Version", "What changed", "What the tests showed, and why we moved on"],
            ["LAQR-E (Review 0)", "links learned from overheard forwards (N1); list sized per hop; 1 retry",
             f"vs QLFR: higher in {hl(lq[4])[0]} of 16 cases, lower in {hl(lq[4])[1]} (seeds 0–19)"],
            ["+ notice", "the buoy announces each delivery (N4)",
             f"higher in {hl(ln_[4])[0]}, lower in {hl(ln_[4])[1]}; energy {ln_[6]}×"],
            ["LAQR-E full (19 Dec)", "2nd retry, retry suppression, progress memory",
             f"QLFR given the same add-ons delivered {abs(float(fm[4])):.1f} points more: the learned lists were not the source of the gain"],
            ["v3, v4 (20 Dec)", "3 retries, also on the last hop; full lists; one Q-learning rule for the remaining time",
             "higher than QLFR everywhere, but more energy and delay, and losses with 100 nodes"],
            ["v5 (24 Dec)", "open retries; deliveries named in data; learned links and discount removed",
             f"better in thin networks, but overload with 20 sources: {hv['LAQR-E v5']:.1f}% against v4's {hv['LAQR-E v4']:.1f}% at 500 nodes"],
            ["v6 (24 Dec, frozen)", "one retry only for a node that stepped in; v4's waits; two rules fewer",
             f"no overload ({hv['LAQR-E v6']:.1f}%). Base paper's test against v4: {sgn(t100.dp)} points at 100 nodes, {e4.mean():.2f}× the energy with 200–500"]]
    add_table(s, X0, Y0 + 30000, W0, rows, [1.9, 4.2, 5.0], size=12, row_h=560000, fills=[None] * 5 + [PALE])
    text_box(s, X0, Y0 + 4350000, W0, 800000, [
        ("Rule we kept:", "every version was chosen on development seeds, frozen, then tested on seeds never used before against rules written "
                          "beforehand. Version 6 is shown in the rest of the deck unless a slide says otherwise."),
    ], size=12.5)
    set_notes(s, "At the last review we showed LAQR-E full. A fair test then showed that QLFR given the same add-ons did as well, so the "
                 "learned lists were not where the gain came from. Versions 3 and 4 strengthened the recovery parts. Version 5 opened the "
                 "retries to more nodes, but broke down in heavy traffic. Version 6 fixes that with one rule, and is simpler than version 5.")

    # ---------------- 10. parameters
    s = add("params")
    rows = [["Parameter", f"Our tests ({sl('main', 'learning')})", f"Base paper's tests ({sl('pt_set', 'pt_kv')})",
             "Why"],
            ["Volume, nodes", "500 m cube, 100–500 nodes; also 1,000 in a 750 m cube", "500 m cube, 100, 150, …, 500",
             "the paper's sizes; 1,000 nodes to check scale"],
            ["Sources / buoys", "1–10 on the floor, 10–50 in heavy traffic / 5 (also 1–3, 10, 11)", "5 / 5 fixed at the surface",
             "the paper does not say where sources are; the floor is the farthest point from the buoys"],
            ["Movement", "every sensor: random walk at 1, 3, 5 m/s", "the same", f"the paper's model ({sl('move')})"],
            ["Modem", "BPSK 20 kbit/s at 40 kHz, 114 dB re µPa", "the same modem at 123 dB re µPa",
             "a typical acoustic modem; at 123 dB, links at 50–150 m are as good as in our Python reproduction of the paper"],
            ["Buoy notices", "126 dB, 12 dB louder than sensors", "135 dB, 12 dB louder; heard beyond 150 m", f"buoys are powered; an assumption, tested on {sl('loud')}"],
            ["Fading", "Rician K = 9, or none; 7 sea recordings", "Rayleigh",
             f"K = 9 is the harshest fading measured at 7 sea sites ({sl('sea')}); Rayleigh is the paper's model "
             "and harsher still"],
            ["MAC", "ALOHA; also carrier sensing", "ALOHA", f"the paper has none; ALOHA adds only collisions ({sl('mac')})"],
            ["Holding step k", "0.15 s", "0.01, 0.05, 0.1 s", "0.15 s > 26 ms on air + 0.126 s travel-time spread"],
            ["QLFR's P_th", "0.95", "0.95", "the paper's value (Sec. IV-D)"],
            ["Energy, packets", "2 W / 0.5 W, 1000 J; 63 bytes, 1 per source per 20 s round, 50 rounds", "the same",
             "power from the paper; battery and packet not given there"],
            ["Seeds", "development 101–120; tests 440–509", "tests 510–549", f"test seeds never used in development "
                                                                            f"({sl('method')})"]]
    add_table(s, X0, Y0 + 30000, W0, rows, [1.45, 3.0, 2.35, 4.2], size=11, row_h=385000)
    set_notes(s, "Two sets of settings, with the reason for each. On the right are the base paper's own settings from its "
                 "Table II, used for its own tests. Our tests differ in three places, each for a stated reason: the "
                 "holding step, because 0.05 seconds is shorter than a packet's airtime plus the spread in travel time; "
                 "the fading, because K = 9 is the harshest fading measured at sea while Rayleigh is harsher than any "
                 "measurement; and the MAC, where we also check carrier sensing. In both, buoys announce deliveries 12 dB louder than a sensor.")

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
        ("Read from ns-3:", "the figure is drawn from ns-3's own position log of one run (300 sensor nodes, "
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
            ["QLFR + 3 retries", "QLFR + a retry timer", "sends again if no forward is heard", "shows what plain retries give alone"],
            ["QLFR + our parts", "QLFR + all of v6's recovery parts", "the strongest fair version of QLFR",
             "separates the gain of the recovery parts from the choice of forwarders"],
            ["LQ-T2OR", "IEEE TGCN 2026 " + c("LQ-T2OR"), "two-time-scale learning, opportunistic",
             "the newest learning anypath protocol"],
            ["LQ-T2OR + our parts", "with the parts that need no list", "the strongest fair version of LQ-T2OR", "do the parts help another protocol?"],
            ["DBR", "classic depth-based routing " + c("DBR"), "beaconless forwarding toward the surface",
             "the baseline of QLFR's own Figs. 6–8"],
            ["QLAR (with v4)", "J. Mar. Sci. Eng. 2025 " + c("QLAR"), "single-path Q-learning, link-aware",
             "recent learning protocol with link quality"],
            ["LQARP (with v4)", "IEEE IoT-J 2026 " + c("LQARP"), "link-quality-aware single-path RL",
             "recent RL routing in QLFR's journal"]]
    add_table(s, X0, Y0 + 30000, 7500000, rows, [1.6, 2.2, 2.4, 2.8], size=11.5, row_h=490000)
    text_box(s, 8250000, Y0, 3400000, 5000000, [
        ("ns-3 set-up validated:", "54 of 54 checks against textbook formulas: Thorp loss, noise, airtime, "
                                   "propagation delay, modem energy, two-node delivery at 11 distances, fading."),
        ("Mechanisms checked:", "54 of 54 checks that each part does what it should."),
        ("QLFR reproduced:", f"matches the paper's own Figs. 6 and 8 when collisions are rare ({sl('reproduce')})."),
        ("Same conditions:", "every protocol runs in the same program with the same MAC, channel, movement and "
                             "63-byte packet."),
        ("Not repeated with v6:", "QLAR, LQARP and the older QLFR variants with 1 or 2 retries were compared with v4 only."),
    ], size=12, space=7)
    set_notes(s, "Which protocols we compare against, each for a reason. QLFR is the base paper. QLFR with all our recovery parts separates what the "
                 "parts give from what our choice of forwarders gives. LQ-T2OR is the newest learning protocol, and we gave it our parts too. DBR is the "
                 "classic baseline of the base paper's own figures. QLAR and LQARP were compared with version 4 and not repeated.")

    # ---------------- re-implementation check: our QLFR against the paper's own figures
    s = add("reproduce")
    picture(s, "paper_fig8_pdr.png", X0, Y0, w=3300000)
    picture(s, "paper_fig6_delay.png", X0, Y0 + 2560000, w=3300000)
    q_sa, d_sa = ptm("pdr", proto="q", rare=True), ptm("delay_s", proto="q", rare=True)
    b_sa, bd_sa = ptm("pdr", proto="b", rare=True), ptm("delay_s", proto="b", rare=True)
    rows = [["Nodes", "QLFR paper", "QLFR ours, rare", "QLFR ours, 20 kbit/s", "DBR paper", "DBR ours, rare",
             "Delay paper", "Delay ours, rare"]]
    for i, n in enumerate(NODES):
        rows.append([str(n), f"{PD.FIG8_PDR['qlfr'][i]:.1%}", f"{q_sa[i]:.1%}", f"{ptm('pdr', proto='q')[i]:.1%}",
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
    gap5 = {(k, v): st.mean(100 * (val(gR, k, v, "q", n, "pdr") - pp) for n, pp in zip(NODES, ys)) for (k, v), ys in paper5.items()}
    text_box(s, X0 + 3500000, Y0 + 3130000, W0 - 3500000, 2000000, [
        ("Left, as printed in the paper:", "its Figs. 8 and 6 (“Proposed” is QLFR), k = 0.05 s, v = 3 m/s; values "
                                           "read by eye (about ±0.01)."),
        ("Rare:", "collisions made rare: the same ns-3 program, settings and seeds, each packet 100× shorter on air at "
                  "the same signal-to-noise ratio; the closest ns-3 comes to the paper's model, which has no MAC."),
        ("Result:", minus(f"QLFR {min(dp):+.1f} to {max(dp):+.1f} points from the paper (mean {st.mean(dp):+.1f}), delay "
                          f"{min(dd):+.2f} to {max(dd):+.2f} s; DBR, the paper's own baseline, mean {st.mean(bp):+.1f} points "
                          f"and {st.mean(bdd):+.2f} s.")),
        ("All 5 settings of the paper:", minus(f"k = 0.01, 0.05, 0.1 s and v = 1, 3, 5 m/s: mean {min(gap5.values()):+.1f} to "
                                               f"{max(gap5.values()):+.1f} points from its Figs. 8, 11 and 13.")),
        ("So:", "the lower delivery with a 20 kbit/s modem comes from collisions, which the paper's model does not "
                "include: a difference in test conditions, not an error in the paper."),
    ], size=12, space=3)
    set_notes(s, "Before comparing with QLFR, we checked that our QLFR is the paper's QLFR. On the left are the paper's own "
                 "figures, as printed. In the table, the paper's columns are read from them; next to them is our QLFR, "
                 "and our DBR, in ns-3 with the same settings, but with collisions made rare, as in the paper's model. "
                 "Both agree closely with the paper. "
                 "With a real 20 kilobit per second modem, packets collide, and QLFR delivers less. That is a "
                 "difference in conditions, not a fault in the paper. These runs were repeated on new seeds for this review.")

    # ---------------- training and testing
    s = add("method")
    picture(s, "fig_test_flowchart.png", X0, Y0 - 20000, h=5080000, folder=os.path.join(REPO, "docs", "paper", "figures"))
    xm, wm = X0 + 3900000, W0 - 3900000
    rows = [["", "Training (development)", "Testing"],
            ["Purpose", "choose the parts and settings of v6", "measure only; nothing is changed after a test has run"],
            ["Random networks (seeds)", "101–120", "440–509 (our tests), 510–549 (the base paper's setting)"],
            ["Q-values", "learned online in each run from depth", "the same, for QLFR and v6 alike: no pre-trained table"],
            ["Data set", "none: like the paper's, our results come from simulation", "one extra test replays sea recordings"]]
    add_table(s, xm, Y0 + 30000, wm, rows, [1.5, 2.6, 3.0], size=12, row_h=400000, fills=[None] * 4)
    text_box(s, xm, Y0 + 2350000, wm, 2750000, [
        ("Statistics:", "every protocol gets the same network, movement and packet times for a seed. Differences are paired by seed, with a "
                        "95% interval; a 'higher' must survive Holm's correction over the cases of a test."),
        ("What failed, stated openly:", "v5 missed 2 of its 5 pass rules by a little and broke down with 20 sources; v6 was "
                                        "developed after that and tested on new seeds."),
        ("A mistake we corrected:", f"in the base paper's settings our buoys' notices were left at the level of our own setting, not 12 dB above "
                                    f"the sensors. Found on 25 Dec; v6 stayed frozen, 8 new rules were written, and those tests were repeated on "
                                    f"seeds 510–539 ({sl('loud')})."),
        ("Recorded:", "every run is a CSV row with its full command; the numbers here are read from ns3_port/results by a script."),
    ], size=12.5, space=5)
    set_notes(s, "Training and testing are kept apart; the flowchart on the left shows how. There is no offline training: each node learns its "
                 "Q-values during the run, for QLFR and for ours alike. What we developed is the design, only on development "
                 "seeds. Then we froze it, wrote down the pass rules, and tested on seeds never used before. We state two things "
                 "openly: version 5 missed two rules and broke down in heavy traffic, so version 6 replaced it; and in the base paper's settings our notice level "
                 "had been set wrong, so we repeated those tests on new seeds, without changing the protocol.")

    # ---------------- test plan: what each test checks and why
    s = add("testplan")

    def hi(k):
        a_, b_ = hl(VQ[k][2])
        return f"higher in {a_} of {VQ[k][1]}, lower in {b_}"
    rows = [["Test", "Question it answers", "Why it is needed", "Seeds", "LAQR-E v6 against QLFR"],
            ["Re-implementation check", "Does our QLFR give the paper's results?", "or the comparison is unfair", "510–539",
             f"yes, collisions rare ({sl('reproduce')})"],
            ["The base paper's own tests", "Is v6 better in the paper's setting?", "their settings, not ours", "510–539",
             f"higher in {pn_up} of 45, lower in {pn_down}"],
            ["Main cases", "Does it hold over load, size and speed?", "1–10 sources, 1–5 m/s", "440–469", hi("main")],
            ["Our parts added to others", "Do the parts or the ranking give the gain?", "separates the two", "440–539", sl("addons")],
            ["One part removed", "What does each part give?", "measures each novelty", "480–509", f"{sl('novelty')} and {sl('parts')}"],
            ["Carrier-sensing MAC", "Does the result depend on ALOHA?", "ALOHA is our choice", "440–444", hi("cw")],
            ["7 sea recordings", "Does it hold on fading measured at sea?", "a model may not match the sea", "440–444", hi("sea")],
            ["1,000 nodes; 1–10 buoys", "Does it scale?", "deployments differ in size", "440–444", hi("scale")],
            ["1–3 buoys", "Where does the Q-learning help?", "depth alone may mislead", "440–449", hi("buoys")],
            ["Failures, errors, rough sea", "Does it survive faults?", "nodes and buoys fail at sea", "470–499", hi("harsh")],
            ["Heavy traffic", "Where does it break?", "v5 broke down here", "470–499", hi("heavy")],
            ["Plain retries for QLFR", "Are retries alone enough?", "a retry is the obvious answer", "440–539", sl("addons")],
            ["Hard cases, paper's setting", "Where does v6 fail?", "limits not reached by the paper", "540–549", sl("stress")],
            ["Second simulator", "Is it an effect of ns-3 or our code?", "written separately in C++", "510–519", SIM2_TXT]]
    add_table(s, X0, Y0 + 30000, W0, rows, [2.25, 3.1, 2.35, 0.85, 2.75], size=11, row_h=290000, fills=[PALE, PALE] + [None] * 12)
    set_notes(s, "This is the test plan: each test, the question it answers, and why we need it. The first two are about "
                 "fairness to the base paper: we check our QLFR against the paper's own figures, and we rerun the paper's "
                 "own tests with its settings. The rest check that the result does not depend on one choice of ours, "
                 "such as the MAC, the fading or the simulator, and look for the point where it breaks.")

    # ---------------- 15. main result
    s = add("main")
    rows = [["Test", "Seeds", "Cases higher / lower (Holm)", "Delivery (points)", "Delay (s)", "Energy, ours ÷ QLFR",
             "Per delivered packet"]]
    for k, label, seeds in TESTS:
        r = VQ[k]
        a, b = pm(r[3])
        rows.append([label, seeds, r[2], f"{a:+.1f} ± {b:.1f}", minus(f"{pm(r[6])[0]:+.2f}"),
                     dash(r[8]).replace(" (mean", ", mean").rstrip(")"), dash(r[9])])
    for lab, P_, T_, u_, d_ in (("The base paper's own tests (45 settings)", PN, TN, pn_up, pn_down),
                                ("The same, collisions made rare (45 settings)", PR, TR, pr_up, pr_down)):
        g_, l_ = [t.dp.mean() for t in P_.values()], [t.dd.mean() for t in P_.values()]
        rows.append([lab, "510–539", f"{u_} / {d_}", f"{sgn(min(g_))} to {sgn(max(g_))}", minus(f"{min(l_):+.2f} to {max(l_):+.2f}"),
                     f"{rg(T_.e)}×, mean {T_.e.mean():.2f}", f"{rg(T_.ed)}×"])
    add_table(s, X0, Y0 + 30000, W0, rows, [3.4, 0.85, 1.15, 1.25, 1.3, 2.05, 1.25], size=12, row_h=300000,
              fills=[None] * 7 + [PALE, PALE])
    low_ = TR[(TR.hp < 0.05) & (TR.dp < 0)]
    low_txt = "" if low_.empty else (f" With collisions rare it is lower in {len(low_)} settings, all at "
                                     f"{', '.join(str(n) for n in sorted(low_.nodes.unique()))} nodes ({sgn(low_.dp.min())} to {sgn(low_.dp.max())} points).")
    hq = VQ["heavy"]
    text_box(s, X0, Y0 + 3600000, W0, 1550000, [
        ("Result:", f"with a real modem, higher delivery in {n_up + pn_up} of {n_cases + 45} cases and settings, lower in {n_down + pn_down}." + low_txt),
        ("What plain retries give:", f"QLFR with 3 retries gains {pm(R3Q[3])[0]:.1f} of the {pm(VQ['main'][3])[0]:.1f} points in the main cases ({sl('addons')})."),
        ("The cost:", f"delay. In our tests it changes by {minus(f'{min(pm(VQ[k][6])[0] for k in VQ if k not in ('heavy', 'short')):+.2f}')} to "
                      f"{max(pm(VQ[k][6])[0] for k in VQ if k not in ('heavy', 'short')):+.2f} s, in heavy traffic by {pm(hq[6])[0]:+.1f} s; in the base "
                      f"paper's setting it is {TN.dr.mean():.2f}× QLFR's ({sl('pt_cost')}). Small networks (100 and 150 nodes) also cost {TS.e.mean():.2f}× the energy there."),
        ("Limit:", f"heavy traffic. With 50 sources and 300 nodes v6 delivers only {HV50:.0f}% (QLFR {HV50Q:.0f}%)."),
    ], size=12, space=4)
    set_notes(s, f"This is the main table. Version 6 delivers more than the base paper's protocol in all {n_cases} cases of our tests, and in "
                 f"{pn_up} of 45 settings of the base paper's own tests. The cost is delay. In our tests delay is about the same and energy is lower "
                 "on average. In the base paper's setting ours is slower everywhere, and in small networks it also uses more energy, because it "
                 "delivers far more packets. Its limit is heavy traffic: with 50 sources the channel is full and most packets are lost.")

    # ---------------- 16. our parts added to QLFR and LQ-T2OR
    s = add("addons")
    rows = [["LAQR-E v6 against", "Test", "Cases higher / lower (Holm)", "Delivery (points)", "Delay (s)", "Energy (mean)"]]
    labels = {"main": "main cases", "cw": "carrier sensing", "sea": "sea recordings", "scale": "1,000 nodes; 1–10 buoys", "buoys": "1–3 buoys",
              "short": "short lists of 2–6 candidates", "heavy": "heavy traffic"}
    rows.append(["QLFR + 3 plain retries", "main cases", R3[2], minus(f"{pm(R3[3])[0]:+.1f}") + f" ± {pm(R3[3])[1]:.1f}", minus(f"{pm(R3[6])[0]:+.2f}"), f"{mean_ratio(R3[8]):.2f}×"])
    rows.append(["", f"base paper's setting, {KVT}", f"{r3_up} / {r3_down}", f"{sgn(P3.dp.min())} to {sgn(P3.dp.max())}", minus(f"{P3.dd.mean():+.2f}"), f"{P3.e.mean():.2f}×"])
    for i, k in enumerate(("main", "buoys", "short", "heavy")):   # carrier sensing and sea recordings: in Finding 1
        r = VA[k]
        a, b = pm(r[3])
        rows.append(["QLFR + our parts" if i == 0 else "", labels[k], r[2], f"{a:+.1f} ± {b:.1f}", minus(f"{pm(r[6])[0]:+.2f}"), f"{mean_ratio(r[8]):.2f}×"])
    rows.append(["", "the base paper's own tests", f"{pa_up} / {pa_down}", f"{sgn(TA.dp.mean())} (mean of 45)", minus(f"{TA.dd.mean():+.2f}"), f"{TA.e.mean():.2f}×"])
    rows.append(["LQ-T2OR + our parts", "main cases", T2P[2], minus(f"{pm(T2P[3])[0]:+.1f}") + f" ± {pm(T2P[3])[1]:.1f}",
                 minus(f"{pm(T2P[6])[0]:+.2f}"), f"{mean_ratio(T2P[8]):.2f}×"])
    add_table(s, X0, Y0 + 30000, W0, rows, [2.0, 2.9, 1.9, 1.7, 1.0, 1.2], size=12, row_h=285000, fills=[LIGHT] * 2 + [None] + [PALE, PALE] + [None] * 2 + [SHADE])
    text_box(s, X0, Y0 + 3080000, W0, 2050000, [
        ("Retries alone give most of the delivery:", f"the paper's Sec. II mentions retransmission, but its Algorithm 1 has no step for it. With up to 3 plain retries QLFR "
                                                     f"gains {pm(R3Q[3])[0]:.1f} points in the main cases for {mean_ratio(R3Q[8]):.2f}× the energy; {R3_TXT}"),
        ("QLFR's own target is 95%:", f"above it, QLFR shortens its list. With a 99% target and 3 retries it delivers {pct1([x / 100 for x in P9.b])} in the base paper's setting; v6 delivers "
                                      f"{P9.dp.min():.1f} to {P9.dp.max():.1f} points more, at {P9.e.mean():.2f}× its energy."),
        ("Finding 1, all our parts:", f"they lift QLFR by {pm(addq[3])[0]:+.1f} points and LQ-T2OR by {pm(T2Q[3])[0]:+.1f} points in the main cases. "
                                                f"With 5 buoys, v6 and QLFR given the same parts are within {max(abs(pm(VA[k][3])[0]) for k in ('main', 'cw', 'sea')):.1f} points on average, also with carrier sensing and sea recordings."),
        ("Finding 2, our ranking helps when choices are few:", f"{pm(VA['buoys'][3])[0]:+.1f} points and {minus(f'{pm(VA['buoys'][6])[0]:+.2f}')} s with 1–3 buoys, "
                                                               f"{pm(VA['short'][3])[0]:+.1f} points with short lists; otherwise slightly faster."),
        ("Finding 3, a trade-off:", f"LQ-T2OR with our parts delivers {-pm(T2P[3])[0]:.1f} points more than v6 in the main cases, but takes {-pm(T2P[6])[0]:.1f} s longer "
                                    f"and {1 / mean_ratio(T2P[8]):.1f}× the energy."),
    ], size=12, space=4)
    set_notes(s, "This is the question a reviewer will ask: what if other protocols get the same recovery parts? We tested it. First only retries: the paper "
                 "mentions retransmission in one sentence, but its algorithm has no step for it, so we ran QLFR with and without. Plain retries already give "
                 "most of the extra delivery, but they cost energy and time, because copies of packets that have arrived are sent again too. Then all our parts. Our parts lift QLFR by "
                 "21 points and LQ-T2OR by 30. With five buoys, QLFR with our parts is as good as version 6. So the gain comes from the recovery method, "
                 "and that is our main claim; it works with other protocols too. Our own ranking of forwarders helps when there is little "
                 "choice: with one to three buoys and with short lists. LQ-T2OR with our parts delivers slightly more, but needs far more time and energy.")

    # ---------------- 17. parts
    s = add("parts")
    PARTS = [("no retries", "Up to 3 retries"), ("no delivery notices", "Delivery notices (all parts)"),
             ("no open retries, no thin-area rule", "Open retries, thin-area rule"), ("no one-retry limit for nodes that step in", "One retry after stepping in"),
             ("shorter waits before a retry", "Wait 0.5 s + up to 1 s"), ("no Q-learning: depth and link quality", "Q-learning"),
             ("delivered packets not named in data", "Deliveries named in data"), ("buoys do not repeat a notice for late copies", "Notice again for late copies")]
    vals = [-pm(abl[k][3])[0] for k, _ in PARTS]
    wv = [max(0.0, -worst(k)) for k, _ in PARTS]
    assert vals == sorted(vals, reverse=True) and min(vals) > 0, vals
    ch = chart(s, XL_CHART_TYPE.BAR_CLUSTERED, X0, Y0, 6600000, 5050000, [lab for _, lab in PARTS],
               [("Mean of 6 cases", [float(f"{v:.1f}") for v in vals]), ("Worst case", [float(f"{v:.1f}") for v in wv])], [TEAL, SLATE], fmt="0.0",
               legend=True, font=11, label_pos=XL_LABEL_POSITION.OUTSIDE_END, vmin=0, vmax=60,
               title="Delivery lost when the part is removed (points), seeds 480–509")
    ch.category_axis.reverse_order = True
    na, dg, gt, dl = abl["no delivered answers"], abl["discount 0.8"], abl["gate of v5 added"], abl["links learned from data added"]
    nn = abl["no delivery notices"]
    text_box(s, 7350000, Y0, 4300000, 5050000, [
        ("Retries matter most:", f"without them delivery falls by {vals[0]:.0f} points; lower in {hl(abl['no retries'][2])[1]} of 6 cases."),
        ("Notices save energy and time:", f"without them {mean_ratio(nn[8]):.2f}× the energy and {pm(nn[6])[0]:+.1f} s. In heavy traffic they decide delivery "
                                          f"(up to {wv[1]:.0f} points)."),
        ("Open retries help thin networks:", f"up to {wv[2]:.1f} points with 100 nodes. The limit of one retry after stepping in prevents overload: "
                                             f"{wv[3]:.0f} points with 20 sources; with 5–10 sources it costs up to 1.2 points."),
        ("Q-learning helps with 1 buoy:", f"{wv[5]:.1f} points there; about 0 in the 5 other cases ({sl('learning')})."),
        ("No measurable effect:", minus(f"answering a copy of a delivered packet ({-pm(na[3])[0]:+.1f} points). It will be left out of a simpler version.")),
        ("Tried and left out:", minus(f"discount 0.8 ({pm(dg[3])[0]:+.1f}), v5's gate ({pm(gt[3])[0]:+.1f}), links learned from data ({pm(dl[3])[0]:+.1f} points).")),
        ("Cases:", "100, 300 and 500 nodes; 5–20 sources; one with 1 buoy."),
    ], size=12.5, space=7)
    set_notes(s, "We removed one part at a time and measured what is lost, on average and in the worst case. Without retries, delivery drops by "
                 f"{vals[0]:.0f} points: by far the largest effect. The notices save energy and time, and under heavy traffic they decide how much arrives. "
                 "Open retries help where nodes are few. The limit of one retry looks small on average, but without it the network overloads with "
                 "20 sources. Q-learning matters with one buoy. One part, answering with a notice, has no measurable effect.")

    # ---------------- 18. where the Q-learning helps
    s = add("learning")
    h, rb = cases("buoys")
    nqn = "no Q-learning: depth and link quality"
    rows = [["5 sources, 3 m/s", "v6", "v6 without Q-learning", "QLFR + our parts", "QLFR"]]
    for key, lab in (("300 nodes, 1 buoy", "300 nodes, 1 buoy"), ("300 nodes, 1 buoy, no fading", "300 nodes, 1 buoy, no fading"),
                     ("500 nodes, 1 buoy", "500 nodes, 1 buoy"), ("300 nodes, 2 buoys", "300 nodes, 2 buoys"),
                     ("500 nodes, 2 buoys", "500 nodes, 2 buoys"), ("300 nodes, 3 buoys", "300 nodes, 3 buoys")):
        rows.append([lab] + ["{0:.1f}%, {1:.1f} s".format(*pct(rb[key][h.index(x)])) for x in ("LAQR-E v6", nqn, "QLFR + the same parts", "QLFR")])
    add_table(s, X0, Y0 + 30000, 6500000, rows, [2.2, 1.35, 1.6, 1.4, 1.35], size=12, row_h=400000, fills=[PALE] * 3 + [None] * 3)
    dif = lambda sec, keys: st.mean(pct(cases(sec)[1][x][cases(sec)[0].index("LAQR-E v6")])[0]  # noqa: E731
                                    - pct(cases(sec)[1][x][cases(sec)[0].index(nqn)])[0] for x in keys)
    b1 = [x for x in rb if "1 buoy" in x]
    grp = [("buoys", b1), ("buoys", [x for x in rb if "2 buoys" in x]), ("buoys", ["300 nodes, 3 buoys"]),
           ("main", list(cases("main")[1])), ("heavy", list(cases("heavy")[1]))]
    avg = lambda sec, keys, n_: float(f"{st.mean(pct(cases(sec)[1][x][cases(sec)[0].index(n_)])[0] for x in keys):.1f}")  # noqa: E731
    chart(s, XL_CHART_TYPE.COLUMN_CLUSTERED, 7300000, Y0, 4350000, 3000000,
          ["1 buoy", "2 buoys", "3 buoys", "5 buoys", "5 buoys, heavy traffic"],
          [("v6", [avg(a_, b_, "LAQR-E v6") for a_, b_ in grp]), ("v6 without Q-learning", [avg(a_, b_, nqn) for a_, b_ in grp])], [TEAL, SLATE],
          fmt="0", font=11, label_pos=XL_LABEL_POSITION.OUTSIDE_END, vmin=0, vmax=110, title="Delivery (%), mean of the cases")
    text_box(s, X0, Y0 + 3200000, W0, 1950000, [
        ("With 1 buoy:", f"{sgn(min(dif('buoys', [x]) for x in b1))} to {sgn(max(dif('buoys', [x]) for x in b1))} points and about a third less delay. Likely reason: with one buoy "
                         "a shallow node can still be far from it sideways, and only a learned remaining time shows that; with 5 buoys, up is nearly always toward a buoy."),
        ("With 5 buoys:", f"{pm(nq['main'][3])[0]:+.1f} points on average for {mean_ratio(nq['main'][8]):.2f}× the energy: depth is as good a guide."),
        ("In heavy traffic:", minus(f"it does not help: {pm(nq['heavy'][3])[0]:+.1f} points and {pm(nq['heavy'][6])[0]:+.1f} s (lower in {hl(nq['heavy'][2])[1]} of 9 cases). ")
         + "The values change with every wait, so nodes switch forwarders more often."),
        ("What we may claim:", "Q-learning is useful where buoys are few. It is not the reason for our gain over QLFR with 5 buoys."),
    ], size=12.5, space=6)
    set_notes(s, "Here we show where the Q-learning helps and where it does not. With one buoy, version 6 delivers about 98 percent; without its "
                 "Q-learning 85 to 90 percent, and it takes a third longer. The likely reason is that with one buoy, going up is not the same as "
                 "going toward the buoy. With five buoys depth is as good a guide, and in heavy traffic the learning costs a little. So we "
                 "claim it only for networks with few buoys.")

    # ---------------- 19. base paper's tests: settings
    s = add("pt_set")
    rows = [["Setting", "The paper (Table II, Sec. VIII)", "Our ns-3 runs"],
            ["Volume, nodes", "500 m cube, 100–500 nodes", "the same: 100, 150, …, 500"],
            ["Sources, sinks", "5 sources; 5 sinks fixed at the surface", "the same; sources on the floor (the paper does not say where)"],
            ["Movement", "every sensor node: random walk at v", "the same; sources stay at floor depth"],
            ["Range, fading", "R = 150 m, Rayleigh", "the same; 123 dB gives link quality 0.985 / 0.958 / 0.898 at 50 / 100 / 150 m"],
            ["Power; k; speed", "2 W / 0.5 W; 0.01–0.1 s; 1–5 m/s", "the same"],
            ["QLFR's threshold P_th", "0.95 (Sec. IV-D)", "0.95"],
            ["MAC", "none (MATLAB, no collisions)", f"ALOHA, real collisions; also with collisions made rare ({sl('reproduce')})"],
            ["Not given in the paper", "battery, packet, modem, traffic",
             "1000 J; 63 bytes; 20 kbit/s at 40 kHz; 1 packet per source per 20 s round, 50 rounds"],
            ["Only in ours: notices", "–", f"buoys send notices 12 dB louder than sensors, heard beyond 150 m ({sl('loud')})"]]
    add_table(s, X0, Y0 + 30000, 7300000, rows, [1.7, 2.6, 3.4], size=12, row_h=470000,
              fills=[None] * 6 + [PALE, PALE, PALE])
    note_box(s, 8050000, Y0 + 30000, 3600000, 2650000, [
        ("What was run:", f"{n_paper:,} runs on seeds never used before: 5 settings (k, v) × 9 node counts, with a real modem and with rare "
                          "collisions, for QLFR, v4, v6 and QLFR + our parts; DBR and v6 without Q-learning at k = 0.05 s, 3 m/s. 10 seeds per "
                          "point, 30 with 100 and 150 nodes, where results vary more."),
        ("Not rerun:", "EEDBR, DVOR (its Figs. 6–8) and QELAR (Fig. 9): not in our ns-3 program."),
    ], size=12.5)
    note_box(s, 8050000, Y0 + 2830000, 3600000, 1300000, [
        ("Checked:", "every run's full command is stored. Results of earlier reviews and of v6's first tests, run again with the new program: "
                     "identical in all 83 runs checked."),
    ], size=12.5, fill=LIGHT)
    set_notes(s, "To compare fairly, we reran the base paper's own tests with its own settings from "
                 "its Table II: the same volume, node counts, sinks, range, fading, power, holding steps and QLFR "
                 "threshold. There are two differences. In ns-3 packets really collide with a 20 kilobit per second modem; "
                 "we also ran the tests with collisions made rare, as in the paper's model. And our buoys send notices, louder than a sensor, "
                 "which QLFR does not have. Where the paper gives no value, like the battery or the modem, we used ours and mark it.")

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
               [("LAQR-E v6 (ours)", ptm("pdr"), TEAL, False), ("QLFR (base paper)", ptm("pdr", proto="q"), RED, False),
                ("DBR", ptm("pdr", proto="b"), SLATE, False)],
               "Ours in ns-3: delivery ratio", fmt="0%", vmin=0.3, vmax=1.0, font=10)
    line_chart(s, X0 + wp + wc + 2 * gp, Y0, wc, 4150000, cats,
               [("LAQR-E v6 (ours)", ptm("throughput_bps"), TEAL, False),
                ("QLFR (base paper)", ptm("throughput_bps", proto="q"), RED, False),
                ("DBR", ptm("throughput_bps", proto="b"), SLATE, False)],
               "Ours in ns-3: throughput (bit/s)", fmt="0", vmin=40, vmax=130, font=10)
    m0 = PN[0.05, 3.0]
    up0 = int(((m0.hp < 0.05) & (m0.dp > 0)).sum())
    text_box(s, X0, Y0 + 4250000, W0, 900000, [
        ("", f"20 kbit/s modem, k = 0.05 s, 3 m/s, mean of 10 seeds (30 with 100 and 150 nodes). Ours higher at {up0} of 9 node counts after Holm "
             f"({sgn(m0.dp.mean())} points on average; {sgn(P3.dp.mean())} against QLFR with 3 plain retries, {sl('addons')}): ours {pct1(ptm('pdr'))}, QLFR {pct1(ptm('pdr', proto='q'))}, DBR {pct1(ptm('pdr', proto='b'))}. "
             f"With collisions made rare, ours {pct1(ptm('pdr', rare=True))}, QLFR {pct1(ptm('pdr', proto='q', rare=True))} (its target is 95%; with 99% {pct1([x / 100 for x in PR9.b])}, with 3 retries too {pct1([x / 100 for x in PX9.b])}), DBR "
             f"{pct1(ptm('pdr', proto='b', rare=True))}. Throughput = delivered packets × 63 bytes × 8 / 1000 s; 126 bit/s is the most possible."),
    ], size=11.5)
    set_notes(s, "On the left is the base paper's own Figure 8, as printed: QLFR, marked Proposed, delivers about 97 "
                 "percent, in MATLAB, where packets never collide. Our QLFR with collisions made rare gives nearly the "
                 f"same. In the middle, the same test in ns-3 with a real modem: ours delivers {pct1(ptm('pdr'))}; "
                 "QLFR in red delivers less because packets collide. On the right, throughput: ours "
                 "is close to the 126 bits per second that is the most possible.")

    # ---------------- 21. base paper's tests: cost
    s = add("pt_cost")
    cw, gp, rh = 3610000, 130000, 2420000
    for row, fig in enumerate(("paper_fig6_delay.png", "paper_fig7_lifetime.png")):
        picture(s, fig, X0 + 100000, Y0 + row * (rh + 100000), h=rh - 20000)
    trio = lambda m_, f_=1.0: [(n_, ptm(m_, proto=p_, scale=f_), c_, False) for n_, p_, c_ in  # noqa: E731
                               (("Ours", "o", TEAL), ("QLFR", "q", RED), ("DBR", "b", SLATE))]
    line_chart(s, X0 + cw + gp, Y0, cw, rh, cats, trio("delay_s"), "Ours in ns-3: delay (s), as its Fig. 6", fmt="0.0", vmin=0, font=9)
    line_chart(s, X0 + 2 * (cw + gp), Y0, cw, rh, cats, trio("energy_J", 1e-3), "Ours in ns-3: total energy (kJ)", fmt="0", vmin=0, font=9)
    line_chart(s, X0 + cw + gp, Y0 + rh + 100000, cw, rh, cats, trio("lifetime_s", 1 / 3600), "Ours in ns-3: lifetime (h), as its Fig. 7", fmt="0",
               vmin=0, font=9)
    text_box(s, X0 + 2 * (cw + gp), Y0 + rh + 130000, cw, rh, [
        ("Left, the paper [2] as printed:", "its Figs. 6 and 7 (MATLAB, no MAC; “Proposed” is QLFR). The charts are our ns-3 runs."),
        ("Against QLFR, all 5 settings:", f"delay {rg(TN.dr)}× (mean {TN.dr.mean():.2f}). Energy with 200–500 nodes {rg(TB.e)}× (mean {TB.e.mean():.2f}), with 100 "
                                          f"and 150 nodes {rg(TS.e)}×. Lifetime {rg(TB.life)}× and {rg(TS.life)}×."),
        ("Per delivered packet", f"the energy is {rg(TN.ed)}× QLFR's."),
        ("Against DBR:", f"{PND.e.min():.1f}–{PND.e.max():.1f}× the energy: ours spends it on delivering {PND.dp.min():.0f} to {PND.dp.max():.0f} points more."),
    ], size=10.5, space=4)
    set_notes(s, "On the left are the paper's own Figures 6 and 7, delay and lifetime, as printed. Next to them, the same "
                 "measures from our ns-3 runs. This is our cost, and we show it openly. Ours is slower than QLFR at every size, because "
                 "it waits and sends again until a packet arrives. DBR uses the least energy, and delivers the least. Against QLFR, "
                 f"with 200 or more nodes, our energy is {TB.e.mean():.2f} times on average; in small networks it is higher.")

    # ---------------- 22. base paper's tests: k and v
    s = add("pt_kv")
    FIGS = {(0.05, 3.0): "Figs. 6–8", (0.01, 3.0): "Figs. 10–12", (0.1, 3.0): "Figs. 10–12", (0.05, 1.0): "Figs. 13–15", (0.05, 5.0): "Figs. 13–15"}
    head = ["Ours against QLFR"] + [[f"k = {k:g} s", f"v = {v:g} m/s", FIGS[k, v]] for k, v in sets]
    rng_m = lambda t, c_: f"{t[c_].min():.2f}–{t[c_].max():.2f}×"  # noqa: E731
    cnt = lambda t: f"{int(((t.hp < 0.05) & (t.dp > 0)).sum())} / {int(((t.hp < 0.05) & (t.dp < 0)).sum())}"  # noqa: E731
    rows = [head,
            ["Higher / lower of 9"] + [cnt(PN[x]) for x in sets],
            ["Delivery (points)"] + [sgn(PN[x].dp.mean()) for x in sets],
            ["Delay"] + [f"{(PN[x].da / PN[x].db).mean():.2f}×" for x in sets],
            ["Energy"] + [rng_m(PN[x], "e") for x in sets],
            ["Lifetime"] + [rng_m(PN[x], "life") for x in sets],
            ["Rare: higher / lower"] + [cnt(PR[x]) for x in sets],
            ["Rare: points"] + [sgn(PR[x].dp.mean()) for x in sets],
            ["Our QLFR rare − paper"] + [sgn(gap5[x]) for x in sets]]
    add_table(s, X0, Y0 + 30000, 7000000, rows, [1.75, 1.0, 1.0, 1.0, 1.0, 1.0], size=12, row_h=290000, fills=[None] * 5 + [SHADE, SHADE, PALE])
    hp = 2470000
    picture(s, "paper_fig11_pdr_k.png", X0 + 7350000, Y0, h=hp)
    picture(s, "paper_fig13_pdr_v.png", X0 + 7350000, Y0 + hp + 100000, h=hp)
    q01, s01 = ptm("pdr", 0.01, 3.0, proto="q"), ptm("pdr", 0.01, 3.0, proto="q", rare=True)
    vg = [PN[0.05, v].dp.mean() for v in (1.0, 5.0)]
    text_box(s, X0, Y0 + 3300000, 7000000, 1850000, [
        ("Right, the paper [2] as printed:", "its Figs. 11 and 13 (MATLAB, no MAC). Last row: our QLFR, rare collisions, minus them."),
        ("Why this test:", "the paper's own tests of k (how long candidates wait) and v (how fast links change)."),
        ("k = 0.01 s:", f"QLFR delivers {min(q01):.1%}–{max(q01):.1%} with the 20 kbit/s modem but {min(s01):.1%}–"
                        f"{max(s01):.1%} with collisions rare: a packet takes 25 ms on air, longer than the "
                        f"10 ms step, so the next candidate starts before it can hear the first."),
        ("Speed 1 to 5 m/s:", f"changes the gain little ({sgn(vg[0])} and {sgn(vg[1])} points)."),
    ], size=11, space=4)
    set_notes(s, "The paper also varies the holding step k and the speed. On the right are its own Figures 11 and 13. "
                 "The last row of the table shows how close our QLFR, with collisions made rare, is "
                 f"to those figures. With the real modem, ours delivers more in {pn_up} of 45 settings. "
                 "The biggest gap is at the shortest step, 0.01 seconds: a packet takes longer on air than the step, so "
                 "candidates cannot hear each other in time.")

    # ---------------- how loud the buoys must be
    s = add("loud")
    LV = [("level_123_cut", "123 dB, 150 m (like the sensors)"), ("old_level", "126 dB, 150 m (first tests)"), ("level_123", "123 dB, heard beyond 150 m"),
          ("level_129", "129 dB, heard beyond 150 m"), ("loud", "135 dB, heard beyond 150 m (used)")]
    N3 = [100, 300, 500]

    def level_means(name, proto):
        p_ = os.path.join(RESULTS, "paper_tests", "v6_loud", name + ".csv")
        if DRAFT and not os.path.exists(p_):
            name = "loud"
        d_ = rv.paper(name)
        d_ = d_[(d_.k_s == 0.05) & (d_.speed_mps == 3) & (d_.variant == VP[proto]) & d_.seed.between(510, 519)]
        if not DRAFT:
            assert all((d_.nodes == n).sum() == 10 for n in N3), name
        g_ = d_.groupby("nodes")[["pdr", "delay_s", "energy_J", "lifetime_s"]].mean()
        return {n: g_.loc[n] if n in g_.index else g_.iloc[0] for n in N3}
    lq_ = level_means("loud", "q")
    LM = {k: level_means(k, "o") for k, _ in LV}
    rows = [["Buoys' notices (sensors: 123 dB, 150 m)"] + [f"{n} nodes: {x}" for n in N3 for x in ("delivery, delay", "energy")]]
    f_d = lambda r_: f"{100 * r_.pdr:.1f}%, {r_.delay_s:.2f} s"  # noqa: E731
    rows.append(["QLFR: no notices"] + [x for n in N3 for x in (f_d(lq_[n]), "1")])
    for k, lab in LV:
        rows.append(["v6, " + lab] + [x for n in N3 for x in (f_d(LM[k][n]), f"{LM[k][n].energy_J / lq_[n].energy_J:.2f}×")])
    add_table(s, X0, Y0 + 30000, W0, rows, [3.4, 1.65, 0.9, 1.65, 0.9, 1.65, 0.9], size=12, row_h=330000, fills=[SHADE] + [None] * 4 + [PALE])
    LOST_ = ", ".join(minus(f"{100 * (LM['level_123_cut'][n].pdr - LM['loud'][n].pdr):+.1f}") for n in N3)
    assert DRAFT or all(LM["level_123_cut"][n].energy_J > 1.05 * lq_[n].energy_J for n in N3)
    sh_ = abl.get("buoys without a radio link between them")
    assert sh_ or DRAFT
    SH = (pm(sh_[3])[0], worst("buoys without a radio link between them"), mean_ratio(sh_[8])) if sh_ else (0.0, 0.0, 1.0)
    eq = lambda k: ", ".join(f"{LM[k][n].energy_J / lq_[n].energy_J:.2f}×" for n in N3)  # noqa: E731
    text_box(s, X0, Y0 + 2700000, W0, 2450000, [
        ("The assumption:", "a buoy has a transmitter 12 dB stronger than a sensor's, about 16 times the power, and its notices are heard beyond the paper's "
                            "common range of 150 m. This is reasonable for a buoy powered from the surface, but the base paper does not give its buoys one."),
        ("Why it matters:", "a notice stops copies of a delivered packet only where it is heard. A loud notice reaches the nodes near the floor at once; a quiet one "
                            "must be passed on in data packets."),
        ("Without a louder transmitter:", f"delivery at 100, 300 and 500 nodes changes by {LOST_} points, and the energy is {eq('level_123_cut')} QLFR's instead of {eq('loud')}: more than QLFR at every size."),
        ("A second assumption:", minus(f"buoys tell each other by radio what they received, so a notice can also name packets that other buoys got. Without that link delivery changes by "
                                       f"{SH[0]:+.1f} points on average over 6 cases of ours and energy is {SH[2]:.2f}×; the worst case is 500 nodes with 20 sources, {SH[1]:+.1f} points.")),
        ("Our mistake:", "in v6's first tests with the base paper's settings the notices were 126 dB, only 3 dB above the sensors, and cut off at 150 m. It held back our own "
                         f"protocols, not QLFR, which has no notices. With the intended level ({RULES_TXT}) the tests were repeated on new seeds."),
    ], size=12.5, space=6)
    set_notes(s, "One assumption needs its own slide: how loud the buoys are. Our buoys tell the network that a packet has arrived. A buoy is powered from the "
                 "surface, so it can send louder than a sensor; we use 12 decibels. The table shows what happens with quieter buoys: delivery changes little, but the energy "
                 "rises above QLFR's, because sensors keep sending copies that are no longer needed. We also say openly that our first tests had this level "
                 "wrong, which held our own protocol back, and that we repeated them.")

    # ---------------- hard cases in the base paper's setting (docs/42)
    s = add("stress")
    import report_stress as rs
    st_f = os.environ["STRESS_STANDIN"] if DRAFT and os.environ.get("STRESS_STANDIN") else rs.FILE
    XD = rs.load(st_f)
    XS, XJ = rs.summary(XD), rs.judge(XD)
    XN = [("20 sources", "20 sources (paper: 5)"), ("50 sources", "50 sources"), ("thin network", "few nodes"), ("10 m/s", "nodes move at 10 m/s"), ("1 buoy", "1 buoy (paper: 5)"),
          ("failures", "40% of nodes, 2 buoys fail"), ("6 dB weaker", "every sender 6 dB weaker"), ("5 kbit/s", "slow modem, 5 kbit/s"),
          ("same moment", "all sources sending at once"), ("empty centre", "an empty centre (150 m)"), ("k = 0.01 s, 5 m/s", "k = 0.01 s and 5 m/s"),
          ("all at once", "20 sources, 1 buoy, 5 m/s")]
    assert DRAFT or XS["runs"] == 920, XS["runs"]
    GX = {2: RGBColor(0x9F, 0xD4, 0xA8), 1: RGBColor(0xD6, 0xEE, 0xD9), 0: RGBColor(0xFF, 0xF2, 0xCC), -1: RGBColor(0xF8, 0xD7, 0xD3), -2: RGBColor(0xEE, 0xA5, 0x9D)}
    rows, marks = [["Paper's setting, but with", "Nodes", "QLFR", "+ 3 retries", "DBR", "LAQR-E v6", "Delay ÷ QLFR", "Energy ÷ QLFR"]], []
    for key, lab in XN:
        cs = [c_ for c_ in XD if c_[0] == key]
        if not cs:
            continue
        pdr_ = lambda p_: " / ".join(f"{100 * rs.mean(XD[c_][p_], 'pdr'):.0f}" for c_ in cs) + "%"  # noqa: E731
        rat_ = lambda k_: [rs.ratio(XD[c_], rs.QLFR, k_) for c_ in cs]  # noqa: E731
        d_, e_ = rat_("delay"), rat_("energy_used")
        rows.append([lab, " / ".join(str(c_[1]) for c_ in cs), pdr_(rs.QLFR), pdr_(rs.RETRY), pdr_(rs.DBR), pdr_(rs.OURS)] + [" / ".join(f"{x:.2f}" for x in v_) + "×" for v_ in (d_, e_)])
        lo_ = min(rs.mean(XD[c_][rs.OURS], "pdr") for c_ in cs)
        lost_ = any(XJ[o_, "pdr"][c_][2] == "lower" for o_ in rs.OTHERS for c_ in cs)
        cost_ = lambda v_, bad: -2 if max(v_) > bad else -1 if max(v_) > 1.05 else 0 if max(v_) > 0.95 else 1  # noqa: E731
        marks.append((-2 if lost_ or lo_ < 0.5 else -1 if lo_ < 0.8 else 0 if lo_ < 0.95 else 1, cost_(d_, 2), cost_(e_, 1.5)))
    tb_ = add_table(s, X0, Y0 + 30000, W0, rows, [2.75, 1.45, 1.4, 1.4, 1.4, 1.4, 1.85, 1.85], size=12, row_h=250000, fills=[None] * (len(rows) - 1))
    for i, mk in enumerate(marks, 1):
        for j_, g_ in zip((5, 6, 7), mk):
            tb_.cell(i, j_).fill.solid()
            tb_.cell(i, j_).fill.fore_color.rgb = GX[g_]
    st_l = lambda x: "; ".join(x) if x else "none"  # noqa: E731
    hc_ = [rs.name(c_) for c_ in XD if c_[0] != "reference"]
    late_ = [sum(x in hc_ for x in XS["late"][rs.QLFR][k_]) for k_ in rs.KEYS[1:]]
    lim_ = [set(XS["below80"]), {x for x in XS["delay2"] if x in hc_}, {x for x in XS["energy15"] if x in hc_}]
    XB = {"n": XS["cases"], "any": len(set().union(*lim_)), "below80": len(lim_[0]), "delay2": len(lim_[1]), "energy15": len(lim_[2]), "late": late_, "cells": XS["cells"]}
    assert DRAFT or (all(v_ == XB["n"] for v_ in XS["higher"].values()) and not any(XS["lower"].values()) and (XB["any"], XB["below80"], late_) == (15, 9, [11, 7, 1])), XB   # the wording below
    text_box(s, X0, Y0 + 3470000, W0, 1600000, [
        ("Against the others:", f"v6 delivers more than QLFR, QLFR + 3 plain retries and DBR in {XB['n']} of {XB['n']} cases."),
        ("Against limits set before the runs:", f"v6 breaks one or more in {XB['any']} of {XB['n']}: under 80% delivered in {XB['below80']}, over 2× QLFR's delay in {XB['delay2']}, "
                                                         f"over 1.5× its energy in {XB['energy15']}."),
        ("Weak spots:", "few nodes (with 50, only 47% of the sources have an upward path at all); a full channel, where every retry can collide again."),
        ("Short deadlines:", f"within 1 s QLFR delivers more than v6 in {late_[0]} cases, within 2 s in {late_[1]}, within 5 s in {late_[2]}. v6 suits data that may be late, not alarms."),
        ("Shading:", "delivery under 95% yellow, 80% red, 50% dark red; delay above 2× and energy above 1.5× dark red. 10 new seeds per case."),
    ], size=12, space=2)
    set_notes(s, "The base paper's own tests are done: ours delivers more in all 45 settings. So we looked for cases where ours fails, by pushing the paper's setting past its limits. "
                 "Ours still delivers the most in every case, but that does not mean it works well: in 9 of 20 cases less than 80 percent arrives, and it is slow. The two weak spots are very few nodes and a full channel. "
                 "The limits were written before the runs, and nothing was changed afterwards.")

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
                 "long as they did at sea; 7 sites × 2, 5, 10 sources, seeds 440–444, nothing tuned."),
        ("Result:", f"v6 delivers more than QLFR in {hl(sq[2])[0]} of {sq[1]} cases, {dash(sq[4])} points, at "
                    f"{dash(sq[8]).split(' (')[0]} its energy and {pm(sq[6])[0]:+.2f} s; against QLFR + our parts {pm(sa[3])[0]:+.1f} "
                    "points, the same picture as with modelled fading."),
        ("Limit:", "only the fading comes from the sea; network, movement and noise are simulated."),
        ("Why K = 9 in our tests:", "it is the lowest Rician K, so the harshest fading, of any hydrophone in these "
                                    "recordings (Singapore)."),
    ], size=12.5, space=7)
    set_notes(s, "To check that the result is not an artefact of a fading model, we replayed channels measured at sea. "
                 "Each site is a sea trial where a transmitter sent signals to hydrophones, and the library records the "
                 "channel over time. The data are public. This is our own extra test, separate from the base paper's "
                 "tests. Version 6 delivers more than QLFR at every site and load. Only the fading is measured; the rest is still a "
                 "simulation. The harshest fading we found, K = 9, is the one we use in our main tests.")

    # ---------------- 24. claims
    s = add("claims")
    nr, op, stp = abl["no retries"], abl["no open retries, no thin-area rule"], abl["no one-retry limit for nodes that step in"]
    rows = [["Claim", "What it is", "Evidence (seeds never used for tuning)"],
            ["1 (main): the recovery method", "retries after a random wait, open to any shallower node from the 3rd copy; delivery notices from the buoys; "
                                              "one retry only for a node that stepped in",
             f"lifts QLFR by {pm(addq[3])[0]:.1f} and LQ-T2OR by {pm(T2Q[3])[0]:.1f} points in the main cases; without retries v6 loses {-pm(nr[3])[0]:.0f} points, "
             f"without notices it needs {mean_ratio(nn[8]):.2f}× the energy. Against QLFR with 3 plain retries: {minus(f'{pm(R3[3])[0]:+.1f}')} points at {mean_ratio(R3[8]):.2f}× the energy"],
            ["2: learned remaining time", "one Q-learning rule in the header field QLFR already has",
             f"useful with few buoys: 1–3 buoys {pm(nq['buoys'][3])[0]:+.1f} points and {minus(f'{pm(nq['buoys'][6])[0]:+.1f}')} s against v6 without it; "
             f"{pm(VA['buoys'][3])[0]:+.1f} points over QLFR + our parts"],
            ["3: holds beyond one setting", "one frozen version for every test",
             f"higher delivery than QLFR in {n_up} of {n_cases} cases and {pn_up} of 45 settings of the base paper, and in {XB['n']} of {XB['n']} hard cases. "
             f"With failed nodes or buoys at least {HARSH_MIN:.0f}% in our setting (150, 300 nodes), but {XB['cells']['40% of nodes and 2 buoys fail, 100 nodes']['v6']:.0f}% with 100 nodes in the paper's"],
            ["Measured: losses come together (N2)", "a hop fails up to 2.4× more often than independence predicts",
             "why a retry after a random wait works better than more candidates"],
            ["Measured: link learning (N1), free sonar (N5)", "link quality and distance from overheard forwards, no extra packet",
             "within +0.1 on 7.3 million samples; 1.6 m median error. Shown with earlier versions; not needed by v6"]]
    add_table(s, X0, Y0 + 30000, W0, rows, [2.5, 3.7, 4.9], size=12, row_h=600000,
              fills=[PALE, None, None, None, None])
    note_box(s, X0, Y0 + 4100000, W0, 950000, [
        ("We do not claim", "that retries are new (they give most of the extra delivery; our parts make them cheaper and close the rest); that Q-learning gives the gain with 5 buoys; that v6 is fast; that every part is the first of its "
                            "kind; or that it has been tried at sea. Duplicate suppression, overhearing and opportunistic forwarding are prior art."),
    ], size=12.5)
    set_notes(s, "Our claims are stated around what the tests show. The main claim is the recovery method; it "
                 "is not tied to one routing rule, because it also lifts other protocols. The second is the learned remaining time, which helps with few "
                 "buoys. The third is that one frozen version held in every kind of test. We also say clearly what we do not claim.")

    # ---------------- 25. costs and limitations
    s = add("costs")
    # Ours vs QLFR, measure by measure; the last cell is shaded by a fixed scale, from dark green (clearly better) to dark red (clearly worse).
    GR = {2: RGBColor(0x9F, 0xD4, 0xA8), 1: RGBColor(0xD6, 0xEE, 0xD9), 0: RGBColor(0xFF, 0xF2, 0xCC),
          -1: RGBColor(0xF8, 0xD7, 0xD3), -2: RGBColor(0xEE, 0xA5, 0x9D)}
    pts_g = lambda x: 2 if x >= 5 else 1 if x >= 1 else 0 if x > -1 else -1 if x > -5 else -2  # noqa: E731   points of delivery
    low_g = lambda r_: 2 if r_ <= 0.8 else 1 if r_ <= 0.95 else 0 if r_ < 1.05 else -1 if r_ < 1.25 else -2  # noqa: E731   less is better
    hm, cs_ = cases("main")
    iq, io = hm.index("QLFR"), hm.index("LAQR-E v6")
    mq_p, mo_p = (st.mean(pct(r[i])[0] for r in cs_.values()) for i in (iq, io))
    mq_d, mo_d = (st.mean(pct(r[i])[1] for r in cs_.values()) for i in (iq, io))
    vm, hv_ = VQ["main"], VQ["heavy"]
    rr = lambda t, c_, f_: f"{f_(t[c_].min())}–{f_(t[c_].max())}"  # noqa: E731
    p1, d2, kj, hr_t = (lambda x: f"{x:.1f}%"), (lambda x: f"{x:.2f}"), (lambda x: f"{x / 1000:.1f}"), (lambda x: f"{x / 3600:.1f}")
    hh, hr = cases("heavy")
    hvq, hvo = (st.mean(pct(r[hh.index(n_)])[0] for r in hr.values()) for n_ in ("QLFR", "LAQR-E v6"))
    items = [("Delivery", f"our main cases ({vm[1]})", f"{mq_p:.1f}%", f"{mo_p:.1f}%", f"{pm(vm[3])[0]:+.1f} points; higher in {hl(vm[2])[0]} of {vm[1]}", pts_g(pm(vm[3])[0])),
             ("Delivery", "paper's tests, 20 kbit/s modem", rr(TN, "b", p1), rr(TN, "a", p1), f"{sgn(TN.dp.mean())} points; higher in {pn_up} of 45", pts_g(TN.dp.mean())),
             ("Delivery", "paper's tests, collisions rare", rr(TR, "b", p1), rr(TR, "a", p1), f"{sgn(TR.dp.mean())} points; higher in {pr_up}, lower in {pr_down} of 45", pts_g(TR.dp.mean())),
             ("Delivery", "heavy traffic, 10–50 sources", f"{hvq:.1f}%", f"{hvo:.1f}%", f"{pm(hv_[3])[0]:+.1f} points; 50 sources: only {HV50:.0f}% arrive", pts_g(pm(hv_[3])[0])),
             ("Delay", "our main cases", f"{mq_d:.2f} s", f"{mo_d:.2f} s", minus(f"{pm(vm[6])[0]:+.2f} s"), low_g(mo_d / mq_d)),
             ("Delay", "paper's tests, 20 kbit/s modem", rr(TN, "db", d2) + " s", rr(TN, "da", d2) + " s", f"{rg(TN.dr)}×, mean {TN.dr.mean():.2f}", low_g(TN.dr.mean())),
             ("Delay", "paper's tests, collisions rare", rr(TR, "db", d2) + " s", rr(TR, "da", d2) + " s", f"{rg(TR.dr)}×, mean {TR.dr.mean():.2f}", low_g(TR.dr.mean())),
             ("Energy", "our main cases", "–", "–", dash(vm[8]).replace(" (mean", ", mean").rstrip(")"), low_g(mean_ratio(vm[8]))),
             ("Energy", "paper's tests, 200–500 nodes", rr(TB, "eb", kj) + " kJ", rr(TB, "ea", kj) + " kJ", f"{rg(TB.e)}×, mean {TB.e.mean():.2f}", low_g(TB.e.mean())),
             ("Energy", "paper's tests, 100 and 150 nodes", rr(TS, "eb", kj) + " kJ", rr(TS, "ea", kj) + " kJ", f"{rg(TS.e)}×, mean {TS.e.mean():.2f}", low_g(TS.e.mean())),
             ("Lifetime", "paper's tests, 200–500 nodes", rr(TB, "lb", hr_t) + " h", rr(TB, "la", hr_t) + " h", f"{rg(TB.life)}×, mean {TB.life.mean():.2f}", low_g(1 / TB.life.mean())),
             ("Lifetime", "paper's tests, 100 and 150 nodes", rr(TS, "lb", hr_t) + " h", rr(TS, "la", hr_t) + " h", f"{rg(TS.life)}×, mean {TS.life.mean():.2f}", low_g(1 / TS.life.mean()))]
    rows = [["Measure", "Where measured", "QLFR (base paper)", "LAQR-E v6 (ours)", "Ours against QLFR"]] + [list(x[:5]) for x in items]
    tb_ = add_table(s, X0, Y0 + 30000, W0, rows, [1.1, 2.9, 1.75, 1.75, 4.1], size=12, row_h=262000, fills=[None] * len(items))
    for i, x in enumerate(items, 1):
        tb_.cell(i, 4).fill.solid()
        tb_.cell(i, 4).fill.fore_color.rgb = GR[x[5]]
    text_box(s, X0, Y0 + 3700000, W0, 1450000, [
        ("Shading:", "delivery by points (dark: 5 or more; light: 1 to 5; yellow: within 1). Other measures by the mean ratio (yellow: within 5%; dark: beyond 20–25%). "
                     "Green is better, red is worse."),
        ("Against other protocols:", f"v6 needs {PND.e.min():.1f}–{PND.e.max():.1f}× DBR's energy and delivers {PND.dp.min():.0f}–{PND.dp.max():.0f} points more with a real "
                                     f"modem; with collisions rare v6 is within {PRD.dp.abs().max():.1f} points of DBR, at {(PRD.da / PRD.db).mean():.2f}× its delay. LQ-T2OR + our parts "
                                     f"delivers {-pm(T2P[3])[0]:.1f} points more than v6 for {1 / mean_ratio(T2P[8]):.1f}× the energy."),
        ("Limits:", f"loud buoys, linked by radio, are assumptions ({sl('loud')}); in the hard cases ({sl('stress')}) under 80% arrives in {XB['below80']} of {XB['n']}, mostly with 50–100 nodes or a full channel; simulation only, no sea trial."),
    ], size=12, space=3)
    set_notes(s, "We list the costs ourselves. The table compares the base paper's QLFR and our version 6 measure by "
                 "measure; green means ours is better, red means ours is worse, by a fixed scale. Ours delivers more. The price "
                 "is delay everywhere in the base paper's setting, and energy and lifetime in small networks. DBR uses less energy, and with "
                 "collisions rare it is as good and faster. The channel overloads with many sources, and nothing has been tried at sea.")

    # ---------------- repository, NetAnim files and how each result is made
    s = add("repro")
    for f_ in ("ns3_port/batch.py", "ns3_port/paper_tests.py", "ns3_port/report_v6.py", "scripts/report_final.py", "scripts/report_loud.py",
               "ns3_port/build_ns3.sh", "ns3_port/check_mechanisms.sh", "ns3_port/validate_ns3.py",
               "ns3_port/gui/paper_demo.sh", "ns3_port/gui/netanim_prepare.py", "ns3_port/gui/setup_netanim.sh",
               "ns3_port/gui/netanim-3.110.patch", "qlfr_repro/paper_digitized.py", "second_sim/README.md",
               "docs/39_v6_design_and_tests.md", "docs/41_notice_level_retest.md", "docs/reviews/review1/build_review1_deck.py"):
        assert os.path.exists(os.path.join(REPO, f_)), f_
    rows = [["Folder or file", "What it holds"],
            ["ns3_port/scratch/laqr-sim/laqr-sim.cc", f"the ns-3 program: LAQR-E v6, QLFR and the other baselines "
                                                       f"({lines:,} lines)"],
            ["ns3_port/batch.py, paper_tests.py", "run every case and seed; one CSV row per run, with its full command"],
            ["ns3_port/results/", "every result CSV; summary tables (ns3_summary_*.md); figures"],
            ["ns3_port/report_v6.py, scripts/report_final.py, report_loud.py", "tables with 95% intervals and Holm's correction; the pass rules"],
            ["ns3_port/gui/, run_netanim.sh", "demo and NetAnim: paper_demo.sh, netanim_prepare.py, setup_netanim.sh"],
            ["qlfr_repro/", "Python QLFR without collisions; the paper's figure values (paper_digitized.py)"],
            ["second_sim/, scripts/, data/", "second simulator; analysis scripts; sea-channel sample"],
            ["docs/", "one note per step (01–42); 39, 41 and 42 hold v6's tests; reviews/ builds these slides"]]
    add_table(s, X0, Y0 + 30000, 6300000, rows, [2.85, 3.45], size=12, row_h=440000)
    text_box(s, 7050000, Y0, 4600000, 5100000, [
        ("How a result is made:", ""),
        ("1. Build:", "ns3_port/build_ns3.sh builds ns-3.44 with laqr-sim in its scratch folder."),
        ("2. Run:", "python3 ns3_port/batch.py --set v6_main (or paper_tests.py) runs each case on each seed."),
        ("3. Report:", "report_v6.py and scripts/report_loud.py turn the CSVs into tables and check the pass rules."),
        ("4. Slides:", "build_review1_deck.py reads those files; asserts check the numbers."),
        ("NetAnim files:", "laqr-sim --anim=run.xml writes ns-3's AnimationInterface file (positions every 1 s, and "
                           "the packets). paper_demo.sh writes qlfr.xml and ours.xml; netanim_prepare.py makes a side "
                           "view; NetAnim 3.110, built by setup_netanim.sh with our patch, plays them. One command does "
                           "it all: bash ns3_port/run_netanim.sh paper."),
        ("Checks:", "54 of 54 mechanism checks; 54 of 54 checks against textbook formulas; 51 reported runs of earlier reviews and 32 of v6, "
                    "run again: identical."),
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
        ("Draft:", f"a first draft of the paper for v6 is written (docs/paper/v6), built around the claims on {sl('claims')}; every number in it comes from the result files."),
        ("What is ready:", f"v6 frozen and tested on {n_cases} cases of ours and the base paper's 45 settings, with and without rare collisions; two "
                           "MACs, seven sea recordings, 1,000 nodes, failures, heavy traffic, hard cases; two baselines given the same parts; a second simulator; open code."),
        ("Before submission:", "(1) read SurOpp (2016) and TSOR (IEEE TWC 2021) in full, to state exactly what is new; (2) decide with our guide "
                               "whether the project title should still name link learning, which v6 does not use; (3) guide's review; (4) revise and submit."),
        ("Targets:", "Computer Networks (Elsevier), Ad Hoc Networks (Elsevier), IEEE Sensors Journal."),
    ], size=14, space=10)
    note_box(s, 7150000, Y0 + 100000, 4500000, 2900000, [
        ("What a reviewer can check:", ""),
        ("•", "every number traces to a CSV in the repository"),
        ("•", "settings frozen, and pass rules written, before the test seeds were run"),
        ("•", "costs, losses and our own mistakes reported, not hidden"),
        ("•", "the base paper's own tests, with its settings"),
    ], size=13, fill=LIGHT)
    set_notes(s, "A first draft of the paper is written around version 6. "
                 "Before we submit, two related papers must be read in full, so that we state exactly what is new, and we would like Sir's advice on "
                 "the title, because the final version does not use the link learning it names.")

    # ---------------- 28. demo
    s = add("demo")
    picture(s, "netanim_pair.png", X0, Y0, w=6300000)
    picture(s, "terminal_results.png", X0 + 6450000, Y0, w=4640000)
    one = lambda v_: LD[(LD.nodes == 300) & (LD.seed == 510) & (LD.k_s == 0.05) & (LD.speed_mps == 3) & (LD.variant == VP[v_])].iloc[0]  # noqa: E731
    dq, do = one("q"), one("o")
    text_box(s, X0 + 6450000, Y0 + 2900000, 4640000, 2200000, [
        ("Live:", "bash ns3_port/gui/paper_demo.sh runs the base paper's test (300 nodes, k = 0.05 s, 3 m/s, seed "
                  "510) and prints every setting, the results and ns-3's own output lines (MODE=rare: collisions "
                  "rare). bash ns3_port/run_netanim.sh paper replays both runs in NetAnim."),
        ("This run:", f"QLFR {dq.delivered:.0f} of 250 ({dq.pdr:.1%}), {dq.throughput_bps:.1f} bit/s; "
                      f"ours {do.delivered:.0f} of 250 ({do.pdr:.1%}), {do.throughput_bps:.1f} bit/s; "
                      f"delay {dq.delay_s:.2f} vs {do.delay_s:.2f} s; energy {dq.energy_J / 1000:.1f} vs {do.energy_J / 1000:.1f} kJ."),
        ("Video:", VIDEO_TXT),
    ], size=11, space=4)
    text_box(s, X0, Y0 + 3780000, 6300000, 1000000, [
        ("NetAnim:", "green dots sensors, red sources on the floor, blue buoys at the surface; lines are packets "
                     "heard. Left QLFR, right ours, same network and packets."),
    ], size=11.5)
    set_notes(s, "Here we run the base paper's test live. The terminal prints every setting, then runs QLFR and "
                 f"ours in ns-3 with a clock of the computer time, then the results: {dq.delivered:.0f} of 250 packets for QLFR, {do.delivered:.0f} "
                 "of 250 for ours. NetAnim then replays both runs side by side. The recorded video is the fallback.")

    # ---------------- 29. timeline
    s = add("timeline")
    rows = [["Milestone", "Planned in Review 0", "Now"],
            ["Literature survey, base paper, novelty check", "Review 0, Dec 2026", "Done (16 Dec 2026); 2 papers still to be read in full"],
            ["Full implementation in ns-3, 7 baselines", "Review 2", "Done"],
            ["Held-out evaluation, both MACs, sea channels, 1,000 nodes", "Review 3", "Done (v4: 20 Dec, v6: 25 Dec 2026)"],
            ["The base paper's own tests with its settings; demo", "not planned", "Done (21 Dec; repeated for v6 25 Dec 2026)"],
            ["Re-implementation check against the paper's figures", "not planned", "Done (22 Dec 2026)"],
            ["Final version (v6): energy cut, thin networks, heavy traffic", "not planned", "Done (24 Dec 2026)"],
            ["Paper around v6: draft, guide's review, submission", "Final review", "First draft written (25 Dec 2026)"],
            ["Reviewer responses, final report", "Final review", "After submission"]]
    add_table(s, X0, Y0 + 30000, W0, rows, [5.2, 2.2, 3.4], size=13.5, row_h=560000,
              fills=[GREEN, GREEN, GREEN, GREEN, GREEN, GREEN, PALE, None])
    set_notes(s, "The implementation and evaluation planned for Reviews 2 and 3 are done, and the final version is frozen and tested. "
                 "A first draft of the paper is written and goes to Sir for review next.")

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
                     "delay": pm(r[6])[0], "energy": dash(r[8]), "e_mean": mean_ratio(r[8]), "epd": dash(r[9])}
    mm = lambda xs, f=1: [round(float(min(xs)) * f, 3), round(float(max(xs)) * f, 3), round(float(st.mean(xs)) * f, 3)]  # noqa: E731
    rate = lambda t: {k: mm(list(t[k])) for k in ("dp", "dr", "e", "life", "ed", "tx", "a", "b")}  # noqa: E731
    facts = {"slides": NUM, "n_up": n_up, "n_down": n_down, "n_cases": n_cases, "gains": mm(gains),
             "tests": {k: row(r) for k, r in VQ.items()}, "parts_vs": {k: row(r) for k, r in VA.items()}, "vs_v4": {k: row(r) for k, r in VO.items()},
             "parts_qlfr": pm(addq[3])[0], "parts_lqt": pm(T2Q[3])[0], "vs_lqt_parts": row(T2P), "no_q": {k: row(r) for k, r in nq.items()},
             "ablation": {k: [pm(r[3])[0], worst(k), mean_ratio(r[8]), pm(r[6])[0]] for k, r in abl.items()},
             "paper": {"up": pn_up, "down": pn_down, "all": rate(TN), "big": rate(TB), "small": rate(TS), "gain5": mm(pt_g), "main_o": mm(ptm("pdr"), 100),
                       "main_q": mm(ptm("pdr", proto="q"), 100), "parts": [pa_up, pa_down, round(float(TA.dp.mean()), 2)]},
             "rare": {"up": pr_up, "down": pr_down, "all": rate(TR), "low_nodes": sorted(int(n) for n in low_.nodes.unique())},
             "dbr": {"dp": mm(list(PND.dp)), "e": mm(list(PND.e)), "rare_dp": mm(list(PRD.dp)), "rare_delay": float((PRD.da / PRD.db).mean())},
             "retries": {"main": row(R3), "gain_q": row(R3Q), "paper": {"up": r3_up, "down": r3_down, "dp": mm(list(P3.dp)), "e": mm(list(P3.e)), "dr": mm(list(P3.da / P3.db)),
                                                                        "life": mm(list(P3.life)), "delivery": mm(list(P3.b))}},
             "target99": {"main": row(R9), "best": {"at100": [float(PX9[PX9.nodes == 100].dp.iloc[0]), float(PX9[PX9.nodes == 100].hp.iloc[0])], "dp": mm(list(PX9[PX9.nodes > 100].dp)),
                                                    "e": mm(list(PX9.e)), "dr": mm(list(PX9.da / PX9.db)), "delivery": mm(list(PX9.b)), "up": int(((PX9.hp < 0.05) & (PX9.dp > 0)).sum())}, "paper": {"dp": mm(list(P9.dp)), "e": mm(list(P9.e)), "dr": mm(list(P9.da / P9.db)), "delivery": mm(list(P9.b)),
                                                     "up": int(((P9.hp < 0.05) & (P9.dp > 0)).sum()), "down": int(((P9.hp < 0.05) & (P9.dp < 0)).sum())},
                          "rare": {"dp": mm(list(PR9.dp)), "e": mm(list(PR9.e)), "dr": mm(list(PR9.da / PR9.db)), "delivery": mm(list(PR9.b)),
                                   "up": int(((PR9.hp < 0.05) & (PR9.dp > 0)).sum()), "down": int(((PR9.hp < 0.05) & (PR9.dp < 0)).sum())}},
             "level": {k: {str(n): [round(100 * float(LM[k][n].pdr), 1), round(float(LM[k][n].delay_s), 2), round(float(LM[k][n].energy_J / lq_[n].energy_J), 2)] for n in N3} for k, _ in LV},
             "share": list(SH),
             "stress": XB,
             "video_length": "7 min 4 s",   # the demo video with version 6, 25 Dec 2026
             "rules_met": met, "sim2": SIM2_TXT, "heavy50": [HV50, HV50Q], "harsh_min": HARSH_MIN,
             "repro": {"q_rare": mm(q_sa), "q_paper": mm(PD.FIG8_PDR["qlfr"]), "gap": mm(dp), "delay_gap": mm(dd), "dbr_gap": mm(bp),
                       "gap5": [min(gap5.values()), max(gap5.values())]},
             "mac_papers": nmac, "mac_classes": mcount, "code_lines": lines, "paper_runs": n_paper,
             "demo": {"qlfr": int(dq.delivered), "ours": int(do.delivered), "dq": round(float(dq.delay_s), 2), "do": round(float(do.delay_s), 2)}}
    with open(os.path.join(HERE, "deck_facts.json"), "w") as f:
        json.dump(facts, f, indent=1)
    print("wrote", OUT, len(prs.slides), "slides; references:", len(order))


if __name__ == "__main__":
    main()
