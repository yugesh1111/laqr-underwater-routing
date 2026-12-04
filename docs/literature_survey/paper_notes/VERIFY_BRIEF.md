# Verification pass (Review 0): check each record against its PDF

Each paper already has a record `paper_notes/P<nn>.json` written from a full reading (see `READING_BRIEF.md` for the schema and rules). Your job is to **re-open the PDF and check the record is true to the paper**, then add four fields. Do not rewrite records that are correct; fix only what is wrong or missing.

PDFs: `docs/literature_survey/paper_downloads/pdfs/P<nn>.pdf`. Get text with PyMuPDF using
`/private/tmp/claude-501/-Users-amritha-Documents-001-LAQR-Underwater-NS3/fbbd8cc3-6081-4388-a150-c65b625195d3/scratchpad/venv/bin/python -I`.
Look at the method section, the algorithm/pseudocode, the system-model figure, the simulation-parameter table and the results figures/tables.

## Check (fix in place if wrong)
- `title`, `authors` (full list, "A. Surname" style), `year`, `venue` (journal, volume, pages/article no.), `doi`.
- `method`: must describe what the paper **actually does**, using the paper's own terms.
- `key_results`: every number must appear in the paper's text, a table, or be read from a named figure. Put the source at the end of each bullet, e.g. "(Fig. 7)", "(Table 4)", "(abstract)". Remove any number you cannot find. Results must be the paper's **real outputs** (delivery ratio, delay, energy, accuracy, lifetime ...), with the baseline named.
- `code_available` / `data_available`: re-search the PDF for github / code / data availability.

## Add these fields
```json
"method_name": "QELAR",                       // the paper's own acronym/name for its method; if none, a short descriptive name in quotes, e.g. "AUV path planner (unnamed)"; for surveys: "Survey"
"architecture": ["...", "..."],               // 2-4 bullets: system/network architecture (centralised vs distributed, node types, layers, sink/AUV/SDN controller, what runs where, what packets/headers carry)
"algorithm": ["...", "..."],                  // 2-5 bullets: the core algorithm step by step (learning rule, state/action/reward, game, optimisation, heuristics, holding timer ...)
"cluster": "...",                             // exactly one of the cluster names below
"verification_notes": ["..."]                 // what you changed and why; [] if nothing
```
Bullets: 15 words or fewer each, crisp, no paragraphs.

## Clusters (pick exactly one)
1. `RL/Q-learning opportunistic (anypath) routing`: learning picks a candidate set / holding-time forwarders.
2. `RL/Q-learning single-path or multipath routing`: learning picks one next hop or a set of explicit relays/paths (QELAR, CARMA ...).
3. `Non-learning opportunistic and depth/pressure routing`: DBR, VAPR, HydroCast, game theory, geometry, network coding OR ...
4. `Other routing (link-quality, layered, SDN, void-avoidance, cross-medium)`: routing that is neither of the above.
5. `MAC, scheduling and cross-layer`
6. `AUV-assisted data collection and localisation`
7. `Surveys, architectures and simulators`
8. `Other UASN applications (tracking, trust, security, signal processing)`

## Do not
- Do not change `similarity`, `group`, `how_we_fill`, `expected_gain` unless they are factually wrong about the paper (say so in verification_notes).
- Do not touch the annotated PDFs, the original PDFs, or git.
- Keep JSON valid (`python3 -c "import json;json.load(open(f))"`).

## Report back
One line per paper: id, method_name, cluster, number of fixes, the most important fix.
