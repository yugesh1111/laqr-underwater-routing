// Render one network size of the demo into PNG frames, 1920x1080, 30 fps, from the replay GUI
// (viewers/viewer_<N>_nodes.html, built by build_viewer.py from the run_demo_sizes.sh traces; the video shows
// QLFR and LAQR-E full with the same start, drift and packets). Every frame is the GUI itself: legend,
// delivery ratio with its trend, per-round bars, energy curve and the network drawn from ns-3's event log.
// Usage: node ns3_port/gui/render_sizes.js <N> <frames_dir>
//   then: ffmpeg -framerate 30 -i <frames_dir>/f%05d.png -c:v libx264 -pix_fmt yuv420p -crf 22 n<N>.mp4
// Needs Playwright with Chromium.
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');

const FPS = 30;
const N = parseInt(process.argv[2] || '300', 10);
const out = process.argv[3] || `frames_${N}`;
const viewer = path.resolve(__dirname, 'viewers', `viewer_${N}_nodes.html`);

// [sim start (s), sim end (s), speed (sim s per video s), caption]
const SEGMENTS = [
  [0.0, 6.0, 3.0, 'Round 1 · beacon phase: every node sends a routing beacon (grey rings) so its neighbours learn its depth and Q-value · 3× speed'],
  [6.0, 11.0, 0.5, 'Round 1 · sources (red triangles) send packets. Lines go to the sender\'s ranked candidates: green = decoded it, red dashed = missed it · slow motion 0.5×'],
  [11.0, 806.0, 60.0, 'Rounds 1–41 at 60× speed · one square per packet: green = delivered, red = lost'],
  [806.0, 811.0, 0.4, 'Round 41 · ours: the buoy that receives a packet sends a delivery notice (gold ring); listed nodes holding a copy (gold circle) drop it · slow motion 0.4×'],
  [811.0, 1000.0, 60.0, 'Rounds 41–50 at 60× speed'],
];
const HOLD_END_S = 5;
const TITLE_S = 3.5;

(async () => {
  fs.mkdirSync(out, { recursive: true });
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1, colorScheme: 'light' });
  await page.goto('file://' + viewer);
  await page.evaluate((n) => {
    playing = false; followLive = false;
    // the video compares QLFR with LAQR-E full only (the page itself also holds LAQR-E + notices)
    const keep = BOOT.runs.filter(x => x.key === 'qlfr' || x.key === 'laqr_pm2_n');
    if (keep.length === 2 && keep.length < BOOT.runs.length) {
      startSession({source: 'replay', pacing: 'fast', rounds: BOOT.rounds}, keep.map(x => x.key));
      keep.forEach((x, i) => { ingestText(RUNS[i], x.csv, true); RUNS[i].done = true; RUNS[i].out = x.out || ''; });
      SESSION.finished = true; playing = false;
    }
    const st = document.createElement('style');
    st.textContent = `#app{grid-template-columns:330px minmax(0,1fr)}aside{padding:12px 14px}#repInfo,#lede{display:none}
      .ctrl,#progRow,#lowerRow,#about,#sweep,#same{display:none !important}
      .wire{margin:3px 0;padding:3px 8px;font-size:12px;line-height:1.35}.sbh{margin:2px 0}canvas.sb{margin:0 0 4px}
      .head{flex-wrap:nowrap}.stats{grid-template-columns:repeat(2,1fr)}.stat span{white-space:nowrap}.trend{font-size:12px;white-space:nowrap}.pdrl{max-width:180px}.vr{display:flex;gap:12px;align-items:flex-start}.vl{flex:1 1 0;min-width:0}canvas.net{flex:0 0 400px;width:400px}.top{position:static;padding:2px 0 6px}main{padding:8px 16px 0}
      .charts{margin-top:8px;gap:10px}.charts .card p{display:none}#compare{margin-top:6px}.cmp{padding:6px 10px}
      #panels{margin-top:8px;gap:10px}.card{padding:8px 10px}.stats{gap:5px;margin-bottom:6px}.stat{padding:3px 7px}
      .pdr{font-size:38px}.head{margin:4px 0}
      #cap{margin:6px 0 0;padding:7px 12px;border-radius:8px;background:#0b7285;color:#fff;font-weight:700;font-size:17px}`;
    document.head.appendChild(st);
    const cap = document.createElement('div');
    cap.id = 'cap';
    document.querySelector('.top').appendChild(cap);
    sizeCanvases = function () {   // fixed heights so network, numbers and charts all fit in 1080 px
      RUNS.forEach((r, i) => { const cv = $('cv' + i); cv.style.height = '415px'; cv.width = cv.clientWidth; cv.height = 415; cv._dpr = 1; });
      for (const id of ['chRound', 'chCum', 'chEn']) { const cv = $(id); cv.style.height = '285px'; cv.width = cv.clientWidth; cv.height = 285; cv._dpr = 1; }
    };
    // numbers and packet squares on the left of each card, the network on the right
    document.querySelectorAll('.card.net').forEach(c => {
      const row = document.createElement('div'), left = document.createElement('div'), net = c.querySelector('canvas.net');
      row.className = 'vr'; left.className = 'vl';
      [...c.children].filter(e => e !== net && e.tagName !== 'H2').forEach(e => left.appendChild(e));
      row.append(left, net); c.appendChild(row);
    });
    const numbers = updateNumbers;   // the page's own loop calls it too, so shorten the captions inside it
    updateNumbers = ms => { numbers(ms);
      document.querySelectorAll('.stats').forEach(e => ['delivered / created', 'mean delay', 'copies sent (per packet)',
        'energy, all sensors', 'energy per delivered', 'notices · nodes told'].forEach((c, k) => { e.children[k].querySelector('span').textContent = c; })); };
    sizeCanvases();
    // full-screen title card, shown before the replay
    const card = document.createElement('div');
    card.id = 'card';
    card.style.cssText = 'position:fixed;inset:0;z-index:9;background:#0b3d4f;color:#fff;display:flex;flex-direction:column;' +
      'justify-content:center;align-items:center;font-family:system-ui;text-align:center';
    card.innerHTML = `<div style="font-size:30px;opacity:.8;margin-bottom:12px">ns-3.44 · UAN module · ALOHA MAC with real collisions</div>
      <div style="font-size:92px;font-weight:800">${n} sensor nodes</div>
      <div style="font-size:30px;margin-top:22px;max-width:1500px;line-height:1.5">10 sources on the sea floor · 5 buoys at the surface · 500 m deep<br>
      both sides: the same start, the same drift and the same packets<br>nodes drift 60 m per round (3 m/s) · sea-measured fading (K = 9) · 50 rounds of 20 s · seed 0</div>
      <div style="font-size:28px;margin-top:30px;opacity:.85">Left: QLFR (base paper) · Right: LAQR-E full (ours: delivery notices, progress memory, up to 2 retries)</div>`;
    document.body.appendChild(card);
  }, N);

  let n = 0;
  const file = () => path.join(out, `f${String(n++).padStart(5, '0')}.png`);
  const first = file();
  await page.screenshot({ path: first });
  for (let k = 1; k < TITLE_S * FPS; k++) fs.copyFileSync(first, file());
  await page.evaluate(() => document.getElementById('card').remove());

  const shot = async (tt, caption) => {
    await page.evaluate(([tt, c]) => {
      t = tt;
      const ms = RUNS.map(r => metrics(r, t));
      RUNS.forEach((r, i) => { drawNet(i); drawBoard(i, ms[i]); }); drawCharts(ms); updateNumbers(ms); updateWire(); updateTop();
      document.getElementById('cap').textContent = c;
    }, [tt, caption]);
    await page.screenshot({ path: file() });
  };
  for (const [a, b, speed, caption] of SEGMENTS) {
    for (let t = a; t < b; t += speed / FPS) await shot(t, caption);
  }
  await shot(1000, `After 50 rounds at ${N} nodes: delivery ratio, delay and energy per delivered packet, compared in the banner at the top`);
  const last = path.join(out, `f${String(n - 1).padStart(5, '0')}.png`);
  for (let k = 1; k < HOLD_END_S * FPS; k++) fs.copyFileSync(last, file());
  await browser.close();
  console.log(`${n} frames written to ${out}`);
})();
