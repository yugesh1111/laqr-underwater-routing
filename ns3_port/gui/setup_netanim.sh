#!/usr/bin/env bash
# Build NetAnim, ns-3's own animation program: official source (nsnam), release 3.110, plus netanim-3.110.patch.
# The patch (1) takes the official repository's later fix for 3.110, which draws no wireless packet at all, and (2) adds a start
# option that opens and plays a file, so that two windows can run side by side on the same clock. Opened without a file, the
# program is the official one apart from fix (1). Needs git, cmake, a C++ compiler and Qt 6 (macOS: brew install qt; Ubuntu: qt6-base-dev).
# Usage: bash ns3_port/gui/setup_netanim.sh [folder, default: netanim next to this repository]
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
TO=${1:-$(cd "$HERE/../../.." && pwd)/netanim}
[ ! -e "$TO" ] || { echo "$TO exists already; give another folder"; exit 1; }
git clone --quiet --depth 1 --branch netanim-3.110 https://gitlab.com/nsnam/netanim.git "$TO"
git -C "$TO" apply "$HERE/netanim-3.110.patch"
cmake -S "$TO" -B "$TO/build" -DCMAKE_BUILD_TYPE=Release
cmake --build "$TO/build" -j 4
echo "Built $TO/build/bin/netanim"
