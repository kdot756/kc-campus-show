#!/usr/bin/env bash
# Starts a new episode by copying EP33's working files and renaming them.
#     bash /opt/kc/new-episode.sh 34 "the-dorm-heist"
# You still rewrite the story parts (sets, props, blocking, music, covers) inside the copied files.
set -euo pipefail
N="${1:?episode number, e.g. 34}"; SLUG="${2:?short slug, e.g. the-dorm-heist}"
N=$(printf '%02d' "$N")
[ "$N" -ge 34 ] || { echo "Only EP34 and later. EP01-EP33 are finished and locked."; exit 1; }
SHOW="/opt/kc/Youtube/Shorts Rebrand/KC Campus Show"
P="$SHOW/production"; B="$P/blender"
E="EP$N"; e="ep$N"
[ -e "$B/$e.py" ] && { echo "$e already exists - not overwriting."; exit 1; }

mkdir -p "$SHOW/Audio/$E" "$SHOW/Videos/$E/cover" "$SHOW/Videos/$E/check" "$B/renders/$E"
cp "$SHOW/Audio/EP33-example/sources.json" "$SHOW/Audio/$E/sources.json"
copyfix() { sed -e "s/EP33/$E/g" -e "s/ep33/$e/g" -e "s/Ep33/Ep$N/g" "$1" > "$2"; echo "  made $2"; }
copyfix "$P/mix-ep33.py"        "$P/mix-$e.py"
copyfix "$P/captions-ep33.py"   "$P/captions-$e.py"
copyfix "$P/finish-ep33.py"     "$P/finish-$e.py"
copyfix "$B/ep33.py"            "$B/$e.py"
copyfix "$B/review_ep33.py"     "$B/review_$e.py"
[ -f "$B/check_ep33_shots.py" ] && copyfix "$B/check_ep33_shots.py" "$B/check_${e}_shots.py"

cat > "$P/episode-qa-$e.json" <<JSON
{
  "episode": "$E",
  "script": "Scripts/${e}_${SLUG//-/_}_KC.md",
  "timeline": "Audio/$E/timeline.json",
  "build_script": "$e.py",
  "blend": "production/blender/$e.blend",
  "render_script": "review_$e.py",
  "render_args": "frames 1 PROGRAM_END_EXCLUSIVE",
  "finish_script": "finish-$e.py",
  "master": "Videos/$E/KC-Campus-Show-$E-Title.mp4",
  "render_report": "Videos/$E/render-report.json",
  "story_gate": "Audio/$E/story-gate.json"
}
JSON
( cd "$P" && sha256sum "mix-$e.py" "blender/$e.py" > "blender/renders/$E/.untouched.sha" )
echo "  made $P/episode-qa-$e.json  (make-episode.sh fills in the master file name for you)"
cat > "$SHOW/Audio/$E/story-gate.json.TODO" <<'JSON'
{
  "climax_line_id": "L??",
  "kc_solves": true,
  "plant_line_id": "L??",
  "payoff_line_id": "L??",
  "two_parter_requested_by_kendal": false,
  "continues_to_next_episode": false,
  "resolution_evidence": "One honest sentence: what KC does with the planted item/idea and how that ends this episode."
}
JSON
echo "  made $SHOW/Audio/$E/story-gate.json.TODO  (fill it in, save as story-gate.json)"
echo
echo "Next: save Kendal's script as $SHOW/Scripts/${e}_${SLUG//-/_}_KC.md  (guide step 2)."
