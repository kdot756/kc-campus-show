#!/usr/bin/env bash
# Runs every mechanical step of an episode. It stops with a clear message when you have to fix or write something.
#
#   bash /opt/kc/make-episode.sh 34          part 1: voices, mix, captions, build, all checks, review contact sheet
#   bash /opt/kc/make-episode.sh 34 render   part 2: full render, covers, final MP4, final checks, tags, zip
#
# Re-run the same command after every fix. Finished steps are skipped (voices are never paid for twice).
set -uo pipefail
N=$(printf '%02d' "${1:?episode number, e.g. 34}"); PART="${2:-prep}"
E="EP$N"; e="ep$N"
SHOW="/opt/kc/Youtube/Shorts Rebrand/KC Campus Show"; P="$SHOW/production"; B="$P/blender"
A="$SHOW/Audio/$E"; V="$SHOW/Videos/$E"; CFG="$P/episode-qa-$e.json"; R="$B/renders/$E"
step() { printf '\n========== %s ==========\n' "$*"; }
stop() { printf '\nSTOPPED: %s\n' "$*"; exit 1; }
cd "$SHOW" || stop "kit missing"
[ -f "$CFG" ] || stop "run: bash /opt/kc/new-episode.sh $N <slug>  first"
SCRIPT=$(py -c "import json;print(json.load(open('$CFG'))['script'])")

if [ "$PART" = "prep" ]; then
  step "0. Inputs present?"
  [ -f "$SCRIPT" ] || stop "write the script at $SHOW/$SCRIPT (copy the EP33 script's layout; guide step 2)"
  grep -q "^## Voice sheet" "$SCRIPT" || stop "$SCRIPT has no '## Voice sheet' section"
  cmp -s "$A/sources.json" "$SHOW/Audio/EP33-example/sources.json" && stop "edit $A/sources.json for THIS episode's characters and lines (guide step 3)"
  [ -f "$A/story-gate.json" ] || stop "write $A/story-gate.json (guide step 4)"
  [ -n "${ELEVENLABS_API_KEY:-}" ] || stop "ELEVENLABS_API_KEY not set - ask Kendal to set it (guide setup step S3)"
  echo "OK"

  step "1. Voices (ElevenLabs Adam takes)"
  py production/tts-elevenlabs.py "$A/sources.json" || stop "ElevenLabs failed (401/quota = tell Kendal, don't retry)"

  step "2. Cut + pitch each line"
  out=$(py production/cut-lines.py "$SCRIPT" "$A" "$A/sources.json" 2>&1); echo "$out"
  echo "$out" | grep -qiE "missing: \[.+\]|not found|alignment failed" && stop "some lines were not found: make sources.json text match the voice sheet word for word, delete that character's mp3 in $A/adam/, re-run"

  untouched() { ( cd "$P" && grep " $1\$" "$R/.untouched.sha" | sha256sum -c --status - ) 2>/dev/null; }
  untouched "mix-$e.py" && stop "voices are done. Now edit production/mix-$e.py for THIS story (line gaps, music, SFX, beats, the hush before the reveal; guide step 5), then run this command again."
  step "3. Mix + timeline"
  py "production/mix-$e.py" || stop "mix-$e.py failed - read the error above"
  step "4. Captions"
  py "production/captions-$e.py" || stop "captions-$e.py failed - read the error above"

  untouched "blender/$e.py" && stop "voices, mix, timeline and captions are done. Now write the scene in production/blender/$e.py for THIS story (guide step 6), then run this command again."
  step "5. Build the scene + every automatic check"
  pwsh -NoProfile -File production/complete-epNN.ps1 -Config "$CFG" -Stage Validate \
    || stop "a check FAILED. Read the newest report in $R/ (and $B/renders/blender-*.log). Fix the EPISODE (never the check), re-run. Same check failing 3 times = send Kendal the report."

  step "6. Review stills + contact sheet"
  ( cd "$B" && pwsh -NoProfile -File run-blender.ps1 -Blend "$e.blend" -Script "review_$e.py" -Args "review" -TimeoutMin 60 )
  ls "$R/review/"*.jpg >/dev/null 2>&1 || stop "no review stills in $R/review - read $B/renders/blender-review_$e.log"
  ffmpeg -y -v error -pattern_type glob -i "$R/review/*.jpg" -vf "scale=270:-1,tile=6x5" "$R/contact-sheet.jpg"
  printf '\nPART 1 DONE.\nNOW: open %s and compare it with /opt/kc/reference/01-MATCH-THIS-EP12-whole-episode.jpg.\n' "$R/contact-sheet.jpg"
  echo "If anything looks like /opt/kc/reference/10-AVOID-*, fix $B/$e.py and run part 1 again."
  echo "When it looks right: bash /opt/kc/make-episode.sh $N render"
  exit 0
fi

[ "$PART" = "render" ] || stop "second argument must be 'render' (or nothing)"
[ -f "$R/audited-scene-sha256.txt" ] || stop "run part 1 first"

step "7. Render every frame (resumes after any stop)"
END=$(py -c "import json;print(json.load(open('$A/timeline.json'))['end'])"); NEED=$((END-1))
for i in $(seq 1 40); do
  ( cd "$B" && pwsh -NoProfile -File run-blender.ps1 -Blend "$e.blend" -Script "review_$e.py" -Args "frames 1 $END" -TimeoutMin 600 )
  DIR=$(ls -dt "$B"/frames_${e}_*/ 2>/dev/null | head -1); n=$( [ -n "$DIR" ] && ls "$DIR" | wc -l || echo 0 )
  echo "frames done: $n / $NEED"; [ "$n" -ge "$NEED" ] && break
done
[ "$n" -ge "$NEED" ] || stop "render incomplete ($n/$NEED). Run this same command again; it continues where it stopped."

step "8. Covers"
py "production/finish-$e.py" covers || stop "covers failed - read the error"
echo "LOOK at $V/cover/Short-cover.png and Short-cover-feed200.png (words readable at 200 px, subject not blocked)."

step "9. Final MP4 + audio check"
TITLE=$(grep -oP "^TITLE='\K[^']+" "production/finish-$e.py") || stop "set TITLE='Your-Title-With-Dashes' in production/finish-$e.py"
[ "$TITLE" = "Santa-Laser-Shootout" ] && stop "TITLE in finish-$e.py is still EP33's - change it (and delete the picture_provenance line)"
grep -q "reused-prefix.json" "production/finish-$e.py" && stop "delete the picture_provenance=... reused-prefix.json line in production/finish-$e.py (EP33 only)"
py - "$CFG" "$E" "$TITLE" <<'PY'
import json,sys; p,E,T=sys.argv[1:]; d=json.load(open(p)); d["master"]=f"Videos/{E}/KC-Campus-Show-{E}-{T}.mp4"; json.dump(d,open(p,"w"),indent=2)
PY
pwsh -NoProfile -File production/complete-epNN.ps1 -Config "$CFG" -Stage Encode \
  || stop "encode or audio check FAILED. Audio only: fix mix-$e.py, run steps 3-4 by hand (py production/mix-$e.py; py production/captions-$e.py), then re-run this command."

step "10. Check the finished MP4"
MP4="$V/KC-Campus-Show-$E-$TITLE.mp4"; mkdir -p "$V/check"
ffprobe -v error -show_entries stream=width,height,r_frame_rate -of csv=p=0 "$MP4"
ffmpeg -i "$MP4" -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I|LRA|Peak):" | tail -3
ffmpeg -y -v error -i "$MP4" -vf "fps=1/5,scale=360:-1,tile=4x4" -frames:v 1 "$V/check/final-contact.jpg"
echo "LOOK at $V/check/final-contact.jpg (captions readable, last frame = cover). Want: 1080,1920,30/1 | I about -14 LUFS | LRA >= 3"

step "11. Tag research"
TOPIC=$(echo "$TITLE" | tr '-' ' ')
py "/opt/kc/Youtube/Shorts Rebrand/Claude-Remake-Kit/Episodes/06-phone-predicts-future/production/tag-research.py" \
   --name "$E $TOPIC" --out "$V" "roblox story" "$TOPIC" "college dorm roblox story" "roblox story funny" || echo "(tag research failed - retry once, then note it in the report)"

if ls "$V"/UPLOAD*.md >/dev/null 2>&1; then
  step "12. Pack for Kendal"; bash /opt/kc/deliver.sh "$N"
else
  printf '\nALMOST DONE: write %s/UPLOAD - %s %s.md (copy the EP33 one; tags ONLY from the tag research file), then run:\n  bash /opt/kc/deliver.sh %s\n' "$V" "$E" "$TOPIC" "$N"
fi
