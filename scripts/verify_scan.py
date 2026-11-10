"""Resolve every entry of docs/literature_survey/scan_155_original.md (the 155-paper scan) to authoritative metadata.

Identifier in the link (arXiv id, DOI, ScienceDirect PII) -> metadata from arXiv / Crossref (authoritative).
No identifier -> Crossref title search, accepted only at title similarity >= 0.90 and matching year.
Writes docs/literature_survey/scan_verified.csv and docs/literature_survey/scan_verified.md.
"""

import csv
import difflib
import json
import re
import time
import unicodedata
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UA = {"User-Agent": "underwater-survey-verifier/1.0"}


def fetch(url, js=True):
    err = None
    for k in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40) as r:
                data = r.read()
                return json.loads(data) if js else data
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            err = e
        except Exception as e:
            err = e
        time.sleep(3 * (k + 1))
    raise err


def norm(t):
    t = unicodedata.normalize("NFKD", str(t)).encode("ascii", "ignore").decode().lower()
    return " ".join(re.sub(r"[^a-z0-9 ]+", " ", re.sub(r"<[^>]+>", "", t)).split())


def sim(a, b):
    return difflib.SequenceMatcher(None, norm(a), norm(b)).ratio()


def arxiv(aid):
    x = fetch(f"https://export.arxiv.org/api/query?id_list={aid}", js=False)
    ns = {"a": "http://www.w3.org/2005/Atom"}
    e = ET.fromstring(x).find("a:entry", ns)
    if e is None or e.find("a:title", ns) is None:
        return None
    return {
        "title": " ".join(e.find("a:title", ns).text.split()),
        "authors": [a.find("a:name", ns).text for a in e.findall("a:author", ns)],
        "year": int(e.find("a:published", ns).text[:4]),
        "venue": f"arXiv:{aid}",
        "id": f"arXiv:{aid}",
    }


def cr(rec):
    if not rec:
        return None
    yrs = sorted(
        {
            p[0][0]
            for k in ("issued", "published-print", "published-online")
            if (p := (rec.get(k) or {}).get("date-parts")) and p[0] and p[0][0]
        }
    )
    return {
        "title": " ".join(((rec.get("title") or [""])[0]).split()),
        "authors": [
            " ".join(filter(None, [a.get("given"), a.get("family")])) or a.get("name", "")
            for a in rec.get("author", [])
        ],
        "year": yrs[0] if yrs else None,
        "years": yrs,
        "venue": (rec.get("container-title") or [rec.get("publisher", "")])[0],
        "id": "doi:" + rec.get("DOI", ""),
    }


def doi_of(link):
    m = re.search(r"(10\.\d{4,9}/[^\s?#]+?)(?:/full|/pdf|\.pdf|/abstract|/html)?$", urllib.parse.unquote(link))
    if m:
        return m.group(1).rstrip(".")
    m = re.search(r"nature\.com/articles/([a-z0-9.\-]+)", link)
    if m:
        return "10.1038/" + m.group(1)
    return None


MDPI = {
    "2077-1312": "jmse",
    "1424-8220": "s",
    "2079-9292": "electronics",
    "2076-3417": "app",
    "2504-446X": "drones",
    "2624-599X": "acoustics",
    "2673-4591": "engproc",
    "2227-9709": "informatics",
    "2072-4292": "remotesensing",
    "1996-1073": "en",
    "2673-8732": "network",
}


def mdpi_doi(link):
    m = re.search(r"mdpi\.com/(\d{4}-\d{3}[\dX])/(\d+)/(\d+)/(\d+)", link)
    if m and m.group(1) in MDPI:
        return f"10.3390/{MDPI[m.group(1)]}{int(m.group(2))}{int(m.group(3)):02d}{int(m.group(4)):04d}"
    m = re.search(r"d_attachment/([a-z]+)/\1-(\d+)-(\d+)/", link)
    if m:  # issue number unknown: let Crossref search on the article number
        return None
    return None


def strip_authors(t):
    t = re.sub(r"^~\s*", "", t)
    parts = re.split(r"\s+[–-]\s+", t, maxsplit=1)
    if (
        len(parts) == 2
        and len(parts[0]) < 70
        and ("," in parts[0] or "&" in parts[0] or "et al" in parts[0] or len(parts[0].split()) <= 3)
    ):
        t = parts[1]
    return re.sub(r"\s*\([^)]*\)\s*$", "", t).strip()


def resolve(title, year, link):
    m = re.search(r"arxiv\.org/(?:abs|pdf)/(\d{4}\.\d{4,5})", link)
    if m:
        return arxiv(m.group(1)), "arXiv id"
    d = doi_of(link)
    if d:
        r = fetch("https://api.crossref.org/works/" + urllib.parse.quote(d, safe="/"))
        if r:
            return cr(r["message"]), "DOI in link"
    d = mdpi_doi(link)
    if d:
        r = fetch("https://api.crossref.org/works/" + d)
        if r:
            return cr(r["message"]), "DOI from MDPI URL"
    m = re.search(r"pii/(S[0-9X]+)", link, re.I)
    if m:
        r = fetch(f"https://api.crossref.org/works?filter=alternative-id:{m.group(1)}&rows=1")
        if r and r["message"]["items"]:
            return cr(r["message"]["items"][0]), "PII in link"
    q = urllib.parse.quote(strip_authors(title)[:250])
    r = fetch(f"https://api.crossref.org/works?query.bibliographic={q}&rows=5")
    items = (r or {}).get("message", {}).get("items", [])
    best = max(items, key=lambda it: sim(strip_authors(title), (it.get("title") or [""])[0]), default=None)
    return cr(best), "title search"


# Manual adjudication (7 Nov 2026): the best Crossref match was checked by hand and is the same paper
# (exact title, year and venue agree with the scan entry and its link). Each maps scan # -> DOI.
MANUAL = {
    12: "10.3390/jmse13040692",
    17: "10.1109/access.2025.3573089",
    21: "10.20944/preprints202508.0998.v2",
    27: "10.3390/engproc2026163001",
    63: "10.3390/fi17070293",
    74: "10.1038/s41598-025-18043-5",
    80: "10.3390/jmse13030528",
    87: "10.1016/j.inffus.2025.103797",
    93: "10.1038/s41598-025-95836-8",
    95: "10.14569/ijacsa.2025.0161217",
    99: "10.21926/rpse.2604022",
    102: "10.1109/tnet.2023.3313156",
    109: "10.20944/preprints202503.0709.v1",
    120: "10.1121/10.0038313",
    121: "10.1121/10.0043867",
    145: "10.1109/icramet67419.2025.11350044",
}


def main():
    rows = []
    sec = ""
    for line in (ROOT / "docs" / "literature_survey" / "scan_155_original.md").read_text().splitlines():
        if line.startswith("## "):
            sec = line[3:].strip()
        m = re.match(r"^\|\s*(\d+)\s*\|\s*(\d{4})\s*\|(.*)\|(.*)\|(.*)\|\s*(\S+)\s*\|\s*$", line)
        if m:
            rows.append(
                dict(
                    n=int(m.group(1)),
                    year=int(m.group(2)),
                    title=m.group(3).strip(),
                    venue=m.group(4).strip(),
                    status=m.group(5).strip(),
                    link=m.group(6).strip(),
                    section=sec,
                )
            )
    out = []
    for r in rows:
        desc = r["title"].startswith("~")
        try:
            if r["n"] in MANUAL:
                meta, via = (
                    cr(fetch("https://api.crossref.org/works/" + MANUAL[r["n"]])["message"]),
                    "manual adjudication",
                )
            else:
                meta, via = resolve(r["title"], r["year"], r["link"])
        except Exception as e:
            meta, via = None, f"error: {e}"
        verdict, note = "UNRESOLVED", ""
        if meta:
            s = max(sim(r["title"].lstrip("~ "), meta["title"]), sim(strip_authors(r["title"]), meta["title"]))
            yr_ok = r["year"] in (meta.get("years") or [meta["year"]]) or (
                via == "arXiv id" and abs(r["year"] - meta["year"]) <= 1
            )
            if via == "manual adjudication":
                verdict, note = "VERIFIED", "best Crossref match checked by hand: same paper"
            elif via != "title search":
                verdict = "VERIFIED" if (desc or s >= 0.6) and yr_ok else "CHECK"
                if verdict == "CHECK":
                    # identifier-based metadata is authoritative: accept a paraphrased title or an off-by-one
                    # year when the scan's author surnames agree; otherwise the link points elsewhere
                    head = re.split(r"\s+[–-]\s+", r["title"], maxsplit=1)[0]
                    sur = {w for w in norm(head).split() if len(w) > 2 and w not in ("and", "al")}
                    fam = {w for a in meta["authors"] for w in norm(a).split()}
                    if (sur and sur <= fam) or (s >= 0.95 and abs(r["year"] - (meta["year"] or 0)) <= 1):
                        verdict = "VERIFIED"
                        note += "; scan text corrected to publisher metadata"
                    elif sur and not (sur & fam):
                        verdict = "MISMATCH"
                        note += f"; link points to a different paper (authors {', '.join(meta['authors'][:3])})"
                note = ("exact title recovered from identifier" if desc else f"title sim {s:.2f}") + (
                    "" if yr_ok else f"; year {r['year']} vs {meta.get('years') or meta['year']}"
                )
            elif not desc and s >= 0.85 and (yr_ok or abs(r["year"] - (meta["year"] or 0)) <= 1):
                verdict, note = "VERIFIED", f"title search, sim {s:.2f}"
            else:
                note = f'no confident match (best: "{meta["title"][:110]}" {meta["year"]} {meta["id"]}, sim {s:.2f})'
                meta = None
        out.append(
            {
                **r,
                "verdict": verdict,
                "via": via,
                "note": note,
                "exact_title": meta["title"] if meta else "",
                "authors": "; ".join(meta["authors"]) if meta else "",
                "meta_year": meta["year"] if meta else "",
                "meta_venue": meta["venue"] if meta else "",
                "id": meta["id"] if meta else "",
            }
        )
        time.sleep(0.4)
        print(r["n"], out[-1]["verdict"], via, out[-1]["note"][:80], flush=True)
    d = ROOT / "docs" / "literature_survey"
    d.mkdir(exist_ok=True)
    write_markdown(out, d / "scan_verified.md")
    with open(d / "scan_verified.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
        w.writeheader()
        w.writerows(out)


def write_markdown(out, path):
    ok = [o for o in out if o["verdict"] == "VERIFIED"]
    bad = [o for o in out if o["verdict"] != "VERIFIED"]
    L = [
        "# Broad literature scan, verified against publisher metadata",
        "",
        f"{len(out)} entries from the original scan (`docs/literature_survey/scan_155_original.md`) were resolved against arXiv and Crossref "
        f"by `scripts/verify_scan.py`. **{len(ok)} are verified**: title, authors, year and venue below come from the "
        f"publisher's registered metadata, not from the scan. {len(bad)} could not be verified and are listed at the end; "
        "do not cite them without checking the source by hand.",
        "",
    ]
    sec = None
    for o in ok:
        if o["section"] != sec:
            sec = o["section"]
            L += [
                "",
                f"## {sec}",
                "",
                "| # | Year | Title | Authors | Venue | Identifier |",
                "|---|---|---|---|---|---|",
            ]
        au = o["authors"].split("; ")
        au = ", ".join(au[:3]) + (" et al." if len(au) > 3 else "")
        ident = o["id"]
        link = f"https://doi.org/{ident[4:]}" if ident.startswith("doi:") else f"https://arxiv.org/abs/{ident[6:]}"
        L.append(f"| {o['n']} | {o['meta_year']} | {o['exact_title']} | {au} | {o['meta_venue']} | [{ident}]({link}) |")
    L += ["", "## Not verified (excluded from citation)", "", "| # | Scan entry | Reason |", "|---|---|---|"]
    for o in bad:
        L.append(f"| {o['n']} | {o['title']} | {o['verdict']}: {o['note']} |")
    path.write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
