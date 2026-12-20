#!/usr/bin/env bash
# Proves the setup works before you touch an episode. Every line must say OK.
#     bash /opt/kc/smoke-test.sh
KC=/opt/kc
SHOW="$KC/Youtube/Shorts Rebrand/KC Campus Show"
PY="$KC/Youtube/_voice-lab/.venv/bin/python"
CAP="$KC/Youtube/Reddit Stories/_scraper/caption-frames.exe"
fail=0
ok()  { echo "OK    $*"; }
bad() { echo "FAIL  $*"; fail=1; }

blender --version 2>/dev/null | head -1 | grep -q "Blender 5" && ok "blender: $(blender --version | head -1)" || bad "blender missing (run setup.sh)"
ffmpeg -version >/dev/null 2>&1 && ok "ffmpeg" || bad "ffmpeg missing"
pwsh -NoProfile -Command 'exit 0' >/dev/null 2>&1 && ok "pwsh" || bad "pwsh missing"
"$PY" -c "import torch, torchaudio, librosa, soundfile, scipy, PIL, numpy" 2>/dev/null && ok "python packages" || bad "python packages (re-run setup.sh step 4)"
[ -n "${ELEVENLABS_API_KEY:-}" ] && ok "ELEVENLABS_API_KEY is set" || bad "ELEVENLABS_API_KEY not set - ask Kendal (guide step S3)"

# caption renderer: 1 second of 1080x400 BGRA frames = 30*1080*400*4 bytes
printf 'G\t0.0\t0.9\nW\t0.0\tTEST\n' > /tmp/kc-cap.tsv
bytes=$("$CAP" /tmp/kc-cap.tsv - 1 30 "$KC/fonts/arialbd.ttf" 0 1080 400 120 '#FF73B8' 2>/dev/null | wc -c)
[ "$bytes" -ge 50000000 ] && ok "caption renderer ($bytes bytes)" || bad "caption renderer (got $bytes bytes; check mono + libgdiplus)"

# Blender + the show's character library: renders the cast line-up
cd "$SHOW/production/blender"
rm -f renders/lineup_ep03.png
pwsh -NoProfile -File run-blender.ps1 -Script lineup_ep03.py -TimeoutMin 30 >/dev/null
[ -s renders/lineup_ep03.png ] && ok "Blender render: $SHOW/production/blender/renders/lineup_ep03.png (LOOK at it: Roblox-style cast in a row)" \
  || bad "Blender render failed - read renders/blender-lineup_ep03.log and renders/lineup_ep03.log"

echo
[ $fail -eq 0 ] && echo "ALL OK - ready for episodes." || echo "Fix every FAIL above before making an episode."
exit $fail
