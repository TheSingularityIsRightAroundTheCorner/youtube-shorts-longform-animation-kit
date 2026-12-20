#!/usr/bin/env python3
"""Embed cut sheets into the viewer template.

Usage: python3 tools/build.py <cuts_dir> <out.html> [--lang en|ko]
Every *.json in cuts_dir (sorted by file name) becomes one example cut;
the first one opens by default. --lang sets the interface language
(default: en).
"""
import html
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "src" / "viewer.html"
MARKER = "<!--CUTS-->"


def main():
    args = sys.argv[1:]
    lang = "en"
    if "--lang" in args:
        i = args.index("--lang")
        lang = args[i + 1] if i + 1 < len(args) else ""
        del args[i:i + 2]
    if len(args) != 2 or lang not in ("en", "ko"):
        sys.exit(__doc__)
    cuts_dir, out = pathlib.Path(args[0]), pathlib.Path(args[1])
    blocks = []
    for path in sorted(cuts_dir.glob("*.json")):
        text = path.read_text(encoding="utf-8")
        data = json.loads(text)  # fail early on bad JSON
        name = data.get("title") or data.get("id") or path.stem
        safe = text.replace("</", "<\\/")  # keep the JSON from closing the script tag
        blocks.append(
            f'<script type="application/json" class="cut-example" data-name="{html.escape(name, quote=True)}">\n{safe}</script>'
        )
    if not blocks:
        sys.exit(f"no *.json cut sheets in {cuts_dir}")
    template = TEMPLATE.read_text(encoding="utf-8")
    if template.count(MARKER) != 1:
        sys.exit("template must contain the marker exactly once")
    page = template.replace(MARKER, "\n".join(blocks)).replace('<html lang="ko">', f'<html lang="{lang}">', 1)
    out.write_text(page, encoding="utf-8")
    print(f"built {out} with {len(blocks)} cut(s), interface: {lang}")


if __name__ == "__main__":
    main()
