#!/usr/bin/env bash
# One-time setup: installs Python packages and downloads the free Kokoro voice model (~120 MB).
set -e
cd "$(dirname "$0")"
pip install -r requirements.txt
mkdir -p models
BASE=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
[ -f models/kokoro.onnx ] || curl -L -o models/kokoro.onnx "$BASE/kokoro-v1.0.int8.onnx"
[ -f models/voices.bin ]  || curl -L -o models/voices.bin  "$BASE/voices-v1.0.bin"
command -v ffmpeg >/dev/null || echo "NOTE: install ffmpeg too (e.g. 'sudo apt install ffmpeg' or 'brew install ffmpeg')"
echo "Setup done. Try: python make_video.py scripts/sky_blue.json"
