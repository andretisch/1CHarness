#!/usr/bin/env bash
# Сборка монолита страницы чата из частей СтраницаЧасти/ → index.html + макет «Страница».
# UTF-8 без BOM; только конкатенация, без strip-BOM helpers.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
exec python3 "$ROOT/scripts/assemble-page.py"
