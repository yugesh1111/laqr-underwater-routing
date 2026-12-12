// Build the demo video: title cards, terminal steps (real commands with their real, captured output from
// docs/demo/transcripts/), the real-time recording of the live viewer, and result slides.
//
// Usage (from the repository root, Playwright + Chromium and ffmpeg installed):
//   node docs/demo/make_demo_video.js <live_frames_dir> <work_dir>
//   ffmpeg -f concat -safe 0 -i <work_dir>/frames.txt -vf fps=30,format=yuv420p -c:v libx264 -crf 22 docs/demo/ns3_demo.mp4
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const ROOT = path.resolve(__dirname, '..', '..');
const T = (f) => fs.readFileSync(path.join(__dirname, 'transcripts', f), 'utf8').replace(/\s+$/, '').split('\n');
const NOTE = (s) => ({ note: s });
const PROMPT = 'user@cloud-ubuntu:~/underwater$ ';

const configure = T('04_configure.txt');
const pick = (lines, from, to) => lines.slice(lines.findIndex((l) => l.includes(from)), lines.findIndex((l) => l.includes(to)) + 1);

const SCENES = [
  { card: ['LAQR · underwater acoustic routing in ns-3', 'How it was installed, built, verified and run, and how to do the same on your laptop', 'Amritha S · github.com/Amritha902/underwater'], secs: 4.5 },
  { card: ['Where this was run', 'A cloud Linux container: Ubuntu 24.04 LTS, 4 CPU cores, 16 GB RAM.', 'Every command and every output in this video is real, captured on that machine.', 'On your laptop: Ubuntu, or Windows 10/11 with WSL2. Step-by-step guide: docs/INSTALL.md'], secs: 7 },
  { title: 'Step 1 · Install the tools (once)', steps: [
    { cmd: 'sudo apt install -y g++ cmake ninja-build git python3 python3-pip python3-venv', out: [NOTE('already installed in this container; on a new laptop this takes a few minutes')] },
  ] },
  { title: 'Step 2 · Get the code', steps: [
    { cmd: 'git clone -b main https://github.com/Amritha902/underwater', out: T('01_clone.txt') },
    { cmd: 'cd underwater && ls', out: [T('02_ls.txt').join('   ')], prompt: 'user@cloud-ubuntu:~$ ' },
    { cmd: 'ls docs', out: [T('02_ls_docs.txt').slice(0, 8).join('   '), T('02_ls_docs.txt').slice(8).join('   ')] },
  ] },
  { title: 'Step 3 · Build ns-3.44 and our simulator', caption: 'First build on a laptop: 10–15 minutes. Shown here: the same command re-run with the build cache.', steps: [
    { cmd: 'bash ns3_port/build_ns3.sh ~/ns-3', out: [...pick(configure, 'Summary of ns-3 settings', 'Build profile'), '...', ...pick(configure, 'Modules configured to be built', 'virtual-net-device'), '...', ...T('04_build.txt').slice(-2)] },
  ] },
  { title: 'Step 4 · Check that the results reproduce exactly', caption: '11 unit tests, then 9 ns-3 runs compared number-for-number with the committed result files', steps: [
    { cmd: 'python3 -m pytest -q qlfr_repro/tests', out: T('03_pytest.txt') },
    { cmd: 'ns3_port/regression_test.sh ~/ns-3', out: T('05_regression.txt') },
  ] },
  { title: 'Step 5 · Run one simulation', caption: 'Our protocol LAQR-CB: 100 nodes, 10 rounds', steps: [
    { cmd: 'export LD_LIBRARY_PATH=~/ns-3/build/lib', out: [] },
    { cmd: '~/ns-3/build/scratch/laqr-sim/ns3.44-laqr-sim --protocol=laqr --ackMode=4 --ackWait=0.5 --rho=0.999 --nodes=100 --seed=0 --rounds=10', out: [
      ...T('06_run.txt'),
      NOTE('line 1: protocol, nodes, seed, speed, delivery ratio, delay (s), energy (J), lifetime (s), transmissions/packet, beacons, MAC refusals'),
      NOTE('line 2: diagnostics; estMean / estCorr / trueMean = raw estimate, bias-corrected estimate, ns-3 ground truth')] },
  ] },
  { title: 'Step 6 · Watch it live', steps: [
    { cmd: 'python3 ns3_port/gui/live.py --ns3 ~/ns-3 --rounds 1', out: T('07_live.txt').slice(0, 2) },
  ] },
  { live: true, caption: 'Live: ns-3 runs three protocols in real time (RealtimeSimulatorImpl); the browser draws each transmission, 1 s behind' },
  { title: 'Step 6 · Watch it live', steps: [
    { cmd: 'python3 ns3_port/gui/live.py --ns3 ~/ns-3 --rounds 1', out: T('07_live.txt') },
  ] },
  { slide: 'qlfr_repro/figures/paper_fig6_delay.png', caption: 'Base paper (QLFR) re-implemented: end-to-end delay within 0.005–0.022 s of the published figure' },
  { slide: 'ns3_port/results/ns3_eval.png', caption: 'ns-3 with a real MAC: link estimates from beacons miss collisions (LAQR v1 loses 23–45 delivery points)' },
  { slide: 'docs/paper/overleaf/previews/estimator_accuracy.png', caption: 'Our estimator against ns-3 ground truth: raw (biased low) vs bias-corrected (LAQR-CB)' },
  { slide: 'docs/paper/overleaf/previews/load.png', caption: 'Delivery and energy across traffic load' },
  { card: ['Everything is in the repository', 'github.com/Amritha902/underwater', 'docs/INSTALL.md: install on your laptop · docs/README.md: index of all documents', 'docs/paper/: the Overleaf-ready paper · docs/literature_survey/: verified survey'], secs: 6 },
];

const PAGE = `<!DOCTYPE html><html><head><meta charset="utf-8"><style>
body{margin:0;width:1600px;height:900px;background:#0e141b;font-family:Inter,system-ui,sans-serif;color:#e6edf3;overflow:hidden}
#bar{height:86px;padding:18px 40px 0;background:#13202c;border-bottom:1px solid #22313f}
#bar h1{margin:0;font-size:30px;font-weight:650}#bar p{margin:6px 0 0;color:#9fb3c8;font-size:18px}
#term{margin:26px 40px;height:720px;border-radius:12px;background:#0b0f14;border:1px solid #263544;overflow:hidden}
#tbar{height:34px;background:#1a2430;display:flex;align-items:center;padding:0 14px;gap:8px;color:#8aa0b5;font-size:14px}
.d{width:12px;height:12px;border-radius:50%}#text{padding:14px 18px;font:18px/1.42 'DejaVu Sans Mono',monospace;white-space:pre-wrap;word-break:break-all}
.p{color:#7ee787}.c{color:#e6edf3}.o{color:#c9d1d9}.n{color:#8b949e;font-style:italic}.ok{color:#7ee787}.cur{background:#e6edf3;color:#0b0f14}
#card{display:none;position:absolute;inset:0;padding:180px 120px;background:linear-gradient(135deg,#0e141b,#123047)}
#card h1{font-size:52px;margin:0 0 30px}#card p{font-size:26px;color:#b8c7d6;margin:14px 0}
#slide{display:none;position:absolute;inset:0;background:#fff}#slide img{position:absolute;top:110px;left:50%;transform:translateX(-50%);max-width:1520px;max-height:760px}
#slide p{position:absolute;top:0;left:0;right:0;margin:0;padding:30px 40px;background:#13202c;color:#e6edf3;font-size:26px;font-weight:600}
</style></head><body>
<div id="bar"><h1 id="h"></h1><p id="cap"></p></div>
<div id="term"><div id="tbar"><span class="d" style="background:#ff5f56"></span><span class="d" style="background:#ffbd2e"></span><span class="d" style="background:#27c93f"></span>&nbsp; bash: Ubuntu 24.04 (cloud container)</div><div id="text"></div></div>
<div id="card"></div><div id="slide"><p id="scap"></p><img id="simg"></div>
<script>
const esc = s => s.replace(/&/g,'&amp;').replace(/</g,'&lt;');
function term(title, cap, html){document.getElementById('card').style.display='none';document.getElementById('slide').style.display='none';
 document.getElementById('h').textContent=title;document.getElementById('cap').textContent=cap||'';const t=document.getElementById('text');t.innerHTML=html;
 const box=document.getElementById('term');while(t.scrollHeight>box.clientHeight-40&&t.firstChild){t.removeChild(t.firstChild);}}
function card(lines){const c=document.getElementById('card');c.style.display='block';document.getElementById('slide').style.display='none';
 c.innerHTML='<h1>'+esc(lines[0])+'</h1>'+lines.slice(1).map(l=>'<p>'+esc(l)+'</p>').join('');}
function slide(src,cap){const s=document.getElementById('slide');s.style.display='block';document.getElementById('card').style.display='none';
 document.getElementById('scap').textContent=cap;document.getElementById('simg').src=src;}
</script></body></html>`;

function esc(s) { return s.replace(/&/g, '&amp;').replace(/</g, '&lt;'); }
function lineHtml(l) {
  if (typeof l === 'object') return `<div class="n"># ${esc(l.note)}</div>`;
  const cls = /^(PASS|passed|\d+ passed)/.test(l) ? 'ok' : 'o';
  return `<div class="${cls}">${esc(l) || '&nbsp;'}</div>`;
}

(async () => {
  const [liveDir, work] = process.argv.slice(2);
  fs.mkdirSync(work, { recursive: true });
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1600, height: 900 }, deviceScaleFactor: 1 });
  await page.setContent(PAGE);
  const list = [];
  let n = 0;
  const shot = async (secs) => {
    const f = path.join(work, `s${String(n++).padStart(5, '0')}.png`);
    await page.screenshot({ path: f });
    list.push([f, secs]);
  };
  for (const sc of SCENES) {
    if (sc.card) { await page.evaluate((l) => card(l), sc.card); await shot(sc.secs); continue; }
    if (sc.slide) {
      const data = 'data:image/png;base64,' + fs.readFileSync(path.join(ROOT, sc.slide)).toString('base64');
      await page.evaluate(([s, c]) => slide(s, c), [data, sc.caption]);
      await page.waitForTimeout(150);
      await shot(4.5); continue;
    }
    if (sc.live) {
      const times = JSON.parse(fs.readFileSync(path.join(liveDir, 'times.json')));
      times.forEach((t, i) => list.push([path.join(liveDir, `f${String(i).padStart(5, '0')}.png`), ((times[i + 1] ?? t + 120) - t) / 1000]));
      continue;
    }
    let html = '';
    for (const st of sc.steps) {
      const pr = `<span class="p">${esc(st.prompt || PROMPT)}</span>`;
      for (let k = 0; k <= st.cmd.length; k += 3) {   // type the command, 3 characters per frame
        await page.evaluate(([a, b, c]) => term(a, b, c), [sc.title, sc.caption, html + pr + `<span class="c">${esc(st.cmd.slice(0, k))}</span><span class="cur"> </span>`]);
        await shot(1 / 30);
      }
      html += pr + `<span class="c">${esc(st.cmd)}</span>\n`;
      await page.evaluate(([a, b, c]) => term(a, b, c), [sc.title, sc.caption, html]);
      await shot(0.45);
      for (const l of st.out) {                        // print the real output, line by line
        html += lineHtml(l);
        await page.evaluate(([a, b, c]) => term(a, b, c), [sc.title, sc.caption, html]);
        await shot(0.09);
      }
      await shot(st.out.length > 3 ? 2.2 : 1.3);
    }
  }
  await browser.close();
  const lines = list.map(([f, d]) => `file '${f}'\nduration ${d.toFixed(4)}`);
  lines.push(`file '${list[list.length - 1][0]}'`);
  fs.writeFileSync(path.join(work, 'frames.txt'), lines.join('\n') + '\n');
  const total = list.reduce((s, [, d]) => s + d, 0);
  console.log(`${list.length} frames, ${total.toFixed(1)} s`);
})();
