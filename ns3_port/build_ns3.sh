#!/usr/bin/env bash
# Fetch and build ns-3 (release) with the modules the QLFR/LAQR port needs, and link our program
# (ns3_port/scratch/laqr-sim) into the ns-3 scratch directory.
# Usage: bash ns3_port/build_ns3.sh [NS3_DIR]   (default: ../../ns-3 relative to this script, i.e. next to the repo)
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
NS3_DIR="${1:-$HERE/../../ns-3}"
TAG="ns-3.44"
if [ ! -d "$NS3_DIR/.git" ]; then
  git clone --depth 1 --branch "$TAG" https://github.com/nsnam/ns-3-dev-git "$NS3_DIR"
fi
ln -sfn "$HERE/scratch/laqr-sim" "$NS3_DIR/scratch/laqr-sim"
ln -sfn "$HERE/scratch/laqr-validate" "$NS3_DIR/scratch/laqr-validate"
cd "$NS3_DIR"
# ns-3.44's ./ns3 script does not start under Python 3.15 (argparse rejects one of its options), so use the first Python that can run it.
PY=""
for p in python3 /usr/bin/python3 python3.13 python3.12 python3.11 python3.10; do
  if command -v "$p" >/dev/null && "$p" ./ns3 --help >/dev/null 2>&1; then PY=$p; break; fi
done
[ -n "$PY" ] || { echo "no Python found that can run ./ns3 (3.15 cannot; install 3.13 or older)" >&2; exit 1; }
"$PY" ./ns3 configure -d release --disable-examples --disable-tests \
  --enable-modules="core;network;mobility;energy;uan;propagation;netanim" -G Ninja
"$PY" ./ns3 build scratch/laqr-sim/laqr-sim scratch/laqr-validate/laqr-validate
