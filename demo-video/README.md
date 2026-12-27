# Proyek Video Demo — Sawit Sans Everywhere

Video demo 32 detik (1080p, 30 fps) yang bisa dibangun ulang sendiri dengan [`fframes-py`](https://github.com/Scr44gr/fframes-py) dan rekaman browser Microsoft Edge asli.

Lihat [storyboard.md](storyboard.md) untuk arah visual dan pembagian adegan.

## Kebutuhan

- Python 3.11–3.14
- Microsoft Edge (atau Chromium) + Playwright Python
- `ffmpeg` dan `ffprobe` di `PATH`

```bash
pip install fframes-py playwright pillow numpy
```

## Cara bangun ulang

1. **Rekam halaman asli HiDPI, klip scroll/ketik, dan screenshot `docs/`:**
   ```bash
   python demo-video/capture.py
   ```
   Skrip ini juga mengunduh TTF Inter 4.1 ke `demo-video/assets/fonts/` kalau belum ada.

2. **Sintesis musik & efek bunyi 48 kHz stereo:**
   ```bash
   python demo-video/audio.py
   ```

3. **Buat contact sheet dan frame kunci PNG:**
   ```bash
   python demo-video/build.py --preview
   ```

4. **Render MP4 penuh 1080p (`demo-video/out/sawit-sans-everywhere-demo.mp4`):**
   ```bash
   python demo-video/build.py --render
   ```

## Susunan folder

- `capture.py` — merekam Wikipedia Indonesia, repositori GitHub, perbandingan polos `docs/before-after.png`, lembar ketik langsung, dan popup HiDPI berbahasa Indonesia.
- `audio.py` — menyusun musik pelog minimal dan efek bunyi tersinkron ke `captures/soundtrack.wav`.
- `components.py` — komponen editorial (`PalmUnderline`, `PlantationHills`, `EditorialBrowser`) dengan palet `#f6f5ec` / `#0e0e0c` / `#e61a1a`.
- `scenes/` — enam file adegan terpisah (`scene_01_intro.py` sampai `scene_06_outro.py`).
- `build.py` — kompilasi, pratinjau contact sheet, dan render H.264 (`libopenh264` + `faststart`).
