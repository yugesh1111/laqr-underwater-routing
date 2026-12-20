# Demo videos

| Video | Length | What it shows |
|---|---|---|
| [`laqr_demo.mp4`](laqr_demo.mp4) | 3 min 36 s | The full walk-through: fresh clone of the public repository → build → regression test → the three protocols run → replay of those runs → results |
| [`laqr_demo_100-500_nodes.mp4`](laqr_demo_100-500_nodes.mp4) | 4 min 45 s | **For the review (16 Dec 2026):** recorded from the ns-3 GUI (`ns3_port/gui/live.html`): QLFR against LAQR-E full (delivery notices, progress memory, up to 2 retries) at 100, 200, 300, 400 and 500 sensor nodes, with the legend, delivery ratio and its trend, energy and per-round charts; then delivery against size over 10 seeds. 1920×1080. How it is made: [`ns3_port/gui/README.md`](../../ns3_port/gui/README.md), section 0 |
| [`laqr_simulation.mp4`](laqr_simulation.mp4) | 85 s | The replay part alone: QLFR, LAQR-E and LAQR-E + delivery notices from the same starting positions, transmission by transmission |

The two older videos are 1280×720. Their last caption says "same network, seed and traffic"; in those runs (13 Dec 2026) the protocols shared only their starting positions. In the 100–500 node video they also share drift and packet times.

## Where the material comes from

- **Terminal parts.** Every command and every output is real. `capture.sh` recorded them on 12 Dec 2026 in a cloud Ubuntu 24.04 container (4 cores), starting from an empty directory:
  - `git clone` of the public repository;
  - `ns3_port/build_ns3.sh`: ns-3.44 and the simulator from scratch (18 min, sharing the CPU with other runs);
  - `ns3_port/regression_test.sh`: 13 of 13 reference runs reproduce the committed results exactly;
  - the three runs (300 nodes, 10 sources, sea-measured fading K = 9, seed 0, 50 rounds of 20 s). They give the same numbers as the stored evaluation rows: delivery 0.618 (QLFR), 0.806 (LAQR-E) and 0.870 (LAQR-E + notices).

  The full transcripts are in [`transcripts/`](transcripts/). The video shows the build output shortened (first and last lines). The run flags appear as two shell variables, whose values are typed out in full in the video.
- **Replay.** `ns3_port/gui/render_video.js` draws the ns-3 traces of those same three runs (`ns3_port/gui/README.md`). The counters equal the simulator's own totals: delivered packets, data transmissions, mean delay and sensor energy.
- **Results.** The slides are in [`results_slides.json`](results_slides.json). Every number comes from a summary in `ns3_port/results/` and appears in the paper.

## Rebuilding

From the repository root, with Playwright + Chromium and ffmpeg installed:

```bash
bash docs/demo/capture.sh
```

Then copy `/home/user/demo_fresh/transcripts/*` into `docs/demo/transcripts/` (edit the paths at the top of `capture.sh` for your machine).

```bash
node docs/demo/make_demo_video.js /tmp/intro intro
```

```bash
node docs/demo/make_demo_video.js /tmp/results results
```

```bash
for p in intro results; do ffmpeg -f concat -safe 0 -i /tmp/$p/frames.txt -vf fps=30,format=yuv420p -c:v libx264 -crf 22 /tmp/$p.mp4; done
```

```bash
node ns3_port/gui/render_video.js /tmp/frames && ffmpeg -framerate 30 -i /tmp/frames/f%05d.png -c:v libx264 -pix_fmt yuv420p -crf 22 /tmp/sim.mp4
```

```bash
ffmpeg -i /tmp/intro.mp4 -i /tmp/sim.mp4 -i /tmp/results.mp4 -filter_complex "[0:v]scale=1280:720,setsar=1,fps=30[a];[1:v]scale=1280:720,setsar=1,fps=30[b];[2:v]scale=1280:720,setsar=1,fps=30[c];[a][b][c]concat=n=3:v=1:a=0,format=yuv420p[v]" -map "[v]" -c:v libx264 -crf 26 docs/demo/laqr_demo.mp4
```

## Older material

[`old/`](old/) holds the 1 Dec 2026 video (`ns3_demo_2026-12-01.mp4`, protocol LAQR-CA), with its stills, transcripts and scripts.
