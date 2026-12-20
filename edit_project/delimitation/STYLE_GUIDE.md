# Zero Noise — Explainer animation style (learned from the delimitation reference)

What the reference does, and how we adapt it for 9:16 Gujarati videos. Code: `anim_d.py` (Manim).

## 1. Canvas
- Warm off-white paper `#F6F4EE`. Never pure white.
- Faint grid patches only in two opposite corners (`#DAD7CF`, 1px). No full-screen grid.
- Lots of empty space; one idea per screen.

## 2. Colour (meaning, not decoration)
| Colour | Hex | Used for |
|---|---|---|
| Ink | `#1A1A1A` | main text, silhouettes, neutral data |
| Coral | `#EF7F6C` | the side under focus / South / "over-represented" / losing |
| Sky blue | `#4FB3E8` | the other side / North / "under-represented" |
| Green | `#4DB879` | gains, "+ seats" |
| Grey / faint | `#8C8A85` / `#DAD7CF` | anything that is no longer the focus |
| Dark pill | `#4A4A4A` | big number callouts ("11.7 Crore people") |

Rule: a colour keeps one meaning for the whole video.

## 3. Type
- Headlines and numbers: tight grotesk (**Inter Tight** SemiBold). Big number with a small unit stacked under it ("543 / Seats").
- Labels, state lists, sources: monospace (**IBM Plex Mono**). For example, "Source: Census of India" sits bottom-left on every data screen.
- Gujarati text: **Noto Sans Gujarati**.

## 4. Visual vocabulary
- **Unit dots**: people as dot grids (1 dot = 1 crore). The size difference does the explaining.
- **Hemicycle**: the Lok Sabha as rings of small seat circles around a solid speaker shape. Individual seats get coloured to show one state's share.
- **State silhouettes**: solid fills, sometimes inside a thin rectangle "card", with the label in black next to them.
- **Timeline**: thin line with ring-and-dot nodes, year under the node.
- **Step counter**: ① ② ③ circles top-left (active = black, inactive = grey) for multi-step arguments.
- **Article proof**: news text in faded grey with the key sentence in black and a hand-drawn red underline, plus the source label.
- **Cut-out people**: B&W photo cut-outs with a colour gradient over the head. Not used by us: no real politicians' photos.
- Small "*Representational purposes only" note when a graphic simplifies.

## 5. Motion (inferred from the frames)
- Lines draw left to right (ease-in-out). Nodes pop from centre.
- Dot grids and seats fill in with a quick stagger, not all at once.
- **Focus shift**: whatever was important a moment ago fades to grey or a pale tint instead of disappearing.
- Numbers count or swap in place (543 → 757). The key number gets a coloured underline or a short pulse.
- Bars grow from the baseline. Pills slide in from the screen edge.
- Calm pacing: one change per spoken phrase, no bounces, no 3D, no glow.

## 6. Adapting 16:9 → 9:16
- Stack vertically: data on top, timeline in the middle, hemicycle or answer at the bottom.
- Keep the top ~250px and bottom ~350px light (Reels and Shorts UI covers them). Only the source line and key go there.
- Side-by-side comparisons become two tall columns (dot grids work like a bar chart).
