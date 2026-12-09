# Architecture diagram — brand asset for RH-PUB.B1

The architecture diagram RH-DESIGN.6 §9 asks for: *"architecture diagram redrawn
in brand (SVG, committed)"*. Prepared here, in the website repository, because
the product repository has one writer at a time and this asset is needed before
the README wave reaches it. **Committing it publishes nothing.**

| file | what it is |
|---|---|
| `make-architecture-diagram.py` | the generator — the source of truth |
| `relayhall-architecture.svg` | Theme `relay-dark`, 1280×848, 86 KB |
| `relayhall-architecture-light.svg` | Theme `relay-light`, same geometry |
| `relayhall-architecture.png`, `…-light.png` | 2× previews, so a reviewer can look without a renderer |

Regenerate (from this directory):

```bash
python3 make-architecture-diagram.py
```

It needs `fontTools` + `brotli` (to read the repository's own IBM Plex `.woff2`
files) and `cairosvg` for the PNG previews. All three must be installed locally
to regenerate the SVG and PNG previews.

## Where the words come from

Every factual caption is derived from a passage in `relayhall/relayhall` at
**`e880af8`**; the accessible description synthesises those same passages.
`SOURCE` in the generator pins the repository, the SHA and the sections —
`README.md` (intro, *Why RelayHall*, *Product boundary and non-goals*,
*Architecture*, *Verify*) and `docs/PROJECT-OVERVIEW.md` (*Product boundary*,
*Runtime components*). **Fidelity to those passages is a human review
obligation whenever the wording or the source pin changes.** Nothing in the
generator checks it.

The table below is that record. **It is documentation, not a control** — no code
validates it, and a wrong entry in it would be caught by a reader, not by a run.

| caption | kind | where it comes from |
|---|---|---|
| They all see the same board | excerpt | `README.md`, *Why RelayHall* — the second sentence of "Harnesses do not talk to each other. They all see the same board.", without its full stop |
| Claude Code, Codex, Gemini CLI, an automation workflow, or a human-operated client can all see the same authorised state. | excerpt | `README.md`, intro — "without being forced into one runtime" is dropped to fit the line, which narrows the claim without changing what remains |
| The browser uses same-origin /api and /ws routes through the frontend container; no deployment hostname is baked into the image. | verbatim | `README.md`, *Verify*, closing paragraph |
| JWT and principal credentials, REST, OpenAPI, authenticated WebSocket task updates, and the plugin proxy. | excerpt | `docs/PROJECT-OVERVIEW.md`, *Runtime components*, Backend — the stack words "Express, TypeScript" move to the kicker beside the title |
| The authoritative board, identities, credentials, reports, configuration records and audit history. | condensation | `docs/PROJECT-OVERVIEW.md`, *Runtime components*, Database — the source reads "PostgreSQL stores the authoritative board, …"; the subject moves to the box title and the serial comma goes |
| one Compose stack · database, backend and frontend host ports bound to 127.0.0.1 | condensation | `README.md`, *Architecture* — of "The default Compose stack binds database, backend, and frontend host ports to 127.0.0.1" |
| Reporter outposts run next to a harness and push bounded telemetry into the reporting seam. | condensation | `docs/PROJECT-OVERVIEW.md` ("run next to a harness and push telemetry into the reporting seam") combined with `README.md` ("push bounded telemetry"); neither source carries "bounded" in the outpost sentence |
| An external orchestrator pulls authorised state, runs a harness, and writes results back. | verbatim | `README.md`, *Product boundary and non-goals*, point 1 |

### Why this is a table and not a mechanism

Four review rounds went into this asset. Rounds 2–4 each found a provenance
defect; round 2 also found missing positive pull-only responsibilities in both
accessible descriptions and stale structural counts, while round 4 also found
tracked bytecode:

- Round 1 (`5516122a`) — the file claimed every caption came from the README
  *Architecture* section and `docs/PROJECT-OVERVIEW.md`, while several came from
  other README sections and some had no support at all. The unsupported lines
  were deleted or replaced with source-supported wording; the citation was
  widened to the sections the words come from.
- Round 2 (`55d2c1f4`) — it still called excerpts and condensations
  "quotation", and the positive half of the pull-only rule had reached the
  drawing but not the accessible description. Both repaired.
- Round 3 (`85ae4cac`) — four of the eight provenance entries named no kind at
  all and one called a rewritten caption verbatim.
- Round 4 (`6e5a6d27`) — the round-3 repair moved the labels into
  `(kind, where)` pairs validated at import and called the defect
  "unrepresentable". The reviewer changed one entry from the honest
  `condensation` to the false but permitted `verbatim`, and the guard passed it:
  a membership check on three spellings can never decide whether the chosen
  spelling is true. It recommended withdrawing the apparatus, and that
  recommendation is taken here.

The guard, `KINDS` and the in-code mapping are gone. What remains is a pinned
`SOURCE`, this table as documentation, and a plain statement of whose job
fidelity is — which is all this file was ever able to honestly offer.

The README's ASCII block is a single vertical chain, which reads as though
plugins hang below PostgreSQL. The drawing keeps the chain and puts plugins and
reporter outposts *beside* the core, as the quoted `docs/PROJECT-OVERVIEW.md`
text describes.

Website-only analogy vocabulary is deliberately absent from this asset: sitting
`9838cde4` R3 keeps it out of product surfaces, and this asset is destined for
the product repository.

## Landing it in the product repository (RH-PUB.B1 [5], not done here)

Recommended destination: **`docs/brand/architecture.svg`** and
`docs/brand/architecture-light.svg`. That directory is a *closed set* in
`scripts/check-brand-assets.py` — an undeclared image anywhere beneath it fails
the gate — so the same commit must add both files to two tables in that script:

```python
SVG_ASSETS = {
    ...
    "docs/brand/architecture.svg": "relay-dark",
    "docs/brand/architecture-light.svg": "relay-light",
}

SVG_VIEW_BOXES = {
    ...
    "docs/brand/architecture.svg": "0 0 1280 848",
    "docs/brand/architecture-light.svg": "0 0 1280 848",
}
```

and `.relayhall-public-allowlist` must gain exactly these two lines, in the same
commit as the files (allowlist same-commit rule,
`scripts/check-public-allowlist.py`):

```text
docs/brand/architecture.svg
docs/brand/architecture-light.svg
```

The declared viewBox must match the files. **It is `0 0 1280 848`, and the
height is derived from the laid-out content** — if a caption is re-worded and the
band wraps to another line, the height changes and these two declarations change
with it. Check the actual `viewBox` attribute before landing.

`docs/` outside `docs/brand/` would need no gate declaration at all — which is
exactly the argument against it. §9 says *in brand*, and only `docs/brand/` makes
the palette rule bind permanently.

The PNG previews are **not** for the product repository: rasters under a closed
directory need a `PNG_ASSETS` entry and are then measured pixel-by-pixel against
the palette, and nothing in the README needs them.

Using it in the README, so it follows the reader's GitHub theme:

```markdown
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/brand/architecture.svg">
  <img alt="RelayHall architecture: callers reach the core through an optional
  deployment-owned ingress; the core is frontend, backend and PostgreSQL in one
  Compose stack; plugins and reporter outposts sit beside it."
  src="docs/brand/architecture-light.svg">
</picture>
```

## What has been verified here, and what has not

Verified, by inspecting the committed bytes:

- **Palette.** The dark file's complete set of colour literals is
  `#0f1216 #14b8a6 #161a20 #f2f4f7`; the light file's is
  `#0f1216 #0f766e #e9edf2 #f7f9fb`. Each is a subset of that Theme's five brand
  tokens in `frontend/src/styles/variables.css` at `e880af8`. Quieter tones are
  those same colours at an opacity, which introduces no further literal.
- **Geometry.** `viewBox="0 0 1280 848"` in both files, matching the declaration
  above.
- **No live `<text>`.** Zero `<text>` elements in either file; every label is a
  `<use>` of a glyph outline defined in the same document, so no renderer can
  substitute a font. Measured on **these** bytes: each file has 139 `<path id=…>`
  definitions and 1,515 `<use>` references, with no unresolved reference and no
  duplicate id. (Round 2 caught an earlier version of this list quoting round
  1's counts, which belonged to a different commit — structural counts are
  candidate-specific and must be re-measured with every regeneration.)
- **Both PNG previews are present and decode as 2× RGB images** of the SVG
  dimensions.

Not verified — stated rather than implied:

- **That `scripts/check-brand-assets.py` passes with these files in place.** That
  gate lives in the product repository and cannot see files that are not in its
  tree; it needs the two declarations above first. Run it there, on the commit
  that lands them.
- **Rendered visual quality**: clipping, legibility, and whether the previews
  correspond byte-for-byte to the current SVGs. The author rendered and looked at
  both (that is how a clipped line and two overlaps were found and fixed), but
  the files cannot prove it and both review rounds were text-only.
- **Fidelity of every caption to the pinned source.** Rounds 1 and 2 checked the
  captions against passages supplied in their briefs and rejected the ones that
  overreached; the wording as it now stands has not been through a further pass.
- **Completeness of the accessible description** — it now carries the boundary
  sentences round 1 found missing and the positive pull-only half round 2 found
  missing, but no reader has been through it against the drawing.
- **Byte-for-byte regeneration** of the committed SVGs and previews on another
  machine.
