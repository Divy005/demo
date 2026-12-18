---
name: new-video
description: Make today's video for a channel in this studio, from topic to finished MP4 and post text. Use when asked for a new video, a daily video, or "/new-video <channel>".
---

1. Read `CLAUDE.md`, `channels/<channel>/channel.md`, `channels/<channel>/character.md`,
   `knowledge/what-works.md` and the last 5 entries of `knowledge/feedback-log.md`.
2. Take the top unchecked idea in `channels/<channel>/ideas.md` unless the owner named a topic.
   For current topics, check it is still accurate today.
3. Research: at least 2 reliable sources, primary for numbers. Write
   `channels/<channel>/videos/<YYYY-MM-DD>-<slug>/sources.md` (claim → source URL).
4. Script (in the same folder): hook ≤ 2 s; question; 3–5 scenes, each with one idea and a visual;
   payoff; the mascot closes with the channel CTA. 30–55 s spoken. Every number traced to sources.md.
5. Pick the engine/style from channel.md and knowledge/tools.md. For our engine write
   `script.json` (see existing ones) with `"character": {"id": "<mascot id>"}`.
6. Render to `video.mp4` in the video folder.
7. QA: frame from every scene (no cut-off text, nothing overlapping captions); Whisper transcript
   vs script; numbers vs sources. Fix and re-render if needed.
8. Write `post.md`: 3 title options (≤ 60 chars), caption (2–3 lines + question), 5–8 hashtags,
   pinned comment, "Sources:" line. Kids channel: no calls to comment/subscribe.
9. Tick the idea in ideas.md, commit everything except the mp4, push, send the mp4 to the owner.
