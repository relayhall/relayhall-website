# Brand package manifest — asset, destination, provenance

Each row is an asset in this package, the exact place a human puts it on publication day, and
where the bytes came from. Digests are
`sha256`, abbreviated to the first and last eight characters, and cover only the assets present
in this reconciled checkout. Before reconciliation, one combined architecture row delegated its
digest to the sibling branch that owned those files; both files are now present and checked
individually. Verify them with `python3 brand/tools/check-manifest-hashes.py`, which
re-derives every digest here from the file it names and exits non-zero on any mismatch — do
that at the sitting rather than trusting this table.

## Assets

| Asset | Destination on publication day | sha256 |
|---|---|---|
| `public/brand/org-avatar-512.png` | organisation profile picture, `github.com/organizations/relayhall/settings/profile` | `7e62a4ae…0bdfe221` |
| `brand/org-profile/README.md` | `relayhall/.github` → `profile/README.md` (public repository, does not exist yet) | `26e9b857…84a50383` |
| `brand/social-card/social-card.png` | repository social preview, `relayhall/relayhall` → Settings → Social preview | `7cab6559…eda050d4` |
| `brand/architecture/relayhall-architecture.svg` | product repository `docs/brand/architecture.svg`, with its `SVG_ASSETS`, `SVG_VIEW_BOXES` and allowlist lines in the same commit — all four written out in `brand/architecture/README.md` | `6f3c9594…693ec1c5` |
| `brand/architecture/relayhall-architecture-light.svg` | product repository `docs/brand/architecture-light.svg`, same commit and the same four declarations | `4e512d2f…dd5e55bc` |

`brand/org-profile/org-settings.md` is not uploaded anywhere: it is the list of field values
a human types into the two settings forms.

## Provenance

- **`social-card-base.svg`** is a byte-identical copy of `docs/brand/social-card.svg` from
  the product repository `relayhall/relayhall` at `e880af8`
  (`sha256 d99264ed5f12a41464a21e80e377bf8012c13fe8b83668370c0b81b72106e8d5`). That file is
  generated there by `scripts/make-brand-assets.py` and marked "do not hand-edit"; it is
  copied rather than edited, and `brand/tools/make-social-card.py` refuses to run if this
  local copy's hash differs from the pinned digest — a guard over this checkout only, which
  cannot by itself tell a local edit from an upstream regeneration. Its own `<desc>` reserves the copy band "x 96..1184, y 392..544" and says
  the band is "empty by design — RH-PUB.B1 fills it when the public package is assembled".
  Filling it is what this package did; nothing above `y=392` was touched.
- **`org-avatar-512.png`** in `public/brand/` is byte-identical to the product repository's
  `docs/brand/org-avatar-512.png` at `e880af8` (both `7e62a4ae…`), which is allowlisted for
  publication at line 587 of `.relayhall-public-allowlist`. It is referenced here rather than
  copied, so this package cannot add a second, divergent copy inside this repository. That
  does not bind the product repository's own copy: re-check both hashes at publication time.
- **The architecture diagram** is in this tree, under `brand/architecture/`, since the merge
  `e2e094c`. Its generator, its sources and the gate declarations it needs in the product
  repository are documented beside it in `brand/architecture/README.md`; it was built in
  parallel on `brand/pub-b1-architecture-diagram` and approved at `2d48fdb` (verdict
  `4342de96`). This manifest indexes it so the directory has one destination table, not two,
  and does not duplicate that documentation.

## Known follow-ups, for the owner and the lanes that own them

1. **The filled card is not yet the product repository's card.** `docs/brand/social-card.svg`
   there still has the empty band, and it is generated, not hand-edited — so folding this fill
   in means teaching `scripts/make-brand-assets.py` the copy band. That is a product-repository
   change and belongs to whoever holds that repository, not to this package.
2. **The site's own `og:image` is still the empty-band card.** `src/layouts/Base.astro` points
   at `/brand/social-card.png`, which is byte-identical to the base. Swapping it for the filled
   card would change a live public page, so it is deliberately not done here; it is a website
   change for the website lane, at whatever moment the owner wants the public preview to change.
3. **Two sessions built this one card, and the halves are now one tree.** Run packet
   `ef6f6bb5` was launched twice: `brand/pub-b1-org-package` (this package, approved at
   `aae7064`, verdict `829ae26c`) and `brand/pub-b1-architecture-diagram` (approved at
   `2d48fdb`, verdict `4342de96`) were written in parallel against the same task `7812ee05`.
   They did not conflict — the file sets are disjoint once this package withdrew its own draft
   of the diagram in favour of the other, which is the better-founded asset for a README
   `<img>` — and merge `e2e094c` reconciled them. Nothing is outstanding here; the duplicate
   dispatch itself remains a matter for the owner.
