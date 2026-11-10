# Installing and running the project on your own laptop

Everything in this repository was built and run in a **cloud Linux container**: Ubuntu 24.04 LTS, 4 CPU cores, 16 GB RAM. The same commands work on your laptop. No special hardware is needed; this is simulation only.

| Your laptop | What to use |
|---|---|
| **Windows 10/11** | WSL2 with Ubuntu 24.04 (step 0 below), then the Ubuntu steps |
| **Ubuntu 22.04 / 24.04** | the Ubuntu steps directly |
| **macOS** | Possible (ns-3 supports macOS), but not tested for this project. Easiest path: an Ubuntu virtual machine (UTM or VirtualBox), then the Ubuntu steps |

**Minimum:** 4 CPU cores, 8 GB RAM, 15 GB free disk. More cores make the experiments faster; they don't change the results.

## 0. Windows only: install WSL2 with Ubuntu (about 10 min, once)

1. Open **PowerShell as Administrator** and run:
   ```powershell
   wsl --install -d Ubuntu-24.04
   ```
2. Restart when asked. Open **Ubuntu** from the Start menu and choose a user name and password.
3. Do everything below **inside that Ubuntu window**. Keep the project inside the Linux home folder (`~`), not under `/mnt/c/...`: builds are much faster there.
4. Browser pages served from WSL (the live viewer) open normally in your Windows browser at `http://localhost:8765`.

## 1. Install the tools (once)

```bash
sudo apt update
sudo apt install -y g++ cmake ninja-build git python3 python3-pip python3-venv
```

## 2. Get the code

```bash
git clone -b main https://github.com/Amritha902/underwater.git
cd underwater
python3 -m venv .venv && source .venv/bin/activate     # a private Python environment for this project
pip install -r requirements.txt
```

Next time you open a terminal, run `cd underwater && source .venv/bin/activate` first.

## 3. Build ns-3 and our simulator (10–15 min the first time)

```bash
bash ns3_port/build_ns3.sh ~/ns-3
```

This downloads ns-3.44 into `~/ns-3`, enables the modules we use and builds our program `laqr-sim`. When it finishes, the last lines are:

```
Finished executing the following commands:
/usr/bin/cmake --build /home/<you>/ns-3/cmake-cache -j ... --target scratch_laqr-sim_laqr-sim
```

## 4. Check that your installation reproduces our results (about 5 min)

```bash
python3 -m pytest -q qlfr_repro/tests        # expect: 11 passed
ns3_port/regression_test.sh ~/ns-3           # expect: passed 9, failed 0
```

`regression_test.sh` re-runs 9 ns-3 simulations and compares them, number for number, with the result files in the repository. If they all pass, your laptop produces exactly the same results as the paper.

## 5. Watch the simulation live

```bash
python3 ns3_port/gui/live.py --ns3 ~/ns-3 --rounds 1
```

Your browser opens <http://localhost:8765>. ns-3 runs the protocols in real time, side by side, and each transmission appears as a ring expanding at the speed of sound. Use `--rounds 6` for a 2-minute run. Press `Ctrl+C` to stop.

There's no need to install anything to look at the **replay** (`ns3_port/gui/viewer.html`) or the **video** (`docs/demo/`): open them directly.

## 6. Run one simulation yourself

```bash
export LD_LIBRARY_PATH=~/ns-3/build/lib
~/ns-3/build/scratch/laqr-sim/ns3.44-laqr-sim --protocol=laqr --ackMode=4 --rho=0.999 --ackWait=0.5 --nodes=100 --seed=0 --rounds=10
```

It prints one line:

```
protocol, nodes, seed, speed, PDR, mean delay (s), energy used (J), lifetime (s), transmissions per packet, beacons sent, MAC refusals
```

`--help` lists every option; `docs/10_runbook.md`, section 6, explains them.

## 7. Reproduce the full results

See `docs/10_runbook.md`, section 4: one command per experiment, with run times.

## 8. Edit the paper

`docs/paper/overleaf/` is a complete LaTeX project, and `docs/paper/laqr_paper_overleaf.zip` is the same project zipped.
- On **overleaf.com**: New Project → Upload Project → choose the zip.
- Locally (`sudo apt install texlive-publishers texlive-latex-extra latexmk`): `cd docs/paper/overleaf && latexmk -pdf main.tex`.

## Troubleshooting

| Problem | Fix |
|---|---|
| `error while loading shared libraries: libns3.44-…` | `export LD_LIBRARY_PATH=~/ns-3/build/lib` |
| The build is killed or very slow | Too little RAM: close other programs. In WSL, give it more memory in `%UserProfile%\.wslconfig` (`[wsl2]` then `memory=8GB`) |
| `simulator not found` from `live.py` | Run step 3 first, or pass `--ns3 /path/to/your/ns-3` |
| The live page stays blank for a few seconds | Normal: each round begins with 6 s of beacons before data packets move |
| `regression_test.sh` fails | Your simulator source differs from the repository, or the build is stale. Run `git status`, then repeat step 3 |
