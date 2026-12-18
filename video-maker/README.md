# Faceless video maker (YouTube Shorts / Instagram Reels)

Turns a short JSON script into a vertical 1080×1920 MP4 with:
- **AI voiceover**, two free engines:
  - [Kokoro](https://github.com/thewh1teagle/kokoro-onnx): runs offline, English, Hindi and more
  - Microsoft Edge voices via [edge-tts](https://github.com/rany2/edge-tts): online, no key, includes **Gujarati** (mixes English words naturally)
- **Optional cartoon host** whose mouth moves with the voice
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
python make_video.py scripts/sky_blue.json            # English, Kokoro voice
python make_video.py scripts/sky_blue_gujarati.json   # Gujarati + English, Edge voice, cartoon host
```
Output: `output/sky_blue.mp4` (~2 minutes for a 40 s video on a normal laptop CPU).

## Write your own script
Copy `scripts/sky_blue.json` and edit it:

| field | meaning |
|---|---|
| `engine` | `kokoro` (default, offline) or `edge` (online, needed for Gujarati) |
| `voice` | e.g. `af_heart`, `af_bella`, `am_michael`, `bf_emma` (British), `hf_alpha` / `hm_omega` (Hindi) |
| | Edge: `gu-IN-DhwaniNeural` (female), `gu-IN-NiranjanNeural` (male), `hi-IN-SwaraNeural`, `en-IN-NeerjaNeural`… |
| `rate` | Edge only, e.g. `+5%`, `-10%` |
| `character` | `{"color": "#ffb703"}` to show the talking host; leave out for no host |
| `lang`  | `en-us`, `en-gb`, `hi` (Hindi), `es`, `fr-fr`, `it`, `pt-br`, `ja`, `cmn` |
| `speed` | Kokoro only, 0.8 – 1.3 |
| `handle` | your @channel name shown at the bottom |
| `scenes[].headline` | big title at the top of the scene |
| `scenes[].text` | what the voice says; also becomes the captions |
| `scenes[].visual` | animation: `question`, `spectrum`, `particles`, `waves`, `eye`, `sunset`, `cta` |
| `scenes[].bg` | two hex colors for the background gradient |

New topics usually need new visuals: add a `v_<name>(L, lt, dur)` function in
`make_video.py` and register it in `VISUALS`.

## Gujarati + English (Gujlish)
Write the narration in Gujarati script and leave the English words in English, e.g.
`"Sunlight આપણને સફેદ દેખાય છે"`. Captions use the bundled Noto Sans Gujarati font
for Gujarati words and a Latin font for English words.

The Edge voice is Microsoft's free online read-aloud service, used unofficially (no key,
no guarantee it stays available).

## Tips for Reels/Shorts
- Hook in the first 2–3 seconds (ask a question).
- Keep it 30–60 s.
- End with a follow call-to-action.
