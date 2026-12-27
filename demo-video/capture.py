"""Capture real Chromium/Edge screenshots and 30fps clips of Sawit Sans Everywhere.

Uses Playwright with Microsoft Edge (--headless=new --load-extension=...) so every
Sawit Sans visual comes straight from the live unpacked extension — zero fake CSS.

Outputs (under demo-video/captures/ and docs/):
  captures/wiki_off.png, captures/wiki_on.png, ../docs/wikipedia.png
  captures/github_off.png, captures/github_on.png, captures/github_scroll.mp4
  captures/live_typing.mp4, captures/timing.json, ../docs/before-after.png
  captures/popup_on.png, captures/popup_site_off.png, ../docs/popup.png

Usage:
  python demo-video/capture.py
"""

from __future__ import annotations

import functools
import http.server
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

VIEWPORT = {"width": 1440, "height": 860}
FPS = 30

WIKI_URL = "https://id.wikipedia.org/wiki/Dirty_Vote"
GITHUB_URL = "https://github.com/Ni-zav/sawit-sans-everywhere"
INTER_RELEASE_ZIP = "https://github.com/rsms/inter/releases/download/v4.1/Inter-4.1.zip"
REQUIRED_INTER_TTFS = (
    "Inter-Regular.ttf",
    "Inter-Bold.ttf",
    "Inter-Italic.ttf",
    "Inter-BoldItalic.ttf",
)

COMPOSER_HTML = """<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8">
<title>Sawit Sans — Live Composer</title>
<style>
  * { box-sizing: border-box; }
  html, body {
    margin: 0;
    padding: 0;
    width: 1440px;
    height: 860px;
    overflow: hidden;
    background: #fafcff;
    color: #162238;
    font-family: Georgia, "Times New Roman", serif;
  }
  .banner {
    background: #ffe838;
    color: #1a1a1a;
    padding: 10px 44px;
    font-size: 16px;
    border-bottom: 2px solid #e6cf20;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
  .page {
    position: relative;
    height: 816px;
    padding: 36px 56px 28px 104px;
    background:
      linear-gradient(#f2a0a8, #f2a0a8) 72px 0 / 2px 100% no-repeat,
      repeating-linear-gradient(
        transparent 0 55px,
        #dce6f7 55px 56px
      ) 0 18px / 100% 100%,
      #fafcff;
  }
  .meta {
    font-size: 15px;
    color: #53658a;
    letter-spacing: 0.04em;
    text-transform: uppercase;
    margin-bottom: 10px;
  }
  .composer-grid {
    display: grid;
    grid-template-columns: 1.52fr 0.78fr;
    gap: 34px;
    align-items: start;
  }
  .card {
    background: rgba(255, 255, 255, 0.94);
    border: 1.5px solid #cbd7ee;
    border-radius: 14px;
    padding: 26px 30px;
    box-shadow: 0 10px 28px rgba(22, 34, 56, 0.06);
  }
  .field-label {
    font-size: 13px;
    color: #64748b;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    margin: 0 0 8px;
  }
  textarea#editor {
    width: 100%;
    height: 92px;
    resize: none;
    border: 2px solid #1c2f8c;
    border-radius: 10px;
    padding: 18px 20px;
    font-family: Georgia, serif;
    font-size: 32px;
    line-height: 1.45;
    color: #162238;
    background: #fcfdff;
    outline: none;
    box-shadow: inset 5px 0 #1c2f8c;
  }
  .style-row {
    margin-top: 20px;
    padding-top: 14px;
    border-top: 1px dashed #d5e0f4;
  }
  .style-tag {
    display: inline-block;
    font-size: 12px;
    font-weight: 700;
    color: #475569;
    background: #eef2ff;
    border: 1px solid #c7d2fe;
    border-radius: 5px;
    padding: 2px 8px;
    margin-bottom: 6px;
  }
  .sample {
    margin: 0;
    font-size: 31px;
    line-height: 1.62;
    min-height: 54px;
    color: #111827;
    white-space: pre;
  }
  .sample.bold { font-weight: 700; }
  .sample.italic { font-style: italic; }
  .sample.bold-italic { font-weight: 700; font-style: italic; }
  .sample.safe { font-size: 27px; color: #1f2937; }
  .caret {
    display: inline-block;
    width: 3px;
    height: 30px;
    background: #1c2f8c;
    vertical-align: -5px;
    margin-left: 2px;
  }
  .side-stack {
    display: flex;
    flex-direction: column;
    gap: 20px;
  }
  .side-card {
    background: #ffffff;
    border: 1.5px solid #cbd7ee;
    border-radius: 14px;
    padding: 20px 22px;
    box-shadow: 0 8px 24px rgba(22, 34, 56, 0.05);
  }
  .side-card h3 {
    margin: 0 0 10px;
    font-size: 18px;
    font-weight: 700;
    color: #1c2f8c;
  }
  .side-card p {
    margin: 6px 0 0;
    font-size: 15px;
    line-height: 1.5;
    color: #475569;
  }
  .monaco-editor {
    margin-top: 10px;
    background: #0f172a;
    color: #e2e8f0;
    border-radius: 9px;
    padding: 14px 16px;
    font-family: "Consolas", "Courier New", monospace;
    font-size: 15px;
    line-height: 1.65;
  }
  .monaco-editor .kw { color: #7dd3fc; }
  .monaco-editor .str { color: #fda4af; }
  .monaco-editor .cmt { color: #94a3b8; }
  .status-bar {
    margin-top: 18px;
    display: flex;
    justify-content: space-between;
    font-size: 14px;
    color: #475569;
    padding: 0 4px;
  }
  .badge-safe {
    color: #065f46;
    background: #d1fae5;
    border: 1px solid #6ee7b7;
    padding: 3px 10px;
    border-radius: 999px;
    font-weight: 600;
    font-size: 13px;
  }
</style>
</head>
<body>
  <div class="banner">
    <span><strong>Sawit Sans Everywhere</strong> — zero page CSS, styled 100% by the browser extension.</span>
    <span>Parody project · Pure OpenType calt + COLR</span>
  </div>
  <div class="page">
    <div class="meta">Live typing composer · 4 Inter 4.1 weights · Shadow DOM · Code exclusion</div>
    <div class="composer-grid">
      <div class="card">
        <p class="field-label">Editable textarea · Regular (400)</p>
        <textarea id="editor" spellcheck="false" autocomplete="off" autocorrect="off" placeholder="Ketik keluhanmu di sini..."></textarea>

        <div class="style-row">
          <span class="style-tag">Bold (700)</span>
          <h2 class="sample bold" id="line2"></h2>
        </div>
        <div class="style-row">
          <span class="style-tag">Italic (400i)</span>
          <p class="sample italic" id="line3"></p>
        </div>
        <div class="style-row">
          <span class="style-tag">Bold Italic (700i)</span>
          <p class="sample bold-italic" id="line4"></p>
        </div>
        <div class="style-row">
          <span class="style-tag">Control sentence (no flagged phrase)</span>
          <p class="sample safe" id="line5"></p>
        </div>
      </div>

      <div class="side-stack">
        <div class="side-card">
          <h3>Shadow DOM Web Component</h3>
          <div id="shadow-host"></div>
          <p>Extension discovers open &amp; closed shadow roots automatically without mutating page nodes.</p>
        </div>

        <div class="side-card">
          <h3>Excluded: Code Editors</h3>
          <div class="monaco-editor">
            <div><span class="cmt">// .monaco-editor keeps monospace</span></div>
            <div><span class="kw">const</span> msg = <span class="str">"Pemerintah tidak becus"</span>;</div>
            <div><span class="kw">console</span>.log(msg);</div>
          </div>
          <p>KaTeX, MathJax, Monaco, Ace, xterm, and icon fonts stay untouched.</p>
        </div>

        <div class="side-card">
          <h3>Privacy Guarantee</h3>
          <p>No text scanning in JavaScript, no servers, no telemetry. Only your on/off toggles are stored locally.</p>
          <p style="margin-top: 10px;"><span class="badge-safe">No data leaves your browser</span></p>
        </div>
      </div>
    </div>
    <div class="status-bar">
      <span>Font engine: OpenType GSUB (calt) + COLR v0 / CPAL</span>
      <span>Notice: palm trees sprout at the instant a phrase completes</span>
    </div>
  </div>
  <script>
    const host = document.getElementById("shadow-host");
    const shadow = host.attachShadow({ mode: "open" });
    shadow.innerHTML = `
      <style>
        .pill {
          background: #fff1f2;
          border: 1.5px solid #fecdd3;
          border-radius: 10px;
          padding: 14px 16px;
          font-size: 21px;
          line-height: 1.7;
          color: #111827;
        }
      </style>
      <div class="pill" id="shadow-text">Menteri cuma omon-omon.</div>
    `;

    window.__setTypingState = (state) => {
      const ed = document.getElementById("editor");
      ed.value = state.line1;
      for (const id of ["line2", "line3", "line4", "line5"]) {
        const el = document.getElementById(id);
        const text = state[id] || "";
        el.textContent = text;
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
    """Download Inter 4.1 TTFs into demo-video/assets/fonts/ if not already present."""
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
    print(f"Downloading Inter 4.1 from {INTER_RELEASE_ZIP}...")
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
        "ffmpeg",
        "-v", "error",
        "-y",
        "-framerate", str(fps),
        "-i", str(frames_dir / "frame_%05d.jpg"),
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "14",
        "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        str(output_mp4),
    ]
    subprocess.run(cmd, check=True)
    print(f"Encoded {output_mp4.name} ({output_mp4.stat().st_size / 1024:.0f} KB)")


def launch_context(playwright, extension_on: bool, profile_dir: Path, viewport: dict | None = None):
    vp = viewport or VIEWPORT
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
        viewport=vp,
        device_scale_factor=1,
    )


def wait_for_sawit(page, selector: str = "h1, p, body") -> str:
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
        raise RuntimeError(f"Expected Sawit Sans extension to apply on {page.url}, got font-family={fam!r}")
    return fam


def clean_wiki_chrome(page) -> None:
    """Scroll slightly only if a fundraising banner exists; hide nothing structural."""
    page.evaluate(
        """() => {
            const banner = document.getElementById('siteNotice');
            if (banner && banner.offsetHeight > 40) banner.style.display = 'none';
            const popups = document.querySelectorAll('.vector-pinned-container, .centralnotice');
            for (const p of popups) {
                if (p.classList.contains('centralnotice')) p.style.display = 'none';
            }
        }"""
    )


def capture_wikipedia(playwright, tmp_root: Path) -> None:
    print("Capturing Wikipedia (OFF)...")
    ctx_off = launch_context(playwright, extension_on=False, profile_dir=tmp_root / "wiki-off")
    try:
        page = ctx_off.new_page()
        page.goto(WIKI_URL, wait_until="domcontentloaded", timeout=30000)
        page.wait_for_timeout(1200)
        clean_wiki_chrome(page)
        page.evaluate("() => window.scrollTo(0, 110)")
        page.wait_for_timeout(300)
        page.screenshot(path=str(CAPTURES_DIR / "wiki_off.png"))
        print(f"  wiki_off.png red_px={count_red_pixels(CAPTURES_DIR / 'wiki_off.png')}")
    finally:
        ctx_off.close()

    time.sleep(2.2)
    print("Capturing Wikipedia (ON)...")
    ctx_on = launch_context(playwright, extension_on=True, profile_dir=tmp_root / "wiki-on")
    try:
        page = ctx_on.new_page()
        page.goto(WIKI_URL, wait_until="domcontentloaded", timeout=30000)
        page.wait_for_timeout(1200)
        fam = wait_for_sawit(page, "#firstHeading, .mw-parser-output p")
        clean_wiki_chrome(page)
        page.evaluate("() => window.scrollTo(0, 110)")
        page.wait_for_timeout(600)
        out = CAPTURES_DIR / "wiki_on.png"
        page.screenshot(path=str(out))
        red_px = count_red_pixels(out)
        print(f"  wiki_on.png font={fam!r} red_px={red_px}")
        shutil.copyfile(out, DOCS_DIR / "wikipedia.png")
    finally:
        ctx_on.close()


def ease_in_out(t: float) -> float:
    return 0.5 - 0.5 * math.cos(math.pi * max(0.0, min(1.0, t)))


def capture_github(playwright, tmp_root: Path) -> None:
    print("Capturing GitHub repo (OFF)...")
    ctx_off = launch_context(playwright, extension_on=False, profile_dir=tmp_root / "gh-off")
    try:
        page = ctx_off.new_page()
        page.goto(GITHUB_URL, wait_until="domcontentloaded", timeout=30000)
        page.wait_for_timeout(1800)
        readme_y = page.evaluate(
            """() => {
                const el = document.querySelector('article.markdown-body');
                return el ? Math.max(0, el.getBoundingClientRect().top + window.scrollY - 64) : 480;
            }"""
        )
        page.evaluate(f"() => window.scrollTo(0, {readme_y})")
        page.wait_for_timeout(350)
        page.screenshot(path=str(CAPTURES_DIR / "github_off.png"))
        print(f"  github_off.png y={readme_y:.0f}")
    finally:
        ctx_off.close()

    print("Capturing GitHub repo (ON + 30fps smooth scroll)...")
    ctx_on = launch_context(playwright, extension_on=True, profile_dir=tmp_root / "gh-on")
    try:
        page = ctx_on.new_page()
        page.goto(GITHUB_URL, wait_until="domcontentloaded", timeout=30000)
        page.wait_for_timeout(2000)
        fam = wait_for_sawit(page, "article.markdown-body h1, article.markdown-body p")
        max_scroll = page.evaluate(
            "() => Math.max(0, document.documentElement.scrollHeight - window.innerHeight)"
        )
        readme_y = page.evaluate(
            """() => {
                const el = document.querySelector('article.markdown-body');
                return el ? Math.max(0, el.getBoundingClientRect().top + window.scrollY - 64) : 480;
            }"""
        )
        start_y = 0
        end_y = min(max_scroll, readme_y + 560)
        page.evaluate(f"() => window.scrollTo(0, {readme_y})")
        page.wait_for_timeout(500)
        gh_on = CAPTURES_DIR / "github_on.png"
        page.screenshot(path=str(gh_on))
        print(f"  github_on.png font={fam!r} red_px={count_red_pixels(gh_on)} range=[{start_y:.0f}, {end_y:.0f}]")

        # Record 6.5s (195 frames) smooth scroll down the real GitHub repository page.
        total_frames = 195
        frames_dir = tmp_root / "gh-frames"
        frames_dir.mkdir(parents=True, exist_ok=True)
        for i in range(total_frames):
            t = i / (total_frames - 1)
            # Brief hold at top (0..0.14) to show full repo + Octicons, smooth scroll, hold on README examples.
            if t < 0.14:
                p = 0.0
            elif t > 0.84:
                p = 1.0
            else:
                p = ease_in_out((t - 0.14) / 0.70)
            y = start_y + (end_y - start_y) * p
            page.evaluate(f"() => window.scrollTo(0, {y:.2f})")
            page.wait_for_timeout(16)
            page.screenshot(path=str(frames_dir / f"frame_{i:05d}.jpg"), type="jpeg", quality=94)
        encode_mp4(frames_dir, CAPTURES_DIR / "github_scroll.mp4")
    finally:
        ctx_on.close()


def make_before_after(off_path: Path, on_path: Path, out_path: Path) -> None:
    """Create a crisp side-by-side OFF vs ON comparison matching slop-sans-extension's README."""
    crop_box = (96, 108, 954, 754)
    off_crop = Image.open(off_path).convert("RGB").crop(crop_box)
    on_crop = Image.open(on_path).convert("RGB").crop(crop_box)

    pad = 24
    header_h = 54
    cw, ch = off_crop.size
    canvas = Image.new("RGB", (cw * 2 + pad * 3, ch + header_h + pad * 2), (241, 245, 249))
    draw = ImageDraw.Draw(canvas)
    bold_font = ImageFont.truetype(str(FONTS_DIR / "Inter-Bold.ttf"), 22)

    labels = [
        ("Extension OFF  (original page font)", (71, 85, 105), pad),
        ("Extension ON   (Sawit Sans Everywhere)", (230, 26, 26), pad * 2 + cw),
    ]
    for text, color, x in labels:
        draw.rounded_rectangle([x, 16, x + cw, header_h + 6], radius=8, fill=(255, 255, 255), outline=(203, 213, 225), width=2)
        draw.ellipse([x + 16, 28, x + 30, 42], fill=color)
        draw.text((x + 42, 21), text, font=bold_font, fill=(15, 23, 42))

    canvas.paste(off_crop, (pad, header_h + pad))
    canvas.paste(on_crop, (pad * 2 + cw, header_h + pad))
    draw.rectangle([pad - 1, header_h + pad - 1, pad + cw, header_h + pad + ch], outline=(203, 213, 225), width=2)
    draw.rectangle([pad * 2 + cw - 1, header_h + pad - 1, pad * 2 + cw * 2, header_h + pad + ch], outline=(230, 26, 26), width=2)
    canvas.save(out_path, optimize=True)
    print(f"Wrote {out_path} ({out_path.stat().st_size / 1024:.0f} KB)")


def capture_live_typing(playwright, tmp_root: Path) -> dict:
    site_dir = tmp_root / "composer-site"
    site_dir.mkdir(parents=True, exist_ok=True)
    (site_dir / "index.html").write_text(COMPOSER_HTML, encoding="utf-8")

    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(site_dir))

    class QuietHandler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=str(site_dir), **kwargs)

        def log_message(self, *args):
            pass

    httpd = socketserver.TCPServer(("127.0.0.1", 0), QuietHandler)
    port = httpd.server_address[1]
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{port}/index.html"

    lines = [
        ("line1", "Pemerintah tidak becus mengurus banjir.", 10, "tidak becus"),
        ("line2", "Menteri cuma omon-omon.", 55, "omon-omon"),
        ("line3", "DPR isinya badut semua.", 84, "badut"),
        ("line4", "Hukum tajam ke bawah.", 113, "tajam ke bawah"),
        ("line5", "Kurirnya telat banget. Pemerintah tidak lambat.", 142, None),
    ]
    total_frames = 210  # 7.0s @ 30fps

    # Precompute typing schedule & exact audio sync frames.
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
        # 1. Baseline OFF full state for docs/before-after.png
        print("Capturing live composer (OFF)...")
        ctx_off = launch_context(playwright, extension_on=False, profile_dir=tmp_root / "comp-off")
        try:
            page = ctx_off.new_page()
            page.goto(url, wait_until="load")
            page.evaluate("(s) => window.__setTypingState(s)", {**state_at(total_frames), "active": ""})
            page.wait_for_timeout(300)
            page.screenshot(path=str(CAPTURES_DIR / "composer_off.png"))
        finally:
            ctx_off.close()

        # 2. Extension ON live typing sequence + final ON screenshot
        print("Capturing live composer (ON + 30fps keystroke typing)...")
        ctx_on = launch_context(playwright, extension_on=True, profile_dir=tmp_root / "comp-on")
        try:
            page = ctx_on.new_page()
            page.goto(url, wait_until="load")
            fam = wait_for_sawit(page, "#line2, #editor")
            print(f"  composer font={fam!r}")

            frames_dir = tmp_root / "typing-frames"
            frames_dir.mkdir(parents=True, exist_ok=True)
            for f in range(total_frames):
                page.evaluate("(s) => window.__setTypingState(s)", state_at(f))
                page.screenshot(path=str(frames_dir / f"frame_{f:05d}.jpg"), type="jpeg", quality=94)

            page.evaluate("(s) => window.__setTypingState(s)", {**state_at(total_frames), "active": ""})
            page.wait_for_timeout(200)
            comp_on = CAPTURES_DIR / "composer_on.png"
            page.screenshot(path=str(comp_on))
            print(f"  composer_on.png red_px={count_red_pixels(comp_on)}")
            encode_mp4(frames_dir, CAPTURES_DIR / "live_typing.mp4")
        finally:
            ctx_on.close()

        make_before_after(
            CAPTURES_DIR / "composer_off.png",
            CAPTURES_DIR / "composer_on.png",
            DOCS_DIR / "before-after.png",
        )
    finally:
        httpd.shutdown()

    return {
        "fps": FPS,
        "live_typing_frames": total_frames,
        "key_frames": key_frames,
        "sprout_frames": sprout_frames,
    }


def capture_popup(playwright, tmp_root: Path) -> None:
    """Render popup.html verbatim with a mocked active tab on id.wikipedia.org."""
    print("Capturing extension popup states...")
    popup_html = (ROOT_DIR / "popup.html").read_text(encoding="utf-8")
    popup_dir = tmp_root / "popup-fixture"
    popup_dir.mkdir(parents=True, exist_ok=True)

    # Inject a lightweight chrome API shim before popup.js so the real popup DOM & CSS render faithfully.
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

        ctx = launch_context(playwright, extension_on=False, profile_dir=tmp_root / f"pop-{state_name}", viewport={"width": 292, "height": 178})
        try:
            page = ctx.new_page()
            page.goto((popup_dir / "popup.html").as_uri(), wait_until="load")
            page.wait_for_timeout(250)
            height = page.evaluate("() => Math.ceil(document.documentElement.scrollHeight)")
            page.set_viewport_size({"width": 292, "height": max(150, height)})
            page.wait_for_timeout(120)
            out = CAPTURES_DIR / state_name
            page.screenshot(path=str(out))
            print(f"  {state_name} ({292}x{max(150, height)})")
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
            if not ((CAPTURES_DIR / "wiki_off.png").is_file() and (CAPTURES_DIR / "wiki_on.png").is_file()):
                capture_wikipedia(p, tmp_root)
            else:
                shutil.copyfile(CAPTURES_DIR / "wiki_on.png", DOCS_DIR / "wikipedia.png")
                print("Reusing existing wiki_off.png and wiki_on.png")
            capture_github(p, tmp_root)
            timing = capture_live_typing(p, tmp_root)
            capture_popup(p, tmp_root)

    timing_path = CAPTURES_DIR / "timing.json"
    timing_path.write_text(json.dumps(timing, indent=2), encoding="utf-8")
    print(f"Wrote {timing_path}")


if __name__ == "__main__":
    main()
