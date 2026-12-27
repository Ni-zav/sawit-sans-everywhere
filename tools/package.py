"""Package the Chrome & Firefox extension into dist/sawit-sans-everywhere.zip."""

import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
OUT = DIST / "sawit-sans-everywhere.zip"

INCLUDE = [
    "manifest.json",
    "font.css",
    "content.js",
    "shadow-main.js",
    "docs-main.js",
    "popup.html",
    "popup.js",
    "LICENSE",
    "fonts/OFL.txt",
    "fonts/SawitSans.woff2",
    "fonts/SawitSans-Bold.woff2",
    "fonts/SawitSans-Italic.woff2",
    "fonts/SawitSans-BoldItalic.woff2",
    "icons/16.png",
    "icons/48.png",
    "icons/128.png",
]


def main():
    DIST.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(OUT, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for rel in INCLUDE:
            path = ROOT / rel
            if not path.is_file():
                raise SystemExit(f"Missing required extension file: {rel}")
            zf.write(path, arcname=rel)
    print(f"Wrote {OUT} ({OUT.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
