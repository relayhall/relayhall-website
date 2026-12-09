#!/usr/bin/env python3
"""Architecture diagram, redrawn in brand (RH-DESIGN.6 §9, card RH-PUB.B1 [1]).

Redraws the ASCII architecture block of the product README and
`docs/PROJECT-OVERVIEW.md` as a brand SVG, in both the light and the dark
built-in Theme.

Why this is GENERATED rather than hand-drawn, like every other brand asset:

  * **The type is the brand.** Labels are laid out from the committed IBM Plex
    outlines and emitted as PATHS, so the diagram carries Plex wherever it is
    rendered. A README image is served as a bare `<img>`: no stylesheet, no
    webfont, no fallback worth having. Live `<text>` would silently degrade to
    whatever sans the reader's device offers, which is the one thing a brand
    asset may not do.
  * **The palette is checkable.** Every colour literal in the output comes from
    THEMES below, whose values are the five brand tokens of
    `frontend/src/styles/variables.css` for that Theme and nothing else — the
    closed set `scripts/check-brand-assets.py` enforces for a brand SVG. Softer
    tones are those same colours at an opacity, which also keeps the raster
    check satisfied: a blend of two palette colours lands ON the segment
    between them, which is what that gate measures against.
  * **The wording is derived from a pinned source, and says so plainly.**
    SOURCE names the repository, SHA and sections; the README beside this file
    records where each challengeable caption comes from and whether it is
    verbatim, excerpted or condensed. That record is documentation. Checking it
    is a human review obligation — four rounds of review went into learning that
    a mechanism here can only ever check the shape of the claim, never its
    truth, and that claiming otherwise is itself the defect.

Run:  python3 make-architecture-diagram.py [--out-dir DIR] [--fonts DIR]
Needs fontTools (+ brotli, for the .woff2 files); both are installed on the AI
VM and are NOT present in the review container. The PNG previews additionally
need cairosvg; without it the SVGs are still written.
"""

from __future__ import annotations

import argparse
import pathlib
import sys

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

# The pinned private source the wording is derived from. SOURCE pins the
# passages; fidelity to those passages is a HUMAN REVIEW OBLIGATION whenever the
# wording or the source pin changes. Nothing in this file checks it, and an
# earlier versions of this file that implied otherwise were rejected across four
# review rounds: the last attempt validated the SPELLING of a per-caption "kind"
# label and was read, correctly, as claiming to validate its TRUTH. A guard that cannot fail
# for the defect it names is worse than the sentence it replaced.
# README.md beside this file records where each challengeable caption comes
# from, as documentation, not as a control.
SOURCE = {
    "repo": "relayhall/relayhall",
    "sha": "e880af8",
    "sections": (
        "README.md — intro, '## Why RelayHall', '## Product boundary and "
        "non-goals', '## Architecture', '### Verify'",
        "docs/PROJECT-OVERVIEW.md — 'Product boundary', 'Runtime components'",
    ),
}

# The five brand tokens, per Theme, exactly as variables.css declares them.
# The diagram paints from four of them; --text-on-fill is carried so this table
# is the whole permitted set rather than the subset one drawing happened to use.
THEMES = {
    "relay-dark": {
        "bg_app": "#0f1216",      # --bg-app       = --slate-900
        "bg_surface": "#161a20",  # --bg-surface   = --slate-800
        "ink": "#f2f4f7",         # --text-primary = --slate-50
        "on_fill": "#0f1216",     # --text-on-fill = --slate-900
        "accent": "#14b8a6",      # --accent-color = --teal-500
    },
    "relay-light": {
        "bg_app": "#e9edf2",      # --bg-app       = --slate-75
        "bg_surface": "#f7f9fb",  # --bg-surface   = --slate-25
        "ink": "#0f1216",         # --text-primary = --slate-900
        "on_fill": "#ffffff",     # --text-on-fill = --white
        "accent": "#0f766e",      # --accent-color = --teal-700
    },
}

# The canvas width is fixed; the height is DERIVED from the laid-out content
# (see the end of build) so the bottom margin always matches the top one
# rather than being a number someone guessed and then had to keep in step.
W = 1280
MARGIN = 64.0

FONT_FILES = {
    "sans": "IBMPlexSans-Regular.woff2",
    "med": "IBMPlexSans-Medium.woff2",
    "semi": "IBMPlexSans-SemiBold.woff2",
    "mono": "IBMPlexMono-Regular.woff2",
}


class Face:
    """One weight of Plex, able to lay out a run for the glyph bank."""

    def __init__(self, key: str, path: pathlib.Path):
        self.key = key
        self.font = TTFont(str(path))
        self.glyphs = self.font.getGlyphSet()
        self.cmap = self.font.getBestCmap()
        self.upem = self.font["head"].unitsPerEm

    def layout(self, s: str, tracking: float = 0.0):
        """Return ([(glyph name, x in font units)], advance in font units).

        Kerning is deliberately not applied: Plex's GPOS pairs move labels this
        short by well under a pixel at these sizes, and skipping it keeps this
        file free of a shaping dependency.
        """
        placed, x = [], 0.0
        for ch in s:
            name = self.cmap.get(ord(ch))
            if name is None:
                raise SystemExit(f"{self.key}: no glyph for {ch!r}")
            placed.append((name, x))
            x += self.glyphs[name].width + tracking
        return placed, (x - tracking if s else 0.0)

    def width(self, s: str, size: float, tracking: float = 0.0) -> float:
        return self.layout(s, tracking)[1] * size / self.upem


class GlyphBank:
    """Each distinct glyph emitted once into <defs>, referenced by <use>.

    Drawing every character's outline inline costs roughly 400 bytes a
    character: the first cut of this file weighed 539 KB, which is not a README
    asset. A bank of the distinct outlines plus one <use> per character is an
    order of magnitude smaller and renders identically. Same-document <use>
    resolves everywhere this asset is displayed, a bare <img> included.
    """

    def __init__(self) -> None:
        self.ids: dict[tuple[str, str], str] = {}
        self.defs: list[str] = []

    def ref(self, face: Face, name: str) -> str:
        """The id for one glyph, or "" for a glyph with no outline (space)."""
        key = (face.key, name)
        if key not in self.ids:
            pen = SVGPathPen(face.glyphs, ntos=lambda v: f"{v:.0f}")
            face.glyphs[name].draw(pen)
            d = pen.getCommands()
            if not d:
                self.ids[key] = ""
            else:
                gid = f"g{len(self.defs)}"
                self.defs.append(f'    <path id="{gid}" d="{d}"/>')
                self.ids[key] = gid
        return self.ids[key]

    def block(self) -> str:
        return "  <defs>\n" + "\n".join(self.defs) + "\n  </defs>"


def text(bank: GlyphBank, face: Face, s: str, x: float, y: float, size: float,
         fill: str, *, opacity: float | None = None, anchor: str = "start",
         tracking: float = 0.0) -> str:
    """One line of type, on its baseline, as references into the bank.

    `anchor` takes start/middle/end like SVG's text-anchor, resolved here
    because a <g> of glyph references has no anchor of its own.
    """
    placed, advance = face.layout(s, tracking)
    if not placed:
        return ""
    scale = size / face.upem
    if anchor == "middle":
        x -= advance * scale / 2
    elif anchor == "end":
        x -= advance * scale
    uses = [f'<use href="#{gid}" x="{gx:.0f}"/>'
            for gid, gx in ((bank.ref(face, name), gx) for name, gx in placed)
            if gid]
    if not uses:
        return ""
    op = "" if opacity is None else f' opacity="{opacity}"'
    return (f'  <g fill="{fill}"{op} transform="translate({x:.2f},{y:.2f}) '
            f'scale({scale:.5f},{-scale:.5f})">{"".join(uses)}</g>')


def wrap(face: Face, s: str, size: float, max_width: float) -> list[str]:
    """Greedy wrap, measured in the real face rather than guessed by characters."""
    lines, line = [], ""
    for word in s.split():
        trial = f"{line} {word}".strip()
        if line and face.width(trial, size) > max_width:
            lines.append(line)
            line = word
        else:
            line = trial
    if line:
        lines.append(line)
    return lines


def rect(x, y, w, h, *, fill=None, stroke=None, rx=10, fill_opacity=None,
         stroke_opacity=None, dash=None) -> str:
    bits = [f'x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}"',
            f'fill="{fill}"' if fill else 'fill="none"']
    if fill_opacity is not None:
        bits.append(f'fill-opacity="{fill_opacity}"')
    if stroke:
        bits.append(f'stroke="{stroke}" stroke-width="1.5"')
    if stroke_opacity is not None:
        bits.append(f'stroke-opacity="{stroke_opacity}"')
    if dash:
        bits.append(f'stroke-dasharray="{dash}"')
    return f'  <rect {" ".join(bits)}/>'


def arrow_down(x, y1, y2, colour, *, opacity=0.85, head=9.0) -> str:
    return (
        f'  <path d="M{x:.1f} {y1:.1f} V{y2 - head:.1f}" stroke="{colour}" '
        f'stroke-width="2" opacity="{opacity}"/>\n'
        f'  <path d="M{x - head * 0.6:.1f} {y2 - head:.1f} H{x + head * 0.6:.1f} '
        f'L{x:.1f} {y2:.1f} Z" fill="{colour}" opacity="{opacity}"/>')


def arrow_h(x1, x2, y, colour, *, opacity=0.85, head=9.0) -> str:
    """A horizontal connector; the head sits at x2, pointing that way."""
    step = head if x2 > x1 else -head
    return (
        f'  <path d="M{x1:.1f} {y:.1f} H{x2 - step:.1f}" stroke="{colour}" '
        f'stroke-width="2" opacity="{opacity}"/>\n'
        f'  <path d="M{x2 - step:.1f} {y - head * 0.6:.1f} V{y + head * 0.6:.1f} '
        f'L{x2:.1f} {y:.1f} Z" fill="{colour}" opacity="{opacity}"/>')


def build(theme_name: str, faces: dict[str, Face]) -> tuple[str, int]:
    t = THEMES[theme_name]
    bank = GlyphBank()
    sans, med, semi, mono = faces["sans"], faces["med"], faces["semi"], faces["mono"]
    ink, accent, surface, ground = t["ink"], t["accent"], t["bg_surface"], t["bg_app"]
    body: list[str] = []
    add = body.append

    M = MARGIN               # page margin
    CW = W - 2 * M           # content width
    HAIRLINE = 0.28          # ink at this opacity is the quiet border
    QUIET = 0.66             # ink at this opacity is secondary copy

    def label(face, s, x, y, size, fill=None, op=None, anchor="start", track=0.0):
        add(text(bank, face, s, x, y, size, fill or ink, opacity=op,
                 anchor=anchor, tracking=track))

    def eyebrow(s, x, y):
        # Mono, letterspaced: the website's section eyebrow, transposed.
        label(mono, s, x, y, 12.5, accent, track=90)

    # ---- Callers, outside the boundary -----------------------------------
    # The four names are the README's own list. Round 1 rejected a per-box
    # subcaption under each: three of the four were unsourced, and the fourth
    # named vendors the architecture section does not. The vendors are in the
    # README intro, so they stay as a faithful excerpt under the row, where the
    # citation is obvious.
    y = 56.0
    eyebrow("CALLERS", M, y)
    label(sans, "They all see the same board", W - M, y, 13.5, ink, 0.55,
          anchor="end")
    y += 20
    callers = ["Browser", "CLI", "External harness", "Automation"]
    gap, ch = 16.0, 58.0
    cw = (CW - gap * (len(callers) - 1)) / len(callers)
    for i, title in enumerate(callers):
        x = M + i * (cw + gap)
        add(rect(x, y, cw, ch, fill=ground, stroke=ink,
                 stroke_opacity=HAIRLINE, dash="6 5"))
        label(med, title, x + cw / 2, y + 35, 16.0, anchor="middle")
    y += ch + 24
    label(sans, "Claude Code, Codex, Gemini CLI, an automation workflow, or a "
                "human-operated client can all see the same authorised state.",
          W / 2, y, 14.0, ink, 0.6, anchor="middle")

    # ---- Ingress ---------------------------------------------------------
    add(arrow_down(W / 2, y + 10, y + 34, accent))
    y += 36
    add(rect(M, y, CW, 62, fill=ground, stroke=ink, stroke_opacity=HAIRLINE,
             dash="6 5"))
    label(med, "Deployment-owned ingress", M + 20, y + 27, 16.0)
    label(sans, "optional · TLS, DNS, SSO proxies, monitoring, secrets, "
                "artifact storage and plugin runtime mounts remain deployment "
                "concerns", M + 20, y + 47, 13.5, ink, 0.6)
    label(mono, "outside the boundary", W - M - 20, y + 38, 12.0, ink, 0.45,
          anchor="end")
    y += 62

    # ---- The core --------------------------------------------------------
    add(arrow_down(W / 2, y + 6, y + 32, accent))
    y += 34
    core_x, core_w, core_h = M, CW * 0.665, 360.0
    add(rect(core_x, y, core_w, core_h, fill=surface, fill_opacity=0.35,
             stroke=accent, rx=14))
    eyebrow("RELAYHALL CORE", core_x + 20, y + 29)
    label(sans, "one Compose stack · database, backend and frontend host ports "
                "bound to 127.0.0.1", core_x + 20, y + 49, 13.5, ink, 0.6)

    inner_x, inner_w = core_x + 20, core_w - 40
    services = [
        ("Frontend", "React, TypeScript, Vite, nginx",
         ["The browser uses same-origin /api and /ws routes through the",
          "frontend container; no deployment hostname is baked into the image."]),
        ("Backend", "Express, TypeScript",
         ["JWT and principal credentials, REST, OpenAPI, authenticated",
          "WebSocket task updates, and the plugin proxy."]),
        ("PostgreSQL 16", "",
         ["The authoritative board, identities, credentials, reports,",
          "configuration records and audit history."]),
    ]
    sy, sh = y + 68, 88.0
    for i, (title, kicker, lines) in enumerate(services):
        by = sy + i * (sh + 14)
        add(rect(inner_x, by, inner_w, sh, fill=surface, stroke=ink,
                 stroke_opacity=HAIRLINE))
        label(semi, title, inner_x + 18, by + 29, 17.0)
        if kicker:
            label(mono, kicker, inner_x + 18 + semi.width(title, 17.0) + 12,
                  by + 29, 12.5, accent)
        for j, line in enumerate(lines):
            label(sans, line, inner_x + 18, by + 51 + j * 18, 13.5, ink, QUIET)
        if i < len(services) - 1:
            add(arrow_down(inner_x + inner_w / 2, by + sh + 1, by + sh + 13,
                           accent, opacity=0.75, head=7))
    core_right, core_bottom = core_x + core_w, y + core_h

    # ---- Beside the core -------------------------------------------------
    rx = core_right + 26
    rw = W - M - rx
    eyebrow("BESIDE THE CORE", rx, y + 29)
    asides = [
        ("Optional plugins", "through the plugin proxy",
         "Separate containers with explicit manifests and their own data "
         "mounts. Core does not inherit a plugin's private runtime access."),
        ("Reporter outposts", "push only",
         "Reporter outposts run next to a harness and push bounded telemetry "
         "into the reporting seam. Until a reporter is connected, Sessions and "
         "Stats show a documented empty state."),
    ]
    ay = y + 68
    ah = (core_h - 68 - 16) / 2
    for i, (title, kicker, blurb) in enumerate(asides):
        by = ay + i * (ah + 16)
        add(rect(rx, by, rw, ah, fill=surface, stroke=ink,
                 stroke_opacity=HAIRLINE))
        label(semi, title, rx + 18, by + 30, 16.5)
        # The connector's name rides with its box: the gutter is 26px wide and
        # a label centred in it lands on top of the copy on both sides.
        label(mono, kicker, rx + 18 + semi.width(title, 16.5) + 12, by + 30,
              12.5, accent)
        for j, line in enumerate(wrap(sans, blurb, 13.5, rw - 36)):
            label(sans, line, rx + 18, by + 54 + j * 19, 13.5, ink, QUIET)

    # Each connector meets its own box on the centre line. Aiming the outbound
    # one at the backend row instead put its head exactly on the seam between
    # the two boxes, where it could be read as arriving at either.
    add(arrow_h(core_right, rx, ay + ah / 2, accent))
    add(arrow_h(rx, core_right, ay + ah + 16 + ah / 2, accent, opacity=0.55))

    # ---- The boundary band -----------------------------------------------
    # Measured, not eyeballed: the first cut set these three sentences as three
    # fixed lines and the middle one ran off the right edge of the canvas.
    lead = "Pull-only."
    prohibition = ("RelayHall does not launch, steer, kill, or inspect agent "
                   "runtimes, and never mounts harness sessions, transcripts, "
                   "config, memory, or workspace directories.")
    positive = ("It stores and serves work, compiles complete task Briefs, and "
                "records lifecycle, attribution, dependencies, review history "
                "and reports. An external orchestrator pulls authorised state, "
                "runs a harness, and writes results back. Core mounts only its "
                "own configuration and data, and does not inherit a plugin's "
                "private runtime access.")
    lead_w = semi.width(lead, 15.5) + 9
    prohibition_lines = wrap(sans, prohibition, 14.5, CW - 44 - lead_w)
    positive_lines = wrap(sans, positive, 14.0, CW - 44)
    y = core_bottom + 30
    band_h = 30 + 22 * (len(prohibition_lines) + len(positive_lines)) + 8
    add(rect(M, y, CW, band_h, fill=accent, fill_opacity=0.10, stroke=accent,
             stroke_opacity=0.55, rx=12))
    label(semi, lead, M + 22, y + 29, 15.5, accent)
    for j, line in enumerate(prohibition_lines):
        label(sans, line, M + 22 + (lead_w if j == 0 else 0), y + 29 + j * 22,
              14.5, ink, 0.86)
    top = y + 29 + len(prohibition_lines) * 22
    for j, line in enumerate(positive_lines):
        label(sans, line, M + 22, top + j * 22, 14.0, ink, 0.6)
    height = round(y + band_h + M)
    body.insert(0, f'  <rect width="{W}" height="{height}" fill="{ground}"/>')

    head = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {height}" '
        f'width="{W}" height="{height}" role="img" '
        f'aria-labelledby="rh-arch-title rh-arch-desc">\n'
        '  <title id="rh-arch-title">RelayHall architecture</title>\n'
        '  <desc id="rh-arch-desc">Callers — a browser, the CLI, an external '
        'harness or automation — reach RelayHall through an optional '
        'deployment-owned ingress, which with TLS, DNS, SSO proxies, '
        'monitoring, secrets, artifact storage and plugin runtime mounts '
        'remains a deployment concern. The RelayHall core is one Compose stack '
        'of three services whose host ports bind to 127.0.0.1: a React '
        'frontend the browser reaches over same-origin /api and /ws routes, an '
        'Express backend holding JWT and principal credentials, REST, OpenAPI, '
        'authenticated WebSocket task updates and the plugin proxy, and '
        'PostgreSQL 16 holding the authoritative board, identities, '
        'credentials, reports, configuration records and audit history. '
        'Optional plugins are separate containers with their own manifests and '
        'data mounts, reached through the plugin proxy; reporter outposts run '
        'next to a harness and push bounded telemetry into the reporting seam; '
        'until a reporter is connected, Sessions and Stats show a documented '
        'empty state. '
        'The core is pull-only: it does not launch, steer, kill or inspect '
        'agent runtimes and never mounts harness sessions, transcripts, '
        'config, memory or workspace directories; it mounts only its own '
        'configuration and data and does not inherit a plugin private runtime '
        'access. It stores and serves work, compiles complete task Briefs, and '
        'records lifecycle, attribution, dependencies, review history and '
        'reports. An external orchestrator pulls authorised state, runs a '
        f'harness, and writes results back. Theme {theme_name}.</desc>\n'
    )
    return head + bank.block() + "\n" + "\n".join(body) + "\n</svg>\n", height


def main() -> int:
    here = pathlib.Path(__file__).resolve().parent
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", type=pathlib.Path, default=here)
    ap.add_argument("--fonts", type=pathlib.Path,
                    default=here.parents[1] / "public" / "fonts")
    args = ap.parse_args()

    faces = {}
    for key, name in FONT_FILES.items():
        path = args.fonts / name
        if not path.exists():
            raise SystemExit(f"font not found: {path}")
        faces[key] = Face(key, path)

    args.out_dir.mkdir(parents=True, exist_ok=True)
    for theme, suffix in (("relay-dark", ""), ("relay-light", "-light")):
        svg, height = build(theme, faces)
        target = args.out_dir / f"relayhall-architecture{suffix}.svg"
        target.write_text(svg, encoding="utf-8", newline="\n")
        print(f"{target.name}: {len(svg):,} bytes, {W}x{height}, Theme {theme}")
        try:
            import cairosvg
        except ImportError:
            print("  (cairosvg absent — PNG preview skipped)")
            continue
        png = args.out_dir / f"relayhall-architecture{suffix}.png"
        cairosvg.svg2png(bytestring=svg.encode("utf-8"), write_to=str(png),
                         output_width=W * 2, output_height=height * 2)
        print(f"  {png.name}: {png.stat().st_size:,} bytes at 2x")
    return 0


if __name__ == "__main__":
    sys.exit(main())
