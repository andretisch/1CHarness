#!/usr/bin/env bash
# Сборка epf/1CHarness.epf из src/CHarness1C.xml через 1C:Designer (предпочтительный pack
# для нескольких TextDocument-макетов). Нужен DISPLAY (например :1).
#
# Переменные:
#   HARNESS_BUILD_BASE — каталог файловой ИБ (по умолчанию bases/unf-karkas)
#   HARNESS_BUILD_USER — /N пользователь; пусто = без /N (пустая ИБ)
#   V8_BIN — путь к 1cv8t
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
V8="${V8_BIN:-/opt/1cv8t/x86_64/8.3.27.2342/1cv8t}"
BASE="${HARNESS_BUILD_BASE:-$ROOT/bases/unf-karkas}"
USER_OPT="${HARNESS_BUILD_USER-Администратор}"
OUT="$ROOT/epf/1CHarness.epf"
SRC="$ROOT/src/CHarness1C.xml"
LOG="${TMPDIR:-/tmp}/1charness-epf-build.log"
export DISPLAY="${DISPLAY:-:1}"

if [[ ! -d "$BASE" ]]; then
  echo "Build base missing: $BASE" >&2
  echo "Create a file IB or set HARNESS_BUILD_BASE. Example:" >&2
  echo "  1cv8t CREATEINFOBASE File=/tmp/1charness-build-ib" >&2
  exit 1
fi

ARGS=(DESIGNER /F "$BASE" /DisableStartupDialogs)
if [[ -n "$USER_OPT" ]]; then
  ARGS+=(/N"$USER_OPT")
fi
ARGS+=(/LoadExternalDataProcessorOrReportFromFiles "$SRC" "$OUT" /Out "$LOG")

"$V8" "${ARGS[@]}"
echo "OK: $OUT (see $LOG)"
