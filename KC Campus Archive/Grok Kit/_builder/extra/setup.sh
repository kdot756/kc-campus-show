#!/usr/bin/env bash
# ONE-TIME SETUP for the KC Campus Show pipeline.
# Target: Ubuntu 22.04 or 24.04, x86-64, internet access, ~25 GB free disk, 16 GB RAM, NVIDIA GPU strongly preferred.
# Run from anywhere AFTER the kit is unzipped so that this file is /opt/kc/setup.sh:
#     bash /opt/kc/setup.sh
# Safe to run again: every step skips work that is already done.
set -euo pipefail
KC=/opt/kc
SHOW="$KC/Youtube/Shorts Rebrand/KC Campus Show"
LAB="$KC/Youtube/_voice-lab"
BLENDER_VERSION="${BLENDER_VERSION:-5.3.1}"          # Kendal's PC runs Blender 5.3.1. Keep the same version.
SUDO=""; [ "$(id -u)" -ne 0 ] && SUDO="sudo"
say() { printf '\n=== %s ===\n' "$*"; }

[ -d "$SHOW/production" ] || { echo "Kit not found at $SHOW. Unzip KC-Campus-Show-Grok-Kit.zip into /opt first (it creates /opt/kc)."; exit 1; }

say "1/7 System packages (ffmpeg, mono, fonts, OpenGL/Vulkan libraries for Blender)"
$SUDO apt-get update -y
$SUDO env DEBIAN_FRONTEND=noninteractive apt-get install -y \
  ffmpeg mono-devel libgdiplus fonts-liberation python3 python3-venv python3-pip \
  wget curl unzip zip xz-utils jq ca-certificates \
  libxi6 libxxf86vm1 libxfixes3 libxrender1 libxkbcommon0 libxkbcommon-x11-0 libsm6 libice6 \
  libgl1 libegl1 libgl1-mesa-dri libglu1-mesa libvulkan1 mesa-vulkan-drivers

say "2/7 PowerShell (pwsh) - the episode supervisor script is PowerShell"
if ! command -v pwsh >/dev/null; then
  . /etc/os-release
  wget -q "https://packages.microsoft.com/config/ubuntu/${VERSION_ID}/packages-microsoft-prod.deb" -O /tmp/msprod.deb
  $SUDO dpkg -i /tmp/msprod.deb
  $SUDO apt-get update -y
  $SUDO env DEBIAN_FRONTEND=noninteractive apt-get install -y powershell
fi
pwsh -NoProfile -Command '$PSVersionTable.PSVersion.ToString()'

say "3/7 Blender $BLENDER_VERSION"
if ! blender --version 2>/dev/null | grep -q "Blender $BLENDER_VERSION"; then
  MM="${BLENDER_VERSION%.*}"
  TAR="blender-${BLENDER_VERSION}-linux-x64.tar.xz"
  wget -q --show-progress "https://download.blender.org/release/Blender${MM}/${TAR}" -O "/tmp/${TAR}"
  $SUDO rm -rf /opt/blender && $SUDO mkdir -p /opt/blender
  $SUDO tar -xf "/tmp/${TAR}" -C /opt/blender --strip-components=1
  $SUDO ln -sf /opt/blender/blender /usr/local/bin/blender
fi
blender --version | head -1

say "4/7 Python voice/caption environment ($LAB/.venv)"
[ -x "$LAB/.venv/bin/python" ] || python3 -m venv "$LAB/.venv"
"$LAB/.venv/bin/python" -m pip install --upgrade pip wheel
"$LAB/.venv/bin/python" -m pip install torch==2.6.0 torchaudio==2.6.0 --index-url https://download.pytorch.org/whl/cpu \
  || "$LAB/.venv/bin/python" -m pip install torch torchaudio --index-url https://download.pytorch.org/whl/cpu
"$LAB/.venv/bin/python" -m pip install numpy==1.26.4 scipy soundfile pillow librosa praat-parselmouth yt-dlp
$SUDO ln -sf "$LAB/.venv/bin/yt-dlp" /usr/local/bin/yt-dlp
# download the wav2vec2 aligner model once (used to cut voice lines and time the captions)
"$LAB/.venv/bin/python" -c "import torchaudio; torchaudio.pipelines.WAV2VEC2_ASR_BASE_960H.get_model(); print('aligner model ready')"
# 'py' = the same python, so commands copied from the Windows docs still work
$SUDO ln -sf "$LAB/.venv/bin/python" /usr/local/bin/py

say "5/7 Caption renderer (C# compiled with Mono)"
CAP="$KC/Youtube/Reddit Stories/_scraper"
mcs -optimize -r:System.Drawing.dll -out:"$CAP/caption-frames-mono.exe" "$CAP/caption-frames.cs"
chmod +x "$CAP/caption-frames.exe"

say "6/7 Fonts (/opt/kc/fonts) - free heavy fonts for captions + covers"
mkdir -p "$KC/fonts"
LIB=/usr/share/fonts/truetype/liberation
ln -sf "$LIB/LiberationSans-Bold.ttf" "$KC/fonts/arialbd.ttf"       # stands in for Arial Bold in old scripts
ln -sf "$LIB/LiberationSans-Bold.ttf" "$KC/fonts/ariblk.ttf"
ln -sf "$LIB/LiberationSans-Bold.ttf" "$KC/fonts/impact.ttf"
GF=https://github.com/google/fonts/raw/main/ofl
for f in luckiestguy/LuckiestGuy-Regular.ttf bangers/Bangers-Regular.ttf anton/Anton-Regular.ttf \
         lilitaone/LilitaOne-Regular.ttf titanone/TitanOne-Regular.ttf archivoblack/ArchivoBlack-Regular.ttf \
         russoone/RussoOne-Regular.ttf bowlbyone/BowlbyOne-Regular.ttf chewy/Chewy-Regular.ttf \
         bungee/Bungee-Regular.ttf; do
  out="$KC/fonts/$(basename "$f")"
  [ -s "$out" ] || wget -q "$GF/$f" -O "$out" || { rm -f "$out"; echo "  (could not fetch $f, skipped)"; }
done
ls "$KC/fonts"

say "7/7 Folders + permissions"
mkdir -p "$KC/OUT" "$SHOW/production/blender/renders"
chmod +x "$KC"/*.sh
echo
echo "SETUP DONE. Next: ask Kendal to set his ElevenLabs key (see GROK - START HERE.md, step S3),"
echo "then run:  bash /opt/kc/smoke-test.sh"
