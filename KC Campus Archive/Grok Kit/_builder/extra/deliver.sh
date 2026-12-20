#!/usr/bin/env bash
# Packs a finished episode for Kendal to download.
#     bash /opt/kc/deliver.sh 34
set -euo pipefail
N=$(printf '%02d' "${1:?episode number}")
E="EP$N"
V="/opt/kc/Youtube/Shorts Rebrand/KC Campus Show/Videos/$E"
OUT="/opt/kc/OUT/KC-Campus-Show-$E.zip"
ls "$V"/*.mp4 >/dev/null 2>&1 || { echo "No MP4 in $V - the episode is not finished."; exit 1; }
[ -f "$V/cover/Short-cover.png" ] || { echo "No cover/Short-cover.png - make the cover first."; exit 1; }
ls "$V"/UPLOAD*.md >/dev/null 2>&1 || { echo "No UPLOAD md - write it first."; exit 1; }
mkdir -p /opt/kc/OUT
rm -f "$OUT"
cd "$V"
zip -r "$OUT" ./*.mp4 ./*.md cover render-report.json check -x '*.tmp' >/dev/null
echo "READY FOR KENDAL: $OUT ($(du -h "$OUT" | cut -f1))"
