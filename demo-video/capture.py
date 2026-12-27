"""Rekam visual browser HiDPI asli untuk Sawit Sans Everywhere (tanpa UI slop).

Menggunakan Playwright + Microsoft Edge (--headless=new --load-extension=...) agar seluruh
huruf dan garis bawah pohon sawit merah datang langsung dari ekstensi yang aktif.

Keluaran (demo-video/captures/ dan docs/):
  captures/wiki_off.png, captures/wiki_on.png, ../docs/wikipedia.png
  captures/github_off.png, captures/github_on.png, captures/github_scroll.mp4
  captures/live_typing.mp4, captures/timing.json, ../docs/before-after.png
  captures/popup_on.png, captures/popup_site_off.png, ../docs/popup.png

Pakai:
  python demo-video/capture.py
"""

from __future__ import annotations

import io
import json
import math
import shutil
import socketserver
import subprocess
import tempfile
import threading
import time
import urllib.request
import zipfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

DEMO_DIR = Path(__file__).resolve().parent
ROOT_DIR = DEMO_DIR.parent
CAPTURES_DIR = DEMO_DIR / "captures"
DOCS_DIR = ROOT_DIR / "docs"
FONTS_DIR = DEMO_DIR / "assets" / "fonts"

FPS = 30
TARGET_W, TARGET_H = 1660, 862

WIKI_URL = "https://id.wikipedia.org/wiki/Dirty_Vote"
GITHUB_URL = "https://github.com/Ni-zav/sawit-sans-everywhere"
INTER_RELEASE_ZIP = "https://github.com/rsms/inter/releases/download/v4.1/Inter-4.1.zip"
REQUIRED_INTER_TTFS = (
    "Inter-Regular.ttf",
    "Inter-Bold.ttf",
    "Inter-Italic.ttf",
    "Inter-BoldItalic.ttf",
)

# Lembar kertas polos untuk perbandingan docs/before-after.png (mengacu slop-sans-extension).
BEFORE_AFTER_HTML = """<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8">
<title>Sawit Sans — Perbandingan</title>
<style>
  * { box-sizing: border-box; }
  html, body {
    margin: 0;
    padding: 0;
    width: 680px;
    height: 440px;
    overflow: hidden;
    background: #ffffff;
    color: #111110;
    font-family: Georgia, "Times New Roman", serif;
  }
  main {
    padding: 28px 34px;
  }
  h2 {
    margin: 0 0 8px;
    font-size: 20px;
    font-weight: 700;
    line-height: 1.3;
    letter-spacing: -0.01em;
  }
  h2 + p { margin-top: 0; }
  section + section { margin-top: 26px; }
  p {
    margin: 0;
    font-size: 18px;
    line-height: 1.72;
    color: #1c1b18;
  }
</style>
</head>
<body>
  <main>
    <section>
      <h2>Catatan soal banjir</h2>
      <p>Pemerintah tidak becus mengurus banjir tahun ini. Menteri cuma omon-omon, sementara DPR isinya badut semua. Publik merasa hukum tajam ke bawah.</p>
    </section>
    <section>
      <h2>Catatan untuk tim</h2>
      <p>Rapat dipindah ke pukul 10.30 karena kurirnya telat banget. Pemerintah tidak lambat mengirim balasan, jadi berkas Jumat sudah siap di folder bersama.</p>
    </section>
  </main>
</body>
</html>
"""

# Lembar tulis editorial polos untuk klip mengetik langsung (830x431 @ 2x = 1660x862).
TYPING_HTML = """<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8">
<title>Sawit Sans — Mengetik Langsung</title>
<style>
  * { box-sizing: border-box; }
  html, body {
    margin: 0;
    padding: 0;
    width: 830px;
    height: 431px;
    overflow: hidden;
    background: #ffffff;
    color: #0e0e0c;
    font-family: Georgia, "Times New Roman", serif;
  }
  main {
    padding: 36px 56px 26px;
    display: flex;
    flex-direction: column;
    height: 100%;
  }
  textarea#editor {
    width: 100%;
    height: 52px;
    resize: none;
    border: 0;
    border-bottom: 1px solid #d8d5c8;
    border-radius: 0;
    padding: 4px 0 8px;
    font-family: Georgia, serif;
    font-size: 25px;
    line-height: 1.5;
    color: #0e0e0c;
    background: transparent;
    outline: none;
  }
  .row {
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    gap: 20px;
    padding: 13px 0;
    border-bottom: 1px solid #eceae0;
    min-height: 58px;
  }
  .sample {
    margin: 0;
    font-size: 24px;
    line-height: 1.55;
    color: #0e0e0c;
    white-space: pre;
    flex: 1;
  }
  .sample.bold { font-weight: 700; }
  .sample.italic { font-style: italic; }
  .sample.bold-italic { font-weight: 700; font-style: italic; }
  .sample.safe { font-size: 22px; color: #3a3934; }
  .meta {
    font-family: system-ui, -apple-system, sans-serif;
    font-size: 11px;
    color: #828076;
    white-space: nowrap;
    flex-shrink: 0;
  }
  .caret {
    display: inline-block;
    width: 2px;
    height: 22px;
    background: #0e0e0c;
    vertical-align: -4px;
    margin-left: 1px;
  }
  .monaco-editor {
    margin-top: auto;
    padding: 11px 16px;
    background: #f4f3ec;
    border: 1px solid #e2dfd4;
    font-family: "Consolas", "Courier New", monospace;
    font-size: 13px;
    line-height: 1.5;
    color: #2f2e29;
  }
  .monaco-editor .cmt { color: #78756a; }
  .monaco-editor .kw { color: #1f3b73; }
  .monaco-editor .str { color: #991b1b; }
</style>
</head>
<body>
  <main>
    <div style="display:flex;align-items:baseline;justify-content:space-between;gap:20px;border-bottom:1px solid #d8d5c8;padding-bottom:6px;">
      <textarea id="editor" spellcheck="false" autocomplete="off" autocorrect="off" placeholder="Ketik keluhanmu..."></textarea>
      <span class="meta">Regular 400</span>
    </div>
    <div class="row">
      <h2 class="sample bold" id="line2"></h2>
      <span class="meta">Bold 700</span>
    </div>
    <div class="row">
      <p class="sample italic" id="line3"></p>
      <span class="meta">Italic 400i</span>
    </div>
    <div class="row">
      <p class="sample bold-italic" id="line4"></p>
      <span class="meta">Bold Italic 700i</span>
    </div>
    <div class="row" style="border-bottom:0;">
      <p class="sample safe" id="line5"></p>
      <span class="meta">Tanpa kritik</span>
    </div>
    <div class="monaco-editor">
      <span class="kw">const</span> msg = <span class="str">"Pemerintah tidak becus"</span>; <span class="cmt">// .monaco-editor tetap monospace</span>
    </div>
  </main>
  <script>
    window.__setTypingState = (state) => {
      const ed = document.getElementById("editor");
      ed.value = state.line1;
      for (const id of ["line2", "line3", "line4", "line5"]) {
        const el = document.getElementById(id);
        el.textContent = state[id] || "";
        if (state.active === id) {
          const caret = document.createElement("span");
          caret.className = "caret";
          el.appendChild(caret);
        }
      }
      if (state.active === "line1") {
        ed.focus();
        ed.setSelectionRange(ed.value.length, ed.value.length);
      } else {
        ed.blur();
      }
    };
  </script>
</body>
</html>
"""


def ensure_inter_fonts() -> None:
    FONTS_DIR.mkdir(parents=True, exist_ok=True)
    if all((FONTS_DIR / name).is_file() for name in REQUIRED_INTER_TTFS):
        return
    cached = Path(tempfile.gettempdir()) / "sawit-build-src" / "inter" / "extras" / "ttf"
    if cached.is_dir():
        for name in REQUIRED_INTER_TTFS:
            if (cached / name).is_file():
                shutil.copyfile(cached / name, FONTS_DIR / name)
    if all((FONTS_DIR / name).is_file() for name in REQUIRED_INTER_TTFS):
        return
    print(f"Mengunduh Inter 4.1 dari {INTER_RELEASE_ZIP}...")
    data = urllib.request.urlopen(INTER_RELEASE_ZIP, timeout=60).read()
    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        for member in zf.namelist():
            base = Path(member).name
            if base in REQUIRED_INTER_TTFS and "extras/ttf/" in member.replace("\\", "/"):
                (FONTS_DIR / base).write_bytes(zf.read(member))


def count_red_pixels(img_path: Path) -> int:
    img = Image.open(img_path).convert("RGB")
    px = img.get_flattened_data()
    return sum(1 for r, g, b in px if r > 170 and g < 85 and b < 85)


def encode_mp4(frames_dir: Path, output_mp4: Path, fps: int = FPS) -> None:
    output_mp4.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg", "-v", "error", "-y",
        "-framerate", str(fps),
        "-i", str(frames_dir / "frame_%05d.jpg"),
        "-vf", f"scale={TARGET_W}:{TARGET_H}:flags=lanczos",
        "-c:v", "libx264", "-preset", "medium", "-crf", "14",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        str(output_mp4),
    ]
    subprocess.run(cmd, check=True)
    print(f"Encoded {output_mp4.name} ({output_mp4.stat().st_size / 1024:.0f} KB)")


def launch_context(playwright, extension_on: bool, profile_dir: Path, viewport: dict, scale: int = 2):
    args = [
        "--headless=new",
        "--hide-scrollbars",
        "--no-first-run",
        "--no-default-browser-check",
        "--disable-blink-features=AutomationControlled",
    ]
    if extension_on:
        args.extend([
            f"--disable-extensions-except={ROOT_DIR}",
            f"--load-extension={ROOT_DIR}",
        ])
    return playwright.chromium.launch_persistent_context(
        str(profile_dir),
        channel="msedge",
        headless=False,
        args=args,
        viewport=viewport,
        device_scale_factor=scale,
    )


def wait_for_sawit(page, selector: str = "h1, h2, p, body") -> str:
    page.evaluate("() => document.fonts.ready")
    page.wait_for_timeout(600)
    fam = page.evaluate(
        """(sel) => {
            const els = [...document.querySelectorAll(sel)];
            const hit = els.find(el => getComputedStyle(el).fontFamily.includes("Sawit Sans"));
            return hit ? getComputedStyle(hit).fontFamily : getComputedStyle(document.body).fontFamily;
        }""",
        selector,
    )
    if "Sawit Sans" not in fam:
        raise RuntimeError(f"Sawit Sans belum aktif di {page.url}, font-family={fam!r}")
    return fam


def hide_wiki_banner(page) -> None:
    page.evaluate(
        """() => {
            const banner = document.getElementById('siteNotice');
            if (banner) banner.style.display = 'none';
            for (const el of document.querySelectorAll('.centralnotice, #vector-page-tools-pinned-container')) {
                el.style.display = 'none';
            }
        }"""
    )


def capture_wikipedia(playwright, tmp_root: Path) -> None:
    vp = {"width": 960, "height": 499}
    print("Merekam Wikipedia Indonesia (OFF)...")
    ctx_off = launch_context(playwright, extension_on=False, profile_dir=tmp_root / "wiki-off", viewport=vp, scale=2)
    try:
        page = ctx_off.new_page()
        page.goto(WIKI_URL, wait_until="domcontentloaded", timeout=30000)
        page.wait_for_timeout(1200)
        hide_wiki_banner(page)
        page.evaluate("() => window.scrollTo(0, 74)")
        page.wait_for_timeout(350)
        raw_off = tmp_root / "wiki_off_raw.png"
        page.screenshot(path=str(raw_off))
        Image.open(raw_off).convert("RGB").resize((TARGET_W, TARGET_H), Image.Resampling.LANCZOS).save(CAPTURES_DIR / "wiki_off.png")
        print(f"  wiki_off.png red_px={count_red_pixels(CAPTURES_DIR / 'wiki_off.png')}")
    finally:
        ctx_off.close()

    time.sleep(2.4)
    print("Merekam Wikipedia Indonesia (ON)...")
    ctx_on = launch_context(playwright, extension_on=True, profile_dir=tmp_root / "wiki-on", viewport=vp, scale=2)
    try:
        page = ctx_on.new_page()
        page.goto(WIKI_URL, wait_until="domcontentloaded", timeout=30000)
        page.wait_for_timeout(1200)
        fam = wait_for_sawit(page, "#firstHeading, .mw-parser-output p")
        hide_wiki_banner(page)
        page.evaluate("() => window.scrollTo(0, 74)")
        page.wait_for_timeout(600)
        raw_on = tmp_root / "wiki_on_raw.png"
        page.screenshot(path=str(raw_on))
        img_on = Image.open(raw_on).convert("RGB").resize((TARGET_W, TARGET_H), Image.Resampling.LANCZOS)
        out = CAPTURES_DIR / "wiki_on.png"
        img_on.save(out)
        print(f"  wiki_on.png font={fam!r} red_px={count_red_pixels(out)}")
        # Potongan rapat bersih untuk README.md (judul + paragraf pembuka + infobox).
        img_on.crop((32, 0, 1628, 720)).save(DOCS_DIR / "wikipedia.png", optimize=True)
    finally:
        ctx_on.close()


def ease_in_out(t: float) -> float:
    return 0.5 - 0.5 * math.cos(math.pi * max(0.0, min(1.0, t)))


def capture_github(playwright, tmp_root: Path) -> None:
    vp = {"width": 1000, "height": 519}
    print("Merekam GitHub (ON + scroll 30fps)...")
    ctx_on = launch_context(playwright, extension_on=True, profile_dir=tmp_root / "gh-on", viewport=vp, scale=2)
    try:
        page = ctx_on.new_page()
        page.goto(GITHUB_URL, wait_until="domcontentloaded", timeout=30000)
        page.wait_for_timeout(2000)
        fam = wait_for_sawit(page, "article.markdown-body h1, article.markdown-body p")
        # Cari posisi bagian "Cek apakah berhasil" supaya akhir scroll tepat menyorot 4 kalimat contoh.
        target_y = page.evaluate(
            """() => {
                const headings = [...document.querySelectorAll('article.markdown-body h3, article.markdown-body h2')];
                const h = headings.find(el => el.textContent.includes('Cek apakah berhasil'));
                if (h) return Math.max(0, h.getBoundingClientRect().top + window.scrollY - 90);
                const art = document.querySelector('article.markdown-body');
                return art ? Math.max(0, art.getBoundingClientRect().top + window.scrollY - 40) : 700;
            }"""
        )
        max_scroll = page.evaluate("() => Math.max(0, document.documentElement.scrollHeight - window.innerHeight)")
        start_y = 0.0
        end_y = min(max_scroll, float(target_y))
        page.evaluate(f"() => window.scrollTo(0, {end_y})")
        page.wait_for_timeout(500)
        raw_gh = tmp_root / "gh_on_raw.png"
        page.screenshot(path=str(raw_gh))
        Image.open(raw_gh).convert("RGB").resize((TARGET_W, TARGET_H), Image.Resampling.LANCZOS).save(CAPTURES_DIR / "github_on.png")
        print(f"  github_on.png font={fam!r} red_px={count_red_pixels(CAPTURES_DIR / 'github_on.png')} range=[{start_y:.0f}, {end_y:.0f}]")

        total_frames = 180  # 6.0 detik @ 30fps
        frames_dir = tmp_root / "gh-frames"
        frames_dir.mkdir(parents=True, exist_ok=True)
        for i in range(total_frames):
            t = i / (total_frames - 1)
            if t < 0.14:
                p = 0.0
            elif t > 0.80:
                p = 1.0
            else:
                p = ease_in_out((t - 0.14) / 0.66)
            y = start_y + (end_y - start_y) * p
            page.evaluate(f"() => window.scrollTo(0, {y:.2f})")
            page.wait_for_timeout(16)
            page.screenshot(path=str(frames_dir / f"frame_{i:05d}.jpg"), type="jpeg", quality=93)
        encode_mp4(frames_dir, CAPTURES_DIR / "github_scroll.mp4")
    finally:
        ctx_on.close()


def make_before_after(off_path: Path, on_path: Path, out_path: Path) -> None:
    """Gabungan kertas putih polos kiri-kanan dengan satu garis pemisah tipis."""
    off_im = Image.open(off_path).convert("RGB")
    on_im = Image.open(on_path).convert("RGB")
    cw, ch = off_im.size
    header_h = 64
    canvas = Image.new("RGB", (cw * 2 + 2, ch + header_h), (255, 255, 255))
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.truetype(str(FONTS_DIR / "Inter-Bold.ttf"), 24)

    draw.text((68, 28), "Ekstensi mati", font=font, fill=(110, 108, 99))
    draw.text((cw + 2 + 68, 28), "Ekstensi nyala", font=font, fill=(110, 108, 99))
    canvas.paste(off_im, (0, header_h))
    canvas.paste(on_im, (cw + 2, header_h))
    draw.rectangle([cw, 0, cw + 1, ch + header_h], fill=(224, 222, 212))
    canvas.save(out_path, optimize=True)
    print(f"Wrote {out_path} ({out_path.stat().st_size / 1024:.0f} KB, {canvas.size[0]}x{canvas.size[1]})")


def capture_before_after_and_typing(playwright, tmp_root: Path) -> dict:
    import http.server

    site_dir = tmp_root / "editorial-site"
    site_dir.mkdir(parents=True, exist_ok=True)
    (site_dir / "compare.html").write_text(BEFORE_AFTER_HTML, encoding="utf-8")
    (site_dir / "typing.html").write_text(TYPING_HTML, encoding="utf-8")

    class QuietHandler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=str(site_dir), **kwargs)

        def log_message(self, *args):
            pass

    httpd = socketserver.TCPServer(("127.0.0.1", 0), QuietHandler)
    port = httpd.server_address[1]
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    compare_url = f"http://127.0.0.1:{port}/compare.html"
    typing_url = f"http://127.0.0.1:{port}/typing.html"

    lines = [
        ("line1", "Pemerintah tidak becus mengurus banjir.", 10, "tidak becus"),
        ("line2", "Menteri cuma omon-omon.", 55, "omon-omon"),
        ("line3", "DPR isinya badut semua.", 84, "badut"),
        ("line4", "Hukum tajam ke bawah.", 113, "tajam ke bawah"),
        ("line5", "Kurirnya telat banget. Pemerintah tidak lambat.", 142, None),
    ]
    total_frames = 210  # 7.0 detik @ 30fps

    key_frames: list[int] = []
    sprout_frames: list[dict] = []
    for key, text, start_f, flagged in lines:
        for i, ch in enumerate(text):
            if ch != " ":
                key_frames.append(start_f + i)
        if flagged:
            end_idx = text.index(flagged) + len(flagged) - 1
            sprout_frames.append({"line": key, "phrase": flagged, "frame": start_f + end_idx})

    def state_at(f: int) -> dict:
        state = {"line1": "", "line2": "", "line3": "", "line4": "", "line5": "", "active": "line1"}
        for key, text, start_f, _ in lines:
            if f >= start_f:
                count = min(len(text), f - start_f + 1)
                state[key] = text[:count]
                state["active"] = key
        return state

    try:
        # 1. Perbandingan bersih OFF vs ON untuk docs/before-after.png.
        print("Merekam perbandingan polos before/after...")
        ba_vp = {"width": 680, "height": 440}
        ctx_off = launch_context(playwright, extension_on=False, profile_dir=tmp_root / "ba-off", viewport=ba_vp, scale=2)
        try:
            page = ctx_off.new_page()
            page.goto(compare_url, wait_until="load")
            page.wait_for_timeout(250)
            page.screenshot(path=str(tmp_root / "ba_off.png"))
        finally:
            ctx_off.close()

        ctx_on = launch_context(playwright, extension_on=True, profile_dir=tmp_root / "ba-on", viewport=ba_vp, scale=2)
        try:
            page = ctx_on.new_page()
            page.goto(compare_url, wait_until="load")
            wait_for_sawit(page, "h2, p")
            page.wait_for_timeout(300)
            page.screenshot(path=str(tmp_root / "ba_on.png"))
        finally:
            ctx_on.close()

        make_before_after(tmp_root / "ba_off.png", tmp_root / "ba_on.png", DOCS_DIR / "before-after.png")

        # 2. Klip mengetik langsung 30fps (830x431 @ 2x = 1660x862 asli).
        print("Merekam lembar ketik langsung (ON, 30fps)...")
        ty_vp = {"width": 830, "height": 431}
        ctx_ty = launch_context(playwright, extension_on=True, profile_dir=tmp_root / "ty-on", viewport=ty_vp, scale=2)
        try:
            page = ctx_ty.new_page()
            page.goto(typing_url, wait_until="load")
            fam = wait_for_sawit(page, "#line2, #editor")
            print(f"  typing font={fam!r}")

            frames_dir = tmp_root / "typing-frames"
            frames_dir.mkdir(parents=True, exist_ok=True)
            for f in range(total_frames):
                page.evaluate("(s) => window.__setTypingState(s)", state_at(f))
                page.screenshot(path=str(frames_dir / f"frame_{f:05d}.jpg"), type="jpeg", quality=93)

            page.evaluate("(s) => window.__setTypingState(s)", {**state_at(total_frames), "active": ""})
            page.wait_for_timeout(150)
            page.screenshot(path=str(CAPTURES_DIR / "typing_end.png"))
            print(f"  typing_end.png red_px={count_red_pixels(CAPTURES_DIR / 'typing_end.png')}")
            encode_mp4(frames_dir, CAPTURES_DIR / "live_typing.mp4")
        finally:
            ctx_ty.close()
    finally:
        httpd.shutdown()

    return {
        "fps": FPS,
        "live_typing_frames": total_frames,
        "key_frames": key_frames,
        "sprout_frames": sprout_frames,
    }


def capture_popup(playwright, tmp_root: Path) -> None:
    """Rekam popup.html asli berbahasa Indonesia pada resolusi 2x HiDPI."""
    print("Merekam popup ekstensi (Bahasa Indonesia, HiDPI 2x)...")
    popup_html = (ROOT_DIR / "popup.html").read_text(encoding="utf-8")
    popup_dir = tmp_root / "popup-fixture"
    popup_dir.mkdir(parents=True, exist_ok=True)

    for state_name, site_checked in (("popup_on.png", True), ("popup_site_off.png", False)):
        paused = [] if site_checked else ["id.wikipedia.org"]
        shim = f"""<script>
window.chrome = {{
  tabs: {{
    query: async () => [{{ id: 1, url: "https://id.wikipedia.org/wiki/Dirty_Vote" }}],
    reload: () => {{}},
  }},
  storage: {{
    local: {{
      get: async () => ({{ enabled: true, pausedSites: {json.dumps(paused)} }}),
      set: async () => {{}},
    }},
  }},
}};
</script>
"""
        fixture = popup_html.replace('<script src="popup.js"></script>', shim + '<script src="popup.js"></script>')
        (popup_dir / "popup.html").write_text(fixture, encoding="utf-8")
        shutil.copyfile(ROOT_DIR / "popup.js", popup_dir / "popup.js")

        ctx = launch_context(
            playwright,
            extension_on=False,
            profile_dir=tmp_root / f"pop-{state_name}",
            viewport={"width": 292, "height": 180},
            scale=2,
        )
        try:
            page = ctx.new_page()
            page.goto((popup_dir / "popup.html").as_uri(), wait_until="load")
            page.wait_for_timeout(250)
            height = page.evaluate("() => Math.ceil(document.documentElement.scrollHeight)")
            page.set_viewport_size({"width": 292, "height": max(150, height)})
            page.wait_for_timeout(120)
            out = CAPTURES_DIR / state_name
            page.screenshot(path=str(out))
            im = Image.open(out)
            print(f"  {state_name} ({im.size[0]}x{im.size[1]})")
        finally:
            ctx.close()

    shutil.copyfile(CAPTURES_DIR / "popup_on.png", DOCS_DIR / "popup.png")


def main() -> None:
    CAPTURES_DIR.mkdir(parents=True, exist_ok=True)
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    ensure_inter_fonts()

    with tempfile.TemporaryDirectory(prefix="sawit-capture-") as td:
        tmp_root = Path(td)
        with sync_playwright() as p:
            capture_wikipedia(p, tmp_root)
            capture_github(p, tmp_root)
            timing = capture_before_after_and_typing(p, tmp_root)
            capture_popup(p, tmp_root)

    timing_path = CAPTURES_DIR / "timing.json"
    timing_path.write_text(json.dumps(timing, indent=2), encoding="utf-8")
    print(f"Wrote {timing_path}")


if __name__ == "__main__":
    main()
