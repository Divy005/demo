---
name: new-channel
description: Add a new channel to the studio with its own unique mascot. Use for "/new-channel <name>" or when the owner wants a new genre.
---

1. Agree the promise, audience and format with the owner in a few lines.
2. Create `channels/<name>/` like the existing ones: channel.md, character.md, ideas.md (10 researched ideas), analytics.md, videos/.
3. Design a **unique original mascot** tied to the channel's theme (shape, colours, one prop, a
   motion habit, personality, catchphrase). It must not resemble any existing character.
   Add `draw_<id>` to `engine/characters.py`, register it, and redraw `characters_sheet.png`.
4. Choose a voice that differs from the other channels and 2–4 matching styles.
5. Make a first test video with `/new-video`, then commit and push.
