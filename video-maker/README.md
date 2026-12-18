# Faceless video maker (YouTube Shorts / Instagram Reels)

Turns a short JSON script into a vertical 1080×1920 MP4 with:
- **AI voiceover**: [Kokoro](https://github.com/thewh1teagle/kokoro-onnx), free, runs offline, no API key
- **Animated illustrations**, drawn in code
- **Word-by-word highlighted captions**
- **Soft background music**, generated in code (no copyright claims)

## Setup (one time)
```bash
./setup.sh
```
Needs Python 3.9+ and ffmpeg.

## Make a video
```bash
python make_video.py scripts/sky_blue.json
```
Output: `output/sky_blue.mp4` (~2 minutes for a 40 s video on a normal laptop CPU).

## Write your own script
Copy `scripts/sky_blue.json` and edit it:

| field | meaning |
|---|---|
| `voice` | e.g. `af_heart`, `af_bella`, `am_michael`, `bf_emma` (British), `hf_alpha` / `hm_omega` (Hindi) |
| `lang`  | `en-us`, `en-gb`, `hi` (Hindi), `es`, `fr-fr`, `it`, `pt-br`, `ja`, `cmn` |
| `speed` | 0.8 – 1.3 |
| `handle` | your @channel name shown at the bottom |
| `scenes[].headline` | big title at the top of the scene |
| `scenes[].text` | what the voice says; also becomes the captions |
| `scenes[].visual` | animation: `question`, `spectrum`, `particles`, `waves`, `eye`, `sunset`, `cta` |
| `scenes[].bg` | two hex colors for the background gradient |

New topics usually need new visuals: add a `v_<name>(L, lt, dur)` function in
`make_video.py` and register it in `VISUALS`.

## Tips for Reels/Shorts
- Hook in the first 2–3 seconds (ask a question).
- Keep it 30–60 s.
- End with a follow call-to-action.
