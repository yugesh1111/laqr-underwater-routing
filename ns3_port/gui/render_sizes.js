// Render one network size of the demo (viewers/viewer_<N>_nodes.html) into PNG frames, 1920x1080, 30 fps.
// Usage: node ns3_port/gui/render_sizes.js <N> <frames_dir>
//   then: ffmpeg -framerate 30 -i <frames_dir>/f%05d.png -c:v libx264 -pix_fmt yuv420p -crf 22 n<N>.mp4
// Needs Playwright with Chromium. The viewer replays the ns-3 traces written by run_demo_sizes.sh
// (QLFR and LAQR-E + delivery notices on the same network, seed and traffic).
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');

const FPS = 30;
const N = parseInt(process.argv[2] || '300', 10);
const out = process.argv[3] || `frames_${N}`;
const viewer = path.resolve(__dirname, 'viewers', `viewer_${N}_nodes.html`);

// [sim start (s), sim end (s), speed (sim s per video s), caption]
const SEGMENTS = [
  [0.0, 6.0, 3.0, 'Round 1 · every node sends a routing beacon (grey rings): neighbours learn its depth and battery · 3× speed'],
  [6.0, 11.0, 0.5, 'Round 1 · sources on the sea floor (red triangles) send data; ranked neighbours relay it up to the buoys (blue squares) · slow motion 0.5×'],
  [11.0, 806.0, 60.0, 'Rounds 1–41 at 60× speed · nodes drift with the current; watch delivered packets, transmissions and battery used'],
  [806.0, 811.0, 0.4, 'Round 41 · ours: when a buoy receives a packet it sends a delivery notice (gold ring), so copies still climbing are dropped · slow motion 0.4×'],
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
    document.querySelector('.controls').style.display = 'none';
    document.querySelectorAll('header p').forEach(p => p.style.display = 'none');
    document.querySelector('.note').style.display = 'none';
    document.getElementById('title').textContent =
      `ns-3 simulation · ${n} sensor nodes · QLFR (base paper) vs LAQR-E + delivery notices (ours) · same network, seed and traffic`;
    const st = document.createElement('style');
    st.textContent = `.grid{grid-template-columns:1fr 1fr;gap:18px;padding:8px 18px}
      .card canvas{width:auto;height:680px;margin:0 auto}.card h2{font-size:18px}.stat b{font-size:20px}.stat span{font-size:13px}
      .legend{font-size:15px;padding:0 18px 6px}h1{font-size:22px}`;
    document.head.appendChild(st);
    const cap = document.createElement('div');
    cap.id = 'cap';
    cap.style.cssText = 'margin:6px 0 0;padding:8px 12px;border-radius:8px;background:var(--accent);color:#fff;font-weight:600;font-size:18px';
    document.querySelector('header').appendChild(cap);
    const clk = document.createElement('div');
    clk.id = 'clk2';
    clk.style.cssText = 'margin:6px 0 0;font-variant-numeric:tabular-nums;color:var(--muted);font-size:15px';
    document.querySelector('header').appendChild(clk);
    // full-screen title card, shown before the replay
    const card = document.createElement('div');
    card.id = 'card';
    card.style.cssText = 'position:fixed;inset:0;z-index:9;background:#0b3d4f;color:#fff;display:flex;flex-direction:column;' +
      'justify-content:center;align-items:center;font-family:system-ui;text-align:center';
    card.innerHTML = `<div style="font-size:30px;opacity:.8;margin-bottom:12px">ns-3.44 · UAN module · ALOHA MAC with real collisions</div>
      <div style="font-size:92px;font-weight:800">${n} sensor nodes</div>
      <div style="font-size:30px;margin-top:22px;max-width:1500px;line-height:1.5">10 sources on the sea floor · 5 buoys at the surface · 500 m deep<br>
      nodes drift up to 3 m/s · sea-measured fading (K = 9) · 50 rounds of 20 s · seed 0</div>
      <div style="font-size:28px;margin-top:30px;opacity:.85">Left: QLFR (base paper) · Right: LAQR-E + delivery notices (ours)</div>`;
    document.body.appendChild(card);
  }, N);

  let n = 0;
  const file = () => path.join(out, `f${String(n++).padStart(5, '0')}.png`);
  // title card: one screenshot, copied for the whole hold
  const first = file();
  await page.screenshot({ path: first });
  for (let k = 1; k < TITLE_S * FPS; k++) fs.copyFileSync(first, file());
  await page.evaluate(() => document.getElementById('card').remove());

  const shot = async (t, caption) => {
    await page.evaluate(([tt, c, nn]) => {
      t = tt; draw();
      document.getElementById('cap').textContent = c;
      document.getElementById('clk2').textContent =
        `simulation time ${tt.toFixed(1)} s · round ${Math.min(50, Math.floor(tt / 20) + 1)} of 50 · ${nn} sensor nodes, 10 sources, 5 buoys`;
    }, [t, caption, N]);
    await page.screenshot({ path: file() });
  };
  for (const [a, b, speed, caption] of SEGMENTS) {
    for (let t = a; t < b; t += speed / FPS) await shot(t, caption);
  }
  const endT = await page.evaluate(() => T_END);
  await shot(endT, `After 50 rounds at ${N} nodes: compare delivered packets, data transmissions and sensor energy`);
  const last = path.join(out, `f${String(n - 1).padStart(5, '0')}.png`);
  for (let k = 1; k < HOLD_END_S * FPS; k++) fs.copyFileSync(last, file());
  await browser.close();
  console.log(`${n} frames written to ${out}`);
})();
