#!/usr/bin/env python3
"""Verify built dist/docs/* pages satisfy every in-app HelpTip docPath target and site HTML checks."""
from html.parser import HTMLParser
from pathlib import Path
import os, sys

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else "dist").resolve()
GENERIC_VARIANT = os.environ.get("PUBLIC_SITE_VARIANT", "generic").strip().lower() == "generic"

# Canonical HelpTip / HelpLabel docPath targets from relayhall/relayhall frontend/src/
EXPECTED_TARGETS = [
    "/docs/approvals",
    "/docs/approvals#collect-window",
    "/docs/approvals#step-up",
    "/docs/approvals#lifetime",
    "/docs/tasks#agent-sessions-spend",
    "/docs/knowledge-search#graph",
    "/docs/services#knowledge-sources",
    "/docs/services#registering-a-knowledge-source-from-an-installer-bundle",
    "/docs/services#enforcement-switches",
    "/docs/services#gateway-borders",
    "/docs/gateway-border",
    "/docs/connectors#selectability",
    "/docs/connectors#automation",
    "/docs/connectors#object-access",
    "/docs/connectors#transport-pin",
    "/docs/connectors#cli-handoff",
    "/docs/connectors#invoker-disclosure",
]


class DocPage(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.ids: set[str] = set()
        self.h1 = 0
        self.lang: str | None = None
        self.canonical: str | None = None
        self.noindex = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = dict(attrs)
        if a.get("id"):
            self.ids.add(a["id"] or "")
        if tag == "html":
            self.lang = a.get("lang")
        if tag == "h1":
            self.h1 += 1
        if tag == "link" and a.get("rel") == "canonical":
            self.canonical = a.get("href")
        if tag == "meta" and a.get("name") == "robots" and "noindex" in (a.get("content") or ""):
            self.noindex = True


errors: list[str] = []
cache: dict[Path, DocPage] = {}

for target in EXPECTED_TARGETS:
    path_part, _, frag = target.partition("#")
    html_path = (ROOT / path_part.lstrip("/") / "index.html").resolve()
    if not html_path.is_file():
        errors.append(f"Missing built page for {target}: {html_path}")
        continue
    if html_path not in cache:
        p = DocPage()
        p.feed(html_path.read_text(encoding="utf-8"))
        cache[html_path] = p
        if p.h1 != 1:
            errors.append(f"{html_path}: expected h1=1, got {p.h1}")
        if p.lang != "en":
            errors.append(f"{html_path}: expected lang=en, got {p.lang}")
        if GENERIC_VARIANT:
            if not p.canonical or not p.canonical.startswith("https://relayhall.com/docs/"):
                errors.append(f"{html_path}: unexpected canonical {p.canonical!r}")
            if p.noindex:
                errors.append(f"{html_path}: unexpected robots noindex")
        else:
            if not p.canonical or not p.canonical.startswith("https://"):
                errors.append(f"{html_path}: unexpected canonical {p.canonical!r}")
    if frag and frag not in cache[html_path].ids:
        errors.append(f"Missing anchor #{frag} in {html_path} for {target}")

docs_index = ROOT / "docs" / "index.html"
if not docs_index.is_file():
    errors.append(f"Missing {docs_index}")
else:
    di = DocPage()
    di.feed(docs_index.read_text(encoding="utf-8"))
    if GENERIC_VARIANT and di.noindex:
        errors.append("dist/docs/index.html still carries noindex")

if errors:
    print("\n".join(errors), file=sys.stderr)
    raise SystemExit(1)

print(f"PASS: {len(EXPECTED_TARGETS)} HelpTip doc targets & {len(cache)} docs pages verified in {ROOT}")
