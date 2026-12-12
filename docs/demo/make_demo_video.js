// Build the walk-through video: title cards, terminal steps (real commands with their real, captured output from
// docs/demo/transcripts/, recorded by docs/demo/capture.sh on a fresh clone of the public repository), and result
// slides. The ns-3 replay (laqr_simulation.mp4, ns3_port/gui/render_video.js) is spliced in by ffmpeg afterwards.
//
// Usage (from the repository root, Playwright + Chromium and ffmpeg installed):
//   node docs/demo/make_demo_video.js <work_dir> intro|results
//   ffmpeg -f concat -safe 0 -i <work_dir>/frames.txt -vf fps=30,format=yuv420p -c:v libx264 -crf 22 <part>.mp4
// then concatenate intro.mp4, laqr_simulation.mp4 and results.mp4 (see docs/demo/README.md).
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const ROOT = path.resolve(__dirname, '..', '..');
const TR = path.join(__dirname, 'transcripts');
// a transcript: first line "$ command", then the output, last line "rc=.. elapsed=..s"
const T = (f) => {
  // a carriage return overwrites the line, as in a terminal (git's progress counters)
  const l = fs.readFileSync(path.join(TR, f), 'utf8').replace(/\s+$/, '').split('\n').map((x) => x.split('\r').filter((y) => y.trim()).pop() || '');
  return { cmd: l[0].replace(/^\$ /, ''), out: l.slice(1, -1), tail: l[l.length - 1] };
};
const NOTE = (s) => ({ note: s });
const PROMPT = 'user@cloud-ubuntu:~/laqr-underwater-routing$ ';
const short = (c) => c.replace(/LD_LIBRARY_PATH=\S+ /, '').replace(/\/home\/user\/demo_fresh\//g, '~/');
const secs = (t) => parseInt(t.tail.match(/elapsed=(\d+)s/)[1], 10);
// the flags of the three captured runs (docs/demo/capture.sh, variables C and E)
const COMMON = '--rounds=50 --rateBps=20000 --fcHz=40000 --bwHz=20000 --txPowerDb=114 --k=0.15 --roundS=20 --cutHolds=0 --retxJitter=1 --fadingK=9 --nodes=300 --sources=10 --speed=3 --seed=0 --dataJitter=3.5';
const LAQR_E = '--protocol=laqr --ackMode=3 --ackWait=0.5 --ageModel=1 --helloEvery=2 --freshRounds=2 --rho=0.95 --retx=1';
const RESULTS = JSON.parse(fs.readFileSync(path.join(__dirname, 'results_slides.json'), 'utf8'));

function intro() {
  const clone = T('01_clone.txt'), ls = T('02_ls.txt'), log = T('03_log.txt'), build = T('04_build.txt');
  const reg = T('05_regression.txt'), q = T('06_run_qlfr.txt'), e = T('07_run_laqr_e.txt'), n = T('08_run_laqr_e_n.txt');
  const pick = (o, re) => o.filter((l) => re.test(l));
  return [
    { card: ['LAQR-E with delivery notices', 'Q-learning anypath routing for underwater acoustic sensor networks, in ns-3',
      'From a fresh clone of the public repository to the results', 'Amritha S · Yugeshwaran P · VIT Chennai'], secs: 5 },
    { card: ['Where this was run', 'A cloud Linux container: Ubuntu 24.04 LTS, 4 CPU cores.',
      'Every command and every output in this video is real, captured on that machine (docs/demo/transcripts/).',
      'On your laptop: Ubuntu, or Windows 10/11 with WSL2. Step-by-step guide: docs/INSTALL.md'], secs: 6 },
    { title: 'Step 1 · Get the code', steps: [
      { cmd: clone.cmd, out: clone.out, prompt: 'user@cloud-ubuntu:~$ ' },
      { cmd: ls.cmd, out: [ls.out.join('   ')] },
      { cmd: log.cmd, out: log.out },
    ] },
    { title: 'Step 2 · Build ns-3.44 and the simulator from scratch',
      caption: `Fresh build on this machine took ${Math.round(secs(build) / 60)} min (it shared the CPU with other runs)`, steps: [
      { cmd: short(build.cmd), out: [build.out[0], ...pick(build.out, /^Build profile/), '...',
        ...pick(build.out, /^\[(1|442|882|883)\/883\]/).map(short), '...', ...build.out.slice(-2).map(short)] },
    ] },
    { title: 'Step 3 · Check that the results reproduce exactly',
      caption: '13 reference ns-3 runs compared number for number with the committed result files', steps: [
      { cmd: short(reg.cmd), out: reg.out },
    ] },
    { title: 'Step 4 · Run the three protocols on the same network',
      caption: '300 nodes, 10 sources, sea-measured fading (K = 9), seed 0, 50 rounds of 20 s', steps: [
      { cmd: 'export LD_LIBRARY_PATH=~/ns-3/build/lib; B=~/ns-3/build/scratch/laqr-sim/ns3.44-laqr-sim', out: [] },
      { cmd: `COMMON="${COMMON}"`, out: [] },
      { cmd: `LAQR_E="${LAQR_E}"`, out: [] },
      { cmd: '$B $COMMON --protocol=qlfr --pdrTh=0.90', out: [q.out[0], NOTE('QLFR, the base paper')] },
      { cmd: '$B $COMMON $LAQR_E', out: [e.out[0], NOTE('LAQR-E: learned per-hop lists')] },
      { cmd: '$B $COMMON $LAQR_E --notice=1 --noticeDb=126 --noticeCensor=1', out: [n.out[0],
        NOTE('LAQR-E + delivery notices (sink notice at +12 dB, censoring on)'),
        NOTE('fields: protocol, nodes, seed, speed, delivery ratio, delay (s), sensor energy (J), first-node lifetime (s), data transmissions per packet, beacons, failed MAC sends')] },
    ] },
    { card: ['Next: watch the three runs', 'A replay of the ns-3 traces of these same three runs, drawn transmission by transmission.',
      'ns3_port/gui/viewer.html opens the same replay in a browser; ns3_port/gui/live.py runs it live.'], secs: 5 },
  ];
}

function results() {
  return [
    ...RESULTS.map((r) => (r.slide ? r : { card: r.card, secs: r.secs || 8 })),
    { card: ['Everything is in the repository', 'github.com/yugesh1111/laqr-underwater-routing',
      'docs/INSTALL.md: install on your laptop · docs/README.md: index of all documents',
      'docs/paper/: the paper · ns3_port/results/: every run and summary · docs/demo/: these videos'], secs: 7 },
  ];
}

const PAGE = `<!DOCTYPE html><html><head><meta charset="utf-8"><style>
body{margin:0;width:1600px;height:900px;background:#0e141b;font-family:Inter,system-ui,sans-serif;color:#e6edf3;overflow:hidden}
#bar{height:86px;padding:18px 40px 0;background:#13202c;border-bottom:1px solid #22313f}
#bar h1{margin:0;font-size:30px;font-weight:650}#bar p{margin:6px 0 0;color:#9fb3c8;font-size:18px}
#term{margin:26px 40px;height:720px;border-radius:12px;background:#0b0f14;border:1px solid #263544;overflow:hidden}
#tbar{height:34px;background:#1a2430;display:flex;align-items:center;padding:0 14px;gap:8px;color:#8aa0b5;font-size:14px}
.d{width:12px;height:12px;border-radius:50%}#text{padding:14px 18px;font:17px/1.42 'DejaVu Sans Mono',monospace;white-space:pre-wrap;word-break:break-all}
.p{color:#7ee787}.c{color:#e6edf3}.o{color:#c9d1d9}.n{color:#8b949e;font-style:italic}.ok{color:#7ee787}.cur{background:#e6edf3;color:#0b0f14}
#card{display:none;position:absolute;inset:0;padding:150px 120px;background:linear-gradient(135deg,#0e141b,#123047)}
#card h1{font-size:50px;margin:0 0 30px}#card p{font-size:26px;color:#b8c7d6;margin:14px 0;line-height:1.35}
#slide{display:none;position:absolute;inset:0;background:#fff}#slide img{position:absolute;top:110px;left:50%;transform:translateX(-50%);max-width:1520px;max-height:760px}
#slide p{position:absolute;top:0;left:0;right:0;margin:0;padding:30px 40px;background:#13202c;color:#e6edf3;font-size:24px;font-weight:600}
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
  const cls = /^(PASS|passed)/.test(l) ? 'ok' : 'o';
  return `<div class="${cls}">${esc(l) || '&nbsp;'}</div>`;
}

(async () => {
  const [work, part] = process.argv.slice(2);
  const SCENES = part === 'results' ? results() : intro();
  fs.mkdirSync(work, { recursive: true });
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1600, height: 900 }, deviceScaleFactor: 1 });
  await page.setContent(PAGE);
  const list = [];
  let n = 0;
  const shot = async (s) => {
    const f = path.join(work, `s${String(n++).padStart(5, '0')}.png`);
    await page.screenshot({ path: f });
    list.push([f, s]);
  };
  for (const sc of SCENES) {
    if (sc.card) { await page.evaluate((l) => card(l), sc.card); await shot(sc.secs); continue; }
    if (sc.slide) {
      const data = 'data:image/png;base64,' + fs.readFileSync(path.join(ROOT, sc.slide)).toString('base64');
      await page.evaluate(([s, c]) => slide(s, c), [data, sc.caption]);
      await page.waitForTimeout(150);
      await shot(sc.secs || 7); continue;
    }
    let html = '';
    for (const st of sc.steps) {
      const pr = `<span class="p">${esc(st.prompt || PROMPT)}</span>`;
      for (let k = 0; k <= st.cmd.length; k += 4) {   // type the command, 4 characters per frame
        await page.evaluate(([a, b, c]) => term(a, b, c), [sc.title, sc.caption, html + pr + `<span class="c">${esc(st.cmd.slice(0, k))}</span><span class="cur"> </span>`]);
        await shot(1 / 30);
      }
      html += pr + `<span class="c">${esc(st.cmd)}</span>\n`;
      await page.evaluate(([a, b, c]) => term(a, b, c), [sc.title, sc.caption, html]);
      await shot(0.45);
      for (const l of st.out) {                        // print the real output, line by line
        html += lineHtml(l);
        await page.evaluate(([a, b, c]) => term(a, b, c), [sc.title, sc.caption, html]);
        await shot(0.08);
      }
      await shot(st.out.length > 3 ? 2.4 : 1.5);
    }
  }
  await browser.close();
  const lines = list.map(([f, d]) => `file '${f}'\nduration ${d.toFixed(4)}`);
  lines.push(`file '${list[list.length - 1][0]}'`);
  fs.writeFileSync(path.join(work, 'frames.txt'), lines.join('\n') + '\n');
  console.log(`${list.length} frames, ${list.reduce((s, [, d]) => s + d, 0).toFixed(1)} s`);
})();
