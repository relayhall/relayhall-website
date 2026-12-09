#!/usr/bin/env python3
"""Fill the RelayHall social-card copy band — RH-PUB.B1, spec RH-DESIGN.6 §9.

The base card (`brand/social-card/social-card-base.svg`) is a byte-identical copy of the
product repository's `docs/brand/social-card.svg`, generated there by
`scripts/make-brand-assets.py`. Its own <desc> says the copy band is "empty by
design — RH-PUB.B1 fills it when the public package is assembled". This is that
fill, and nothing else: the lockup, the ground, the accent rule and every
coordinate above y=392 are the base's, untouched.

Two properties carried over from the product generator, deliberately:

1. **The letterforms are real.** Every glyph outline is pulled from the same IBM
   Plex woff2 this site ships and serves (`public/fonts/`). Nothing is traced,
   and the rendered PNG does not depend on a font being installed anywhere.
2. **The colours are the palette's.** Ink values are PARSED OUT OF
   `src/styles/tokens.css` at generation time, so a regenerated card cannot
   carry an ink the stylesheet no longer declares.

Both properties hold only for a run. Nothing here watches anything: if this
local base copy no longer matches the pinned SHA-256 the script fails rather
than filling a card it does not recognise, but a palette, type or upstream-base
change leaves the committed outputs stale until someone runs it again.

    python3 brand/tools/make-social-card.py

Needs fontTools (+brotli) for the outlines and cairosvg for the PNG — two of the
three the product generator declares (it also needs Pillow, for an ICO this
script does not produce).
"""
from __future__ import annotations

import hashlib
import pathlib
import re
import sys

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

ROOT = pathlib.Path(__file__).resolve().parents[2]
BRAND = ROOT / "brand"
FONTS = ROOT / "public" / "fonts"
TOKENS_CSS = ROOT / "src" / "styles" / "tokens.css"

BASE_SVG = BRAND / "social-card" / "social-card-base.svg"
# relayhall/relayhall  docs/brand/social-card.svg @ e880af8 — see brand/MANIFEST.md
BASE_SHA256 = "d99264ed5f12a41464a21e80e377bf8012c13fe8b83668370c0b81b72106e8d5"

OUT_SVG = BRAND / "social-card" / "social-card.svg"
OUT_PNG = BRAND / "social-card" / "social-card.png"

# The copy band the base reserves, from its own trailing comment:
#   "Copy band: x 96..1184, y 392..544. Left empty on purpose."
BAND = (96, 392, 1184, 544)

# Baselines chosen inside that band; cap-top of line 1 and the descender of the
# strap line both stay inside it (asserted below, not assumed). The tagline is one
# sentence, so both of its lines carry one ink; the strap is a different voice and
# gets a different ink and enough leading to read as a separate line.
LINES = [
    dict(text="The governed system of record",
         font="IBMPlexSans-Medium.woff2", size=46, baseline=434, token="--text-primary"),
    dict(text="for a mixed human and AI workforce.",
         font="IBMPlexSans-Medium.woff2", size=46, baseline=488, token="--text-primary"),
    dict(text="self-hosted  ·  MIT licensed  ·  relayhall.com",
         font="IBMPlexMono-Regular.woff2", size=21, baseline=536, token="--text-tertiary"),
]


def palette() -> dict[str, str]:
    """Token -> hex, read from the site's own :root block."""
    css = TOKENS_CSS.read_text(encoding="utf-8")
    root = re.search(r":root\s*\{(.*?)\}", css, re.S)
    if not root:
        sys.exit("tokens.css: no :root block")
    return {m.group(1): m.group(2).strip()
            for m in re.finditer(r"(--[\w-]+)\s*:\s*([^;]+);", root.group(1))}


def text_paths(text: str, font_path: pathlib.Path, size: float, x: float, baseline: float):
    """(list of 'd' strings, advance width in px) for `text` set at `size`."""
    font = TTFont(font_path)
    upem = font["head"].unitsPerEm
    cmap = font.getBestCmap()
    hmtx = font["hmtx"]
    glyphset = font.getGlyphSet()
    scale = size / upem

    ds, pen_x = [], 0.0
    for ch in text:
        name = cmap.get(ord(ch))
        if name is None:
            sys.exit(f"glyph missing for {ch!r} in {font_path.name}")
        pen = SVGPathPen(glyphset, ntos=lambda v: f"{v:g}")
        glyphset[name].draw(pen)
        d = pen.getCommands()
        if d:
            ds.append((pen_x, d))
        pen_x += hmtx[name][0]

    # y-up font units -> y-down user units, one transform per glyph run
    out = []
    for gx, d in ds:
        tx = x + gx * scale
        out.append(f'<path transform="translate({tx:.2f},{baseline:.2f}) '
                   f'scale({scale:.6f},{-scale:.6f})" d="{d}"/>')
    return out, pen_x * scale


def vmetrics(font_path: pathlib.Path, size: float) -> tuple[float, float]:
    """(cap height, descender depth) in px, both positive."""
    font = TTFont(font_path)
    upem = font["head"].unitsPerEm
    cap = getattr(font["OS/2"], "sCapHeight", None) or font["hhea"].ascent
    desc = abs(font["hhea"].descent)
    return cap * size / upem, desc * size / upem


def main() -> None:
    raw = BASE_SVG.read_bytes()
    got = hashlib.sha256(raw).hexdigest()
    if got != BASE_SHA256:
        sys.exit(f"local base card differs from the pinned SHA-256: expected {BASE_SHA256}, "
                 f"got {got}.\nThis guard reads only this checkout, so it cannot tell a local "
                 f"edit from an upstream regeneration. Establish which happened; if upstream "
                 f"relayhall/relayhall docs/brand/social-card.svg changed, re-import it and re-pin "
                 f"deliberately.")
    base = raw.decode("utf-8")
    tokens = palette()
    x0, y0, x1, y1 = BAND

    groups = []
    for spec in LINES:
        font_path = FONTS / spec["font"]
        colour = tokens[spec["token"]]
        paths, width = text_paths(spec["text"], font_path, spec["size"], x0, spec["baseline"])
        cap, desc = vmetrics(font_path, spec["size"])
        top, bottom = spec["baseline"] - cap, spec["baseline"] + desc
        if top < y0 or bottom > y1:
            sys.exit(f"line {spec['text'][:24]!r} leaves the copy band: "
                     f"{top:.1f}..{bottom:.1f} outside {y0}..{y1}")
        if x0 + width > x1:
            sys.exit(f"line {spec['text'][:24]!r} is {x0 + width - x1:.0f}px too wide")
        print(f"  {spec['text'][:34]:36} {width:7.1f}px wide, "
              f"{top:.0f}..{bottom:.0f} in band {y0}..{y1}", file=sys.stderr)
        groups.append(f'  <g fill="{colour}">\n    ' + "\n    ".join(paths) + "\n  </g>")

    body = ("\n  <!-- Copy band filled by RH-PUB.B1 (brand/tools/make-social-card.py).\n"
            "       Glyph outlines from public/fonts/IBMPlex*.woff2; ink from src/styles/tokens.css. -->\n"
            + "\n".join(groups) + "\n</svg>")
    filled = base.replace("</svg>", "").rstrip()
    # keep the base's own trailing band comment, drop nothing else
    filled = filled + body + "\n"

    OUT_SVG.write_text(filled, encoding="utf-8", newline="\n")
    print(f"wrote {OUT_SVG.relative_to(ROOT)}", file=sys.stderr)

    import cairosvg
    cairosvg.svg2png(bytestring=filled.encode("utf-8"), write_to=str(OUT_PNG),
                     output_width=1280, output_height=640)
    print(f"wrote {OUT_PNG.relative_to(ROOT)}", file=sys.stderr)


if __name__ == "__main__":
    main()
