#!/usr/bin/env bash
# Export allowlisted relayhall-website snapshot into a clean squashed orphan commit with residue & gitleaks 8.28.0 checks.
set -euo pipefail
umask 077

SCRIPT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
ROOT=$(git -C "$SCRIPT_DIR" rev-parse --show-toplevel)
ALLOWLIST_REL='.relayhall-website-public-allowlist'
GITLEAKS_IMAGE='ghcr.io/gitleaks/gitleaks@sha256:cdbb7c955abce02001a9f6c9f602fb195b7fadc1e812065883f695d1eeaba854'
CANONICAL_TARGET='https://github.com/relayhall/relayhall-website.git'
BOT_NAME='RelayHall Release Bot'
BOT_EMAIL='release-bot@users.noreply.github.com'

DRY_RUN_ONLY=${DRY_RUN_ONLY:-1}
SOURCE_REF=${SOURCE_REF:-HEAD}
TARGET=${TARGET:-$CANONICAL_TARGET}
BRANCH=${BRANCH:-main}
RECEIPT=${RELAYHALL_WEBSITE_EXPORT_RECEIPT:-/tmp/relayhall-website-export-receipt.json}
RESIDUE_SCRIPT=${RESIDUE_CHECK_SCRIPT:-}
REQUIRE_DEPLOYMENT_PATTERNS=${REQUIRE_DEPLOYMENT_PATTERNS:-0}
MODE='dry-run'

usage() {
  cat <<'EOF'
Usage: scripts/export-public.sh [options]

Default mode (DRY_RUN_ONLY=1): exports .relayhall-website-public-allowlist from --source
into a squashed single-commit orphan repository, verifies brand/MANIFEST hashes, runs
check-public-residue.py and pinned gitleaks 8.28.0 (detect + git), and writes a mode-0600
JSON receipt. Nothing is pushed unless BOTH --push AND DRY_RUN_ONLY=0 are set.

Options:
  --source REF                     Git ref to export (default: HEAD)
  --residue-script PATH            Path to check-public-residue.py
  --require-deployment-patterns    Enforce deployment-specific residue patterns
  --receipt PATH                   Output receipt JSON path (default: /tmp/relayhall-website-export-receipt.json)
  --push                           Owner-approved push to canonical GitHub (requires DRY_RUN_ONLY=0)
  -h, --help
EOF
}

while [ "$#" -gt 0 ]; do
  case "$1" in
    --source) SOURCE_REF=${2:?missing source}; shift 2 ;;
    --residue-script) RESIDUE_SCRIPT=${2:?missing residue script}; shift 2 ;;
    --require-deployment-patterns) REQUIRE_DEPLOYMENT_PATTERNS=1; shift ;;
    --receipt) RECEIPT=${2:?missing receipt}; shift 2 ;;
    --push) MODE='push'; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Unknown argument: $1" >&2; usage >&2; exit 2 ;;
  esac
done

resolve_residue_script() {
  local cand
  if [ -n "$RESIDUE_SCRIPT" ] && [ -f "$RESIDUE_SCRIPT" ]; then
    printf '%s\n' "$RESIDUE_SCRIPT"
    return 0
  fi
  for cand in \
    "$ROOT/../relayhall/scripts/check-public-residue.py" \
    "$ROOT/../lane-e1549-knowledge-overview/scripts/check-public-residue.py" \
    "$ROOT/../lane-e1544-descriptor-digestion/scripts/check-public-residue.py"
  do
    if [ -f "$cand" ]; then
      printf '%s\n' "$cand"
      return 0
    fi
  done
  return 1
}

run_gitleaks() {
  local subcmd=$1
  local scan_dir=$2
  if command -v gitleaks >/dev/null 2>&1 && [ "$(gitleaks version 2>/dev/null || true)" = '8.28.0' ]; then
    (cd "$scan_dir" && gitleaks "$subcmd" --no-banner --no-color --redact=100 --exit-code 1 --max-archive-depth 20 --max-decode-depth 20 .)
  elif command -v docker >/dev/null 2>&1; then
    local dcfg rc
    dcfg=$(mktemp -d)
    printf '{"auths":{}}\n' > "$dcfg/config.json"
    if DOCKER_CONFIG="$dcfg" docker run --rm --network none --workdir /scan -v "$scan_dir:/scan:ro" "$GITLEAKS_IMAGE" \
      "$subcmd" --no-banner --no-color --redact=100 --exit-code 1 --max-archive-depth 20 --max-decode-depth 20 .; then
      rc=0
    else
      rc=$?
    fi
    rm -rf "$dcfg"
    return "$rc"
  else
    echo "Pinned gitleaks 8.28.0 unavailable (install gitleaks 8.28.0 or Docker)" >&2
    return 2
  fi
}

WORK_ROOT=$(mktemp -d "${TMPDIR:-/tmp}/rh-website-export.XXXXXX")
cleanup() {
  rm -rf -- "$WORK_ROOT"
}
trap cleanup EXIT

ALLOWLIST_PATH="$ROOT/$ALLOWLIST_REL"
[ -f "$ALLOWLIST_PATH" ] || { echo "Missing allowlist: $ALLOWLIST_PATH" >&2; exit 2; }

SOURCE_SHA=$(git -C "$ROOT" rev-parse --verify "${SOURCE_REF}^{commit}")
RESIDUE_TOOL=$(resolve_residue_script) || {
  echo "Unable to locate check-public-residue.py; pass --residue-script PATH or RESIDUE_CHECK_SCRIPT" >&2
  exit 2
}

mapfile -t ALLOW_PATHS < <(grep -v '^[[:space:]]*#' "$ALLOWLIST_PATH" | sed '/^[[:space:]]*$/d')
[ "${#ALLOW_PATHS[@]}" -gt 0 ] || { echo "Allowlist is empty" >&2; exit 2; }

for rel in "${ALLOW_PATHS[@]}"; do
  case "$rel" in
    site.variant.local.json|deploy/*|.gitea/*|brand/org-profile/*)
      echo "Forbidden private path present in allowlist: $rel" >&2
      exit 2
      ;;
  esac
  git -C "$ROOT" cat-file -e "${SOURCE_SHA}:${rel}" 2>/dev/null || {
    echo "Allowlisted path missing from $SOURCE_SHA: $rel" >&2
    exit 2
  }
done

EXPORT_DIR="$WORK_ROOT/public-tree"
mkdir -p "$EXPORT_DIR"
git -C "$ROOT" archive "$SOURCE_SHA" -- "${ALLOW_PATHS[@]}" | tar -x -C "$EXPORT_DIR"

for forbidden in site.variant.local.json deploy .gitea brand/org-profile; do
  if [ -e "$EXPORT_DIR/$forbidden" ]; then
    echo "Forbidden private artifact leaked into export: $forbidden" >&2
    exit 2
  fi
done

(cd "$ROOT" && python3 brand/tools/check-manifest-hashes.py)
RESIDUE_ARGS=(--root "$EXPORT_DIR")
if [ "$MODE" = 'push' ] || [ "$REQUIRE_DEPLOYMENT_PATTERNS" = '1' ]; then
  RESIDUE_ARGS+=(--require-deployment-patterns)
fi
python3 "$RESIDUE_TOOL" "${RESIDUE_ARGS[@]}"

git -C "$EXPORT_DIR" init -q -b "$BRANCH"
git -C "$EXPORT_DIR" config user.name "$BOT_NAME"
git -C "$EXPORT_DIR" config user.email "$BOT_EMAIL"
git -C "$EXPORT_DIR" add -A
GIT_AUTHOR_DATE="2026-12-09T00:00:00Z" GIT_COMMITTER_DATE="2026-12-09T00:00:00Z" \
  git -C "$EXPORT_DIR" commit -q --no-gpg-sign -m "chore(release): publish relayhall-website snapshot"
PUBLIC_COMMIT=$(git -C "$EXPORT_DIR" rev-parse HEAD)

run_gitleaks detect "$EXPORT_DIR"
run_gitleaks git "$EXPORT_DIR"

PUSHED=false
if [ "$MODE" = 'push' ]; then
  if [ "$DRY_RUN_ONLY" != '0' ]; then
    echo "Refusing push while DRY_RUN_ONLY=$DRY_RUN_ONLY (explicit DRY_RUN_ONLY=0 required)" >&2
    exit 2
  fi
  if [ "$TARGET" != "$CANONICAL_TARGET" ]; then
    echo "Refusing push to non-canonical target: $TARGET" >&2
    exit 2
  fi
  git -C "$EXPORT_DIR" push --force "$TARGET" "$BRANCH:$BRANCH"
  PUSHED=true
fi

mkdir -p "$(dirname "$RECEIPT")"
python3 - "$RECEIPT" "$SOURCE_SHA" "$PUBLIC_COMMIT" "${#ALLOW_PATHS[@]}" "$MODE" "$PUSHED" <<'PY'
import json, os, sys
path, src_sha, pub_sha, count_s, mode, pushed_s = sys.argv[1:]
doc = {
    "source_commit": src_sha,
    "public_commit": pub_sha,
    "allowlisted_files": int(count_s),
    "mode": mode,
    "pushed": pushed_s == "true",
    "gitleaks": "clean",
    "residue": "clean",
}
fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
try:
    os.write(fd, (json.dumps(doc, indent=2) + "\n").encode("utf-8"))
finally:
    os.close(fd)
print(json.dumps(doc))
PY
