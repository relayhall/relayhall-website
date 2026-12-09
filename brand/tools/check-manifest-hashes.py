#!/usr/bin/env python3
"""Check every digest in brand/MANIFEST.md against the file it names.

The manifest tells a reader at the publication sitting to trust its hashes. Round 2 of the
cross-family review found one of them stale — the org-profile README had been rewritten in the
round-1 repair and its hand-typed digest had not moved with it. A hand-copied hash in a
document goes stale exactly when the document matters most, so this makes the manifest's own
claim executable instead of asking a human to re-derive it.

    python3 brand/tools/check-manifest-hashes.py

Exit 0 if every digest matches, 1 otherwise, printing the correct value for each mismatch.

A row delegates its digest only by carrying the exact DELEGATED_MARKER; anything else that is
not a well-formed digest is a FAILURE, not a delegation. The first version of this script got
that wrong — an abbreviation with a nine-character tail did not match the digest shape, fell
through to the prose branch, and was reported as delegated, so the one stale hash it existed
to catch passed clean. A checker that cannot tell a typo from an intention is not a check.
"""
from __future__ import annotations

import hashlib
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "brand" / "MANIFEST.md"

ROW = re.compile(r"^\|\s*`([^`]+)`\s*\|.*\|\s*(.*?)\s*\|\s*$")
DIGEST = re.compile(r"^`([0-9a-f]{8})…([0-9a-f]{8})`$")
DELEGATED_MARKER = "see that branch"


def main() -> int:
    checked = delegated = 0
    failures: list[str] = []

    for lineno, line in enumerate(MANIFEST.read_text(encoding="utf-8").splitlines(), 1):
        m = ROW.match(line)
        if not m:
            continue
        name, cell = m.groups()

        if cell == DELEGATED_MARKER:
            delegated += 1
            print(f"  delegated  {name}  ({DELEGATED_MARKER})")
            continue

        d = DIGEST.match(cell)
        if not d:
            failures.append(
                f"{MANIFEST.name}:{lineno}: {name}"
                f"\n      digest cell is neither a well-formed `xxxxxxxx…yyyyyyyy` digest"
                f"\n      nor the delegation marker {DELEGATED_MARKER!r}: {cell!r}")
            continue

        head, tail = d.groups()
        target = ROOT / name
        if not target.is_file():
            failures.append(f"{MANIFEST.name}:{lineno}: {name} does not exist")
            continue

        actual = hashlib.sha256(target.read_bytes()).hexdigest()
        checked += 1
        if actual.startswith(head) and actual.endswith(tail):
            print(f"  ok         {name}  {head}…{tail}")
        else:
            failures.append(
                f"{MANIFEST.name}:{lineno}: {name}"
                f"\n      manifest says {head}…{tail}"
                f"\n      file hashes   {actual[:8]}…{actual[-8:]}   (full: {actual})")

    print(f"\n{checked} digest(s) checked, {delegated} delegated, {len(failures)} failing")
    for f in failures:
        print("  FAIL  " + f)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
