// Record the live viewer (ns3_port/gui/live.py) in real time as PNG frames + frame times (ms).
// Usage: python3 ns3_port/gui/live.py --ns3 ~/ns-3 --rounds 1 --no-browser &  then
//        node docs/demo/record_live.js <out_dir> [port]
const { chromium } = require('playwright');
(async () => {
  const out = process.argv[2];
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1600, height: 900 }, deviceScaleFactor: 1 });
  await p.goto(`http://localhost:${process.argv[3] || 8765}/`);
  const t0 = Date.now(); let n = 0; const times = [];
  while (Date.now() - t0 < 25000) {
    await p.screenshot({ path: `${out}/f${String(n++).padStart(5,'0')}.png` }); times.push(Date.now() - t0);
  }
  const fs = require('fs'); fs.writeFileSync(`${out}/times.json`, JSON.stringify(times));
  console.log(n, 'frames in', ((Date.now()-t0)/1000).toFixed(1), 's');
  await b.close();
})();
