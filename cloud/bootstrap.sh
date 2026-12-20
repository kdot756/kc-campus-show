#!/usr/bin/env bash
# Run inside a Linux x86-64 Codex Cloud checkout. No rendering or paid work.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
EPISODE="${1:-46}"
EPISODE="${EPISODE#EP}"
[[ "$EPISODE" =~ ^[0-9]+$ ]] || { echo 'Pass an episode number, for example: bash cloud/bootstrap.sh 46' >&2; exit 2; }
command -v git >/dev/null || { echo 'git is required' >&2; exit 1; }
command -v git-lfs >/dev/null || { echo 'git-lfs is required' >&2; exit 1; }
command -v python3 >/dev/null || { echo 'python3 is required' >&2; exit 1; }
command -v ffmpeg >/dev/null || { echo 'ffmpeg is required' >&2; exit 1; }
command -v ffprobe >/dev/null || { echo 'ffprobe is required' >&2; exit 1; }
command -v pwsh >/dev/null || { echo 'PowerShell 7 (pwsh) is required for the episode supervisors' >&2; exit 1; }
[[ "$(uname -s)" == Linux && "$(uname -m)" == x86_64 ]] || { echo 'This bootstrap needs Linux x86-64' >&2; exit 1; }

cd "$ROOT"
git lfs install --local
LFS_INCLUDE="production/blender/ep${EPISODE}.blend,Audio/EP${EPISODE}/**,kit/fonts/**"
if [[ "$EPISODE" == 47 || "$EPISODE" == 40 ]]; then
  # Both New Year's stories use the EP39 lounge as their starting set.
  LFS_INCLUDE="$LFS_INCLUDE,production/blender/ep39.blend"
fi
git lfs pull --include="$LFS_INCLUDE"
if [[ -f "production/blender/ep${EPISODE}.blend" ]]; then
  echo "Existing EP${EPISODE} scene is available."
else
  echo "EP${EPISODE} has no scene yet; bootstrap is ready for a new build."
fi

if ! command -v blender >/dev/null || ! blender --version 2>/dev/null | sed -n '1p' | grep -q '^Blender 5\.3\.1$'; then
  TOOLS="$ROOT/.cloud-tools"
  ARCHIVE="$TOOLS/blender-5.3.1-linux-x64.tar.xz"
  mkdir -p "$TOOLS"
  if [[ ! -f "$ARCHIVE" ]]; then
    command -v curl >/dev/null || { echo 'curl is required to get Blender 5.3.1' >&2; exit 1; }
    curl --fail --location --retry 3 --output "$ARCHIVE" \
      'https://mirror.blender.org/release/Blender5.3/blender-5.3.1-linux-x64.tar.xz'
  fi
  printf '%s  %s\n' '32949925325bb85ee4273ea4c05841aa7abad81c5549c1543409f6824bc182fe' "$ARCHIVE" | sha256sum --check --status
  if [[ ! -x "$TOOLS/blender/blender" ]]; then
    mkdir -p "$TOOLS/blender"
    tar -xf "$ARCHIVE" -C "$TOOLS/blender" --strip-components=1
  fi
  export PATH="$TOOLS/blender:$PATH"
fi

python3 -m venv "$ROOT/.cloud-venv"
"$ROOT/.cloud-venv/bin/python" -m pip install 'numpy==1.26.4' scipy soundfile pillow

printf 'Repository: %s\n' "$ROOT"
printf 'Episode: EP%s\n' "$EPISODE"
blender --version | sed -n '1p'
ffmpeg -version | sed -n '1p'
"$ROOT/.cloud-venv/bin/python" -c 'import numpy, scipy, soundfile, PIL; print("Python audio and image dependencies ready")'
printf 'Bootstrap complete. Check cloud/README.md before submitting a farm job.\n'
