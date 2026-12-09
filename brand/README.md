# `brand/` — the public brand package, prepared privately

This directory is **RH-PUB.B1** (task `7812ee05`, spec RH-DESIGN.6 `9f01ba4b` §9): the
assets and copy that go on the public face of RelayHall, assembled and reviewed here so that
publication day is a checklist rather than a design session.

**This site's build and deploy do not publish anything in this directory.** Astro copies only
`public/` into `dist/`, and `deploy/deploy.sh` rsyncs only `dist/`; a full build was run and
`dist/` contained none of these files. That is the claim that was checked — copies of these
bytes outside this repository's build and deploy paths were not. `brand/` is source in the
private Gitea repository, and each asset reaches its public destination only through the
manual upload or repository merge named for it in [`MANIFEST.md`](MANIFEST.md), at the
`c2885bbd` publication sitting.

## What is here

| Path | What it is |
|---|---|
| `org-profile/README.md` | source for the GitHub organisation profile README (`relayhall/.github` → `profile/README.md`) |
| `org-profile/org-settings.md` | the organisation-profile fields and the repository payload values this package covers, each with its provenance or an owner-decision marker |
| `social-card/social-card-base.svg` | the card template as the product repository generates it, byte-identical, copy band empty |
| `social-card/social-card.svg` | that card with the copy band filled — the deliverable |
| `social-card/social-card.png` | the same, rasterised at 1280×640 for upload |
| `architecture/` | the runtime architecture redrawn in brand, in both built-in Themes, with its own generator — see [`architecture/README.md`](architecture/README.md) |
| `tools/make-social-card.py` | regenerates the two social-card outputs from the base |

## Regenerating

```bash
python3 brand/tools/make-social-card.py
```

When it is run, the generator refuses a local base whose hash is not the pinned value, and
reads the ink from `src/styles/tokens.css` and the letterforms from the woff2 files in
`public/fonts/` as they stand at that moment. There is no watcher and no freshness check:
a palette change, a type change or a regenerated upstream base leaves the committed outputs
stale until someone re-imports the base and runs this again. It needs
`fontTools` (with `brotli`) for the outlines and `cairosvg` for the PNG — two of the three the
product repository's own `scripts/make-brand-assets.py` declares (it also needs Pillow, for the
ICO this package does not produce).

The architecture diagram is the same card's subtask [1]. It was produced in parallel on
`brand/pub-b1-architecture-diagram` — run packet `ef6f6bb5` was launched twice — with its own
generator, its own `architecture/README.md` and its own review, approved at `2d48fdb` (verdict
`4342de96`), and merged into this tree by `e2e094c`. Regenerate it with
`python3 brand/architecture/make-architecture-diagram.py`; that generator has its own
dependencies, described beside it. This package's manifest indexes the diagram; it does not
duplicate its documentation.
