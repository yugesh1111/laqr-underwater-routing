# Reading brief for the literature survey (one record + one annotated PDF per paper)

## Our work (what every paper is compared against)

**Draft title:** Collision-Aware Forwarder Selection for Q-Learning Based Opportunistic Routing in Underwater Acoustic Sensor Networks.

**Base paper:** QLFR. Zhou, Cao, Xiang, "Anypath Routing Protocol Design via Q-Learning for Underwater Sensor Networks", IEEE IoT Journal 8(10), 2021.
- We re-implemented it from the paper; there was no code or data.
- Delay matches the paper within 0.005–0.022 s. Delivery is 0.90 against the paper's 0.97.

**Our setting:**
- ns-3 UAN module, with a real MAC (ALOHA and CW), so collisions happen.
- Thorp loss; Rician fading calibrated from measured channels.
- Mobility; 100–500 nodes.

**What we add:**
1. **Rank-attributed implicit-ACK link estimation.** Link quality is learned from overheard data forwards, which feel collisions. Beacons, which most papers use, do not. No extra packets.
2. **Per-hop candidate-set sizing** from those estimates: the smallest list that meets a per-hop reliability target. QLFR uses one global list length.
3. **Common-mode loss floor (Theorem 2).** Losses shared by all candidates cap what extra candidates can add; one retry helps more.
4. **Duplicate suppression.** Audibility gating and progress memory. In holding-time anypath, about 30 nodes forward each packet because candidates can't hear each other. This cuts energy by 20–24 %.

**Results so far (delivery ratio, density sweep):**

| Protocol | 300 nodes | 500 nodes |
|---|---|---|
| Ours (LAQR-E) | 0.96 | 0.95 |
| QLFR + 1 retry | 0.90 | 0.90 |
| QLFR | 0.83 | 0.86 |
| LQ-T2OR (2026) | 0.70 | 0.68 |
| QLAR (2025) | 0.51 | 0.38 |
| LQARP (2026) | 0.35 | 0.36 |

## Similarity score (0–100) to OUR title and method
- **90–100:** Q-learning or RL opportunistic/anypath routing for UASNs that also learns link quality or sizes candidate sets.
- **70–89:** RL or Q-learning routing for UASNs (single-path or OR), or OR with link-quality modelling.
- **50–69:** non-RL underwater OR or routing baselines (DBR, VAPR, Hydrocast…), UASN simulators, routing surveys.
- **30–49:** underwater MAC, cross-layer, energy, data collection that touches routing.
- **< 30:** underwater networking with little to do with routing (tracking, AUV paths, trust, localisation).

**Colour group:** green if similarity ≥ 60 (close to us); yellow otherwise (reference only). The base paper is "base".

## Read the WHOLE paper
- Get the text with `pdftotext -layout <pdf> -` or PyMuPDF.
- Look at the figures and tables. Use the Read tool on PDF pages; it renders them as images.
- Don't guess: every value must come from the paper.
- Code and data availability: search the paper for "github", "code", "available", "dataset", "data availability", "supplementary". A link → Yes (give it). "Available on request" → On request. Nothing → No. You may also run one web search for "<title> github". Report only a repository you can see belongs to the paper.

## Output 1: record JSON
Write `docs/literature_survey/paper_notes/P<id>.json` (id two digits, e.g. P07.json). Every list item is one crisp bullet of 12 words or fewer. No paragraphs.

```json
{
 "id": 7, "title": "...", "authors": "A. Surname, B. Surname, ...", "year": 2010,
 "venue": "IEEE Trans. Mobile Computing", "doi": "10.xxxx/...",
 "pdf_pages": 14,
 "problem": ["...", "..."],
 "method": ["...", "...", "..."],
 "data_source": ["Simulator: ... (version)", "Channel model: ...", "Dataset/sea trial: ... or none"],
 "eval_setup": ["nodes/area/range/rate/MAC ...", "baselines: ..."],
 "key_results": ["PDR 0.93 vs 0.85 (QELAR) at 300 nodes", "..."],
 "code_available": "Yes: <url>" | "No" | "On request",
 "data_available": "Yes: <url>" | "No" | "On request" | "N/A (simulation only)",
 "gaps": ["...", "..."],
 "how_we_fill": ["...", "..."],
 "expected_gain": ["honest, specific; say 'not comparable' if so"],
 "similarity": 0,
 "similarity_reason": "one line",
 "group": "base" | "green" | "yellow",
 "best_finding": "the single most useful thing in this paper for us (<= 20 words)",
 "annotated_pdf": "pdfs/annotated/P07_annotated.pdf"
}
```

## Output 2: annotated PDF (PyMuPDF)
- Python with PyMuPDF: `/private/tmp/claude-501/-Users-amritha-Documents-001-LAQR-Underwater-NS3/fbbd8cc3-6081-4388-a150-c65b625195d3/scratchpad/venv/bin/python`, `import pymupdf`.
- Save to `docs/literature_survey/paper_downloads/pdfs/annotated/P<id>_annotated.pdf`. Never modify the original.
- Highlight short exact phrases found with `page.search_for(phrase)` and `page.add_highlight_annot(quads)`, then `annot.set_colors(stroke=...)`, `annot.set_info(content=note)` and `annot.update()`.
- Colour code:

| Colour | RGB | Use for |
|---|---|---|
| Yellow | (1, 0.92, 0.2) | core idea and method, key equations |
| Green | (0.55, 0.9, 0.55) | where the data comes from: simulator, channel model, dataset, sea trial, parameters |
| Blue | (0.55, 0.75, 1) | headline results and numbers |
| Orange | (1, 0.65, 0.3) | limitations and gaps we exploit |

- Every highlight gets a note: "METHOD: …", "DATA: …", "RESULT: …", "GAP → OURS: …".
- On page 1, add a sticky note (`page.add_text_annot`) summarising the paper in 3–5 bullets, its similarity score and group.
- Aim for 8–15 highlights per paper. For the base paper: 30 or more, covering every equation and parameter we use, every point where our re-implementation differs, and every failure mode we beat.
- If `search_for` fails on a phrase (ligatures, hyphenation), try a shorter phrase.

## Report back
For each paper, one line: id, similarity, group, code/data, number of annotations. Plus anything that looked wrong in our existing survey entry.
