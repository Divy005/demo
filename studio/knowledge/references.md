# References and what we learned from them

Each entry: what it is, who gave it, what to take from it.

## 2026-12-18: two tutorial videos the owner shared (transcripts)
Video A (English): a creator making animated explainers and mythology reels with Claude Code
and style libraries. Video B (Hindi): a creator selling a "faceless shorts" skill and automating
idea → video → YouTube upload.

What to take from them:
- **Three levels of quality.** (1) Claude edits from scratch: bland but OK. (2) Claude studies
  reference videos you love and copies the *style*: better. (3) Claude uses style libraries
  (lemo-opuscar, HyperFrames, Manim, etc.) plus references: best. We aim for level 3.
- **Toolkit:** ffmpeg (editing), yt-dlp (download references), Whisper (transcribe and check
  audio), an animation library (HyperFrames or Remotion), plus style skills.
- **Reference loop:** give Claude reels you like → it studies frames → writes a style sheet →
  you give feedback → the style is saved and reused. Our version: `knowledge/styles/<name>.md`.
- **Do not copy characters.** Video B points out a viral style that copied a YouTuber's character;
  make our own characters inspired by a look, never the same character.
- **Story formats go viral:** mythology stories in claymation, folk art, pixel art and cartoon styles;
  explainers in stick-figure, blueprint, assembly-line diagram and Vox-style paper collage.
- **Voice:** Video A uses ElevenLabs with a custom voice (paid). We use free Kokoro now; an
  ElevenLabs voice is a possible upgrade later.
- **Automation (Video B):** a daily scheduled task finds an idea, researches, scripts, voices,
  renders and uploads. Upload via Zapier MCP + Google Drive link. We can do the same with
  Composio (YouTube, Google Drive) or the YouTube Data API.
- **Money (Video B):** YouTube Partner Program; TikTok Creator Rewards (said: videos ≥ 1 min,
  10k followers, 100k views in 30 days; not verified by us); selling these videos to businesses
  as a service. Claims of quick money are hype; expect 3–4 months of consistent posting.
- Typical time: ~10 min for a reel, 1–1.5 h for a long YouTube video (their claim).

## Libraries and skills found (2026-12-18)
- HyperFrames (HeyGen), Apache 2.0, HTML → video, agent skills incl. reverse-any-video:
  https://github.com/heygen-com/hyperframes
- lemo-opuscar: 99 film styles in code (stick-figure, crayon picture book, blueprint, whiteboard,
  map explainer, …). Code MIT, docs CC BY-NC, films we make are ours (commercial OK):
  https://github.com/lemomo-ai/lemo-opuscar
- Manim (3Blue1Brown-style maths animation), MIT: https://github.com/ManimCommunity/manim
- Catalog of ~180 video skills, security-graded: https://github.com/zhuyansen/awesome-claude-video-skills
- Vox-style collage: https://github.com/Alisa0808/vox-director (uses a paid cloud service),
  https://github.com/jaredcassoutt/vox-editorial (free local narration), not yet reviewed.
- Copy a reference's editing style: https://github.com/delyrafael/v-rea,
  https://github.com/ishaanobvious/copy-effect, not yet reviewed.
- Not identified yet from the transcript: "anoodle"/Anidoodle (31 styles, motionsites.org),
  "Hashu Art Motion", "brag" (20 s launch videos).
