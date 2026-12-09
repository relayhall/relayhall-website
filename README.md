# relayhall.com

The RelayHall product website: a static Astro 5 site on the product's own "slate ledger" design system, self-hosted IBM Plex fonts, optional self-hosted cookieless analytics, and zero third-party runtime requests.

- **Stack:** Astro 5 (`output: "static"`), one markdown content collection for news, markdown HelpTip product reference docs (`src/content/docs/`), `@astrojs/rss`, `@astrojs/sitemap`, and `sharp`.
- **Brand:** Tokens in `src/styles/tokens.css` mirror the product's `variables.css` (`relay-dark`). Fonts (`IBMPlexSans-*`, `IBMPlexMono-*`) and brand SVGs live locally under `public/`.

## Develop

```bash
npm ci
npm run dev        # http://localhost:4321
npm run build      # -> dist/ (defaults to PUBLIC_SITE_VARIANT=generic)
npm run preview
```

## Build Variants (`generic` vs `sky`)

`src/config/siteVariant.ts` supports two build-time variants without duplicating pages or leaking tenant configuration into tracked source:

- **`PUBLIC_SITE_VARIANT=generic` (default):** Public `relayhall.com` configuration (`index, follow`, generic OIDC/SCIM recipes, zero tenant-specific strings).
- **`PUBLIC_SITE_VARIANT=sky`:** Reads an untracked, gitignored `site.variant.local.json` overlay (see `site.variant.example.json` for schema) for tenant branding, custom OIDC notes, and `noindex` preview headers.

## Static & Link Checks

```bash
python3 scripts/check_docs_helptip.py dist
python3 scripts/check_site.py dist
```

## Static Deployment

Build `dist/` and upload via your configured static host (`DEPLOY_SSH` + `DEPLOY_DOCROOT` via `rsync` or any CDN/object store). Video `.mp4` streams under `public/video/` are excluded from static site deploys and served separately.

## License

MIT — see `LICENSE`.
