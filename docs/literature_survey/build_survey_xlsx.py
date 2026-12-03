"""Build literature_survey_v3.xlsx from the per-paper reading records.

Inputs:  paper_notes/P??.json (one record per paper we read in full)
         paper_notes/papers_index.json (the 64-paper list; used only for papers whose PDF we don't have yet)
Output:  literature_survey_v3.xlsx

Run:  python build_survey_xlsx.py   (needs openpyxl)
"""
import glob
import json
import os
import re

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
NOTES = os.path.join(HERE, "paper_notes")
OUT = os.path.join(HERE, "literature_survey_v3.xlsx")

FILL = {
    "base": PatternFill("solid", fgColor="BDD7EE"),    # blue: base paper
    "green": PatternFill("solid", fgColor="E2EFDA"),   # close to our work
    "yellow": PatternFill("solid", fgColor="FFF2CC"),  # further away, reference only
}
HEAD_FILL = PatternFill("solid", fgColor="D9D9D9")
THIN = Side(style="thin", color="A6A6A6")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
WRAP = Alignment(wrap_text=True, vertical="top")


def bullets(items):
    if not items:
        return ""
    if isinstance(items, str):
        items = [items]
    return "\n".join(f"• {x}" for x in items)


def bare_doi(d):
    return re.sub(r"^https?://(dx\.)?doi\.org/", "", d or "").strip()


def load():
    recs = {}
    for f in glob.glob(os.path.join(NOTES, "P[0-9][0-9].json")):
        j = json.load(open(f))
        recs[j["id"]] = j
    index = {x["id"]: x for x in json.load(open(os.path.join(NOTES, "papers_index.json")))}
    pending = []
    for i, x in index.items():
        if i in recs:
            continue
        sim = x.get("relevance", 0)
        pending.append({
            "id": i, "year": x["year"], "authors": x["authors"],
            "title": re.sub(r"\s*\([A-Z0-9-]+\)\s*$", "", x["title"]),
            "venue": x["venue"], "doi": x["doi"], "similarity": sim,
            "similarity_reason": "Estimate from abstract; PDF not yet read",
            "group": "green" if sim >= 60 else "yellow",
            "problem": [], "method": [], "data_source": [], "eval_setup": [],
            "key_results": [], "gaps": ["PDF pending: not yet read in full"],
            "how_we_fill": [], "expected_gain": [],
            "code_available": "Not checked", "data_available": "Not checked",
            "best_finding": "", "annotated_pdf": "", "_pending": True,
        })
    return recs, pending


def survey_sheet(ws, recs, pending):
    cols = [
        ("#", 5), ("Year", 7), ("Similarity\n(0-100)", 11), ("Group", 9),
        ("Authors", 24), ("Title", 38), ("Venue", 22), ("DOI", 24),
        ("Problem", 34), ("Method", 40), ("Data source & set-up", 40),
        ("Key results", 40), ("Their gap", 42), ("How we fill it", 42),
        ("How much better", 36), ("Code available", 18), ("Data available", 18),
        ("Best finding for us", 36), ("Annotated PDF", 18),
    ]
    for c, (h, w) in enumerate(cols, 1):
        cell = ws.cell(row=1, column=c, value=h)
        cell.font = Font(bold=True)
        cell.fill = HEAD_FILL
        cell.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center")
        cell.border = BORDER
        ws.column_dimensions[get_column_letter(c)].width = w
    ws.freeze_panes = "F2"

    rows = list(recs.values()) + pending
    base = [r for r in rows if r.get("group") == "base"]
    rest = [r for r in rows if r.get("group") != "base"]
    rest.sort(key=lambda r: (-int(r["year"]), -int(r["similarity"]), r["id"]))

    for n, r in enumerate(base + rest, 2):
        group = r.get("group", "yellow")
        sim = r["similarity"]
        vals = [
            f"P{r['id']:02d}", r["year"],
            f"{sim} (est.)" if r.get("_pending") else sim,
            {"base": "BASE", "green": "Close", "yellow": "Reference"}[group],
            r["authors"], r["title"], r["venue"], bare_doi(r["doi"]),
            bullets(r["problem"]), bullets(r["method"]),
            bullets(list(r["data_source"]) + list(r.get("eval_setup", []))),
            bullets(r["key_results"]), bullets(r["gaps"]),
            bullets(r["how_we_fill"]), bullets(r["expected_gain"]),
            r["code_available"], r["data_available"], r["best_finding"],
            "" if r.get("_pending") else f"annotated/P{r['id']:02d}_annotated.pdf",
        ]
        for c, v in enumerate(vals, 1):
            cell = ws.cell(row=n, column=c, value=v)
            cell.alignment = WRAP
            cell.border = BORDER
            cell.fill = FILL[group]
            if group == "base":
                cell.font = Font(bold=(c <= 8))
    ws.auto_filter.ref = f"A1:{get_column_letter(len(cols))}{len(rows) + 1}"
    return base + rest


def base_sheet(ws, recs):
    b = recs[4]
    ws.column_dimensions["A"].width = 34
    ws.column_dimensions["B"].width = 110
    rows = [
        ("Base paper", f"{b['authors']}, \"{b['title']}\", {b['venue']}, DOI {bare_doi(b['doi'])}"),
        ("Why this is the base paper", bullets(b.get("base_justification", []))),
        ("How we beat it (measured, ns-3)", bullets(b.get("how_we_beat", []))),
        ("Its gaps", bullets(b["gaps"])),
        ("How we fill them", bullets(b["how_we_fill"])),
        ("Where its data comes from", bullets(b["data_source"] + b["eval_setup"])),
        ("Its headline results", bullets(b["key_results"])),
        ("Fairness notes for our paper", bullets([
            "Our 'QLFR as published' beacons every round: 45-53% of its energy",
            "The paper says Hello overhead is negligible; state this when comparing energy",
            "P_th = 0.90 chosen to match its lifetime trend; 0.97 reproduces its 0.97 PDR",
            "Our PDF is the arXiv preprint; published IEEE version also in pdfs/ (P04_published.pdf)",
        ])),
        ("Independent support", bullets([
            "P19 PCQR (IoTJ 2026) re-implements QLFR in ns-3 with CSMA collisions",
            "There QLFR delivers ~0.53 vs PCQR 0.65 at 50 nodes",
            "P16 SQAR (IoTJ 2023) also uses QLFR as a baseline",
        ])),
        ("Annotated copy", "paper_downloads/pdfs/annotated/P04_annotated.pdf (69 annotations, 7 'HOW WE BEAT IT' notes)"),
    ]
    for n, (k, v) in enumerate(rows, 1):
        a = ws.cell(row=n, column=1, value=k)
        a.font = Font(bold=True)
        a.fill = FILL["base"]
        for cell in (a, ws.cell(row=n, column=2, value=v)):
            cell.alignment = WRAP
            cell.border = BORDER


def novelty_sheet(ws):
    """Closest prior work to each of our four contributions, from the full readings."""
    head = ["Our contribution", "Closest prior work", "What they already do", "What they miss (our claim)"]
    widths = [32, 30, 50, 55]
    rows = [
        ("1. Rank-attributed implicit-ACK link estimation (collision-aware)",
         "P09 CARMA (JSAC 2019)",
         ["Counts overheard real traffic: estimates feel collisions",
          "Implicit ACK confirms delivery"],
         ["No attribution to the forwarder's rank in the list",
          "Carries all link estimates in header (up to 30 B)",
          "Static networks of <= 40 nodes only"]),
        ("1. (cont.)", "P12 IR2P (IoTJ 2026); P10 CAMP (IoTJ 2025)",
         ["Learn per-link success from overheard next-hop forward"],
         ["Single path (P12) or ant colony multipath (P10), not anypath",
          "P12 has no MAC; P10 only 14-42 nodes"]),
        ("1. (cont.)", "P27 HydroCast (INFOCOM 2010)",
         ["Explicit ACKs; footnote says passive overhearing is unreliable"],
         ["Reviewer may raise this: we must report implicit-ACK accuracy"]),
        ("2. Per-hop candidate-set sizing to a reliability target",
         "P15 BGOR (TCOMM 2025)",
         ["Adds relays cheapest first until 1 - prod(1 - p) >= 0.9 per hop"],
         ["p from an SNR formula, not learned; blind to collisions",
          "Assumes independent candidate losses",
          "No retransmission; ignores duplicates from mutually deaf relays"]),
        ("2. (cont.)", "P17 ORDT (IoTJ 2023); P10 CAMP",
         ["Choose number of forwarders / paths for a reliability target"],
         ["Both multiply failures as if independent",
          "ORDT needs locations, directional transducers, an AUV"]),
        ("3. Common-mode loss floor (Theorem 2)",
         "P04 QLFR, P09 CARMA, P15 BGOR, P17 ORDT, P29 SectOR, P11 ETTOR",
         ["All compute hop success as 1 - prod(1 - p_i)"],
         ["None models losses shared by all candidates",
          "None shows one retry beats more candidates",
          "P19 PCQR notes collided packets are lost without backup: supports us"]),
        ("4. Duplicate suppression (audibility gating + progress memory)",
         "P27 HydroCast, P30 VAPR",
         ["Pick only mutually-audible candidates (greedy max-clique)",
          "Measured DBR: >60% chance of redundant transmission"],
         ["Need 2-hop maps and pairwise distances; we learn audibility from overheard forwards",
          "VAPR carries the forwarding set in a 19-byte Bloom filter"]),
        ("4. (cont.)", "P19 PCQR (IoTJ 2026); P01 LQ-T2OR (TGCN 2026)",
         ["PCQR: fixed main + backup forwarder, backup drops on overhearing",
          "LQ-T2OR: FIB beacon before data to coordinate"],
         ["Fixed two forwarders, not sized; no link-quality estimate",
          "LQ-T2OR: 221 tx/packet and 9.9 s delay at 500 nodes in our ns-3 run"]),
    ]
    for c, (h, w) in enumerate(zip(head, widths), 1):
        cell = ws.cell(row=1, column=c, value=h)
        cell.font = Font(bold=True)
        cell.fill = HEAD_FILL
        cell.border = BORDER
        cell.alignment = WRAP
        ws.column_dimensions[get_column_letter(c)].width = w
    for n, (a, b, c, d) in enumerate(rows, 2):
        for col, v in enumerate([a, b, bullets(c), bullets(d)], 1):
            cell = ws.cell(row=n, column=col, value=v)
            cell.alignment = WRAP
            cell.border = BORDER


def notes_sheet(ws, ordered, pending):
    ws.column_dimensions["A"].width = 28
    ws.column_dimensions["B"].width = 110
    n_read = sum(1 for r in ordered if not r.get("_pending"))
    code = [f"P{r['id']:02d}: {r['code_available']}" for r in ordered
            if str(r["code_available"]).startswith("Yes")]
    rows = [
        ("What this is", f"{len(ordered)} papers; {n_read} read in full and annotated, {len(pending)} PDFs pending"),
        ("Sort order", "Base paper first; then newest year first; within a year, highest similarity first"),
        ("Colours", "Blue = base paper (QLFR)\nGreen = close to our work (similarity >= 60)\nYellow = further away, kept for reference"),
        ("Similarity score", bullets([
            "90-100: Q-learning/RL anypath OR for UASNs that learns links or sizes candidates",
            "70-89: RL/Q-learning UASN routing, or OR with link-quality modelling",
            "50-69: non-RL underwater OR/routing baselines, simulators, routing surveys",
            "30-49: MAC, cross-layer, energy, data collection touching routing",
            "<30: underwater work with little to do with routing",
        ])),
        ("Annotated PDFs", "paper_downloads/pdfs/annotated/ (git-ignored: copyrighted)\n"
                           "Yellow = method, Green = data source, Blue = results, Orange = gaps we exploit"),
        ("Public code found", "\n".join(code) or "none"),
        ("PDFs still pending", "\n".join(f"P{r['id']:02d}: {r['title']} ({bare_doi(r['doi'])})" for r in pending)),
        ("Source records", "paper_notes/P??.json (one per paper); rebuild with build_survey_xlsx.py"),
    ]
    for n, (k, v) in enumerate(rows, 1):
        a = ws.cell(row=n, column=1, value=k)
        a.font = Font(bold=True)
        for cell in (a, ws.cell(row=n, column=2, value=v)):
            cell.alignment = WRAP
            cell.border = BORDER


def main():
    recs, pending = load()
    wb = Workbook()
    ws = wb.active
    ws.title = "Literature survey"
    ordered = survey_sheet(ws, recs, pending)
    base_sheet(wb.create_sheet("Base paper (QLFR)"), recs)
    novelty_sheet(wb.create_sheet("Novelty check"))
    notes_sheet(wb.create_sheet("Notes"), ordered, pending)
    wb.save(OUT)
    print(f"wrote {OUT}: {len(ordered)} rows ({len(recs)} read, {len(pending)} pending)")


if __name__ == "__main__":
    main()
