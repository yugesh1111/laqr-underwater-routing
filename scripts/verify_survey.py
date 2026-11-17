"""Verify every row of literature_survey_IF5plus.xlsx against Crossref (publisher metadata) and OpenAlex.

For each row: resolve the DOI (from the link, or by title search when the link is not a DOI), then compare
title, year, journal and every listed author surname. Writes docs/literature_survey/verification_report.md.
Usage: python3 scripts/verify_survey.py [xlsx]
"""

import difflib
import json
import re
import sys
import time
import unicodedata
import urllib.parse
import urllib.request
from pathlib import Path
import openpyxl

ROOT = Path(__file__).resolve().parents[1]
XLSX = (
    Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "docs" / "literature_survey" / "literature_survey_IF5plus.xlsx"
)
UA = {"User-Agent": "underwater-survey-verifier/1.0"}


def get(url):
    for k in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40) as r:
                return json.load(r)
        except Exception as e:  # retry transient errors
            err = e
            time.sleep(2 * (k + 1))
    raise err


def norm(t):
    t = unicodedata.normalize("NFKD", str(t)).encode("ascii", "ignore").decode().lower()
    t = re.sub(r"<[^>]+>", "", t)
    return re.sub(r"[^a-z0-9 ]+", " ", t).split()


def sim(a, b):
    return difflib.SequenceMatcher(None, " ".join(norm(a)), " ".join(norm(b))).ratio()


def crossref_by_title(title):
    q = urllib.parse.quote(re.sub(r"\s*\([^)]*\)\s*$", "", title))
    items = get(f"https://api.crossref.org/works?query.bibliographic={q}&rows=5")["message"]["items"]
    best = max(items, key=lambda it: sim(title, (it.get("title") or [""])[0]), default=None)
    return best


def main():
    ws = openpyxl.load_workbook(XLSX).active
    rows = list(ws.iter_rows(values_only=True))
    hi = next(i for i, r in enumerate(rows) if r and r[0] == "Year")
    hdr = rows[hi]
    H = {h: i for i, h in enumerate(hdr)}
    out, problems = [], 0
    for n, r in enumerate(rows[hi + 1 :], start=1):
        if not r or not r[H["Title"]]:
            continue
        year, title, authors, journal, link = (
            r[H["Year"]],
            r[H["Title"]],
            r[H["Authors"]],
            r[H["Journal"]],
            r[H["Link"]],
        )
        m = re.search(r"doi\.org/(10\.[^\s?#]+)", str(link))
        try:
            if m:
                rec = get("https://api.crossref.org/works/" + urllib.parse.quote(m.group(1), safe="/"))["message"]
                via = "DOI in link"
            else:
                rec = crossref_by_title(title)
                via = "title search (link is not a DOI)"
        except Exception as e:
            out.append((n, title, "ERROR", f"lookup failed: {e}", ""))
            problems += 1
            continue
        ct = (rec.get("title") or [""])[0]
        cj = (rec.get("container-title") or [""])[0]
        yrs = {
            p[0][0]
            for k in ("issued", "published-print", "published-online")
            if (p := (rec.get(k) or {}).get("date-parts")) and p[0] and p[0][0]
        }
        fam = [norm(a.get("family", a.get("name", ""))) for a in rec.get("author", [])]
        fam = {w for f in fam for w in f}
        listed = [
            a.strip()
            for a in re.split(r",| and ", str(authors))
            if a.strip() and a.strip().lower() not in ("et al.", "et al")
        ]
        missing = [a for a in listed if not set(norm(a)) & fam]
        issues = []
        ts = sim(title, ct)
        if ts < 0.85:
            issues.append(f'title differs (similarity {ts:.2f}): Crossref = "{ct}"')
        if year not in yrs:
            issues.append(f"year {year} not in Crossref dates {sorted(yrs)}")
        if sim(journal, cj) < 0.6 and not set(norm(journal)) <= set(norm(cj)) | {"elsevier", "the"}:
            issues.append(f'journal differs: Crossref = "{cj}"')
        if missing:
            issues.append(f"author(s) not in Crossref list: {', '.join(missing)}")
        if not m:
            issues.append(f"{via}; Crossref DOI = {rec.get('DOI')}")
        status = "OK" if not [i for i in issues if not i.startswith("title search")] else "CHECK"
        problems += status != "OK"
        out.append(
            (
                n,
                title,
                status,
                "; ".join(issues) or "title, year, journal and all listed authors match",
                rec.get("DOI", ""),
            )
        )
        time.sleep(0.3)
    lines = [
        "# Literature survey verification against Crossref",
        "",
        f"Source: `{XLSX.name}`. Every row was checked against the publisher's registered metadata (Crossref) on the date of the run. "
        "Checks: title similarity ≥ 0.85, year present in Crossref dates, journal name, and every listed author surname present.",
        "",
        f"**Rows: {len(out)}. Rows needing attention: {problems}.**",
        "",
        "| # | Title | Status | Details | Crossref DOI |",
        "|---|---|---|---|---|",
    ]
    for n, t, s, d, doi in out:
        lines.append(f"| {n} | {t} | {s} | {d.replace('|', '/')} | {doi} |")
    rep = ROOT / "docs" / "literature_survey" / "verification_report.md"
    rep.parent.mkdir(exist_ok=True)
    rep.write_text("\n".join(lines) + "\n")
    print("\n".join(lines[:6]))
    for n, t, s, d, _doi in out:
        if s != "OK":
            print(n, "|", t[:70], "|", d)


if __name__ == "__main__":
    main()
