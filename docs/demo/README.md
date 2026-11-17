# Demo: how the project was installed, built, verified and run

**Video:** [`ns3_demo.mp4`](ns3_demo.mp4) (93 s, 1600×900).

Every command and output in it is real, captured in the cloud Ubuntu 24.04 container where the work was done. The full transcripts are in [`transcripts/`](transcripts/).

| Part | What you see |
|---|---|
| 1 | Install the tools, clone the repository, look at `docs/` |
| 2 | Build ns-3.44 and the LAQR simulator (`ns3_port/build_ns3.sh`) |
| 3 | Verify: 11 unit tests, then the regression test (9/9 runs match the committed results exactly) |
| 4 | Run one simulation and read its output line |
| 5 | **Live:** ns-3 running QLFR, LAQR v1 and LAQR-CA in real time in the browser (`ns3_port/gui/live.py`) |
| 6 | Base-paper reproduction and the main results |

| Still | |
|---|---|
| ![terminal](demo_terminal.png) | Regression test: passed 9, failed 0 |
| ![live](demo_live.png) | Live ns-3 view of the three protocols on the same network |

**To do the same on your laptop**, follow [`../INSTALL.md`](../INSTALL.md).

**To rebuild the video:**

1. Record the live view with `record_live.js`.
2. Build the frames:
   ```bash
   node docs/demo/make_demo_video.js <live_frames_dir> <work_dir>
   ```
3. Encode the video with the `ffmpeg` command given at the top of `make_demo_video.js`.

The video shows LAQR-CA, the protocol as of the recording. LAQR-CB (bias-corrected) followed. Its results are in [`../08b_bias_corrected_estimator.md`](../08b_bias_corrected_estimator.md).
