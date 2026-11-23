// Builds the personal study deck (docs/personal/LAQR_Personal_Study_Deck.pptx): the whole project, the literature
// survey, the base paper, the gaps, everything built and found, and the implementation details.
// Derived from build_review_decks.js (same theme and slide builders) plus divider, chart and code slides.
// Content: scripts/personal_deck_content.js. Usage: PPTX_SKILL=<pptx skill dir> node scripts/build_personal_deck.js
const path = require("path");
const fs = require("fs");
const pptxgen = require("pptxgenjs");
const sharp = require("sharp");

const SKILL = process.env.PPTX_SKILL || "";
const { applyTheme } = require(path.join(SKILL, "scripts/apply_theme.js"));

const ROOT = path.resolve(__dirname, "..");
const OUT = path.join(ROOT, "docs/personal");
fs.mkdirSync(OUT, { recursive: true });

const THEME = {
  name: "Abyss Sonar",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "14232E", lt1: "FFFFFF", dk2: "0B2A3C", lt2: "E6F2F3",
    accent1: "0E8C99", accent2: "F28C38", accent3: "3B6E8F",
    accent4: "8FCFD1", accent5: "C0392B", accent6: "6B7B86",
    hlink: "0E8C99", folHlink: "3B6E8F",
  },
};
const HEX = THEME.colors;
const W = 13.333, H = 7.5, MX = 0.6;

const img = (p) => path.join(ROOT, p);
async function dims(p) {
  const m = await sharp(img(p)).metadata();
  return { w: m.width, h: m.height };
}
async function fit(p, x, y, w, h) {
  const d = await dims(p);
  const r = Math.min(w / d.w, h / d.h);
  const iw = d.w * r, ih = d.h * r;
  return { path: img(p), x: x + (w - iw) / 2, y: y + (h - ih) / 2, w: iw, h: ih };
}

function makeDeck(review) {
  const pres = new pptxgen();
  pres.layout = "LAYOUT_WIDE";
  pres.author = "Amritha S";
  pres.title = review.title;
  pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
  const C = pres.SchemeColor;
  const footer = "Amritha S  ·  LAQR capstone  ·  personal study deck";

  pres.defineSlideMaster({
    title: "TITLE_DARK",
    background: { color: C.text2 },
    objects: [
      { placeholder: { options: { name: "kicker", type: "body", x: MX, y: 1.25, w: 12, h: 0.5, fontSize: 16, bold: true, color: C.accent4, charSpacing: 2 }, text: "" } },
      { placeholder: { options: { name: "title", type: "title", x: MX, y: 1.85, w: 11.5, h: 2.3, fontSize: 40, bold: true, color: C.background1, fontFace: THEME.headFontFace, valign: "top", align: "left" }, text: "" } },
      { placeholder: { options: { name: "subtitle", type: "body", x: MX, y: 4.3, w: 11, h: 1.0, fontSize: 18, color: C.background2, valign: "top" }, text: "" } },
      { placeholder: { options: { name: "author", type: "body", x: MX, y: 6.0, w: 11, h: 0.8, fontSize: 14, color: C.accent4, valign: "top" }, text: "" } },
    ],
  });
  pres.defineSlideMaster({
    title: "CONTENT",
    background: { color: C.background1 },
    margin: [0.5, 0.6, 0.7, 0.6],
    objects: [
      { placeholder: { options: { name: "title", type: "title", x: MX, y: 0.35, w: W - 2 * MX, h: 0.9, fontSize: 30, bold: true, color: C.text2, fontFace: THEME.headFontFace, valign: "middle", align: "left" }, text: "" } },
      { text: { text: footer, options: { x: MX, y: H - 0.5, w: 8, h: 0.3, fontSize: 10, color: C.accent6, margin: 0 } } },
    ],
    slideNumber: { x: W - MX - 0.6, y: H - 0.5, w: 0.6, h: 0.3, fontSize: 10, color: C.accent6, align: "right" },
  });
  pres.defineSlideMaster({
    title: "CLOSING_DARK",
    background: { color: C.text2 },
    objects: [
      { placeholder: { options: { name: "title", type: "title", x: MX, y: 0.6, w: 12, h: 1.0, fontSize: 34, bold: true, color: C.background1, fontFace: THEME.headFontFace, align: "left" }, text: "" } },
    ],
  });
  return { pres, C };
}

// ---------- slide builders ----------
function ping(slide, C, x, y, d, label, fill) {
  slide.addShape("ellipse", { x, y, w: d, h: d, fill: { color: fill || C.accent1 }, line: { color: fill || C.accent1 }, objectName: "ping" });
  slide.addText(String(label), { x, y, w: d, h: d, align: "center", valign: "middle", fontSize: d > 0.6 ? 18 : 13, bold: true, color: C.background1, margin: 0, isTextBox: true });
}

const B = {
  title(d, s, sec) {
    const sl = d.pres.addSlide({ masterName: "TITLE_DARK", sectionTitle: sec });
    sl.addText(s.kicker, { placeholder: "kicker" });
    sl.addText(s.title, { placeholder: "title" });
    sl.addText(s.subtitle, { placeholder: "subtitle" });
    sl.addText(s.author || "Amritha S  ·  Final-year capstone project", { placeholder: "author" });
    // sonar rings motif
    [2.6, 1.9, 1.2].forEach((r, i) => sl.addShape("ellipse", { x: W - 1.2 - r, y: H - 1.1 - r, w: 2 * r, h: 2 * r, fill: { color: d.C.text2 }, line: { color: d.C.accent1, width: 1.5, transparency: 30 + 20 * i }, objectName: "sonar ring" }));
    sl.addShape("ellipse", { x: W - 1.35, y: H - 1.25, w: 0.3, h: 0.3, fill: { color: d.C.accent2 }, line: { color: d.C.accent2 }, objectName: "node" });
    if (s.notes) sl.addNotes(s.notes);
  },
  bulletsImage(d, s, sec) {
    const sl = d.pres.addSlide({ masterName: "CONTENT", sectionTitle: sec });
    sl.addText(s.title, { placeholder: "title" });
    const tw = s.img ? 5.6 : W - 2 * MX;
    sl.addText(s.bullets.map((b, i) => (typeof b === "string" ? { text: b, options: { bullet: true, breakLine: i < s.bullets.length - 1 } } : { text: b.t, options: { bullet: true, bold: !!b.bold, breakLine: i < s.bullets.length - 1 } })),
      { x: MX, y: 1.45, w: tw, h: 5.3, fontSize: 17, color: d.C.text1, valign: "top", paraSpaceAfter: 10, isTextBox: true });
    if (s.img) {
      sl.addImage(Object.assign(s._fit, { altText: s.caption || s.title }));
      if (s.caption) sl.addText(s.caption, { x: 6.6, y: 6.45, w: W - 6.6 - MX, h: 0.4, fontSize: 11, italic: true, color: d.C.accent6, margin: 0, isTextBox: true });
    }
    if (s.notes) sl.addNotes(s.notes);
  },
  stats(d, s, sec) {
    const sl = d.pres.addSlide({ masterName: "CONTENT", sectionTitle: sec });
    sl.addText(s.title, { placeholder: "title" });
    const n = s.stats.length, gap = 0.35, cw = (W - 2 * MX - gap * (n - 1)) / n, y = s.lead ? 2.35 : 1.7;
    if (s.lead) sl.addText(s.lead, { x: MX, y: 1.35, w: W - 2 * MX, h: 0.7, fontSize: 18, color: d.C.text1, margin: 0, isTextBox: true });
    s.stats.forEach((st, i) => {
      const x = MX + i * (cw + gap);
      sl.addShape("roundRect", { x, y, w: cw, h: 3.0, rectRadius: 0.12, fill: { color: d.C.background2 }, line: { color: d.C.background2 }, objectName: "stat card" });
      sl.addText(st.v, { x: x + 0.2, y: y + 0.3, w: cw - 0.4, h: 1.3, fontSize: st.v.length > 7 ? 36 : 54, bold: true, color: st.bad ? d.C.accent5 : d.C.accent1, fontFace: THEME.headFontFace, align: "left", valign: "middle", margin: 0, isTextBox: true });
      sl.addText(st.l, { x: x + 0.2, y: y + 1.65, w: cw - 0.4, h: 1.2, fontSize: 16, color: d.C.text1, valign: "top", margin: 0, isTextBox: true });
    });
    if (s.note) sl.addText(s.note, { x: MX, y: y + 3.3, w: W - 2 * MX, h: 1.1, fontSize: 15, color: d.C.text1, valign: "top", margin: 0, isTextBox: true });
    if (s.notes) sl.addNotes(s.notes);
  },
  table(d, s, sec) {
    const sl = d.pres.addSlide({ masterName: "CONTENT", sectionTitle: sec });
    sl.addText(s.title, { placeholder: "title" });
    const fs = s.fontSize || 16;
    const rows = s.rows.map((r, ri) => r.map((c) => {
      const txt = typeof c === "object" ? c.t : c;
      const o = { fontSize: fs, color: d.C.text1, valign: "middle", margin: [4, 6, 4, 6] };
      if (ri === 0) Object.assign(o, { bold: true, color: d.C.background1, fill: { color: d.C.text2 } });
      else if (ri % 2 === 0) o.fill = { color: d.C.background2 };
      if (typeof c === "object") { if (c.good) Object.assign(o, { bold: true, color: d.C.accent1 }); if (c.bad) Object.assign(o, { bold: true, color: d.C.accent5 }); if (c.b) o.bold = true; }
      return { text: txt, options: o };
    }));
    const tw = W - 2 * MX;
    const avail = (s.noteY || 6.0) - 1.45 - 0.25;
    sl.addTable(rows, { x: MX, y: 1.45, w: tw, rowH: Math.min(0.62, avail / rows.length), colW: s.colW.map((f) => f * tw), border: { type: "solid", pt: 0.5, color: "C9DCDF" }, autoPage: false });
    if (s.note) sl.addText(s.note, { x: MX, y: s.noteY || 6.0, w: tw, h: 0.75, fontSize: 14, italic: true, color: d.C.text1, valign: "top", margin: 0, isTextBox: true });
    if (s.notes) sl.addNotes(s.notes);
  },
  cards(d, s, sec) {
    const sl = d.pres.addSlide({ masterName: "CONTENT", sectionTitle: sec });
    sl.addText(s.title, { placeholder: "title" });
    const n = s.cards.length, cols = n <= 3 ? n : n === 4 ? 2 : 3, rows = Math.ceil(n / cols);
    const gap = 0.35, cw = (W - 2 * MX - gap * (cols - 1)) / cols, top = 1.5, ch = (5.25 - gap * (rows - 1)) / rows;
    s.cards.forEach((c, i) => {
      const x = MX + (i % cols) * (cw + gap), y = top + Math.floor(i / cols) * (ch + gap);
      sl.addShape("roundRect", { x, y, w: cw, h: ch, rectRadius: 0.12, fill: { color: d.C.background2 }, line: { color: d.C.background2 }, objectName: "card" });
      ping(sl, d.C, x + 0.25, y + 0.25, 0.55, c.k || i + 1, c.bad ? d.C.accent5 : c.warm ? d.C.accent2 : null);
      sl.addText(c.h, { x: x + 0.95, y: y + 0.15, w: cw - 1.15, h: 0.9, fontSize: cw < 4.5 ? 18 : 20, bold: true, color: d.C.text2, valign: "middle", margin: 0, isTextBox: true });
      sl.addText(c.t, { x: x + 0.25, y: y + 1.2, w: cw - 0.5, h: ch - 1.35, fontSize: n > 4 ? 16 : 18, color: d.C.text1, valign: "top", margin: 0, isTextBox: true });
    });
    if (s.notes) sl.addNotes(s.notes);
  },
  flow(d, s, sec) {
    const sl = d.pres.addSlide({ masterName: "CONTENT", sectionTitle: sec });
    sl.addText(s.title, { placeholder: "title" });
    const n = s.steps.length, gap = 0.3, cw = (W - 2 * MX - gap * (n - 1)) / n, y = 2.0;
    if (s.lead) sl.addText(s.lead, { x: MX, y: 1.3, w: W - 2 * MX, h: 0.55, fontSize: 17, color: d.C.text1, margin: 0, isTextBox: true });
    s.steps.forEach((st, i) => {
      const x = MX + i * (cw + gap);
      ping(sl, d.C, x, y, 0.7, st.k || i + 1, st.warm ? d.C.accent2 : null);
      if (i < n - 1) sl.addShape("line", { x: x + 0.8, y: y + 0.35, w: cw + gap - 0.9, h: 0, line: { color: d.C.accent4, width: 2, endArrowType: "triangle" }, objectName: "arrow" });
      sl.addText(st.h, { x, y: y + 0.9, w: cw, h: 0.8, fontSize: 19, bold: true, color: d.C.text2, valign: "top", margin: 0, isTextBox: true });
      sl.addText(st.t, { x, y: y + 1.75, w: cw, h: 2.9, fontSize: n > 4 ? 15 : 17, color: d.C.text1, valign: "top", margin: 0, isTextBox: true });
    });
    if (s.note) sl.addText(s.note, { x: MX, y: 6.15, w: W - 2 * MX, h: 0.6, fontSize: 15, italic: true, color: d.C.text1, margin: 0, isTextBox: true });
    if (s.notes) sl.addNotes(s.notes);
  },
  figure(d, s, sec) {
    const sl = d.pres.addSlide({ masterName: "CONTENT", sectionTitle: sec });
    sl.addText(s.title, { placeholder: "title" });
    sl.addImage(Object.assign(s._fit, { altText: s.caption || s.title }));
    if (s.takeaway) {
      sl.addShape("roundRect", { x: s._side, y: 1.6, w: W - MX - s._side, h: 4.6, rectRadius: 0.12, fill: { color: d.C.background2 }, line: { color: d.C.background2 }, objectName: "takeaway card" });
      sl.addText(s.takeaway.map((b, i) => ({ text: b, options: { bullet: true, breakLine: i < s.takeaway.length - 1 } })), { x: s._side + 0.25, y: 1.8, w: W - MX - s._side - 0.5, h: 4.2, fontSize: 16, color: d.C.text1, valign: "top", paraSpaceAfter: 10, isTextBox: true });
    }
    if (s.caption) sl.addText(s.caption, { x: MX, y: 6.5, w: W - 2 * MX, h: 0.35, fontSize: 11, italic: true, color: d.C.accent6, margin: 0, isTextBox: true });
    if (s.notes) sl.addNotes(s.notes);
  },
  compare(d, s, sec) {
    const sl = d.pres.addSlide({ masterName: "CONTENT", sectionTitle: sec });
    sl.addText(s.title, { placeholder: "title" });
    const cw = (W - 2 * MX - 0.4) / 2;
    [s.left, s.right].forEach((col, i) => {
      const x = MX + i * (cw + 0.4);
      sl.addShape("roundRect", { x, y: 1.5, w: cw, h: 4.6, rectRadius: 0.12, fill: { color: i === 0 ? d.C.background2 : d.C.text2 }, line: { color: i === 0 ? d.C.background2 : d.C.text2 }, objectName: "column" });
      sl.addText(col.h, { x: x + 0.3, y: 1.65, w: cw - 0.6, h: 0.7, fontSize: 22, bold: true, color: i === 0 ? d.C.text2 : d.C.accent4, valign: "middle", margin: 0, isTextBox: true });
      sl.addText(col.items.map((b, j) => ({ text: b, options: { bullet: true, breakLine: j < col.items.length - 1 } })), { x: x + 0.3, y: 2.45, w: cw - 0.6, h: 3.5, fontSize: 18, color: i === 0 ? d.C.text1 : d.C.background1, valign: "top", paraSpaceAfter: 10, isTextBox: true });
    });
    if (s.note) sl.addText(s.note, { x: MX, y: 6.3, w: W - 2 * MX, h: 0.5, fontSize: 15, italic: true, color: d.C.text1, margin: 0, isTextBox: true });
    if (s.notes) sl.addNotes(s.notes);
  },
  closing(d, s, sec) {
    const sl = d.pres.addSlide({ masterName: "CLOSING_DARK", sectionTitle: sec });
    sl.addText(s.title, { placeholder: "title" });
    const cw = (W - 2 * MX - 0.4) / 2;
    [s.left, s.right].forEach((col, i) => {
      const x = MX + i * (cw + 0.4);
      sl.addText(col.h, { x, y: 1.9, w: cw, h: 0.6, fontSize: 20, bold: true, color: i === 0 ? d.C.accent4 : d.C.accent2, margin: 0, isTextBox: true });
      sl.addText(col.items.map((b, j) => ({ text: b, options: { bullet: true, breakLine: j < col.items.length - 1 } })), { x, y: 2.6, w: cw, h: 3.9, fontSize: 18, color: d.C.background1, valign: "top", paraSpaceAfter: 10, isTextBox: true });
    });
    sl.addText("Questions?", { x: MX, y: 6.55, w: 6, h: 0.5, fontSize: 18, italic: true, color: d.C.accent4, margin: 0, isTextBox: true });
    if (s.notes) sl.addNotes(s.notes);
  },
};

// ---------- extra slide builders for the personal deck ----------
Object.assign(B, {
  divider(d, s, sec) {
    const sl = d.pres.addSlide({ masterName: "CLOSING_DARK", sectionTitle: sec });
    sl.addText(s.title, { placeholder: "title" });
    ping(sl, d.C, MX, 2.1, 1.1, s.k, d.C.accent2);
    sl.addText(s.lead, { x: MX + 1.5, y: 2.05, w: W - 2 * MX - 1.5, h: 1.3, fontSize: 22, color: d.C.background1, valign: "middle", margin: 0, isTextBox: true });
    if (s.items) sl.addText(s.items.map((b, j) => ({ text: b, options: { bullet: true, breakLine: j < s.items.length - 1 } })),
      { x: MX + 1.5, y: 3.7, w: W - 2 * MX - 1.5, h: 3.0, fontSize: 18, color: d.C.background2, valign: "top", paraSpaceAfter: 8, isTextBox: true });
    [2.2, 1.6, 1.0].forEach((r, i) => sl.addShape("ellipse", { x: W - 0.9 - r, y: H - 0.8 - r, w: 2 * r, h: 2 * r, fill: { color: d.C.text2 }, line: { color: d.C.accent1, width: 1.25, transparency: 35 + 20 * i }, objectName: "sonar ring" }));
    if (s.notes) sl.addNotes(s.notes);
  },
  chart(d, s, sec) {
    const sl = d.pres.addSlide({ masterName: "CONTENT", sectionTitle: sec });
    sl.addText(s.title, { placeholder: "title" });
    const cw = s.takeaway ? 7.7 : W - 2 * MX;
    const data = s.series.map((x) => ({ name: x.name, labels: s.labels, values: x.values }));
    const palette = [HEX.accent1, HEX.accent2, HEX.accent3, HEX.accent5, HEX.accent4, HEX.accent6];
    const opts = {
      x: MX, y: 1.45, w: cw, h: 4.95, objectName: "chart",
      chartColors: s.colors || palette.slice(0, s.series.length),
      showLegend: s.series.length > 1, legendPos: "b", legendFontSize: 12, legendFontFace: "+mn-lt", legendColor: HEX.dk1,
      catAxisLabelColor: HEX.dk1, valAxisLabelColor: HEX.dk1, catAxisLabelFontSize: 12, valAxisLabelFontSize: 12,
      catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt",
      valGridLine: { color: "D5E3E5", size: 0.75 }, catGridLine: { style: "none" },
      showValAxisTitle: !!s.yTitle, valAxisTitle: s.yTitle || "", valAxisTitleFontSize: 12, valAxisTitleColor: HEX.dk1, valAxisTitleFontFace: "+mn-lt",
      showCatAxisTitle: !!s.xTitle, catAxisTitle: s.xTitle || "", catAxisTitleFontSize: 12, catAxisTitleColor: HEX.dk1, catAxisTitleFontFace: "+mn-lt",
      valAxisMinVal: s.yMin, valAxisMaxVal: s.yMax, valAxisLabelFormatCode: s.fmt || "0.00",
      showValue: !!s.showValue, dataLabelPosition: "outEnd", dataLabelFontSize: 11, dataLabelColor: HEX.dk1, dataLabelFormatCode: s.fmt || "0.00", dataLabelFontFace: "+mn-lt",
    };
    if (s.kind === "line") Object.assign(opts, { lineSize: 2.5, lineDataSymbol: "circle", lineDataSymbolSize: 7 });
    if (s.kind === "bar") Object.assign(opts, { barDir: "col", barGapWidthPct: 60 });
    sl.addChart(s.kind === "line" ? d.pres.charts.LINE : d.pres.charts.BAR, data, opts);
    if (s.takeaway) {
      const x = MX + cw + 0.35;
      sl.addShape("roundRect", { x, y: 1.5, w: W - MX - x, h: 4.85, rectRadius: 0.12, fill: { color: d.C.background2 }, line: { color: d.C.background2 }, objectName: "takeaway card" });
      sl.addText(s.takeaway.map((b, i) => ({ text: b, options: { bullet: true, breakLine: i < s.takeaway.length - 1 } })), { x: x + 0.25, y: 1.7, w: W - MX - x - 0.5, h: 4.5, fontSize: 15, color: d.C.text1, valign: "top", paraSpaceAfter: 8, isTextBox: true });
    }
    if (s.caption) sl.addText(s.caption, { x: MX, y: 6.55, w: W - 2 * MX, h: 0.35, fontSize: 11, italic: true, color: d.C.accent6, margin: 0, isTextBox: true });
    if (s.notes) sl.addNotes(s.notes);
  },
  code(d, s, sec) {
    const sl = d.pres.addSlide({ masterName: "CONTENT", sectionTitle: sec });
    sl.addText(s.title, { placeholder: "title" });
    const cw = s.side ? 7.6 : W - 2 * MX;
    sl.addShape("roundRect", { x: MX, y: 1.45, w: cw, h: 5.0, rectRadius: 0.1, fill: { color: d.C.text2 }, line: { color: d.C.text2 }, objectName: "code block" });
    sl.addText(s.code.join("\n"), { x: MX + 0.25, y: 1.6, w: cw - 0.5, h: 4.7, fontFace: "Courier New", fontSize: s.fontSize || 13, color: d.C.background2, valign: "top", margin: 0, isTextBox: true });
    if (s.side) {
      const x = MX + cw + 0.35;
      sl.addText(s.side.map((b, i) => (typeof b === "string" ? { text: b, options: { bullet: true, breakLine: i < s.side.length - 1 } } : { text: b.t, options: { bullet: true, bold: true, color: d.C.text2, breakLine: i < s.side.length - 1 } })),
        { x, y: 1.45, w: W - MX - x, h: 5.0, fontSize: 15, color: d.C.text1, valign: "top", paraSpaceAfter: 8, isTextBox: true });
    }
    if (s.caption) sl.addText(s.caption, { x: MX, y: 6.6, w: W - 2 * MX, h: 0.35, fontSize: 11, italic: true, color: d.C.accent6, margin: 0, isTextBox: true });
    if (s.notes) sl.addNotes(s.notes);
  },
});

async function prepare(s) {
  if (s.type === "bulletsImage" && s.img) s._fit = await fit(s.img, 6.6, 1.5, W - 6.6 - MX, 4.85);
  if (s.type === "figure") {
    const side = s.takeaway ? 8.6 : W - MX;
    s._fit = await fit(s.img, MX, 1.5, side - MX - (s.takeaway ? 0.3 : 0), 4.9);
    s._side = s._fit.x + s._fit.w + 0.35;
  }
}

(async () => {
  const deck = require("./personal_deck_content.js");
  const d = makeDeck(deck);
  let sec = "Opening";
  for (const s of deck.slides) {
    if (s.section) { d.pres.addSection({ title: s.section }); sec = s.section; }
    await prepare(s);
    B[s.type](d, s, sec);
  }
  const file = path.join(OUT, deck.file);
  await d.pres.writeFile({ fileName: file });
  await applyTheme(file, THEME);
  console.log("wrote", file, `(${deck.slides.length} slides)`);
})();
