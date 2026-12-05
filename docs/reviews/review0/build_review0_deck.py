"""Build the Zeroth Review deck from the VIT SENSE template.

Input:  review0_template_structured.pptx  (the official template, with the format-instruction
        slide removed and extra content slides duplicated; same layout and styling)
        ../../literature_survey/paper_notes/*.json  (survey records, novelty and gaps)
Output: Review0_LAQR-E.pptx

Section order (as the template requires): guide-signed first slide, Introduction,
Problem Statement, Objectives, Proposed Methodology, Expected Outcomes,
Tools/Technologies, Project Timeline, References.

Run:  python docs/reviews/review0/build_review0_deck.py   (needs python-pptx)
"""
import copy
import glob
import json
import os
import re

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from pptx.util import Emu, Pt

HERE = os.path.dirname(os.path.abspath(__file__))
NOTES = os.path.abspath(os.path.join(HERE, "..", "..", "literature_survey", "paper_notes"))
SRC = os.path.join(HERE, "review0_template_structured.pptx")
OUT = os.path.join(HERE, "Review0_LAQR-E.pptx")

NAVY = RGBColor(0x1D, 0x2F, 0x82)
LIGHT = RGBColor(0xE8, 0xEC, 0xF7)
ALT = RGBColor(0xF5, 0xF7, 0xFC)
GREEN = RGBColor(0xC6, 0xEF, 0xCE)
RED = RGBColor(0xF8, 0xCB, 0xAD)
GREY = RGBColor(0x59, 0x59, 0x59)
BLACK = RGBColor(0, 0, 0)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

TITLE = ("Learning How Many Forwarders Each Hop Needs: Collision-Aware Candidate Sets "
         "for Q-Learning Anypath Routing in Underwater Acoustic Sensor Networks")

# Reference order = order of first citation in the slides. (survey id, short name) or a fixed string.
REFS = [
    (4, "QLFR"), (1, "LQ-T2OR"), (31, "DBR"), (27, "HydroCast"), (7, "QELAR"), (9, "CARMA"),
    (15, "BGOR"), (6, "RLOR"), (12, "IR2P"), (10, "CAMP"), (19, "PCQR"), (5, "QLAR"),
    (2, "LQARP"), (30, "VAPR"), (8, "AI routing survey"), (23, "Aqua-Sim FG"),
    "G. F. Riley and T. R. Henderson, “The ns-3 network simulator,” in Modeling and Tools for "
    "Network Simulation, Springer, 2010, pp. 15–34, doi: 10.1007/978-3-642-12331-3_2.",
    "Z. Li, M. Chitre, D. A. Cuji, J. Preisig, A. C. Singer, M. Stojanovic, and P. van Walree, "
    "“Underwater acoustic channel library,” arXiv:2609.03207, 2026; data: doi: 10.5281/zenodo.21287414.",
]
CITE = {name: i + 1 for i, r in enumerate(REFS) if isinstance(r, tuple) for name in [r[1]]}
CITE["ns-3"] = 17
CITE["UWA"] = 18


def c(*names):
    return "[" + ", ".join(str(CITE[n]) for n in names) + "]"


# ---------------------------------------------------------------- text helpers
def shape(slide, name):
    for sh in slide.shapes:
        if sh.name == name:
            return sh
    raise KeyError(name)


def set_text(sh, text, size=None, bold=None, color=None):
    tf = sh.text_frame
    p0 = tf.paragraphs[0]
    for p in tf.paragraphs[1:]:
        p._p.getparent().remove(p._p)
    runs = p0.runs
    for r in runs[1:]:
        r._r.getparent().remove(r._r)
    r = runs[0] if runs else p0.add_run()
    r.text = text
    if size:
        r.font.size = Pt(size)
    if bold is not None:
        r.font.bold = bold
    if color is not None:
        r.font.color.rgb = color


def set_bullets(sh, items, size=15, space=6):
    """items: str | (label, text) | ('-', text) for a sub-bullet."""
    tf = sh.text_frame
    tf.word_wrap = True
    proto = copy.deepcopy(tf.paragraphs[0]._p)
    body = tf._txBody
    for p in list(body.findall(qn("a:p"))):
        body.remove(p)
    for it in items:
        p = copy.deepcopy(proto)
        for r in p.findall(qn("a:r")):
            p.remove(r)
        body.append(p)
        para = tf.paragraphs[-1]
        sub = isinstance(it, tuple) and it[0] == "-"
        ppr = para._p.get_or_add_pPr()
        if sub:
            ppr.set("marL", "457200")
            ppr.set("indent", "-177800")
            bu = ppr.find(qn("a:buChar"))
            if bu is not None:
                bu.set("char", "–")
        spc = ppr.find(qn("a:spcAft"))
        if spc is not None:
            spc.find(qn("a:spcPts")).set("val", str(space * 100))
        if isinstance(it, tuple) and not sub:
            label, text = it
            r = para.add_run()
            r.text = label + " "
            r.font.bold = True
            r.font.color.rgb = NAVY
            r.font.size = Pt(size)
            r.font.name = "Calibri"
            r2 = para.add_run()
            r2.text = text
            r2.font.size = Pt(size)
            r2.font.name = "Calibri"
            r2.font.color.rgb = BLACK
        else:
            r = para.add_run()
            r.text = it[1] if sub else it
            r.font.size = Pt(size - 1 if sub else size)
            r.font.name = "Calibri"
            r.font.color.rgb = GREY if sub else BLACK
        # keep end-paragraph properties consistent
        end = para._p.find(qn("a:endParaRPr"))
        if end is not None:
            para._p.remove(end)
            para._p.append(end)


def add_table(slide, x, y, w, rows, col_w, size=11, head_size=None, row_h=None, fills=None):
    nrows, ncols = len(rows), len(rows[0])
    h = row_h * nrows if row_h else Emu(300000 * nrows)
    gt = slide.shapes.add_table(nrows, ncols, Emu(x), Emu(y), Emu(w), Emu(h))
    t = gt.table
    tot = sum(col_w)
    for j, cw in enumerate(col_w):
        t.columns[j].width = Emu(int(w * cw / tot))
    for i, row in enumerate(rows):
        if row_h:
            t.rows[i].height = Emu(row_h)
        for j, val in enumerate(row):
            cell = t.cell(i, j)
            cell.margin_left = cell.margin_right = Emu(60000)
            cell.margin_top = cell.margin_bottom = Emu(30000)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            tf = cell.text_frame
            tf.word_wrap = True
            tf.text = ""
            lines = val if isinstance(val, list) else [val]
            for k, line in enumerate(lines):
                p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
                bold = False
                if isinstance(line, tuple):
                    line, bold = line
                r = p.add_run()
                r.text = str(line)
                r.font.name = "Calibri"
                r.font.size = Pt(head_size or size) if i == 0 else Pt(size)
                r.font.bold = (i == 0) or bold
                r.font.color.rgb = WHITE if i == 0 else BLACK
            cell.fill.solid()
            if i == 0:
                cell.fill.fore_color.rgb = NAVY
            elif fills and fills[i - 1] is not None:
                cell.fill.fore_color.rgb = fills[i - 1]
            else:
                cell.fill.fore_color.rgb = ALT if i % 2 == 0 else WHITE
    return t


def box(slide, x, y, w, h, text, fill=LIGHT, line=NAVY, size=12, bold=False, color=BLACK,
        shape_type=MSO_SHAPE.ROUNDED_RECTANGLE):
    s = slide.shapes.add_shape(shape_type, Emu(x), Emu(y), Emu(w), Emu(h))
    s.fill.solid()
    s.fill.fore_color.rgb = fill
    s.line.color.rgb = line
    s.line.width = Pt(1)
    s.shadow.inherit = False
    tf = s.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Emu(70000)
    tf.margin_top = tf.margin_bottom = Emu(30000)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    lines = text.split("\n")
    for k, line in enumerate(lines):
        p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = line
        r.font.size = Pt(size if k == 0 else size - 2)
        r.font.bold = bold if k == 0 else False
        r.font.name = "Calibri"
        r.font.color.rgb = color if k == 0 else (GREY if fill != NAVY else WHITE)
    return s


def arrow(slide, x1, y1, x2, y2, color=NAVY):
    con = slide.shapes.add_connector(1, Emu(x1), Emu(y1), Emu(x2), Emu(y2))
    con.line.color.rgb = color
    con.line.width = Pt(1.5)
    ln = con.line._get_or_add_ln()
    tail = ln.makeelement(qn("a:tailEnd"), {"type": "triangle", "w": "med", "len": "med"})
    ln.append(tail)
    return con


def note(sh, text, size=11):
    set_text(sh, text, size=size)


# ---------------------------------------------------------------- data
def load():
    recs = {}
    for f in glob.glob(os.path.join(NOTES, "P[0-9][0-9].json")):
        j = json.load(open(f))
        recs[j["id"]] = j
    idx = {x["id"]: x for x in json.load(open(os.path.join(NOTES, "papers_index.json")))}
    ng = json.load(open(os.path.join(NOTES, "novelty_and_gaps.json")))
    return recs, idx, ng


def ieee(r):
    authors = [a.strip() for a in re.split(r",\s*(?:and\s+)?|\s+and\s+", r["authors"]) if a.strip()]
    if len(authors) > 6:
        a = authors[0] + " et al."
    elif len(authors) > 1:
        a = ", ".join(authors[:-1]) + ", and " + authors[-1]
    else:
        a = authors[0]
    venue = r["venue"]
    yr = str(r["year"])
    v = venue if yr in venue else f"{venue}, {yr}"
    doi = re.sub(r"^https?://(dx\.)?doi\.org/", "", r.get("doi") or "")
    return f"{a}, “{r['title']},” {v}, doi: {doi}."


# ---------------------------------------------------------------- slides
def main():
    recs, idx, ng = load()
    prs = Presentation(SRC)
    S = list(prs.slides)
    (s_title, s_intro, s_lit, s_prob, s_gaps, s_obj, s_meth, s_alg, s_nov,
     s_out, s_tools, s_time, s_ref1, s_ref2, s_end) = S
    for n, s in enumerate(S, 1):
        set_text(shape(s, "Text 0"), str(n))

    # 1. Title slide (to be signed by the guide and scanned)
    head, tail = TITLE.split(": ", 1)
    t3 = shape(s_title, "Text 3")
    set_text(t3, head + ":", size=20)
    r0 = t3.text_frame.paragraphs[0].runs[0]._r
    r1 = copy.deepcopy(r0)
    r1.find(qn("a:t")).text = tail
    br = r0.makeelement(qn("a:br"), {})
    br.append(copy.deepcopy(r0.find(qn("a:rPr"))))
    r0.addnext(br)
    br.addnext(r1)
    set_text(shape(s_title, "Text 5"), "Amritha S — 23BEC1368", size=14)
    t5 = shape(s_title, "Text 5")
    p = t5.text_frame.add_paragraph()
    r = p.add_run()
    r.text = "Yugeshwaran P — 23BEC1404"
    r.font.size = Pt(14)
    r.font.name = "Calibri"
    t5.top = Emu(2990000)
    t5.height = Emu(440000)
    for r in t5.text_frame.paragraphs[0].runs:
        r.font.size = Pt(13)
    t5.text_frame.paragraphs[1].runs[0].font.size = Pt(13)
    set_text(shape(s_title, "Text 8"), "Dr. Sivakumar S, SENSE")

    # 2. Introduction
    set_bullets(shape(s_intro, "Text 2"), [
        ("Background:", "Underwater acoustic sensor networks (UASNs) relay seabed sensor readings hop by hop to "
                        "surface sinks using sound, because radio does not travel underwater."),
        ("-", "Sound travels at ~1,500 m/s, links carry a few kbit/s, packets collide easily, "
              "nodes drift with currents and batteries are rarely replaced."),
        ("Motivation and relevance:", "every hop must decide which neighbours forward each packet; "
                                      "a lost or duplicated packet costs energy on several nodes."),
        ("-", "Applications: ocean and climate monitoring, offshore oil and gas pipelines, tsunami and "
              "seismic warning, harbour security."),
        ("Existing work in brief:", ""),
        ("-", f"Opportunistic (anypath) routing: candidates wait a holding time by rank; the best receiver "
              f"forwards first, the rest overhear and cancel (DBR {c('DBR')}, HydroCast {c('HydroCast')})."),
        ("-", f"Q-learning routing learns the ranking: QELAR {c('QELAR')}, CARMA {c('CARMA')}, "
              f"QLFR {c('QLFR')} (our base paper), RLOR {c('RLOR')}, LQ-T2OR {c('LQ-T2OR')}."),
        ("-", f"Candidate-set sizing to a reliability target: BGOR {c('BGOR')}, CARMA {c('CARMA')}."),
    ], size=15, space=5)

    # 3. Introduction: literature survey at a glance
    set_text(shape(s_lit, "Text 1"), "Introduction: Literature Survey at a Glance")
    from_xlsx = __import__("importlib").import_module
    import sys
    sys.path.insert(0, os.path.abspath(os.path.join(NOTES, "..")))
    CLUSTERS = from_xlsx("build_survey_xlsx").CLUSTERS
    PENDING = from_xlsx("build_survey_xlsx").PENDING_CLUSTER
    allr = dict(recs)
    for i, x in idx.items():
        if i not in allr:
            allr[i] = {"id": i, "cluster": PENDING.get(i), "group": "yellow", "method_name": "",
                       "similarity": x.get("relevance", 0), "year": x["year"]}
    rows = [["Cluster (what the method does)", "Papers", "Close", "Representative methods"]]
    for name, what, miss in CLUSTERS:
        m = [r for r in allr.values() if r.get("cluster") == name]
        m.sort(key=lambda r: -int(r["similarity"]))
        names = []
        for r in m:
            mn = (r.get("method_name") or "").split(" (")[0].split(" / ")[0]
            if not mn or mn == "Survey" or "unnamed" in mn or len(mn) > 18:
                continue
            names.append(mn)
        reps = ", ".join(names[:5]) or "Surveys and unnamed schemes"
        close = sum(1 for r in m if r.get("group") in ("base", "green"))
        rows.append([name, str(len(m)), str(close), reps])
    n_read = len(recs)
    close_all = sum(1 for r in allr.values() if r.get("group") in ("base", "green"))
    rows.append([("Total", True), (str(len(allr)), True), (str(close_all), True), ""])
    body = shape(s_lit, "Text 2")
    body.height = Emu(700000)
    set_bullets(body, [
        ("How:", f"{len(allr)} papers (2008–2026; IEEE IoTJ, TMC, JSAC, TCOMM, TGCN, Computer Networks, "
                 f"Ocean Eng., ACM CSUR …) via VIT library (myLOFT). {n_read} read in full and annotated "
                 f"(method, data source, results, gaps); every record re-checked against its PDF."),
    ], size=14)
    add_table(s_lit, 640080, 2050000, 10881360, rows, [34, 7, 7, 52], size=11, row_h=400000)

    # 4. Problem statement
    set_bullets(shape(s_prob, "Text 2"), [
        ("Problem definition:", "in Q-learning anypath routing, each hop must choose which neighbours, and "
                                "how many, to list as candidate forwarders. That needs each candidate's "
                                "reception probability under real MAC collisions, fading and mobility, "
                                "learned without extra control traffic."),
        ("Limitations of existing solutions / gap identified:", ""),
        ("-", "Link quality comes from channel formulas, offline tables or beacons: blind to collisions of "
              "data packets. In ns-3 a beacon-driven router loses 23–45 delivery points to QLFR."),
        ("-", f"QLFR {c('QLFR')} uses one global list length for every hop; sizing rules "
              f"{c('BGOR', 'CARMA')} assume candidates fail independently."),
        ("-", "Holding-time anypath floods: ~33 nodes forward each packet of a 5–6-hop path."),
        ("-", "Most papers evaluate without a MAC layer, on small static networks, and release no code "
              "(2 of 62 surveyed papers do)."),
        ("Scope of the proposed work:", "routing layer of a 3-D UASN, simulated in ns-3 (UAN module) with "
                                        "ALOHA / CW MAC, measured-channel fading and mobility, 100–500 "
                                        "nodes. Simulation only; no hardware."),
    ], size=15, space=5)

    # 5. Problem statement: gaps from the survey
    set_text(shape(s_gaps, "Text 1"), "Problem Statement: Gaps Found in the Survey")
    g = shape(s_gaps, "Text 2")
    g.height = Emu(380000)
    set_bullets(g, [("From 62 papers read in full:", "six recurring gaps; the first three are what this project targets.")], size=14)
    gl = [["#", "Gap in existing work", "Papers with the gap", "How our work fills it"]]
    for x in ng["gaps"]:
        names = []
        for pid in x["papers"]:
            r = recs.get(int(pid[1:]))
            names.append((r.get("method_name") if r and r.get("method_name") and len(r["method_name"]) < 14 else pid))
        gl.append([x["id"], x["gap"], ", ".join(names), x["ours"]])
    add_table(s_gaps, 640080, 1780000, 10881360, gl, [4, 36, 22, 38], size=10.5, row_h=640000,
              fills=[LIGHT, LIGHT, LIGHT, None, None, None])

    # 6. Objectives
    set_bullets(shape(s_obj, "Text 2"), [
        ("Main objective:", "design and validate a Q-learning anypath routing protocol (LAQR-E) that learns "
                            "collision-aware reception probabilities at zero overhead and uses them to size "
                            "each hop's forwarder list, outperforming the base paper QLFR in ns-3."),
        ("Specific objectives (clear and measurable):", ""),
        ("-", "O1. Re-implement QLFR from its paper; match its published delay within 0.03 s."),
        ("-", "O2. Build a rank-attributed implicit-ACK estimator: |bias| ≤ 0.1 against ns-3 per-packet "
              "ground truth, with no extra packet or header byte."),
        ("-", "O3. Delivery ratio ≥ 0.95 at 300–500 nodes with ALOHA MAC (QLFR: 0.83–0.86), "
              "never below QLFR in any tested scenario."),
        ("-", "O4. Measure candidate-loss correlation and model it (common-mode floor, Theorem 2); "
              "predict retry failure on held-out seeds."),
        ("-", "O5. Compare with ≥ 6 baselines (QLFR, QLFR+R, QLFR-SR, QLAR, LQ-T2OR, LQARP, DBR) on "
              "held-out seeds with paired 95% confidence intervals; release all code."),
    ], size=15, space=6)

    # 7. Proposed methodology + block diagram
    set_bullets(shape(s_meth, "Text 2"), [
        ("Proposed approach:", "keep QLFR's Q-learning ranking and holding-time forwarding; replace how "
                               "each hop's candidate list is built."),
        ("Modules / stages of work:", ""),
        ("-", "M1  QLFR re-implementation (Python + ns-3)"),
        ("-", "M2  Rank-attributed censored link estimator"),
        ("-", "M3  Per-hop list sizing to target ρ + one retry"),
        ("-", "M4  Duplicate control (audibility gating, progress memory)"),
        ("-", "M5  ns-3 evaluation vs 7 baselines"),
        ("Design / algorithm:", "Q-learning (α = 0.5, γ = 0.8); estimator with Theorem 1 (bias "
                                "never positive); Theorem 2 (common-mode loss floor)."),
    ], size=14, space=4)
    dg = shape(s_meth, "Diagram Area")
    x0, y0, W, H = dg.left, dg.top, dg.width, dg.height
    dg._element.getparent().remove(dg._element)
    bw, bh, gap = 3500000, 560000, 175000
    bx = x0 + 200000
    steps = [
        ("Packet to forward", "node holds a data packet", LIGHT),
        ("Q-learning ranks neighbours", "shallower neighbours by Q-value (QLFR)", LIGHT),
        ("Per-hop list sizing (M3)", "smallest list with 1 − ∏(1 − p̂ᵢ) ≥ ρ", GREEN),
        ("Broadcast; candidates hold by rank", "best receiver forwards first (M4 gates duplicates)", LIGHT),
        ("Overhear first forward (M2)", "rank i: received; better: lost; worse: censored", GREEN),
        ("Update p̂ per neighbour", "no forward heard → one retry", LIGHT),
    ]
    ys = []
    for k, (a, b, fill) in enumerate(steps):
        y = y0 + k * (bh + gap)
        ys.append(y)
        box(s_meth, bx, y, bw, bh, f"{a}\n{b}", fill=fill, size=12, bold=True, color=NAVY)
        if k:
            arrow(s_meth, bx + bw // 2, y - gap, bx + bw // 2, y)
    # feedback loop from the last box back to the sizing box
    fx = bx + bw + 450000
    yl = ys[5] + bh // 2
    yt = ys[2] + bh // 2
    for (a1, b1, a2, b2) in [(bx + bw, yl, fx, yl), (fx, yl, fx, yt)]:
        con = s_meth.shapes.add_connector(1, Emu(a1), Emu(b1), Emu(a2), Emu(b2))
        con.line.color.rgb = RGBColor(0x37, 0x86, 0x3C)
        con.line.width = Pt(1.5)
    a = arrow(s_meth, fx, yt, bx + bw, yt, color=RGBColor(0x37, 0x86, 0x3C))
    lbl = s_meth.shapes.add_textbox(Emu(fx - 330000), Emu((yl + yt) // 2 - 450000), Emu(1250000), Emu(900000))
    lbl.text_frame.word_wrap = True
    p = lbl.text_frame.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    r = p.add_run()
    r.text = "learned estimates feed the next list"
    r.font.size = Pt(10)
    r.font.italic = True
    r.font.color.rgb = RGBColor(0x37, 0x86, 0x3C)
    lbl.left = Emu(fx + 60000)
    lbl.width = Emu(W - (fx - x0) - 60000)

    # 8. Proposed methodology: the estimator and why the retry
    set_text(shape(s_alg, "Text 1"), "Proposed Methodology: Estimator and Analysis")
    body = shape(s_alg, "Text 2")
    body.width = Emu(5303520)
    set_bullets(body, [
        ("Rank-attributed implicit ACKs (M2):", "holding times order the forwards, so the first forwarder the "
                                                 "sender overhears tells it about several candidates at once."),
        ("-", "candidate that forwarded: received the packet"),
        ("-", "better-ranked candidates: did not receive (they would have gone first)"),
        ("-", "worse-ranked candidates: censored (outcome unknown)"),
        ("Theorem 1:", "the estimate is unbiased when forwards are overheard and never biased upwards "
                       "otherwise; beacon counters remove the overhearing factor."),
        ("Theorem 2 (common-mode floor):", "under load, interference shared by every candidate caps what extra "
                                           "candidates can add; a retry is a partly independent second draw."),
        ("Why it matters:", "estimates now include collisions, so the list size per hop is set on real "
                            "reception, not on a channel formula."),
    ], size=14, space=5)
    dg = shape(s_alg, "Diagram Area")
    x0, y0, W, H = dg.left, dg.top, dg.width, dg.height
    dg._element.getparent().remove(dg._element)
    # worked example: sender S, candidates ranked 1..4, candidate 3 forwards first
    box(s_alg, x0 + 1900000, y0 + 50000, 1500000, 480000, "Sender S\nlists 4 candidates", fill=NAVY,
        line=NAVY, size=12, bold=True, color=WHITE)
    labels = [("Rank 1", "no forward heard\n→ lost (0)", RED), ("Rank 2", "no forward heard\n→ lost (0)", RED),
              ("Rank 3", "forwards first\n→ received (1)", GREEN), ("Rank 4", "cancelled\n→ censored (–)", ALT)]
    cw, ch, cg = 1200000, 900000, 130000
    cx0 = x0 + (W - (4 * cw + 3 * cg)) // 2
    cy = y0 + 1150000
    for k, (a, b, fill) in enumerate(labels):
        x = cx0 + k * (cw + cg)
        box(s_alg, x, cy, cw, ch, f"{a}\n{b}", fill=fill, size=12, bold=True, color=NAVY)
        arrow(s_alg, x0 + 2650000, y0 + 530000, x + cw // 2, cy)
    t = s_alg.shapes.add_textbox(Emu(x0), Emu(cy + ch + 150000), Emu(W), Emu(1500000))
    t.text_frame.word_wrap = True
    for k, line in enumerate([
        "One overheard forward → three updates, zero extra bytes.",
        "Validated against 7.3 million per-packet ns-3 ground-truth samples: bias falls from "
        "−0.17…−0.22 (naive) to +0.02…+0.10.",
        "Parameters: ρ = 0.95 (energy) or 0.995 (reliability); holding step k = 0.15 s; Lₘₐₓ = 8.",
    ]):
        p = t.text_frame.paragraphs[0] if k == 0 else t.text_frame.add_paragraph()
        r = p.add_run()
        r.text = line
        r.font.size = Pt(12)
        r.font.bold = k == 0
        r.font.color.rgb = NAVY if k == 0 else BLACK
        p.space_after = Pt(4)

    # 9. Proposed methodology: what is new (novelty check against all papers)
    set_text(shape(s_nov, "Text 1"), "Proposed Methodology: What Is New After the Survey")
    nb = shape(s_nov, "Text 2")
    nb.height = Emu(380000)
    set_bullets(nb, [("Rule:", "claim only what no surveyed paper already does; everything else is cited as a component.")], size=14)
    rows = [["Contribution", "Closest prior work (* outside the 64-paper survey)", "Verdict"]]
    fills = []

    def short(name):
        # outside-survey entries carry long labels in the JSON; show "Name year*" on the slide
        if "outside survey" not in name:
            return name
        if name.startswith("kappa"):
            return "κ / β factors 2008–10*"
        if name.startswith("Link-correlation"):
            return "Link-correlation-aware OR 2012–14*"
        year = re.search(r"(19|20)\d\d", name).group(0)
        return f"{name.split(' (')[0]} {year}*"

    for x in ng["contributions"]:
        prior = "; ".join(short(p[0]) for p in x["prior"])
        rows.append([[(f"{x['id']}. {x['name']}", True), x["claim"][0]], prior, (x["verdict"], True)])
        fills.append(GREEN)
    for x in ng["dropped"]:
        pri = []
        for w in x["why"]:
            mm = re.match(r"(P\d+ [\w-]+(?: / P\d+ [\w-]+)?)", w)
            pri.append(mm.group(1) if mm else "Li et al. 2018; Naderi et al. 2026")
        rows.append([[(x["name"], True), x["kept_as"]], "; ".join(pri),
                     ("Not claimed as new", True)])
        fills.append(RED)
    rows.append([[("Learning link quality from overheard data traffic (in general)", True),
                  "Kept only in the rank-attributed form of N1"],
                 f"CARMA {c('CARMA')}; QELAR {c('QELAR')}; IR2P {c('IR2P')}; CAMP {c('CAMP')}",
                 ("Not claimed as new", True)])
    fills.append(RED)
    add_table(s_nov, 640080, 1780000, 10881360, rows, [42, 40, 18], size=11, row_h=800000, fills=fills)

    # 10. Expected outcomes
    body = shape(s_out, "Text 2")
    body.width = Emu(5600000)
    set_bullets(body, [
        ("Expected results / deliverables:", ""),
        ("-", "LAQR-E protocol in ns-3 (C++) with the estimator, per-hop sizing, retry and duplicate control"),
        ("-", "Reproducibility package: simulators, scripts, raw results, regression test"),
        ("-", "Journal paper (IEEE IoTJ / TMC class) and project report"),
        ("-", "Literature-survey dataset: 64 records, annotated PDFs, Excel"),
        ("Target performance:", "delivery ≥ 0.95 at 300–500 nodes; never worse than QLFR; energy "
                                "per delivered packet no worse than QLFR with retry; delay cost ≤ 2 s."),
        ("Applications and benefits:", "longer-lived, more reliable seabed monitoring networks without "
                                       "extra control traffic or hardware."),
    ], size=14, space=5)
    # ns3_port/results/ns3_eval_2026.csv (run_eval_2026.sh): mean of seeds 0-2, rounded half up
    res = [["Delivery ratio (ns-3, ALOHA)", "100", "300", "500 nodes"],
           [("LAQR-E (ours, current prototype)", True), ("0.76", True), ("0.95", True), ("0.95", True)],
           ["QLFR + 1 retry", "0.83", "0.90", "0.90"],
           [f"QLFR {c('QLFR')} (base paper)", "0.65", "0.83", "0.86"],
           [f"LQ-T2OR {c('LQ-T2OR')} (2026) + 1 retry", "0.78", "0.84", "0.83"],
           [f"LQ-T2OR {c('LQ-T2OR')} (2026)", "0.60", "0.70", "0.68"],
           [f"QLAR {c('QLAR')} (2025)", "0.37", "0.51", "0.38"],
           [f"LQARP {c('LQARP')} (2026)", "0.30", "0.35", "0.36"]]
    add_table(s_out, 6450000, 1325880, 5100000, res, [49, 17, 17, 17], size=12, row_h=400000,
              fills=[GREEN] + [None] * (len(res) - 2))
    cap = s_out.shapes.add_textbox(Emu(6450000), Emu(1325880 + len(res) * 400000 + 100000), Emu(5100000), Emu(700000))
    cap.text_frame.word_wrap = True
    r = cap.text_frame.paragraphs[0].add_run()
    r.text = ("Density sweep, first run on 3 held-out seeds. LAQR-E leads from 200 nodes up; at 100 nodes the "
              "retry baselines deliver more. Never worse than QLFR in 64 paired comparisons; cost: up to ~2 s delay.")
    r.font.size = Pt(11)
    r.font.italic = True
    r.font.color.rgb = GREY

    # 11. Tools
    set_bullets(shape(s_tools, "Text 2"), [
        ("Hardware components:", "none (simulation study); runs on a laptop / workstation."),
        ("Software and programming tools:", "C++17 (ns-3 protocol code), Python 3 (NumPy, SciPy, pandas, "
                                            "matplotlib) for analysis, Git (GitHub / GitLab), LaTeX."),
        ("Simulation / design platforms:", f"ns-3.44 with the UAN module {c('ns-3')}: Thorp path loss, "
                                           "ambient noise, ALOHA and UanMacCw MAC, Rician / Rayleigh fading, "
                                           "3-D random-walk and Gauss–Markov mobility."),
        ("-", "Python re-implementation of QLFR's own channel model, to reproduce the base paper."),
        ("Datasets or other resources:", f"Underwater Acoustic Channel Library {c('UWA')}: measured sea-trial "
                                         "channels (Mariana Trench, Singapore, North Atlantic) to calibrate fading."),
        ("-", "VIT library (myLOFT): IEEE Xplore, ScienceDirect, SpringerLink, ACM DL for the survey."),
    ], size=15, space=6)

    # 12. Timeline
    tbl = None
    for sh in s_time.shapes:
        if sh.has_table:
            tbl = sh.table
    plan = [
        ("Literature survey and problem identification (64 papers; base paper QLFR re-implemented)",
         "Oct 2026 – Dec 2026", "Zeroth Review"),
        ("Design and methodology finalisation (estimator, per-hop sizing, Theorems 1–2)",
         "Dec 2026 – Jan 2027", "Review 1"),
        ("Implementation / development in ns-3 (LAQR-E and 7 baselines)", "Jan 2027 – Feb 2027", "Review 2"),
        ("Testing, validation and result analysis (held-out seeds, measured channels)",
         "Feb 2027 – Mar 2027", "Review 3"),
        ("Report, journal paper and final demonstration", "Mar 2027 – Apr 2027", "Final Review"),
    ]
    for i, (a, b, m) in enumerate(plan, 1):
        for j, v in ((1, a), (2, b), (3, m)):
            cell = tbl.cell(i, j)
            para = cell.text_frame.paragraphs[0]
            if para.runs:
                para.runs[0].text = v
                for r in para.runs[1:]:
                    r.text = ""
            else:
                rr = para.add_run()
                rr.text = v
                rr.font.size = Pt(12)
                rr.font.name = "Calibri"
    for sh in s_time.shapes:
        if sh.has_text_frame and sh.text_frame.text.startswith("Edit the phases"):
            set_text(sh, "A working ns-3 prototype already exists (QLFR re-implementation, estimator and first "
                         "evaluation); the plan above refines, validates and documents it.")

    # 13-14. References (IEEE)
    refs = []
    for k, r in enumerate(REFS, 1):
        if isinstance(r, tuple):
            refs.append(f"[{k}] " + ieee(recs[r[0]]))
        else:
            refs.append(f"[{k}] " + r)
    half = 9
    for s, part in ((s_ref1, refs[:half]), (s_ref2, refs[half:])):
        set_bullets(shape(s, "Text 2"), part, size=11.5, space=3)
        for p in shape(s, "Text 2").text_frame.paragraphs:
            ppr = p._p.get_or_add_pPr()
            bu = ppr.find(qn("a:buChar"))
            if bu is not None:
                ppr.remove(bu)
                ppr.insert(0, ppr.makeelement(qn("a:buNone"), {}))
            ppr.set("marL", "0")
            ppr.set("indent", "0")
    set_text(shape(s_ref2, "Text 1"), "References (continued)")
    for s in (s_ref1, s_ref2):
        set_text(shape(s, "Text 3"), "Full survey (64 papers, IEEE format) in the Review 0 report and "
                                     "literature_survey_v3.xlsx.")

    prs.save(OUT)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
