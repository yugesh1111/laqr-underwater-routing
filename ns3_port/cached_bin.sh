#!/usr/bin/env bash
# laqr-sim with a result cache, for long batches: LAQR_BIN=ns3_port/cached_bin.sh ./run_xxx.sh ...
# A run is deterministic in its arguments, so the same arguments (and the same binary) give the same
# output. Finished runs are stored under $LAQR_CACHE (default ~/laqr_cache) and replayed on the next call,
# so a batch that a restart interrupted resumes where it stopped, even in scripts without RESUME.
REAL=${LAQR_REAL_BIN:-/home/user/ns-3/build/scratch/laqr-sim/ns3.44-laqr-sim}
C=${LAQR_CACHE:-$HOME/laqr_cache}
k=$({ stat -c %Y:%s "$REAL"; printf '%s\0' "$@"; } | sha1sum | cut -c1-40)
d=$C/${k:0:2}
f=$d/$k
if [ -f "$f.rc" ]; then
  cat "$f.out"
  cat "$f.err" >&2
  exit "$(cat "$f.rc")"
fi
mkdir -p "$d"
"$REAL" "$@" >"$f.out.$$" 2>"$f.err.$$"
rc=$?
mv "$f.out.$$" "$f.out"
mv "$f.err.$$" "$f.err"
echo "$rc" >"$f.rc.$$" && mv "$f.rc.$$" "$f.rc"
cat "$f.out"
cat "$f.err" >&2
exit "$rc"
