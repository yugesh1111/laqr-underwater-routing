// Render viewer.html (ns-3 trace replay) into PNG frames for an MP4 video.
// Usage: node ns3_port/gui/render_video.js <frames_dir>
//        ffmpeg -framerate 30 -i <frames_dir>/f%05d.png -c:v libx264 -pix_fmt yuv420p -crf 20 ns3_port/gui/ns3_simulation.mp4
// Requires Playwright with Chromium (npm i playwright; npx playwright install chromium).
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');

const FPS = 30;
// [sim start (s), sim end (s), speed (sim s per video s), caption]
const SEGMENTS = [
  [0.0, 6.0, 3.0, 'Round 1 — every node broadcasts a routing beacon (grey rings) · fast-forward 3×'],
  [6.0, 9.6, 0.12, 'Round 1 — five sources on the sea floor send data; forwarders relay it to the surface sinks · slow motion 0.12×'],
  [9.6, 26.0, 8.0, 'Fast-forward to round 2'],
  [26.0, 29.6, 0.25, 'Round 2 — data phase · slow motion 0.25×'],
  [29.6, 120.0, 6.0, 'Rounds 3–6 · fast-forward 6× — watch the delivered counters'],
];
const HOLD_END_S = 4;

(async () => {
  const out = process.argv[2] || 'frames';
  fs.mkdirSync(out, { recursive: true });
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1600, height: 900 }, deviceScaleFactor: 1 });
  await page.goto('file://' + path.resolve(__dirname, 'viewer.html'));
  await page.evaluate(() => {
    document.querySelector('.controls').style.display = 'none';
    const cap = document.createElement('div');
    cap.id = 'cap';
    cap.style.cssText = 'margin:6px 16px 0;padding:8px 12px;border-radius:8px;background:var(--accent);color:#fff;font-weight:600;font-size:15px';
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
      document.getElementById('clk2').textContent = `simulation time ${tt.toFixed(2)} s · round ${Math.floor(tt / 20) + 1} of 6`;
    }, [t, caption]);
    await page.screenshot({ path: path.join(out, `f${String(n++).padStart(5, '0')}.png`) });
  };
  for (const [a, b, speed, caption] of SEGMENTS) {
    for (let t = a; t < b; t += speed / FPS) await shot(t, caption);
  }
  const endT = await page.evaluate(() => T_END);
  for (let k = 0; k < HOLD_END_S * FPS; k++) await shot(endT, 'Final counters after 6 rounds (same network, seed and traffic for all three protocols)');
  await browser.close();
  console.log(`${n} frames written to ${out}`);
})();
