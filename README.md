# Sawit Sans Everywhere

A Chrome and Firefox extension that shows every web page in [Sawit Sans](https://nairkivm.github.io/sawit-sans/), a parody font by Fikri Aulyanor ([@nairkivm](https://x.com/nairkivm)) that detects 413 Indonesian phrases criticizing the government via OpenType rules and underlines them with red palm trees as you read or type.

![Comparison of the same composer with the extension off and on. With it on, all four Inter 4.1 weights render in Sawit Sans and flagged phrases sprout red palm trees while the control sentence stays clean.](docs/before-after.png)

> **Parody.** This project is not affiliated with the government, any state institution, or any palm oil company. A red palm-tree underline does not mean a sentence is right or wrong, and this extension is not a censorship tool.

Inspired by [Slop Sans Everywhere](https://github.com/NousResearch/slop-sans-extension), it works on ordinary web pages, inside text boxes as you type, inside Shadow DOM web components, and in Google Docs and Sheets. You can [turn it on and off](#turn-it-on-and-off) from the browser's toolbar, everywhere or for one site.

## Install

### Chrome (and Edge / Brave / Chromium 119+)

1. **[Download sawit-sans-everywhere.zip](https://github.com/Ni-zav/sawit-sans-everywhere/releases/latest/download/sawit-sans-everywhere.zip)** (or clone this repo) and unzip it into a permanent folder — Chrome runs unpacked extensions directly from that folder.
2. Open `chrome://extensions` in the address bar.
3. Turn on **Developer mode** in the top right corner.
4. Click **Load unpacked** and choose the folder containing `manifest.json`.
5. Reload any tabs you already had open.

### Firefox (140+)

Firefox only keeps signed add-ons permanently; unsigned add-ons stay loaded until you quit Firefox.

1. Download and unzip the same [sawit-sans-everywhere.zip](https://github.com/Ni-zav/sawit-sans-everywhere/releases/latest/download/sawit-sans-everywhere.zip).
2. Open `about:debugging#/runtime/this-firefox` in the address bar.
3. Click **Load Temporary Add-on...** and select `manifest.json` inside the extension folder.
4. Reload any tabs you already had open.

### Check that it works

Open [Wikipedia Indonesia's Dirty Vote article](https://id.wikipedia.org/wiki/Dirty_Vote) or type any of these into a text box or Google Doc:

- `Pemerintah tidak becus mengurus banjir.`
- `Menteri cuma omon-omon.`
- `DPR isinya badut semua.`
- `Hukum tajam ke bawah.`

The text renders in Sawit Sans (with real Regular, Bold, Italic, and Bold Italic weights) and matching phrases sprout a red row of palm trees underneath—entirely inside the font, with zero text scanning in JavaScript:

![Wikipedia Indonesia's Dirty Vote article with Sawit Sans Everywhere active, showing red palm-tree underlines under Dandhy Dwi Laksono, Bivitri Susanti, Feri Amsari, and Zainal Arifin Mochtar](docs/wikipedia.png)

## Turn it on and off

Click the puzzle piece icon in the toolbar, then **Sawit Sans Everywhere**:

<img src="docs/popup.png" width="292" alt="The extension popup with two checkboxes: Use Sawit Sans, and On id.wikipedia.org">

- **Use Sawit Sans** turns it on or off everywhere.
- **On [this site]** turns it on or off for the current site.

Normal web pages update immediately with no reload. Google Docs and Sheets reload the active tab so the canvas picks up the change.

## Demo Video

A reproducible 34-second 1080p @ 30fps demo video built with [`fframes-py`](https://github.com/Scr44gr/fframes-py) and real Microsoft Edge browser captures lives in [`demo-video/`](demo-video/). Download the rendered MP4 from the [latest GitHub Release](https://github.com/Ni-zav/sawit-sans-everywhere/releases/latest), or rebuild it yourself:

```bash
pip install fframes-py playwright pillow numpy
python demo-video/capture.py
python demo-video/audio.py
python demo-video/build.py --render
```

## If something looks wrong

| What you see | What to do |
| --- | --- |
| "Manifest file is missing or unreadable" | Pick the folder that directly contains `manifest.json`. |
| Nothing changed on a page | Reload the tab. Browsers block extensions on internal pages (`chrome://`, `about:`, browser web stores). |
| The font changed but no palm trees appear | The page may not contain any of Sawit Sans's 413 phrases/triggers. Try typing `Pemerintah tidak becus mengurus banjir.` into a text box. |
| Nothing changes on local `file://` pages | In `chrome://extensions`, open **Details** for Sawit Sans Everywhere and enable **Allow access to file URLs**. |
| A site looks broken | Turn the extension off for that site from the toolbar popup. |

## What to expect

- **Everything happens inside the font.** Sawit Sans uses OpenType `calt` (contextual alternates) and `COLR`/`CPAL` color layers. Your text is never altered, censored, logged, or sent anywhere.
- **Line breaks can split a match.** Because browsers shape text line-by-line, a phrase or trigger that wraps onto the next line may lose part of its underline.
- **Subtle sarcasm and slang won't match**, and triggers must appear before general criticism phrases in the same sentence.
- **Math, code editors, terminals, and icon fonts keep their own fonts.** The extension skips KaTeX, MathJax, Monaco, Ace, xterm, common icon font classes, and icon-font selectors from readable stylesheets, and restricts `@font-face` `unicode-range` to the exact codepoints Sawit Sans covers.
- **Google Docs and Sheets** swap the canvas font inside `CanvasRenderingContext2D` calls so line wrapping and multi-word phrase shaping work on your screen without modifying the actual document.

## Privacy

The browser warns that the extension can read and change data on all websites because it injects the font stylesheet across pages. It has no server, makes no network requests, and collects nothing—only your on/off toggles are saved locally in `chrome.storage.local`.

## How it works

| File | Job |
| --- | --- |
| `manifest.json` | MV3 manifest compatible with both Chrome and Firefox. |
| `font.css` | Registers all four `Sawit Sans` font faces (Regular, Bold, Italic, Bold Italic). |
| `content.js` | Applies Sawit Sans across documents and shadow roots, handles toggles, and skips icon/code/math selectors. |
| `shadow-main.js` | Notifies `content.js` when a page attaches a new shadow root. |
| `docs-main.js` | Swaps the canvas font on Google Docs and Sheets and joins justified words so phrases shape together. |
| `popup.html` / `popup.js` | Toolbar popup for global and per-site toggles. |
| `tools/make_styles.py` | Builds all four `.woff2` styles from `SawitSans.ttf` + Inter 4.1 TTFs, refits palm underlines and kerning to each style's glyph widths, maps NBSP (`U+00A0`) to space, and keeps an empty `.null` at GID 1 for clean Windows DirectWrite COLR v0 rendering. |
| `tools/make_icons.py` | Generates the 16, 48, and 128 px extension icons. |
| `tools/package.py` | Packages the extension into `dist/sawit-sans-everywhere.zip`. |
| `demo-video/` | Standalone `fframes-py` + Playwright demo video project and storyboard. |

### Rebuilding the fonts

Sawit Sans upstream ships only a Regular weight, and browsers cannot synthesize faux bold or faux italic on COLR/CPAL color fonts. To rebuild all four styles from upstream `SawitSans.ttf` and [Inter 4.1](https://github.com/rsms/inter/releases/tag/v4.1):

```bash
pip install fonttools brotli pillow
python tools/make_styles.py SawitSans.ttf Inter-Regular.ttf fonts/SawitSans.woff2
python tools/make_styles.py SawitSans.ttf Inter-Bold.ttf fonts/SawitSans-Bold.woff2
python tools/make_styles.py SawitSans.ttf Inter-Italic.ttf fonts/SawitSans-Italic.woff2
python tools/make_styles.py SawitSans.ttf Inter-BoldItalic.ttf fonts/SawitSans-BoldItalic.woff2
python tools/make_icons.py Inter-Bold.ttf
python tools/package.py
```

## Credits and licences

- [Sawit Sans](https://github.com/nairkivm/sawit-sans) by Fikri Aulyanor ([@nairkivm](https://x.com/nairkivm)) — try it at [nairkivm.github.io/sawit-sans](https://nairkivm.github.io/sawit-sans/).
- Extension architecture derived from [Slop Sans Everywhere](https://github.com/NousResearch/slop-sans-extension) by [Nous Research](https://github.com/NousResearch) (MIT License).
- Letter shapes from [Inter](https://github.com/rsms/inter) (SIL Open Font License 1.1).
- Extension code is licensed under the [MIT License](LICENSE). The font files in `fonts/` are licensed under the [SIL Open Font License 1.1](fonts/OFL.txt).
