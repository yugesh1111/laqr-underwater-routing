// Render viewer.html (ns-3 trace replay) into PNG frames for an MP4 video.
// Usage: node ns3_port/gui/render_video.js <frames_dir> [viewer.html]
//        ffmpeg -framerate 30 -i <frames_dir>/f%05d.png -c:v libx264 -pix_fmt yuv420p -crf 20 docs/demo/laqr_simulation.mp4
// Requires Playwright with Chromium. The default viewer replays three 50-round ns-3 runs (traces/*.csv; see README).
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');

const FPS = 30;
// [sim start (s), sim end (s), speed (sim s per video s), caption]
const SEGMENTS = [
  [0.0, 6.0, 3.0, 'Round 1: every node broadcasts a routing beacon (grey rings) · 3× speed'],
  [6.0, 14.0, 0.4, 'Round 1: ten sources on the sea floor send data; forwarders relay it up to the surface sinks · slow motion 0.4×'],
  [14.0, 806.0, 40.0, 'Rounds 1–41 at 40× speed: watch delivered packets, data transmissions and sensor energy'],
  [806.0, 814.0, 0.25, 'Round 41 (after warm-up): with notices, each sink\'s gold ring tells nodes the packet has arrived, so copies still climbing are dropped · slow motion 0.25×'],
  [814.0, 1000.0, 40.0, 'Rounds 41–50 at 40× speed'],
];
const HOLD_END_S = 6;

(async () => {
  const out = process.argv[2] || 'frames';
  const viewer = process.argv[3] || path.resolve(__dirname, 'viewer.html');
  fs.mkdirSync(out, { recursive: true });
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1600, height: 900 }, deviceScaleFactor: 1 });
  await page.goto('file://' + path.resolve(viewer));
  await page.evaluate(() => {
    document.querySelector('.controls').style.display = 'none';
    document.querySelector('header p').style.display = 'none';
    const cap = document.createElement('div');
    cap.id = 'cap';
    cap.style.cssText = 'margin:6px 16px 0;padding:8px 12px;border-radius:8px;background:var(--accent);color:#fff;font-weight:600;font-size:16px';
    document.querySelector('header').appendChild(cap);
    const clk = document.createElement('div');
    clk.id = 'clk2';
    clk.style.cssText = 'margin:6px 16px 0;font-variant-numeric:tabular-nums;color:var(--muted)';
    document.querySelector('header').appendChild(clk);
  });
  let n = 0;
  const shot = async (t, caption) => {
    await page.evaluate(([tt, c]) => {
      t = tt; draw();
      document.getElementById('cap').textContent = c;
      document.getElementById('clk2').textContent =
        `simulation time ${tt.toFixed(2)} s · round ${Math.min(50, Math.floor(tt / 20) + 1)} of 50 · 300 nodes, 10 sources, sea-measured fading (K = 9), seed 0`;
    }, [t, caption]);
    await page.screenshot({ path: path.join(out, `f${String(n++).padStart(5, '0')}.png`) });
  };
  for (const [a, b, speed, caption] of SEGMENTS) {
    for (let t = a; t < b; t += speed / FPS) await shot(t, caption);
  }
  const endT = await page.evaluate(() => T_END);
  for (let k = 0; k < HOLD_END_S * FPS; k++) {
    await shot(endT, 'After 50 rounds from the same starting positions: compare delivered packets, data transmissions and sensor energy');
  }
  await browser.close();
  console.log(`${n} frames written to ${out}`);
})();
