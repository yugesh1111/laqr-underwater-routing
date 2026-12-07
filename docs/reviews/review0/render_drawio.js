// Export every page of a .drawio file to a PNG with draw.io's drawing engine (mxGraph), for the deck.
//
//   npm install mxgraph@4.2.2            (once, in any folder; pass that folder's node_modules/mxgraph)
//   node render_drawio.js plan_flowchart.drawio diagrams/ <path to node_modules/mxgraph>
//   node render_drawio.js figures.drawio diagrams/print/ <path to node_modules/mxgraph> --pdf
//
// With --pdf each page is also written as a vector PDF at its true size (1 draw.io px = 1/96 in), for
// LaTeX: \includegraphics without a width keeps the 8 pt text at 8 pt.
// Writes diagrams/<page id>.png at 4x (about 384 dpi) and diagrams/bounds.json with each image's place
// on the slide in draw.io pixels (1 px = 9525 EMU), so the deck builder can put it exactly there.
// It also checks the drawing: every connector must be attached to a source and a target.
const fs = require("fs");
const path = require("path");
const { chromium } = require("playwright");

const [src, outDir, mx, mode] = process.argv.slice(2);
const PDF = mode === "--pdf";

const MARGIN = PDF ? 2 : 6; // the PDFs are placed by LaTeX: keep them tight

(async () => {
  fs.mkdirSync(outDir, { recursive: true });
  const xml = fs.readFileSync(src, "utf8");
  const page_html = path.resolve(outDir, ".render.html");
  const client = path.resolve(mx, "javascript/mxClient.js");
  fs.writeFileSync(page_html, `<!doctype html><html><head><meta charset="utf-8">
<style>html,body{margin:0;background:transparent}#c{position:absolute;left:0;top:0;width:1400px;height:800px}</style>
<script>var mxBasePath="${path.resolve(mx, "javascript/src")}";var mxLoadResources=false;var mxLoadStylesheets=false;</script>
<script src="file://${client}"></script></head><body><div id="c"></div></body></html>`);
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1400, height: 800 }, deviceScaleFactor: 4 });
  await page.goto("file://" + page_html);
  const ids = await page.evaluate((xml) => {
    const doc = mxUtils.parseXml(xml);
    return Array.from(doc.getElementsByTagName("diagram")).map((d) => d.getAttribute("id"));
  }, xml);
  const bounds = {};
  for (const id of ids) {
    const r = await page.evaluate(([xml, id]) => {
      const doc = mxUtils.parseXml(xml);
      const dia = Array.from(doc.getElementsByTagName("diagram")).find((d) => d.getAttribute("id") === id);
      // each page as its own document: every draw.io page reuses the ids "0" and "1"
      const pageDoc = mxUtils.parseXml(
        new XMLSerializer().serializeToString(dia.getElementsByTagName("mxGraphModel")[0]));
      const c = document.getElementById("c");
      c.innerHTML = "";
      const graph = new mxGraph(c);
      graph.setHtmlLabels(true);
      graph.foldingEnabled = false;
      new mxCodec(pageDoc).decode(pageDoc.documentElement, graph.getModel());
      const problems = [];
      const cells = graph.getModel().cells;
      for (const k in cells) {
        const cell = cells[k];
        if (cell.isEdge() && (!cell.source || !cell.target)) problems.push("loose connector " + cell.id);
      }
      const b = graph.getGraphBounds();
      return { x: b.x, y: b.y, w: b.width, h: b.height, problems };
    }, [xml, id]);
    if (r.problems.length) throw new Error(id + ": " + r.problems.join(", "));
    await page.evaluate(() => document.fonts.ready);
    const clip = { x: Math.max(0, r.x - MARGIN), y: Math.max(0, r.y - MARGIN) };
    clip.width = r.x + r.w + MARGIN - clip.x;
    clip.height = r.y + r.h + MARGIN - clip.y;
    await page.screenshot({ path: path.join(outDir, id + ".png"), clip, omitBackground: true });
    bounds[id] = clip;
    console.log(id, JSON.stringify(clip));
    if (PDF) {
      // move the drawing to the page origin and print exactly its box: vector shapes, real text
      const size = await page.evaluate(([cx, cy, w, h]) => {
        // nothing may stick out of the page box, or Chrome shrinks the whole drawing to fit
        const c = document.getElementById("c");
        c.style.left = -cx + "px";
        c.style.top = -cy + "px";
        c.style.width = cx + w + "px";
        c.style.height = cy + h + "px";
        c.style.overflow = "hidden";
        for (const el of [document.documentElement, document.body]) {
          el.style.width = w + "px";
          el.style.height = h + "px";
          el.style.overflow = "hidden";
        }
        return [w, h];
      }, [clip.x, clip.y, clip.width, clip.height]);
      await page.pdf({ path: path.join(outDir, id + ".pdf"), width: size[0] + "px", height: size[1] + "px",
                       margin: { top: 0, right: 0, bottom: 0, left: 0 }, pageRanges: "1", printBackground: false });
      await page.evaluate(() => {
        const c = document.getElementById("c");
        c.removeAttribute("style");
        document.documentElement.removeAttribute("style");
        document.body.removeAttribute("style");
      });
    }
  }
  fs.writeFileSync(path.join(outDir, "bounds.json"), JSON.stringify(bounds, null, 1) + "\n");
  fs.unlinkSync(page_html);
  await browser.close();
})().catch((e) => {
  console.error(e);
  process.exit(1);
});
