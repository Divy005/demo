# Studio: faceless short-video channels

This repo is the whole operation: instructions, what we have learned, every channel, and the
video engines. Any Claude session (any account) that opens this repo should be able to continue
the work by reading this file and `knowledge/`.

## Goal
Grow faceless channels on **YouTube Shorts, Instagram Reels and Facebook Reels** to make money
(ad revenue, then sponsors, affiliates and selling content to businesses), with **one video per
active channel per day**.

Every video must give the viewer **clear value**: a real fact, a method, a story, an
"aha". No "AI slop": no filler, no recycled scripts, no templated sameness. YouTube demonetizes
whole channels for mass-produced, repetitive content (see `knowledge/platform-rules.md`).

## The owner's standing preferences
- **English only** for now. The free Gujarati voice was not good enough (2026-12-18).
- Every channel has its **own unique mascot** (engine/characters.py), shown in every video.
- Videos must be **attention-grabbing**: hook in the first 1–2 s, fast pace, strong visuals.
- Claude does **everything**: research, script, voice, visuals, render, post text.
  The owner reviews, gives direction and references, and uploads (until uploading is automated).
- Every piece of feedback the owner gives goes into `knowledge/feedback-log.md` (dated) and,
  if it is a lasting rule, into this file or the channel's `channel.md`.

## Layout
```
CLAUDE.md                  this file
knowledge/                 what we know: feedback, what works, references, platform rules, tools
engine/                    our own Python engine (Kokoro voice, code-drawn visuals, captions)
channels/<channel>/        one folder per channel
  channel.md               audience, promise, tone, voice, look, handle, posting time
  ideas.md                 ranked backlog of researched topics
  videos/<date>-<slug>/    one folder per video: script, sources.md, post.md (+ video.mp4, not in git)
  analytics.md             weekly numbers and lessons
setup.sh                   installs everything a new session needs (third-party libraries too)
.claude/skills/            /new-video, /weekly-review, /new-channel
```

## How to make a video (summary; full steps in `.claude/skills/new-video/SKILL.md`)
1. Read `channels/<channel>/channel.md`, `knowledge/what-works.md`, the last 5 entries of
   `knowledge/feedback-log.md`.
2. Pick the top topic from `ideas.md` (or research a fresh one).
3. Research with at least 2 reliable sources; primary sources for numbers. Save `sources.md`.
4. Script: hook (1–2 s), curiosity gap, payoff, one surprising detail, loop/CTA. 30–55 s.
5. Choose the engine and style the channel uses (see channel.md): our `engine/`,
   or a style library (lemo-opuscar, HyperFrames, Manim). See `knowledge/tools.md`.
6. Render, then QA: look at a frame from every scene, transcribe the voice with Whisper and
   compare with the script, check every number against `sources.md`.
7. Write `post.md`: title, caption, hashtags, pinned comment, sources line.
8. Commit the folder (not the mp4) and push. Deliver the mp4 to the owner.

## Hard rules
- Never invent facts or numbers. If unsure, leave it out or say "about".
- No copied characters, logos used as if official, or anyone's real voice. Our own characters only.
  Copying a *style* (pacing, captions, colours) is fine; copying a *character* is not.
- Money content carries "Not financial advice"; health content is avoided.
- Kids content is uploaded as **Made for Kids**.
- Third-party libraries keep their licences: install them with `setup.sh`, do not copy their
  docs into this repo (lemo-opuscar docs are CC BY-NC; films made with it are ours).
- Commit and push at the end of every session, so nothing is lost when the container ends.
