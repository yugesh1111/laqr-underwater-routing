// Intro and closing cards of the demo video (1920x1080 PNGs), the closing chart drawn from traces/demo_scale.csv
// (run_demo_scale.sh: QLFR, LAQR-E + delivery notices and LAQR-E full, 100-500 nodes, seeds 0-9).
// Usage: node ns3_port/gui/render_cards.js <out_dir>   ->  intro.png, how.png, chart.png, end.png
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');

const out = process.argv[2] || 'cards';
fs.mkdirSync(out, { recursive: true });
const CSS = `body{margin:0;width:1920px;height:1080px;font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;color:#16202a;background:#f6f7f9}
.dark{background:#0b3d4f;color:#fff}.wrap{padding:70px 110px}h1{font-size:54px;margin:0 0 18px;line-height:1.2}h2{font-size:40px;margin:0 0 26px}
.sub{font-size:30px;opacity:.85;line-height:1.5}.row{display:flex;gap:40px;margin-top:34px}.box{flex:1;background:#fff;border:2px solid #dfe4ea;
border-radius:18px;padding:26px 30px;font-size:27px;line-height:1.45}.box b{color:#0b7285}.dark .box{background:#11516a;border-color:#1d6f8e;color:#fff}
.dark .box b{color:#9fe3ee}li{margin:8px 0}.small{font-size:22px;color:#5b6876;margin-top:20px}`;

function stats(rows, v, n, col) {
  const xs = rows.filter(r => r.variant === v && +r.nodes === n).map(r => +r[col]);
  const m = xs.reduce((a, b) => a + b, 0) / xs.length;
  const sd = Math.sqrt(xs.reduce((a, b) => a + (b - m) ** 2, 0) / (xs.length - 1));
  return { m, ci: 2.262 * sd / Math.sqrt(xs.length), k: xs.length }; // t(0.975, 9) = 2.262
}

function chartSvg(rows) {
  const sizes = [100, 200, 300, 400, 500];
  const W = 930, H = 560, L = 90, R = 30, T = 30, B = 70;   // fits beside the 700 px table box
  const x = i => L + (i + 0.5) * (W - L - R) / sizes.length;
  const y = v => T + (1 - v) * (H - T - B);
  let s = `<svg width="${W}" height="${H}" font-family="system-ui" font-size="22">`;
  for (let g = 0; g <= 10; g += 2) {
    const v = g / 10;
    s += `<line x1="${L}" x2="${W - R}" y1="${y(v)}" y2="${y(v)}" stroke="#dfe4ea"/><text x="${L - 12}" y="${y(v) + 7}" text-anchor="end" fill="#5b6876">${(v * 100).toFixed(0)}%</text>`;
  }
  const series = [['qlfr', '#8a94a0', 'QLFR (base paper)'], ['laqr_e_n', '#0c8599', 'LAQR-E + notices (ours)'], ['laqr_pm2_n', '#2b8a3e', 'LAQR-E full (ours)']];
  const bw = 38;
  sizes.forEach((n, i) => {
    series.forEach(([v, c], j) => {
      const st = stats(rows, v, n, 'delivery');
      const cx = x(i) + (j - 1) * (bw + 6);
      s += `<rect x="${cx - bw / 2}" y="${y(st.m)}" width="${bw}" height="${y(0) - y(st.m)}" fill="${c}" rx="4"/>`;
      s += `<line x1="${cx}" x2="${cx}" y1="${y(st.m + st.ci)}" y2="${y(Math.max(0, st.m - st.ci))}" stroke="#16202a" stroke-width="2"/>`;
      s += `<text x="${cx}" y="${y(st.m + st.ci) - 8}" text-anchor="middle" font-size="17" font-weight="700" fill="${c}">${(st.m * 100).toFixed(0)}%</text>`;
    });
    s += `<text x="${x(i)}" y="${H - B + 34}" text-anchor="middle" fill="#16202a">${n} nodes</text>`;
  });
  series.forEach(([, c, name], j) => {
    s += `<rect x="${L + j * 300}" y="${H - 22}" width="22" height="22" fill="${c}" rx="3"/><text x="${L + 30 + j * 300}" y="${H - 4}" font-size="20">${name}</text>`;
  });
  return s + '</svg>';
}

(async () => {
  const csv = fs.readFileSync(path.resolve(__dirname, 'traces', 'demo_scale.csv'), 'utf8').trim().split('\n');
  const head = csv[0].split(',');
  const rows = csv.slice(1).map(l => Object.fromEntries(l.split(',').map((v, i) => [head[i], v])));
  const sizes = [100, 200, 300, 400, 500];
  const F = 'laqr_pm2_n';   // LAQR-E full: the strongest held-out configuration
  const ePerPkt = (v, n) => stats(rows, v, n, 'sensorEnergy_J').m / stats(rows, v, n, 'delivery').m;
  const table = sizes.map(n => {
    const q = stats(rows, 'qlfr', n, 'delivery'), o = stats(rows, 'laqr_e_n', n, 'delivery'), f = stats(rows, F, n, 'delivery');
    return `<tr><td>${n}</td><td>${(q.m * 100).toFixed(1)}%</td><td>${(o.m * 100).toFixed(1)}%</td><td><b>${(f.m * 100).toFixed(1)}%</b></td><td>+${((f.m - q.m) * 100).toFixed(1)}</td><td>${(ePerPkt(F, n) / ePerPkt('qlfr', n)).toFixed(2)}×</td></tr>`;
  }).join('');
  let wins = 0, pairs = 0;
  for (const n of sizes) for (let sd = 0; sd < 10; sd++) {
    const a = rows.find(r => r.variant === 'qlfr' && +r.nodes === n && +r.seed === sd), b = rows.find(r => r.variant === F && +r.nodes === n && +r.seed === sd);
    if (a && b) { pairs++; if (+b.delivery > +a.delivery) wins++; }
  }
  const costs = { d: sizes.map(n => `${stats(rows, 'qlfr', n, 'meanDelay_s').m.toFixed(1)} → ${stats(rows, F, n, 'meanDelay_s').m.toFixed(1)} s`).join(', '),
    e: sizes.map(n => (stats(rows, F, n, 'sensorEnergy_J').m / stats(rows, 'qlfr', n, 'sensorEnergy_J').m).toFixed(2) + '×').join(', ') };
  const fRange = [Math.min(...sizes.map(n => stats(rows, F, n, 'delivery').m)), Math.max(...sizes.map(n => stats(rows, F, n, 'delivery').m))].map(v => (v * 100).toFixed(1));
  const qRange = [Math.min(...sizes.map(n => stats(rows, 'qlfr', n, 'delivery').m)), Math.max(...sizes.map(n => stats(rows, 'qlfr', n, 'delivery').m))].map(v => (v * 100).toFixed(1));
  const QA = 'qlfr_all_max', qa = sizes.map(n => stats(rows, QA, n, 'delivery'));   // QLFR given every add-on, no cap
  if (qa.some(x => x.k !== 10)) throw new Error('demo_scale.csv has no complete qlfr_all_max rows');
  const qaRange = [Math.min(...qa.map(x => x.m)), Math.max(...qa.map(x => x.m))].map(v => (v * 100).toFixed(1));
  const pages = {
    intro: `<body class="dark"><div class="wrap" style="padding-top:150px">
      <div class="sub">Project-II (2026–27) · SENSE, VIT Chennai · Demo of the ns-3 implementation</div>
      <h1 style="font-size:60px;margin-top:24px">Rank-Attributed Link Learning and Delivery Notices: Collision-Aware Candidate Sets
      for Q-Learning Anypath Routing in Underwater Acoustic Sensor Networks</h1>
      <div class="sub" style="margin-top:40px">Amritha S (23BEC1368) · Yugeshwaran P (23BEC1404) · Guide: Dr. Sivakumar S</div></div></body>`,
    how: `<body><div class="wrap"><h2>What you will see</h2>
      <div class="row"><div class="box"><b>The network</b><ul>
        <li>Sensor nodes (grey dots) spread through a 500 m deep, 500 m wide sea (side view: surface at the top), drifting with the current</li>
        <li>10 sources on the sea floor (red triangles) send a reading every 20 s</li>
        <li>5 buoys at the surface (blue squares) collect them</li>
        <li>Sound reaches about 150 m, so packets hop 5 to 6 times</li></ul></div>
      <div class="box"><b>The two protocols, same start, same drift, same packets</b><ul>
        <li><b>Left: QLFR</b>, the base paper: neighbours ranked by Q-value, the same list length at every hop</li>
        <li><b>Right: LAQR-E full</b>, ours: learns each link from the forwards it overhears and lists just enough neighbours; the buoy's delivery notice (gold ring) stops leftover copies; progress memory drops copies already overtaken; up to 2 retries</li></ul></div></div>
      <div class="row"><div class="box"><b>Rings</b>: sound spreading at 1,500 m/s (coloured = data, one colour per source; grey = routing beacon; gold dashed = delivery notice).
        <b>Lines</b> from a sender to its ranked candidates: green = that candidate decoded the copy, red dashed = it missed it (collision, fading or distance).
        <b>Numbers</b> above each panel: delivery ratio with its round-to-round trend, delay, copies sent, energy; the charts below show delivery per round and energy over the run.</div></div>
      <div class="small">Everything shown is replayed from ns-3.44 (UAN module) traces: real acoustic propagation, ALOHA MAC with collisions, sea-measured fading (K = 9), random-walk mobility. We run 100, 200, 300, 400 and 500 sensor nodes.</div></div></body>`,
    chart: `<body><div class="wrap" style="padding-top:50px"><h2>Delivery against network size · 10 seeds per bar (seeds 0–9), 95% confidence interval</h2>
      <div style="display:flex;gap:50px;align-items:flex-start">${chartSvg(rows)}
      <div class="box" style="flex:0 0 700px"><table style="width:100%;font-size:23px;border-collapse:collapse;text-align:center">
      <tr style="color:#5b6876;font-size:19px"><td>nodes</td><td>QLFR</td><td>LAQR-E + notices</td><td>LAQR-E full</td><td>points</td><td>energy per delivered</td></tr>${table}</table>
      <div class="small" style="font-size:20px">"points": LAQR-E full − QLFR. "energy per delivered": sensor energy per delivered packet, LAQR-E full ÷ QLFR. 10 sources, 5 buoys, sea-measured fading K = 9, 3 m/s drift, 50 rounds of 20 s, ALOHA MAC. On each seed every protocol gets the same start, drift and packets. Runs of 19 Dec 2026, ns-3.44 on a Mac.</div></div></div>
      <div class="row" style="margin-top:30px"><div class="box"><b>LAQR-E full delivers more than QLFR in ${wins} of ${pairs} paired runs</b> (5 sizes × 10 seeds). <b>Costs:</b> mean delay ${costs.d} (retries and the wait for an overheard forward); total sensor energy ${costs.e} QLFR's at 100–500 nodes, because it delivers far more packets. <b>Fair test:</b> QLFR given all our add-ons and no list cap delivers ${qaRange[0]}–${qaRange[1]}%, so the gain comes from the add-ons (notice, retries, memory) and longer lists.</div></div></div></body>`,
    end: `<body class="dark"><div class="wrap" style="padding-top:170px"><h1>Summary</h1>
      <div class="sub" style="font-size:32px;line-height:1.7">• Fully implemented in ns-3.44: LAQR-E, the delivery notice, QLFR and 6 more baselines<br>
      • LAQR-E full delivers ${fRange[0]}–${fRange[1]}% of the readings at 100–500 nodes; QLFR as published delivers ${qRange[0]}–${qRange[1]}%<br>
      • QLFR given all our add-ons reaches ${qaRange[0]}–${qaRange[1]}%: the gain comes from the add-ons<br>
      • Code, traces and scripts: github.com/yugesh1111/laqr-underwater-routing (ns3_port/)</div>
      <div class="sub" style="margin-top:50px">Amritha S · Yugeshwaran P · Guide: Dr. Sivakumar S · SENSE, VIT Chennai</div></div></body>`,
  };
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  for (const [name, body] of Object.entries(pages)) {
    await page.setContent(`<html><head><meta charset="utf-8"><style>${CSS}</style></head>${body}</html>`);
    await page.screenshot({ path: path.join(out, name + '.png') });
  }
  await browser.close();
  console.log('cards written to', out);
})();
