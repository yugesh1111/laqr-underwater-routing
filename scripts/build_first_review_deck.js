// First-review deck (docs/reviews/first_review/LAQR_First_Review.pptx). Plain, hand-made style on purpose:
// white slides, simple titles, first-person bullets, real screenshots from docs/reviews/first_review/img/.
// Usage: NODE_PATH=<dir with pptxgenjs and sharp> node scripts/build_first_review_deck.js
const path = require("path");
const pptxgen = require("pptxgenjs");
const sharp = require("sharp");

const ROOT = path.resolve(__dirname, "..");
const IMG = (f) => path.join(ROOT, "docs/reviews/first_review/img", f);
const REPO = (f) => path.join(ROOT, f);
const OUT = path.join(ROOT, "docs/reviews/first_review/LAQR_First_Review.pptx");

const W = 13.333, H = 7.5, MX = 0.7;
const INK = "222222", GREY = "666666", LINE = "BBBBBB", BLUE = "1F4E79", SOFT = "F2F2F2";
const FONT = "Calibri";

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";
pres.author = "Amritha S";
pres.title = "LAQR-E: first review";
pres.theme = { headFontFace: FONT, bodyFontFace: FONT };

let n = 0;
function slide(title) {
  const s = pres.addSlide();
  s.background = { color: "FFFFFF" };
  n += 1;
  if (title) s.addText(title, { x: MX, y: 0.35, w: W - 2 * MX, h: 0.8, fontFace: FONT, fontSize: 28, bold: true, color: INK, margin: 0, isTextBox: true });
  s.addText("Amritha S  |  LAQR-E  |  first review", { x: MX, y: H - 0.45, w: 6, h: 0.3, fontSize: 10, color: GREY, margin: 0, isTextBox: true });
  s.addText(String(n), { x: W - MX - 0.6, y: H - 0.45, w: 0.6, h: 0.3, fontSize: 10, color: GREY, align: "right", margin: 0, isTextBox: true });
  return s;
}
function bullets(s, items, o = {}) {
  const runs = [];
  items.forEach((it, i) => {
    const t = typeof it === "string" ? { t: it } : it;
    const last = i === items.length - 1;
    if (t.sub) t.sub.forEach((x, j) => runs.push({ text: x, options: { bullet: { indent: 18 }, indentLevel: 1, fontSize: (o.size || 18) - 2, color: INK, breakLine: !(last && j === t.sub.length - 1) } }));
    runs.splice(runs.length - (t.sub ? t.sub.length : 0), 0, { text: t.t, options: { bullet: { indent: 18 }, bold: !!t.b, color: t.c || INK, breakLine: !(last && !t.sub) } });
  });
  s.addText(runs, { x: o.x ?? MX, y: o.y ?? 1.35, w: o.w ?? W - 2 * MX, h: o.h ?? 5.4, fontFace: FONT, fontSize: o.size || 18, valign: "top", paraSpaceAfter: 7, isTextBox: true });
}
function note(s, text, y = 6.55, x = MX, w = W - 2 * MX) {
  s.addText(text, { x, y, w, h: 0.4, fontSize: 12, italic: true, color: GREY, margin: 0, isTextBox: true });
}
function table(s, rows, colW, o = {}) {
  const fs = o.size || 14;
  const data = rows.map((r, ri) => r.map((c) => {
    const cell = typeof c === "object" && c !== null ? c : { t: String(c) };
    const opt = { fontFace: FONT, fontSize: fs, color: INK, valign: "middle", margin: [3, 5, 3, 5] };
    if (ri === 0) Object.assign(opt, { bold: true, fill: { color: "E7E6E6" } });
    if (cell.b) opt.bold = true;
    if (cell.link) Object.assign(opt, { hyperlink: { url: cell.link }, color: BLUE, underline: { style: "sng" } });
    if (cell.c) opt.color = cell.c;
    return { text: cell.t, options: opt };
  }));
  const w = o.w || W - 2 * MX;
  s.addTable(data, { x: o.x ?? MX, y: o.y ?? 1.35, w, colW: colW.map((f) => f * w), border: { type: "solid", pt: 0.75, color: LINE }, rowH: o.rowH || 0.36, autoPage: false });
}
async function pic(s, file, x, y, w, h, caption) {
  const m = await sharp(file).metadata();
  const r = Math.min(w / m.width, h / m.height);
  const iw = m.width * r, ih = m.height * r;
  s.addImage({ path: file, x: x + (w - iw) / 2, y, w: iw, h: ih, altText: caption || path.basename(file), line: { color: LINE, width: 0.75 } });
  if (caption) s.addText(caption, { x, y: y + ih + 0.06, w, h: 0.35, fontSize: 11, italic: true, color: GREY, align: "center", margin: 0, isTextBox: true });
  return ih;
}

(async () => {
  // 1 ---------------------------------------------------------------- title
  let s = slide(null);
  s.addText("LAQR-E", { x: MX, y: 1.6, w: 11, h: 0.9, fontSize: 44, bold: true, color: INK, margin: 0, isTextBox: true });
  s.addText("Learning how many forwarders each hop needs, for underwater acoustic sensor networks", { x: MX, y: 2.55, w: 11.5, h: 1.0, fontSize: 24, color: INK, margin: 0, isTextBox: true });
  s.addText("First review", { x: MX, y: 3.9, w: 6, h: 0.5, fontSize: 18, bold: true, color: BLUE, margin: 0, isTextBox: true });
  s.addText("Amritha S  (with Yugeshwaran P)\nFinal-year project, being prepared as a journal paper\n23 November 2026", { x: MX, y: 4.45, w: 9, h: 1.3, fontSize: 16, color: GREY, margin: 0, isTextBox: true });
  s.addText([{ text: "Code: ", options: { color: GREY } }, { text: "github.com/yugesh1111/laqr-underwater-routing", options: { color: BLUE, hyperlink: { url: "https://github.com/yugesh1111/laqr-underwater-routing" } } }, { text: "  (private)", options: { color: GREY } }], { x: MX, y: 5.9, w: 11, h: 0.4, fontSize: 14, margin: 0, isTextBox: true });

  // 2 ---------------------------------------------------------------- in my words
  s = slide("What I am working on, in plain words");
  bullets(s, [
    "Sensors sitting on the sea floor have to send their readings up to buoys at the surface",
    "Radio does not travel under water, so they use sound. Sound is slow (1,500 m/s), the bandwidth is tiny and batteries cannot be swapped easily",
    "So packets hop from sensor to sensor. At every hop the sender names a short list of neighbours that are allowed to forward it",
    { t: "My question: how long should that list be, at each hop?", b: true, sub: ["Too short: the packet gets lost", "Too long: duplicate copies waste energy and cause more collisions"] },
    "The base paper (QLFR, IEEE IoT Journal 2021) uses one list length for the whole network. I size it per hop, from how reliable each neighbour really is",
    "The trick: I learn that reliability for free, just from the order in which neighbours are heard forwarding",
  ]);

  // 3 ---------------------------------------------------------------- why hard
  s = slide("Why routing under water is hard");
  table(s, [["", "Radio (on land)", "Acoustic (under water)", "What it means for routing"],
    ["Speed", "3 x 10^8 m/s", "about 1,500 m/s", "0.1 s per 150 m hop, so collisions are hard to avoid"],
    ["Bandwidth", "MHz", "a few kHz (20 kbit/s modem)", "every extra transmission is expensive"],
    ["Energy", "often rechargeable", "battery, rarely replaced", "network lifetime matters a lot"],
    ["Nodes", "mostly fixed", "drift 1 to 5 m/s with currents", "routes must keep adapting"],
    ["Channel", "fairly stable", "fading, noise, multipath", "links fail often and unevenly"]], [0.14, 0.2, 0.26, 0.4], { size: 15, rowH: 0.5 });
  note(s, "Sensors know their own depth (pressure sensor), so they forward towards shallower neighbours.", 4.7);

  // 4 ---------------------------------------------------------------- applications
  s = slide("Where this would actually be used");
  bullets(s, [
    { t: "Offshore oil and gas", sub: ["pipeline and wellhead leak monitoring on the sea floor"] },
    { t: "Aquaculture (fish farms)", sub: ["oxygen, temperature and water-quality sensing in the pens"] },
    { t: "Ports, harbours and subsea cables", sub: ["security, intrusion and cable-condition monitoring"] },
    { t: "Disaster early warning", sub: ["tsunami and seismic pressure sensors"] },
    { t: "Environment and research", sub: ["coral reefs, pollution tracking, ocean observatories"] },
    { t: "Defence", sub: ["seabed surveillance networks"] },
  ], { w: 7.4, size: 17 });
  s.addShape(pres.shapes.RECTANGLE, { x: 8.5, y: 1.4, w: 4.1, h: 2.9, fill: { color: SOFT }, line: { color: LINE, width: 0.75 } });
  s.addText([{ text: "From my survey\n", options: { bold: true } },
    { text: "Two of the 50 papers I surveyed are exactly about this: \"Towards the Underwater Internet of Things for Subsea Oil and Gas Monitoring\" (Internet of Things, 2025) and the IoUT big-data survey (IEEE COMST, 2021). The rest are routing, MAC and AUV papers that assume such sensor fields exist." }],
    { x: 8.7, y: 1.55, w: 3.7, h: 2.65, fontSize: 14, color: INK, valign: "top", margin: 0, isTextBox: true });

  // 5 ---------------------------------------------------------------- business
  s = slide("Why anyone would care (the business side)");
  bullets(s, [
    { t: "The expensive part of an underwater network is not the sensor, it is the ship", sub: ["Every battery swap means sending a vessel and divers or an ROV out to sea", "So energy per delivered packet translates directly into maintenance trips"] },
    { t: "What LAQR-E changes", sub: ["7 to 32% less energy per delivered packet than the base paper, with 5 to 20 points more delivery (held-out seeds)", "the retry fix I added on 23 Nov saves another 2 to 10% energy, never losing delivery"] },
    { t: "It is software only", sub: ["no new hardware, no new packet types, no extra control messages", "it could ship as a firmware update for acoustic modems that already exist"] },
    { t: "What I have NOT done yet", c: "A23B23", sub: ["no market-size figure: I will only quote one from a cited market report", "no sea trial: everything so far is simulation, calibrated on real ocean recordings"] },
  ], { size: 17 });

  // 6 ---------------------------------------------------------------- lit survey process
  s = slide("Literature survey: how I did it");
  bullets(s, [
    { t: "Step 1: broad scan", sub: ["155 entries (2024 to 2026): routing, MAC, localisation, security, AUVs, simulators", "125 verified against Crossref or arXiv, 29 marked do-not-cite"] },
    { t: "Step 2: focused survey, impact factor 5 or more", sub: ["50 papers in an Excel sheet: year, venue, IF, relevance, the paper's gap, how my work answers it", "re-checked today: 50 of 50 match Crossref on title, year, journal and every author"] },
    { t: "Step 3: who I compete with (2025 to 2026)", sub: ["12 Crossref queries (124 records) + every paper that cites QLFR (75) + 31 abstracts read"] },
    { t: "Step 4: every link opened", sub: ["84 links, 75 of 75 DOIs live, 1 broken free-PDF link replaced"] },
  ], { w: 6.3, size: 16 });
  await pic(s, IMG("11_excel_survey.png"), 7.2, 1.35, 5.45, 4.6, "literature_survey_IF5plus.xlsx, sheet 1 (rendered from the actual file)");

  // 7 ---------------------------------------------------------------- key papers with links
  s = slide("Key papers (click the DOI)");
  table(s, [["Paper", "Venue, year", "Why it matters to me", "Link"],
    ["DBR: depth-based routing", "Networking (LNCS), 2008", "classic baseline, implemented", { t: "10.1007/978-3-540-79549-0_7", link: "https://doi.org/10.1007/978-3-540-79549-0_7" }],
    ["QELAR: ML-based adaptive routing", "IEEE TMC, 2010", "first Q-learning underwater router", { t: "10.1109/TMC.2010.28", link: "https://doi.org/10.1109/TMC.2010.28" }],
    ["CARMA: channel-aware RL multipath", "IEEE JSAC, 2019", "RL routing with channel awareness", { t: "10.1109/JSAC.2019.2933968", link: "https://doi.org/10.1109/JSAC.2019.2933968" }],
    [{ t: "QLFR: anypath routing via Q-learning", b: true }, "IEEE IoT Journal, 2021", { t: "my base paper", b: true }, { t: "10.1109/JIOT.2020.3042901", link: "https://doi.org/10.1109/JIOT.2020.3042901" }],
    ["QLAR: Q-learning link-aware routing", "J. Mar. Sci. Eng., 2025", "recent baseline, implemented", { t: "10.3390/jmse13122374", link: "https://doi.org/10.3390/jmse13122374" }],
    ["LQ-T2OR: dual-time-scale learning OR", "IEEE TGCN, 2026", "closest competitor, not built yet", { t: "10.1109/TGCN.2026.3707821", link: "https://doi.org/10.1109/TGCN.2026.3707821" }],
    ["LQARP: link quality-aware RL routing", "IEEE IoT Journal, 2026", "same claim as mine, not built yet", { t: "10.1109/JIOT.2026.3706332", link: "https://doi.org/10.1109/JIOT.2026.3706332" }],
    ["Underwater Acoustic Channel Library", "Zenodo dataset, 2026", "real ocean recordings I used", { t: "10.5281/zenodo.21287414", link: "https://doi.org/10.5281/zenodo.21287414" }]], [0.33, 0.2, 0.25, 0.22], { size: 13, rowH: 0.42 });
  note(s, "Full list (50 + 21 to download): docs/literature_survey/literature_survey_IF5plus.xlsx. Link check: docs/literature_survey/link_check_2026-11-23.md", 5.4);

  // 8 ---------------------------------------------------------------- base paper
  s = slide("Base paper: QLFR (Zhou, Cao, Xiang, IEEE IoT Journal 2021)");
  bullets(s, [
    "Each node learns a Q-value for every shallower neighbour (reward = depth progress and remaining energy of both nodes)",
    "The top L neighbours by Q go in the packet header; candidate n waits k(n-1) seconds before forwarding",
    "If it hears a better-ranked neighbour forward first, it cancels its own copy",
    { t: "One list length L for the whole network, grown or shrunk so delivery stays near a threshold P_th", b: true },
    "Tested in their own simulator with no MAC layer (so no collisions)",
    { t: "What I did first: rebuilt it in Python from the full text", sub: ["delay within 0.005 to 0.022 s of their Fig. 6 at all 9 densities", "some constants are not given in the paper, so I had to choose them (listed in docs/01)"] },
  ], { w: 6.4, size: 16 });
  await pic(s, REPO("qlfr_repro/figures/paper_fig6_delay.png"), 7.3, 1.5, 5.3, 3.6, "their Fig. 6 (left) vs my rebuild (right)");

  // 9 ---------------------------------------------------------------- gaps
  s = slide("What the base paper leaves open (my gaps)");
  table(s, [["Gap", "Did I take it?", "How"],
    ["one global list length", "yes", "per-hop lists sized to a reliability target"],
    ["link quality never measured on data traffic", "yes", "learn it from the order of overheard forwards (no extra packets)"],
    ["no MAC, no collisions in the evaluation", "yes", "ns-3 with real acoustic MAC (ALOHA, carrier sense)"],
    ["beacons every round (45 to 53% of its energy)", "yes", "routing state in data headers, beacons every 2nd round"],
    ["no fading, no real channels", "yes", "Rician, Rayleigh and K = 9 measured at sea"],
    ["2026 competitors", "partly", "QLAR built; LQ-T2OR and LQARP need their PDFs"],
    ["voids, AUVs, sea trials", "no", "out of scope for now"]], [0.4, 0.14, 0.46], { size: 15, rowH: 0.46 });

  // 10 --------------------------------------------------------------- idea picture
  s = slide("My idea: the order of forwards tells me who got the packet");
  const cx = [1.4, 3.4, 5.4, 7.4], lab = ["c0", "c1", "c2", "c3"], col = ["C00000", "C00000", "2E7D32", "888888"];
  s.addShape(pres.shapes.OVAL, { x: 4.15, y: 4.6, w: 0.8, h: 0.8, fill: { color: "FFFFFF" }, line: { color: INK, width: 1.5 } });
  s.addText("me", { x: 4.15, y: 4.6, w: 0.8, h: 0.8, align: "center", valign: "middle", fontSize: 14, bold: true, margin: 0, isTextBox: true });
  cx.forEach((x, i) => {
    const tx = x + 0.4, left = tx < 4.55;
    // from my node (4.55, 4.6) up to the candidate's bottom (tx, 2.9); flips keep width/height positive
    s.addShape(pres.shapes.LINE, { x: Math.min(tx, 4.55), y: 2.9, w: Math.abs(tx - 4.55), h: 1.7, flipV: true, flipH: left, line: { color: LINE, width: 1, endArrowType: "triangle" } });
    s.addShape(pres.shapes.OVAL, { x, y: 2.1, w: 0.8, h: 0.8, fill: { color: "FFFFFF" }, line: { color: col[i], width: 2 } });
    s.addText(lab[i], { x, y: 2.1, w: 0.8, h: 0.8, align: "center", valign: "middle", fontSize: 14, bold: true, color: col[i], margin: 0, isTextBox: true });
  });
  s.addText("missed", { x: 0.95, y: 1.5, w: 1.7, h: 0.4, align: "center", fontSize: 13, color: "C00000", margin: 0, isTextBox: true });
  s.addText("missed", { x: 2.95, y: 1.5, w: 1.7, h: 0.4, align: "center", fontSize: 13, color: "C00000", margin: 0, isTextBox: true });
  s.addText("heard first: got it", { x: 4.6, y: 1.5, w: 2.4, h: 0.4, align: "center", fontSize: 13, color: "2E7D32", margin: 0, isTextBox: true });
  s.addText("hidden (suppressed)", { x: 6.7, y: 1.5, w: 2.2, h: 0.4, align: "center", fontSize: 13, color: "888888", margin: 0, isTextBox: true });
  bullets(s, ["c2 is the first one I hear forwarding, so it received the packet",
    "c0 and c1 rank higher. If either had it, I would have heard them first, so they missed it",
    "c3 was suppressed by c2, so I learn nothing about it (it is 'censored')",
    "No forward heard at all: everyone on the list missed it",
    { t: "Theorem 1: with perfect overhearing this estimate is exact at every rank; otherwise it can only underestimate", b: true }], { x: 9.0, y: 1.35, w: 3.7, h: 5.0, size: 14 });
  note(s, "Implemented in LaqrSim::CheckList (laqr-sim.cc, line 1563). Zero extra packets.", 6.2, MX, 8);

  // 11 --------------------------------------------------------------- novelty
  s = slide("Is this new? How I checked");
  table(s, [["Part of LAQR-E", "Closest prior work I found", "Status"],
    ["Q-learning anypath with holding times", "QLFR 2021, QELAR 2010", "not mine (base)"],
    ["link term in the Q-reward", "many 2025 to 2026 underwater papers", "not new"],
    ["list sized so 1 - prod(1 - p) >= rho", "PRO 2018 (vehicles), Naderi 2026", "new only in combination"],
    [{ t: "rank-attributed, censored implicit ACKs", b: true }, "not found in papers or patents", { t: "my core contribution", b: true, c: "2E7D32" }],
    ["beacon estimates fail under collisions, measured", "correlation known on land (Basalamah 2012)", "new for underwater"],
    ["common-mode loss floor and partial retry independence", "not found", "new (23 Nov)"]], [0.38, 0.38, 0.24], { size: 14, rowH: 0.45 });
  bullets(s, ["Searched: Crossref (155 + 124 records), every paper citing QLFR (75, Semantic Scholar), 31 abstracts read in full, a patent search (docs/09)",
    "Honest level: incremental but real. LQ-T2OR and LQARP full texts still have to confirm they do not learn from data forwards"], { y: 4.85, h: 1.5, size: 14 });

  // 12 --------------------------------------------------------------- what I built
  s = slide("What I actually built, in order");
  table(s, [["Step", "What", "Outcome"],
    ["1", "Python rebuild of QLFR + 4 baselines (DBR, EEDBR, DVOR, QELAR)", "matches the paper's delay; 11 unit tests"],
    ["2", "First design (Double Q, void penalty, adaptive list) + ablation", "only the adaptive list helps; Double Q dropped"],
    ["3", "LAQR v1 in Python", "+6.9 points, 1.47x lifetime (no MAC)"],
    ["4", "Port to ns-3.44 (C++), real acoustic PHY, MAC and energy model", "LAQR v1 loses 23 to 45 points: estimates wrong"],
    ["5", "Rank-attributed estimator (LAQR-CA) + bias correction (LAQR-CB)", "gap closed; checked on 7.3 M ground-truth samples"],
    ["6", "LAQR-E: data headers, sparse beacons, link survival, one retry", "never worse than QLFR in 64 comparisons"],
    ["7", "QLAR re-implemented, fading added, real ocean channels", "beats QLAR in all 64; never worse at measured fading"],
    ["8", "23 Nov: loss floor, retry test, spurious-retry suppression", "2 to 10% less energy for every protocol"]], [0.06, 0.52, 0.42], { size: 13, rowH: 0.44 });

  // 13 --------------------------------------------------------------- tech stack
  s = slide("Tech stack and tools");
  table(s, [["What", "Tool"],
    ["Network simulator", "ns-3.44, UAN module (C++20), my program laqr-sim.cc (2,200+ lines)"],
    ["Build", "CMake + Ninja; GCC on Linux, Apple Clang 21 on my MacBook (arm64)"],
    ["Base-paper rebuild, analysis, plots", "Python 3 with numpy, pandas, matplotlib; pytest for tests"],
    ["Live viewer and video", "browser viewer (HTML/JS), ns-3 NetAnim, ffmpeg"],
    ["Real ocean data", "Underwater Acoustic Channel Library (Zenodo), uwa-channels toolbox"],
    ["Literature", "Excel (openpyxl), Crossref and Semantic Scholar APIs for checking"],
    ["Paper", "LaTeX (IEEEtran) on Overleaf; Tectonic locally"],
    ["Version control", "Git, private GitHub repository (98 + 9 commits)"]], [0.34, 0.66], { w: 6.2, size: 12, rowH: 0.48 });
  await pic(s, IMG("01_stack.png"), 7.1, 1.35, 5.55, 4.6, "versions on my MacBook (terminal)");

  // 14 --------------------------------------------------------------- build
  s = slide("Setting it up on my MacBook");
  bullets(s, ["ns-3's own ./ns3 script crashed with Python 3.15, so I configure with CMake directly:"], { h: 0.6, size: 16 });
  s.addText("cmake -S . -B cmake-cache -G Ninja -DCMAKE_BUILD_TYPE=Release \\\n  \"-DNS3_ENABLED_MODULES=core;network;mobility;energy;uan;propagation;netanim\"\ncmake --build cmake-cache -j 10", { x: MX, y: 1.95, w: W - 2 * MX, h: 0.95, fontFace: "Courier New", fontSize: 13, color: INK, fill: { color: SOFT }, margin: 6, isTextBox: true });
  await pic(s, IMG("02_build.png"), MX, 3.15, 11.9, 1.4, "rebuilding my program after an edit (real output)");
  bullets(s, ["My program is linked into ns-3's scratch folder, so one rebuild takes a few seconds",
    "Python tools in a virtual environment (numpy, pandas, matplotlib, pytest, openpyxl)"], { y: 5.25, h: 1.2, size: 15 });

  // 15 --------------------------------------------------------------- code
  s = slide("The core of the estimator in my code");
  await pic(s, IMG("10_code.png"), MX, 1.3, 7.6, 4.9, "laqr-sim.cc, lines 1562 to 1585");
  bullets(s, ["CheckList runs when my listening timer expires after a broadcast",
    "It finds the rank m of the first candidate I heard forwarding",
    "Ranks above m get a failure record, rank m a success, ranks below m nothing",
    "Each record updates an average (rate 0.2) that sizes the next list",
    "Sinks never forward, so they are skipped"], { x: 8.6, w: 4.1, size: 15 });

  // 16 --------------------------------------------------------------- run
  s = slide("Running one simulation");
  await pic(s, IMG("03_run_laqre.png"), MX, 1.3, 11.9, 1.6, null);
  await pic(s, IMG("04_run_qlfr.png"), MX, 3.0, 11.9, 1.2, "same network, same seed: my protocol (top) and the base paper (bottom)");
  bullets(s, ["300 nodes, 5 sources, 50 rounds of 20 s, seed 0",
    { t: "Delivery: 94.8% for LAQR-E vs 81.2% for QLFR", b: true },
    "Beacons: 7,625 vs 15,250 (half), because routing state rides in data headers",
    "One run is only an example: every result in the paper is 10 seeds, paired, with 95% confidence intervals"], { y: 4.75, h: 1.7, size: 15 });

  // 17 --------------------------------------------------------------- viewer
  s = slide("Watching it run");
  await pic(s, IMG("12_sim_frame.png"), MX, 1.25, 8.3, 4.7, "frame from ns3_simulation.mp4 (replay of a real ns-3 run)");
  bullets(s, ["Three panels: QLFR, my first version, my collision-aware version, on the same network",
    "Rings are acoustic transmissions spreading at 1,500 m/s",
    "Sources sit on the sea floor (red), sinks on the surface (blue)",
    "There is also a live mode: ns-3 runs in real time and the browser draws each packet"], { x: 9.2, w: 3.5, size: 14 });

  // 18 --------------------------------------------------------------- correctness
  s = slide("How I know the simulator is right");
  await pic(s, IMG("05_validate.png"), MX, 1.3, 6.0, 1.0, null);
  await pic(s, IMG("06_tests.png"), MX, 2.55, 6.0, 1.3, "re-run today on my MacBook");
  bullets(s, [{ t: "54 of 54 physics checks", sub: ["Thorp absorption, noise, timing and energy against textbook formulas", "fading against Monte Carlo"] },
    { t: "Theorem 1 checked by Monte Carlo", sub: ["200 random set-ups, within 3.44 standard errors"] },
    { t: "Base-paper rebuild: 11 unit tests" },
    { t: "Ground truth inside ns-3", sub: ["I log which neighbours really decoded each packet and compare with my estimates"] }], { x: 7.1, w: 5.6, size: 15 });

  // 19 --------------------------------------------------------------- dataset
  s = slide("Dataset: real ocean channels");
  table(s, [["Recording", "Where", "Rician K", "Deepest 1% fade"],
    ["black", "Mariana Trench, 8.7 km", "about 3800", "-0.2 dB"],
    ["red_1", "Singapore, 0.1 to 0.4 km", "35 (lowest 9)", "-2.3 dB"],
    ["blue_1", "North Atlantic, 3 to 7 km", "39 (25 to 75)", "-2.3 dB"],
    ["Rayleigh (my stress test)", "model", "0", "-20 dB"]], [0.26, 0.34, 0.2, 0.2], { w: 7.6, size: 14, rowH: 0.45 });
  bullets(s, ["Real fading is mild, so Rayleigh is a stress test, not normal conditions",
    "I re-ran every protocol at K = 9, the worst value measured: LAQR-E was never worse than any baseline"], { y: 3.85, w: 7.6, h: 1.6, size: 15 });
  s.addText([{ text: "Links\n", options: { bold: true, color: INK } },
    { text: "Data (Zenodo)", options: { color: BLUE, hyperlink: { url: "https://doi.org/10.5281/zenodo.21287414" }, breakLine: true } },
    { text: "Paper (arXiv 2609.03207)", options: { color: BLUE, hyperlink: { url: "https://arxiv.org/abs/2609.03207" }, breakLine: true } },
    { text: "Toolbox (github.com/uwa-channels)", options: { color: BLUE, hyperlink: { url: "https://github.com/uwa-channels" }, breakLine: true } },
    { text: " ", options: { breakLine: true } },
    { text: "Licence CC BY 4.0. A small sample with credit is in data/uwa_channels_sample/.", options: { color: GREY } }],
    { x: 8.7, y: 1.4, w: 3.9, h: 3.2, fontSize: 14, valign: "top", fill: { color: SOFT }, margin: 8, isTextBox: true });

  // 20 --------------------------------------------------------------- results table
  s = slide("Results: delivery without fading (held-out seeds 0 to 9)");
  table(s, [["Scenario", "LAQR-E", "LAQR-E (rho 0.995)", "QLFR", "QLFR+R", "QLFR-SR", "QLAR"],
    ["Density, spread-out", "0.915", { t: "0.930", b: true }, "0.800", "0.880", "0.880", "0.472"],
    ["Density, simultaneous", "0.888", { t: "0.906", b: true }, "0.703", "0.862", "0.864", "0.478"],
    ["1 source", "0.954", { t: "0.984", b: true }, "0.952", "0.948", "0.896", "0.608"],
    ["2 sources", "0.961", { t: "0.993", b: true }, "0.894", "0.931", "0.892", "0.590"],
    ["5 sources", "0.950", { t: "0.965", b: true }, "0.844", "0.896", "0.902", "0.538"],
    ["10 sources", "0.812", { t: "0.825", b: true }, "0.615", "0.791", "0.816", "0.361"],
    ["1 m/s", "0.972", { t: "0.983", b: true }, "0.860", "0.904", "0.898", "0.823"],
    ["5 m/s", "0.930", { t: "0.950", b: true }, "0.853", "0.899", "0.894", "0.444"]], [0.25, 0.12, 0.16, 0.11, 0.12, 0.12, 0.12], { size: 14, rowH: 0.4 });
  bullets(s, ["QLFR+R and QLFR-SR are the base paper given my retry (and my sparse beacons): the strongest baselines I could build",
    "320 paired comparisons in total; after Holm correction the only losses left (7) are under Rayleigh fading"], { y: 5.2, h: 1.2, size: 14 });

  // 21 --------------------------------------------------------------- results figure
  s = slide("All protocols, all channels");
  await pic(s, REPO("docs/personal/img/fig9_final_pdr.png"), MX, 1.3, 11.9, 4.4, "paper Fig. 9: no fading (held-out and fresh seeds), K = 5, measured K = 9, Rayleigh");
  note(s, "Costs I report: up to 2 s more delay, and under heavy load the busiest node's battery runs out sooner (0.69 to 0.84 of QLFR).", 6.4);

  // 22-23 ------------------------------------------------------------ problems
  s = slide("Problems I ran into, and what I did (1/2)");
  table(s, [["Problem", "How I found it", "What I did"],
    ["My first ns-3 'win' was fake: 10 s rounds cut off packets in flight (541 cut for QLFR, 18 for mine)", "audit before believing the result", "20 s rounds, no cancelling; re-ran 600 runs; kept old files"],
    ["Beacon-based link estimates fail with real collisions (-23 to -45 points)", "diagnosis with forced list length 8", "new estimator from overheard data forwards"],
    ["Raw estimate biased by -0.2", "7.3 M ground-truth samples", "proved why (Theorem 1), corrected with beacon counters"],
    ["Paper's holding step 0.05 s too short for sound", "timing check", "k = 0.15 s (airtime + propagation)"],
    ["UanMacRc cannot run several sinks", "it aborts in ns-3", "documented, not used"]], [0.42, 0.24, 0.34], { size: 13, rowH: 0.62 });

  s = slide("Problems I ran into, and what I did (2/2)");
  table(s, [["Problem", "How I found it", "What I did"],
    ["QLAR looped (0.4% delivery)", "debugging its own scenario: 1 source gave 100%", "advance-only actions, in its favour"],
    ["Colliding senders retried at the same moment and collided again", "same QLAR diagnosis", "random retry delay U(0,1) s for every protocol"],
    ["Long background runs killed (2 h limit, container restart)", "missing rows", "resumable scripts (RESUME=1), every row checked"],
    ["On my Mac the exact numbers differ from Linux", "regression test failed", "random number libraries differ; showed conclusions agree (41/48, no new losses)"],
    ["Half my retries were unnecessary (47 to 74%)", "ground truth on retries (23 Nov)", "cancel a retry once a shallower node is heard sending the packet"],
    ["A survey link had a broken certificate", "opened all 84 links", "replaced with the working university link"]], [0.38, 0.27, 0.35], { size: 13, rowH: 0.62 });

  // 24 --------------------------------------------------------------- reproducibility
  s = slide("Can someone else reproduce it? I tried on a second machine");
  await pic(s, IMG("07_platform.png"), MX, 1.3, 11.9, 1.3, "my MacBook vs the original Linux runs (same scenarios and seeds)");
  bullets(s, ["Delivery differs by 0.40 points on average (max 2.1) across 72 cells",
    "41 of 48 delivery verdicts and 40 of 48 energy verdicts are identical; the rest are borderline 'same' vs 'better'",
    "No comparison flips to a loss",
    "Everything is scripted: one script per experiment, one report per results file, a regression test on Linux",
    "All work is in Git with a dated message per step (right)"], { y: 3.05, w: 5.4, h: 3.4, size: 15 });
  await pic(s, IMG("09_git.png"), 6.3, 3.05, 6.35, 3.3, null);

  // 25 --------------------------------------------------------------- paper
  s = slide("Where the paper is");
  await pic(s, IMG("13_paper_p1.png"), MX, 1.25, 3.7, 5.0, "page 1");
  await pic(s, IMG("14_paper_secL.png"), 4.6, 1.25, 3.7, 5.0, "new Sec. L (23 Nov)");
  bullets(s, ["IEEE journal format, 16 pages, 47 references, compiles cleanly",
    "Overleaf project ready to upload",
    "Six contributions, all with numbers and confidence intervals",
    "I am not rushing it: the work has to be solid first"], { x: 8.6, w: 4.1, size: 15 });

  // 26 --------------------------------------------------------------- status
  s = slide("Honest status and what is left");
  bullets(s, [
    { t: "Solid now", sub: ["method, theorem, ground truth, evaluation design, reproduction on a second machine", "good enough for Computer Networks, Ad Hoc Networks or IEEE Sensors Journal"] },
    { t: "Not yet enough for IEEE IoT Journal / TGCN", c: "A23B23", sub: ["LQ-T2OR and LQARP (2026) are not implemented: I need their PDFs (college IEEE login)", "per-hop sizing alone never beats the best fixed list length; I want a rule that uses the loss floor"] },
    { t: "Next, in this order", sub: ["1. get the two PDFs and build both baselines", "2. floor-aware list rule (development seeds first)", "3. fading that lasts seconds, like the sea recordings", "4. only then rewrite the paper's storyline"] },
  ], { size: 17 });

  await pres.writeFile({ fileName: OUT });
  console.log("wrote", OUT, n, "slides");
})();
