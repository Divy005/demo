# Tools and when to use them

| Need | Tool | Notes |
|---|---|---|
| Fast explainer with our mascots, captions, charts | `engine/make_video.py` | Kokoro voice, our visuals, ~2 min render |
| Rich hand-made looks (crayon book, whiteboard, stick figures, maps, data stories) | **lemo-opuscar** (`$VENDOR/lemo-opuscar`, read its `AGENTS.md`) | 99 styles; MIT code, CC BY-NC docs; films we make are ours |
| HTML/CSS/JS motion graphics, kinetic type, reverse-engineer a reference | **HyperFrames** (`hyperframes` CLI, skills in `$VENDOR/hyperframes/skills`) | Apache 2.0 |
| Maths animation (3Blue1Brown look) | **Manim** (`manim`) | MIT |
| Transcribe voice to check pronunciation and timing | `faster-whisper` | model downloads from huggingface.co |
| Download a reference reel to study | `yt-dlp` | needs the site's host allowed in the cloud environment |
| Cut, mix, encode | `ffmpeg` (7+) | |

Voices: Kokoro (free, offline). Upgrade path: ElevenLabs custom voice (paid).
Uploading: manual for now; later Composio (YouTube, Google Drive) or YouTube Data API.

Studying a reference: download it, extract frames every 0.5 s with ffmpeg, transcribe with Whisper,
then write `knowledge/styles/<name>.md`: pacing (cuts per 10 s), caption style, colours, fonts,
camera moves, sound. Copy the style, never the characters.
