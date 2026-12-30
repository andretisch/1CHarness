#!/usr/bin/env bash
# Post-open file checks for bundled Noto Color Emoji under Wine + Windows 1cv8t.
# Non-fatal when Wine prefix or 1C page tree is missing (exit 0 + SKIP).
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
WINEPREFIX="${WINEPREFIX:-$ROOT/.wine-1c-v8}"
EXPECT_BUILD="${HARNESS_EXPECT_BUILD:-20251230-emoji-woff2-v1}"
EXPECT_BYTES="${HARNESS_EXPECT_FONT_BYTES:-1999420}"
# Allow ~1% slack for future font updates
MIN_BYTES=$((EXPECT_BYTES * 99 / 100))
MAX_BYTES=$((EXPECT_BYTES * 101 / 100))

skip() {
  echo "SKIP: $*"
  exit 0
}

if ! command -v wine >/dev/null 2>&1; then
  skip "wine not installed"
fi

if [[ ! -d "$WINEPREFIX" ]]; then
  skip "WINEPREFIX missing ($WINEPREFIX)"
fi

DRIVE="$WINEPREFIX/drive_c"
if [[ ! -d "$DRIVE" ]]; then
  skip "no drive_c in prefix"
fi

mapfile -t PAGE_DIRS < <(
  find "$DRIVE" -type f -name 'harness-chat.html' 2>/dev/null \
    | while IFS= read -r f; do dirname "$f"; done \
    | sort -u
)

if [[ ${#PAGE_DIRS[@]} -eq 0 ]]; then
  skip "no harness-chat.html under $WINEPREFIX (open EPF in ENTERPRISE first)"
fi

FAILED=0
for dir in "${PAGE_DIRS[@]}"; do
  echo "== $dir"
  font="$dir/web/fonts/noto-color-emoji.woff2"
  marker="$dir/web/.harness-page-build"
  html="$dir/harness-chat.html"

  if [[ ! -f "$font" ]]; then
    echo "FAIL: missing $font"
    FAILED=1
    continue
  fi
  size=$(stat -c '%s' "$font" 2>/dev/null || stat -f '%z' "$font")
  if [[ "$size" -lt "$MIN_BYTES" || "$size" -gt "$MAX_BYTES" ]]; then
    echo "FAIL: font size $size (expected ~$EXPECT_BYTES)"
    FAILED=1
  else
    echo "OK: font $size bytes"
  fi

  if [[ ! -f "$marker" ]]; then
    echo "FAIL: missing $marker"
    FAILED=1
  else
    build=$(tr -d '\r\n' <"$marker")
    if [[ "$build" != "$EXPECT_BUILD" ]]; then
      echo "FAIL: build id '$build' (expected $EXPECT_BUILD)"
      FAILED=1
    else
      echo "OK: .harness-page-build"
    fi
  fi

  if [[ ! -f "$html" ]]; then
    echo "FAIL: missing $html"
    FAILED=1
    continue
  fi
  if ! grep -q "harness-page-build:$EXPECT_BUILD" "$html"; then
    echo "FAIL: HTML missing harness-page-build comment"
    FAILED=1
  else
    echo "OK: HTML build comment"
  fi
  if ! grep -q 'url("web/fonts/noto-color-emoji.woff2")' "$html"; then
    echo "FAIL: HTML missing relative @font-face url"
    FAILED=1
  else
    echo "OK: relative @font-face url"
  fi
done

if [[ "$FAILED" -ne 0 ]]; then
  exit 1
fi
echo "PASS: wine emoji file checks (${#PAGE_DIRS[@]} page dir(s))"