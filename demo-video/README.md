# Sawit Sans Everywhere — Demo Video Project

Reproducible 1080p @ 30fps demo video built with [`fframes-py`](https://github.com/Scr44gr/fframes-py) and real Microsoft Edge browser captures running the unpacked **Sawit Sans Everywhere** extension.

See [storyboard.md](storyboard.md) for the complete scene-by-scene script and audio cue sheet.

## Prerequisites

- Python 3.11–3.14
- Microsoft Edge (or Chromium) with Playwright Python bindings
- `ffmpeg` and `ffprobe` on `PATH`

```bash
pip install fframes-py playwright pillow numpy
```

## Build Steps

1. **Capture real browser screenshots, scroll/typing clips, and `docs/` screenshots:**
   ```bash
   python demo-video/capture.py
   ```
   This also fetches Inter 4.1 TTFs into `demo-video/assets/fonts/` if missing.

2. **Synthesize the frame-synced 48 kHz stereo soundtrack:**
   ```bash
   python demo-video/audio.py
   ```

3. **Preview contact sheet & keyframes (`demo-video/out/`):**
   ```bash
   python demo-video/build.py --preview
   ```

4. **Render the final 1080p MP4 (`demo-video/out/sawit-sans-everywhere-demo.mp4`):**
   ```bash
   python demo-video/build.py --render
   ```

## Layout

- `capture.py` — launches Edge with `--load-extension`, captures real pages (Wikipedia Indonesia, live GitHub repo, live typing composer with Shadow DOM & code exclusion, extension popup), and updates `docs/*.png`.
- `audio.py` — synthesizes copyright-free music and frame-synced keystroke/sprout/toggle SFX into `captures/soundtrack.wav`.
- `components.py` — reusable `fframes.compose` components (`NotebookBackground`, `StudioBackground`, `BrowserWindow`, `StatusPill`, `PalmDivider`, `InfoCard`).
- `scenes/` — six modular scene files (`scene_01_intro.py` through `scene_06_outro.py`).
- `build.py` — compiles the full 34.0s composition, exports preview contact sheets/stills, and renders the final MP4.
