#!/usr/bin/env bash
# One-time setup for a fresh machine or cloud session. Safe to run again.
# Installs: our engine (Kokoro voice), Whisper, yt-dlp, Manim, HyperFrames, lemo-opuscar.
set -e
cd "$(dirname "$0")"
ROOT=$(pwd)
VENDOR=${VENDOR:-$HOME/studio-vendor}
mkdir -p "$VENDOR" engine/models

echo "== Python packages"
pip install -q -r engine/requirements.txt yt-dlp faster-whisper imageio-ffmpeg
# Manim: its 'srt' dependency fails to build on some Debian Pythons; install srt.py by hand if needed.
if ! python3 -c "import manim" 2>/dev/null; then
  pip install -q srt manim 2>/dev/null || {
    tmp=$(mktemp -d); pip download -q --no-deps --no-binary :all: srt -d "$tmp"
    tar xzf "$tmp"/srt-*.tar.gz -C "$tmp"; cp "$tmp"/srt-*/srt.py "$(python3 -c 'import site;print(site.getsitepackages()[0])')/"
    pip install -q --no-deps manim
    pip show manim | sed -n 's/^Requires: //p' | tr ',' '\n' | grep -viE '^ ?srt$' | xargs pip install -q; }
fi

echo "== ffmpeg 7+ (lemo-opuscar needs it)"
if ! ffmpeg -version 2>/dev/null | head -1 | grep -qE 'version n?([7-9]|[1-9][0-9])'; then
  F=$(python3 -c "import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())")
  mkdir -p "$HOME/.local/bin" && ln -sf "$F" "$HOME/.local/bin/ffmpeg"
  echo "  linked $F as ~/.local/bin/ffmpeg (put ~/.local/bin first on PATH)"
fi

echo "== Kokoro voice model"
BASE=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
[ -f engine/models/kokoro.onnx ] || curl -sSL -o engine/models/kokoro.onnx "$BASE/kokoro-v1.0.int8.onnx"
[ -f engine/models/voices.bin ]  || curl -sSL -o engine/models/voices.bin  "$BASE/voices-v1.0.bin"

echo "== Style libraries (kept outside the repo; they have their own licences)"
for r in lemomo-ai/lemo-opuscar heygen-com/hyperframes; do
  d="$VENDOR/$(basename $r)"
  if [ -d "$d/.git" ]; then git -C "$d" pull -q --ff-only || true
  else GIT_LFS_SKIP_SMUDGE=1 git clone -q --depth 1 "https://github.com/$r" "$d"; fi
done
(cd "$VENDOR/lemo-opuscar" && sh plugin/skills/lemo-opuscar/scripts/setup.sh deps voice | tail -3)
command -v hyperframes >/dev/null || npm install -g hyperframes --no-audit --no-fund --loglevel=error

echo "== Done. Libraries in $VENDOR"
