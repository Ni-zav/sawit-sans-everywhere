# Sawit Sans Everywhere — Demo Video Storyboard

**Target Output:** `demo-video/out/sawit-sans-everywhere-demo.mp4`  
**Resolution / Rate:** 1920 × 1080 @ 30 fps (H.264 `yuv420p`, BT.709, AAC stereo 48 kHz)  
**Total Duration:** 34.0 seconds (1,020 frames)  
**Renderer:** [`fframes-py`](https://github.com/Scr44gr/fframes-py) (native Rust/Skia compositor) + real Microsoft Edge captures

---

## Scene Breakdown

| # | Time | Duration | Scene File | Visuals & Choreography | Audio Cues |
| --- | --- | --- | --- | --- | --- |
| 1 | `0.0 – 4.5s` | 4.5s | `scene_01_intro.py` | Sawit Sans notebook paper background with yellow parody banner. `icons/128.png` springs in, **"Sawit Sans Everywhere"** in Inter Bold, red vector palm-tree divider wipes left→right, subtitle + 3 staggered chips (`Chrome 119+`, `Firefox 140+`, `Pure OpenType`). | Minimal pelog bell pulse + rising warm D-minor pad. |
| 2 | `4.5 – 11.0s` | 6.5s | `scene_02_wikipedia.py` | Deep slate studio backdrop. Real `id.wikipedia.org/wiki/Dirty_Vote` inside a framed `BrowserWindow` springs up. Vertical red scanner bar wipes from `wiki_off.png` to `wiki_on.png`, revealing real palm-tree underlines under named critics in prose & bold headings, followed by subtle zoom. | Transition whoosh + soft wipe shimmer + groove drops in. |
| 3 | `11.0 – 17.5s` | 6.5s | `scene_03_github.py` | Real `github.com/Ni-zav/sawit-sans-everywhere` playing `github_scroll.mp4` (30fps live smooth scroll with extension ON). Two floating callout cards spring in: **4 Real Font Styles** and **Icons & Code Untouched**. | Transition whoosh + steady groove & melody. |
| 4 | `17.5 – 24.5s` | 7.0s | `scene_04_typing.py` | Real live-composer page (zero page CSS) playing `live_typing.mp4` (30fps deterministic keystrokes). Text types into `<textarea>` + Bold + Italic + Bold Italic + safe control sentence; palm trees sprout instantaneously on phrase completion while Shadow DOM updates and `.monaco-editor` stays monospace. | Transition whoosh + exact frame-synced keystroke ticks + ascending sprout chimes. |
| 5 | `24.5 – 29.5s` | 5.0s | `scene_05_popup.py` | Real `id.wikipedia.org/wiki/Dirty_Vote` with real captured extension popup floating over the top-right toolbar icon. Click at `+1.7s` pauses the site (popup & page switch instantly to OFF); click at `+3.3s` re-enables immediately with zero reload. | Transition whoosh + crisp UI toggle clicks (low pop OFF, bright pop ON). |
| 6 | `29.5 – 34.0s` | 4.5s | `scene_06_outro.py` | Notebook paper fades back in with `icons/128.png`, **"Sawit Sans Everywhere"**, palm divider, **`github.com/Ni-zav/sawit-sans-everywhere`** badge, **`Chrome & Firefox · MIT + OFL`** pill, and parody/attribution credits. | Final sparkling chord + smooth 1.6s fade-out. |

## Authenticity Notes

- Every website screenshot and scrolling/typing video clip is captured directly from Microsoft Edge running the unpacked extension (`--load-extension=.`).
- Zero fake HTML/CSS underline overlays are drawn on browser screenshots — every red palm-tree underline is rendered live by Sawit Sans's OpenType `calt` + `COLR` v0 tables.
- Inter 4.1 TTF fonts are bundled locally into `demo-video/assets/fonts/` (auto-fetched by `capture.py` if missing) with `load_system_fonts=False` for deterministic typography.
