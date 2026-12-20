# Shorts & Long-form Animation Kit

**An all-in-one, offline cut viewer for hand-drawn animation in YouTube Shorts
and long-form video.** Drop your PNG parts, play the cut from a small JSON cut
sheet, and see straight away whether it reads on a phone: Shorts / TikTok UI
zones, 16:9 title-safe, fit vs. crop, real-size phone previews and line weight
in millimetres.

It is one HTML file. No install, no server, no upload — your art never leaves
your computer.

## What it checks

- **Shorts UI**: which text, captions or cards sit under the like/comment
  buttons or the caption area (YouTube Shorts and TikTok, approximate zones).
- **9:16 ↔ 16:9**: the same cut in the other format, fitted or cropped, with
  action-safe and title-safe guides. Works for vertical and wide cuts.
- **Whole-cut scan**: every frame, grouped into time ranges.
- **Real size**: phone previews at physical size after a one-time card
  calibration, plus a table of line weight and text size in mm per screen.
- **Parts**: resolution vs. camera zoom, transparency, aspect ratio, and
  automatic trimming of transparent margins (export on the full canvas is fine).

## Quick start

1. Open `index.html` in a browser.
2. Pick an example cut in the **Data** tab, or drop your own `*.json` cut sheet.
3. Drop PNG parts anywhere on the window. A file goes to the part whose id is in
   its name (`dispenser_v2.png` → `dispenser`). Parts not drawn yet play as
   placeholders.
4. Optional: drop an audio file to play in sync.
5. Space plays, ← / → step one frame, Shift + arrow steps ten.

## Make a cut sheet

See [SPEC.md](SPEC.md). In short: list the parts you will draw, then layers
with keyframe tracks. Parenting (`parent`, `detachAt`), pose cycles (`cycle`),
drawing swaps (`swap`), subtitles, camera moves and exact-ratio comparisons are
built in. The examples in `cuts/` cover each feature.

## Build

The viewer template lives in `src/viewer.html`. Example cut sheets are
embedded at build time:

```sh
python3 tools/build.py cuts index.html            # English interface (default)
python3 tools/build.py my_cuts my_viewer.html --lang ko   # Korean interface
```

Point it at another folder to build a viewer with your own cuts. Interface
strings live in one table (`STR`) in `src/viewer.html`; add a language there.

## Status

v1. Tested by script against all bundled examples; UI zones are
approximations. Feedback and issues welcome.
