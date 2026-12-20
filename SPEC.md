# Cut sheet format (v1)

A **cut sheet** is one JSON object that describes one cut: the canvas, the
hand-drawn parts it needs, and how those parts move over time. The viewer
(`index.html`) plays it and checks it against YouTube Shorts / TikTok UI
zones and 16:9 safe areas.

This document is the contract. If the viewer and this file disagree, the
file wins and the viewer has a bug.

## Top level

| key | type | required | meaning |
|---|---|---|---|
| `id` | string | yes | Stable id. Edits saved in the browser are keyed by it. |
| `title` | string | | Name shown in the example list. |
| `episode`, `cut` | string | | Shown in the header. |
| `canvas` | `{width, height, background}` | yes | Cut size in px. 1080×1920 for vertical, 1920×1080 for wide. Any size works. |
| `time` | `{start, end, fps}` | yes | Seconds. `start` can be the cut's position inside the episode (e.g. 25). |
| `font`, `ink`, `accent` | string | | CSS font stack, line colour, accent colour. |
| `parts` | object | yes | What has to be drawn. See **Parts**. |
| `layers` | array | yes | What is drawn, bottom first. See **Layers**. |
| `camera` | object | | Tracks `x`, `y` (world point at screen centre) and `scale`. |
| `compare` | object | | Exact-ratio length comparison. See **Compare**. |
| `beats` | array | | `{t, end, text, sfx?}` script beats shown beside the timeline. |
| `audio` | `{start}` | | Cut time (s) where a dropped audio file's 0:00 lands. Default `time.start`. |
| `framing` | object | | Platform zones and safe areas. See **Framing**. |
| `screens` | object | | `phoneWidthMm`, `phoneHeightMm`, `laptopPlayerWidthMm` for real-size readouts. |

## Parts

```json
"parts": {
  "dispenser": { "label": "Dispenser", "note": "Draw once.", "width": 300, "height": 140, "transparent": true,
                 "placeholder": { "shape": "round", "fill": "#e8eef7" } }
}
```

- The key is the **part id**. A dropped PNG goes to the part whose id appears in
  its file name (`dispenser_v3.png` → `dispenser`). Longest id wins.
- `width` is the size the part is drawn at inside the cut. Height follows the
  image's aspect ratio; `height` is the expected size before the art exists.
- Transparent margins are trimmed on load (2 px padding kept), so a part exported
  on the full canvas still fits. Anchors are relative to the trimmed image.
- `transparent: false` turns off the "background is not transparent" warning.
- `placeholder.shape`: `box` (default), `round`, `circle`, `machine`, `lined`,
  `ruler`, `bar`, `face`. Without it the shape is guessed from the id.

## Layers

Every layer has `id` and `type`. Common keys:

| key | meaning |
|---|---|
| `x`, `y`, `scale`, `rotation` (deg), `opacity` | Static values. Each can also be a track. |
| `tracks` | `{ "x": [[t, value, ease?], ...], ... }` |
| `space` | `"world"` (default, follows the camera) or `"screen"` (fixed on screen). |
| `parent` | Layer id. Position, scale, rotation and opacity are relative to the parent's pivot. |
| `detachAt` | Seconds. From this time the child keeps the parent's transform at that moment (a sticker left behind by a hand). |
| `anchor` | `[ax, ay]` pivot inside the part, 0–1. Default `[0.5, 0.5]`. |
| `flipX` | Mirror a part. |

**Keyframes**: `[time, value, ease]`. The ease applies to the segment that
ends at this key. Eases: `linear` (default), `in`, `out`, `inOut`,
`backOut`, `step` (hold, then jump at this key). Before the first key the
first value holds; after the last key the last value holds.

### Types

- **`part`** — draws a part. Extra keys:
  - `part`: part id.
  - `swap`: `[[t, partId], ...]` switch to another drawing from time `t`.
  - `cycle`: `{ "parts": [a, b, ...], "fps": 8, "from": t0, "to": t1 }` loop poses
    between `t0` and `t1` (typing, blinking). Outside that range `swap`/`part` apply.
  - `shakeWhile`: compare item id; jitters while that item is printing.
- **`text`** — `text`, `size`, `weight`, `color`. Centred on `x, y`.
- **`card`** — box with lines: `w`, `h`, `align` (`left`|`center`), `lines: [{text, size, weight, color}]`.
- **`speaker`** — dialogue panel: `part` (face icon), `name`, `text`, `size`, `w`, `h`.
- **`subtitle`** — timed lines: `lines: [[t0, t1, speaker, text], ...]`, `size`,
  `maxWidth` (wraps), `colors: {speaker: css}`. Fades 0.12 s in and out.
- **`strip`** — compare item printed as a strip: `part`, `item`.
- **`mark`** — part placed at a compare item's end: `part`, `item` (`shortest`, `longest` or an item id).

## Compare

For "B is 80% of A" shots where the ratio has to be exact.

```json
"compare": { "printStart": 1, "shortestStopsAt": 3, "originY": 520, "maxLength": 760, "shake": 2,
             "items": [ { "id": "left",  "label": "LEFT",  "value": 100, "x": 300 },
                        { "id": "right", "label": "RIGHT", "value": 80,  "x": 780 } ] }
```

Length = `value / max(value) × maxLength`. All strips print at the same
speed, chosen so the shortest stops at `shortestStopsAt`; the others stop
later on their own. The viewer shows the resulting stop times.

## Framing

```json
"framing": {
  "shorts":   { "youtube": { "label": "YouTube Shorts (approx.)", "zones": [ { "name": "buttons", "x": 930, "y": 860, "w": 150, "h": 640 } ] } },
  "shortsSize": { "width": 1080, "height": 1920 },
  "longform": { "width": 1920, "height": 1080, "actionSafe": 0.93, "titleSafe": 0.90 },
  "cropCenter": { "x": 960, "y": 540 },
  "checkTypes": ["text", "card", "speaker", "subtitle", "mark"]
}
```

- Zone rectangles are in **target-screen pixels** (1080×1920), not cut pixels.
  The numbers shipped here are approximations; platforms change their UI.
- Each target (Shorts, long-form) is checked in the mode picked in the viewer:
  **fit** (whole cut, bars around it) or **crop** (fill the frame, cut the
  overflow around `cropCenter`).
- Only layers whose type is in `checkTypes` are reported. Layers fully outside
  the cut itself are ignored (a hand waiting off-screen is not a problem).
- Reports: overlap with a UI zone, outside title-safe (long-form, text only),
  partly cut off, fully off screen.

## Readouts

- **Line weight**: median run of dark pixels in the trimmed part, converted to
  cut px, then to mm on each target device using the current fit/crop scale.
- **Rules of thumb used for colours**: lines ≥ 0.2 mm clear, < 0.12 mm lost;
  text em size ≥ 2.6 mm comfortable, < 1.8 mm unreadable.
- **Real size**: calibrate once by matching a bank card (85.60 × 53.98 mm)
  on screen; stored per browser.

## Not in v1

Frame export, audio waveform, nested cuts / sequences, easing curves other
than the six listed, per-layer blend modes, mesh deformation.
