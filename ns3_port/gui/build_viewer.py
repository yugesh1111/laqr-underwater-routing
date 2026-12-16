"""Build a self-contained interactive HTML viewer from laqr-sim traces (--trace=...).

Usage: python3 ns3_port/gui/build_viewer.py [trace.csv ...] -o ns3_port/gui/viewer.html
Default: the three traces in ns3_port/gui/traces/full/ (QLFR, LAQR-E, LAQR-E + delivery notices) side by side.
"""

import argparse
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
LABELS = {
    "qlfr": "QLFR — base paper (Zhou et al., IEEE IoTJ 2021)",
    "laqr_e": "LAQR-E — ours (learned per-hop lists)",
    "laqr_e_n": "LAQR-E + delivery notices — OUR PROTOCOL",
    "laqr": "LAQR v1 — ours, first version (beacon estimator)",
    "laqr_ca": "LAQR-CA — OUR PROTOCOL (collision-aware)",
}


def load(path):
    p = Path(path)
    d = {
        # file names like n300_qlfr.csv (run_demo_sizes.sh) use the label of the part after the size
        "name": LABELS.get(p.stem, LABELS.get(p.stem.split("_", 1)[-1], p.stem)),
        "meta": "",
        "nodes": [],
        "pos": [],
        "tx": [],
        "gen": [],
        "dlv": [],
        "energy": [],
        "notice": [],
    }
    for line in p.read_text().splitlines():
        if line.startswith("# laqr-sim trace:"):
            d["meta"] = line.split(":", 1)[1].strip()
            continue
        if not line or line.startswith("#"):
            continue
        f = line.split(",")
        k = f[0]
        if k == "N":
            d["nodes"].append([int(f[1]), f[2], float(f[3]), float(f[4]), float(f[5])])
        elif k == "P":
            d["pos"].append(
                [round(float(f[1]), 4), int(f[2]), round(float(f[3]), 1), round(float(f[4]), 1), round(float(f[5]), 1)]
            )
        elif k == "T":
            d["tx"].append([round(float(f[1]), 5), int(f[2]), int(f[3]), int(f[4]), int(f[5]), int(f[6])])
        elif k == "G":
            d["gen"].append([round(float(f[1]), 4), int(f[2]), int(f[3])])
        elif k == "D":
            d["dlv"].append([round(float(f[1]), 5), int(f[2]), int(f[3]), int(f[4]), round(float(f[5]), 4)])
        elif k == "E":
            d["energy"].append([round(float(f[1]), 3), int(f[2]), round(float(f[3]), 3)])
        elif k == "K":
            d["notice"].append([round(float(f[1]), 5), int(f[2])])
    return d


TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>UASN Routing Viewer</title>
<style>
:root{--bg:#f6f7f9;--panel:#ffffff;--ink:#16202a;--muted:#5b6876;--line:#dfe4ea;--water1:#e8f3fb;--water2:#c9e2f3;
--sensor:#2e8b57;--source:#d7263d;--sink:#1f5fd6;--beacon:rgba(90,100,110,.35);--accent:#0b7285}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--bg:#0f1418;--panel:#161d23;--ink:#e6edf3;--muted:#9aa7b3;
--line:#2a343d;--water1:#0f2633;--water2:#08202c;--sensor:#4cc38a;--source:#ff5a6e;--sink:#5b9bff;--beacon:rgba(180,190,200,.25);--accent:#4fc1d1}}
:root[data-theme="dark"]{--bg:#0f1418;--panel:#161d23;--ink:#e6edf3;--muted:#9aa7b3;--line:#2a343d;--water1:#0f2633;--water2:#08202c;
--sensor:#4cc38a;--source:#ff5a6e;--sink:#5b9bff;--beacon:rgba(180,190,200,.25);--accent:#4fc1d1}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:14px/1.45 system-ui,-apple-system,Segoe UI,Roboto,sans-serif}
header{padding:16px 16px 6px}h1{font-size:19px;margin:0 0 4px}header p{margin:0 0 6px;color:var(--muted);max-width:980px}
.controls{display:flex;flex-wrap:wrap;gap:10px 16px;align-items:center;padding:10px 16px;position:sticky;top:0;background:var(--bg);
border-bottom:1px solid var(--line);z-index:2}
button{font:inherit;padding:6px 14px;border-radius:8px;border:1px solid var(--line);background:var(--panel);color:var(--ink);cursor:pointer}
button.primary{background:var(--accent);border-color:var(--accent);color:#fff;min-width:84px}
label{color:var(--muted);display:flex;gap:6px;align-items:center}select,input[type=range]{accent-color:var(--accent)}
select{font:inherit;padding:4px 6px;border-radius:6px;border:1px solid var(--line);background:var(--panel);color:var(--ink)}
#tslider{width:min(420px,70vw)}.clock{font-variant-numeric:tabular-nums;font-weight:600;min-width:150px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:14px;padding:14px 16px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:10px 12px}
.card h2{font-size:15px;margin:0 0 6px}canvas{width:100%;height:auto;display:block;border-radius:8px}
.stats{display:grid;grid-template-columns:repeat(5,1fr);gap:6px;margin-top:8px}
.stat{border:1px solid var(--line);border-radius:8px;padding:5px 6px}.stat b{display:block;font-size:16px;font-variant-numeric:tabular-nums}
.stat span{color:var(--muted);font-size:11.5px}.legend{display:flex;flex-wrap:wrap;gap:14px;padding:0 16px 16px;color:var(--muted);font-size:13px}
.dot{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:5px;vertical-align:-1px}
.note{padding:0 16px 22px;color:var(--muted);font-size:12.5px;max-width:1000px}
</style>
</head>
<body>
<header>
<h1 id="title">Underwater acoustic routing in ns-3: replay</h1>
<p><b>Idea:</b> every node forwards packets toward the surface through a ranked list of neighbours (Q-learning, from the base paper QLFR).
<b>LAQR-E (ours)</b> learns how often each neighbour really receives data from the order in which it hears them forward, and sizes each list to a delivery target.
<b>Delivery notices (ours):</b> the surface sink that first decodes a packet broadcasts a short notice, louder than a sensor (a powered buoy), so copies still climbing are cancelled instead of sent.</p>
<p id="sub">Each panel replays an ns-3 (UAN module) run on the <em>same</em> network, seed and traffic. Rings are acoustic transmissions expanding at 1,500 m/s; coloured rings are data packets, grey rings are routing beacons. Sources sit on the sea floor and sinks at the surface.</p>
</header>
<div class="controls">
<button id="play" class="primary">Play</button>
<button id="restart">Restart</button>
<label>Speed <select id="speed"><option value="0.05">0.05×</option><option value="0.15">0.15×</option><option value="0.4" selected>0.4×</option><option value="1">1×</option><option value="4">4×</option></select></label>
<label><input type="checkbox" id="skip" checked> Skip quiet periods</label>
<label><input type="checkbox" id="beacons" checked> Show beacons</label>
<label>View <select id="view"><option value="side" selected>Side (depth)</option><option value="top">Top</option></select></label>
<input type="range" id="tslider" min="0" max="1000" value="0" aria-label="time">
<span class="clock" id="clock">t = 0.00 s</span>
</div>
<div class="grid" id="grid"></div>
<div class="legend">
<span><i class="dot" style="background:var(--source)"></i>source (sea floor)</span>
<span><i class="dot" style="background:var(--sink)"></i>sink (surface)</span>
<span><i class="dot" style="background:var(--sensor)"></i>sensor (shade = residual energy)</span>
<span>◯ data transmission (colour = source flow)</span><span>◯ beacon</span><span>✦ delivery at a sink</span><span style="color:#c98a00">◌ delivery notice from a sink</span>
</div>
<p class="note" id="meta"></p>
<script>
const RUNS = __DATA__;
const LIVE = __LIVE__;   // true when served by live.py: events stream in while ns-3 runs in real time
const AREA = 500, C = 1500, RANGE = 165, NOTICE_RANGE = 506;  // notice: +12 dB, reaches about 506 m
// rings stay visible a little longer when watching at 1x live speed
const RING = LIVE ? 0.8 : 0.35;
// live view runs this many seconds behind ns-3, so every event has arrived before its moment is drawn
const LIVE_DELAY = 1.0;
const cs = getComputedStyle(document.documentElement);
const col = v => cs.getPropertyValue(v).trim();
const flowHue = s => [0, 125, 205, 275, 320][s % 5];  // no yellow/orange: gold is reserved for notices
let T_END = 1;
const computeEnd = () => { T_END = Math.max(1, ...RUNS.map(r => Math.max(r.tx.length ? r.tx[r.tx.length-1][0] : 0, ...r.energy.map(e => e[0]), 0))); };
computeEnd();
let t = 0, playing = false, last = null;

function prep(r){
  r.notice = r.notice || [];
  r.idx = {}; r.nodes.forEach(n => r.idx[n[0]] = n);
  r.posT = [...new Set(r.pos.map(p => p[0]))].sort((a,b)=>a-b);
  r.posAt = r.posT.map(tt => { const m = {}; r.pos.filter(p => p[0] === tt).forEach(p => m[p[1]] = [p[2],p[3],p[4]]); return m; });
  r.eT = [...new Set(r.energy.map(e => e[0]))].sort((a,b)=>a-b);
  r.eAt = r.eT.map(tt => { const m = {}; r.energy.filter(e => e[0] === tt).forEach(e => m[e[1]] = e[2]); return m; });
  r.dataTx = r.tx.filter(x => x[2] === 1);
}
RUNS.forEach(prep);
let DATA_T = [];
const computeDataT = () => { DATA_T = [...new Set(RUNS.flatMap(r => r.dataTx.map(x => x[0])))].sort((a,b)=>a-b); };
computeDataT();

function lastIdx(arr, v){ let lo=0, hi=arr.length-1, a=-1; while(lo<=hi){ const m=(lo+hi)>>1; if(arr[m]<=v){a=m;lo=m+1}else hi=m-1 } return a; }
function position(r, id, tt){
  const n = r.idx[id]; if (!n) return null; let p = [n[2], n[3], n[4]];
  const k = lastIdx(r.posT, tt);
  for (let j = k; j >= 0; j--) { const q = r.posAt[j][id]; if (q) { p = q; break; } }
  return p;
}
function energyOf(r, id, tt){ const k = lastIdx(r.eT, tt); return k < 0 ? 1000 : (r.eAt[k][id] ?? 1000); }

const grid = document.getElementById('grid');
RUNS.forEach((r, i) => {
  const card = document.createElement('div'); card.className = 'card';
  card.innerHTML = `<h2${/OUR PROTOCOL/.test(r.name) ? ' style="color:var(--accent)"' : ''}>${r.name}</h2><canvas width="900" height="900" id="cv${i}"></canvas>
  <div class="stats"><div class="stat"><b id="pdr${i}">–</b><span>delivered / generated</span></div>
  <div class="stat"><b id="dtx${i}">0</b><span>data transmissions</span></div>
  <div class="stat"><b id="dly${i}">–</b><span>mean delay (s)</span></div>
  <div class="stat"><b id="en${i}">0</b><span>sensor energy used (J)</span></div>
  <div class="stat"><b id="nt${i}">0</b><span>delivery notices</span></div></div>`;
  grid.appendChild(card);
});
document.getElementById('meta').textContent = 'Runs: ' + RUNS.map(r => r.name + ' [' + r.meta + ']').join('  ·  ') +
  '. Generated by ns3_port/gui/build_viewer.py from laqr-sim --trace output.';

function draw(){
  const view = document.getElementById('view').value, showB = document.getElementById('beacons').checked;
  RUNS.forEach((r, i) => {
    const cv = document.getElementById('cv' + i), g = cv.getContext('2d'), W = cv.width, H = cv.height, pad = 30;
    const sx = x => pad + x / AREA * (W - 2*pad);
    const sy = v => pad + v / AREA * (H - 2*pad);
    const P = p => view === 'side' ? [sx(p[0]), sy(p[2])] : [sx(p[0]), sy(p[1])];
    const grad = g.createLinearGradient(0, 0, 0, H); grad.addColorStop(0, col('--water1')); grad.addColorStop(1, col('--water2'));
    g.fillStyle = grad; g.fillRect(0, 0, W, H);
    g.fillStyle = col('--muted'); g.font = '22px system-ui';
    if (view === 'side') { g.fillText('surface', pad + 4, pad - 6); g.fillText('sea floor (500 m)', pad + 4, H - 8); }
    else g.fillText('top view (x–y)', pad + 4, pad - 6);
    const scale = (W - 2*pad) / AREA;
    // transmissions active now
    const lo = lastIdx(r.tx.map(x => x[0]), t - RING);
    for (let k = Math.max(0, lo); k < r.tx.length && r.tx[k][0] <= t; k++) {
      const x = r.tx[k], age = t - x[0]; if (age < 0 || age > RING) continue;
      if (x[2] === 0 && !showB) continue;
      const pos = position(r, x[1], x[0]); if (!pos) continue; // node not streamed in yet (live start)
      const [cx, cy] = P(pos);
      const rad = Math.min(C * age, RANGE) * scale, a = 1 - age / RING;
      g.beginPath(); g.arc(cx, cy, Math.max(rad, 2), 0, 2*Math.PI);
      if (x[2] === 1) { g.strokeStyle = `hsla(${flowHue(x[3])},85%,50%,${0.9*a})`; g.lineWidth = 4; }
      else { g.strokeStyle = col('--beacon'); g.globalAlpha = a; g.lineWidth = 2; }
      g.stroke(); g.globalAlpha = 1;
      if (x[2] === 1) { g.beginPath(); g.arc(cx, cy, 11, 0, 2*Math.PI); g.fillStyle = `hsla(${flowHue(x[3])},85%,50%,${a})`; g.fill(); }
    }
    // delivery notices: a dashed gold ring from the sink, reaching about 506 m (+12 dB)
    // drawn for 0.6 s: it reaches its full range (506 m) after 0.34 s, then stays there while it fades
    r.notice.forEach(x => { const age = t - x[0]; if (age < 0 || age > 0.6) return;
      const pos = position(r, x[1], x[0]); if (!pos) return;
      const [cx, cy] = P(pos), a = 1 - Math.pow(age / 0.6, 2);
      const nr = Math.max(Math.min(C * age, NOTICE_RANGE) * scale, 2);
      g.beginPath(); g.arc(cx, cy, nr, 0, 2*Math.PI); g.fillStyle = `rgba(255,196,0,${0.16*a})`; g.fill();
      g.setLineDash([18, 9]); g.strokeStyle = `rgba(120,80,0,${0.55*a})`; g.lineWidth = 9; g.stroke();
      g.strokeStyle = `rgba(255,190,0,${a})`; g.lineWidth = 5; g.stroke(); g.setLineDash([]); });
    // nodes
    r.nodes.forEach(n => {
      const [x, y] = P(position(r, n[0], t) || [n[2], n[3], n[4]]);
      if (n[1] === 'sink') { g.fillStyle = col('--sink'); g.fillRect(x - 9, y - 9, 18, 18); }
      else if (n[1] === 'source') { g.fillStyle = col('--source'); g.beginPath(); g.moveTo(x, y - 12); g.lineTo(x - 11, y + 9); g.lineTo(x + 11, y + 9); g.closePath(); g.fill(); }
      else { const e = energyOf(r, n[0], t) / 1000; g.fillStyle = col('--sensor'); g.globalAlpha = 0.35 + 0.65 * e; g.beginPath(); g.arc(x, y, 6, 0, 2*Math.PI); g.fill(); g.globalAlpha = 1; }
    });
    // deliveries (flash at sink for 1 s)
    r.dlv.forEach(d => { const age = t - d[0]; if (age >= 0 && age < 1) {
      const dp = position(r, d[1], d[0]); if (!dp) return;
      const [x, y] = P(dp); g.strokeStyle = `hsla(${flowHue(d[2])},90%,45%,${1-age})`; g.lineWidth = 4;
      g.beginPath(); for (let s = 0; s < 8; s++) { const a = s * Math.PI / 4; g.moveTo(x, y); g.lineTo(x + Math.cos(a) * 26, y + Math.sin(a) * 26); } g.stroke(); } });
    // stats
    const gen = r.gen.filter(x => x[0] <= t).length, del = r.dlv.filter(x => x[0] <= t);
    document.getElementById('pdr' + i).textContent = gen ? `${del.length}/${gen} (${(del.length / gen * 100).toFixed(0)}%)` : '–';
    document.getElementById('dtx' + i).textContent = r.dataTx.filter(x => x[0] <= t).length;
    document.getElementById('dly' + i).textContent = del.length ? (del.reduce((s, x) => s + x[4], 0) / del.length).toFixed(2) : '–';
    const k = lastIdx(r.eT, t);
    document.getElementById('en' + i).textContent = k < 0 ? '0' : Object.entries(r.eAt[k]).reduce((s, [id, v]) => s + ((r.idx[id] && r.idx[id][1] !== 'sink') ? 1000 - v : 0), 0).toFixed(0);
    document.getElementById('nt' + i).textContent = r.notice.filter(x => x[0] <= t).length;
  });
  document.getElementById('clock').textContent = (LIVE ? 'LIVE (1 s buffer) · ' : '') + `t = ${t.toFixed(2)} s · round ${Math.floor(t / 20) + 1}`;
  document.getElementById('tslider').value = Math.round(t / T_END * 1000);
}
function step(ts){
  if (!playing) { last = null; return; }
  if (last !== null) {
    let dt = (ts - last) / 1000 * parseFloat(document.getElementById('speed').value);
    if (document.getElementById('skip').checked) {
      const k = lastIdx(DATA_T, t + 0.6);
      const next = DATA_T.find(v => v > t);
      const busy = DATA_T.some(v => v > t - RING - 0.5 && v < t + 0.6);
      if (!busy && next !== undefined) t = Math.max(t, next - 0.5);
    }
    t += dt;
    if (t >= T_END) { t = T_END; playing = false; document.getElementById('play').textContent = 'Play'; }
  }
  last = ts; draw(); requestAnimationFrame(step);
}
document.getElementById('play').onclick = e => { playing = !playing; e.target.textContent = playing ? 'Pause' : 'Play'; if (playing) requestAnimationFrame(step); };
document.getElementById('restart').onclick = () => { t = 0; draw(); };
document.getElementById('tslider').oninput = e => { t = e.target.value / 1000 * T_END; draw(); };
['view', 'beacons'].forEach(id => document.getElementById(id).onchange = draw);
window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', () => location.reload());
draw();

// ---- live mode: poll live.py for new trace lines; simulation time follows the server's wall clock ----
function ingest(r, line){
  if (!line || line[0] === '#') { if (line && line.startsWith('# laqr-sim trace:')) r.meta = line.split(':')[1].trim(); return; }
  const f = line.split(','), k = f[0], num = i => parseFloat(f[i]), int = i => parseInt(f[i]);
  if (k === 'N') r.nodes.push([int(1), f[2], num(3), num(4), num(5)]);
  else if (k === 'P') r.pos.push([num(1), int(2), num(3), num(4), num(5)]);
  else if (k === 'T') r.tx.push([num(1), int(2), int(3), int(4), int(5), int(6)]);
  else if (k === 'G') r.gen.push([num(1), int(2), int(3)]);
  else if (k === 'D') r.dlv.push([num(1), int(2), int(3), int(4), num(5)]);
  else if (k === 'E') r.energy.push([num(1), int(2), num(3)]);
  else if (k === 'K') (r.notice = r.notice || []).push([num(1), int(2)]);
}
if (LIVE) {
  document.getElementById('title').textContent = 'Underwater acoustic routing in ns-3: LIVE';
  document.getElementById('sub').innerHTML = 'ns-3 is running these three simulations <b>right now</b> in real time (ns-3 RealtimeSimulatorImpl): each ring appears the moment ns-3 simulates that transmission. Same network, seed and traffic in every panel.';
  ['play', 'restart', 'tslider', 'speed', 'skip'].forEach(id => { const el = document.getElementById(id); (el.closest('label') || el).style.display = 'none'; });
  let serverT = 0, serverWall = performance.now(), finished = false;
  RUNS.forEach(r => r.offset = 0);
  async function poll(){
    let allDone = true;
    for (let i = 0; i < RUNS.length; i++) {
      const r = RUNS[i];
      try {
        const res = await fetch(`/events?run=${i}&offset=${r.offset}`); const js = await res.json();
        js.lines.forEach(l => ingest(r, l)); r.offset = js.offset; allDone = allDone && js.done;
        serverT = js.now; serverWall = performance.now();
      } catch (e) { allDone = false; }
    }
    RUNS.forEach(prep); computeEnd(); computeDataT();
    document.getElementById('meta').textContent = 'LIVE: ns-3 is running these simulations in real time. ' + RUNS.map(r => r.name + ' [' + r.meta + ']').join('  ·  ');
    finished = allDone;
    if (!finished) setTimeout(poll, 200);
  }
  function liveFrame(){
    t = finished ? T_END : Math.max(0, serverT + (performance.now() - serverWall) / 1000 - LIVE_DELAY);
    draw();
    if (finished) document.getElementById('clock').textContent = `finished · t = ${T_END.toFixed(1)} s`;
    requestAnimationFrame(liveFrame);
  }
  poll(); requestAnimationFrame(liveFrame);
}
</script>
</body>
</html>
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "traces", nargs="*", default=[str(HERE / "traces" / "full" / f) for f in ("qlfr.csv", "laqr_e.csv", "laqr_e_n.csv")]
    )
    ap.add_argument("-o", "--out", default=str(HERE / "viewer.html"))
    a = ap.parse_args()
    runs = [load(p) for p in a.traces]
    Path(a.out).write_text(
        TEMPLATE.replace("__DATA__", json.dumps(runs, separators=(",", ":"))).replace("__LIVE__", "false")
    )
    print("wrote", a.out, f"({Path(a.out).stat().st_size / 1024:.0f} KiB)")


if __name__ == "__main__":
    main()
