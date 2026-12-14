#!/usr/bin/env bash
# Быстрая проверка харнесса: склейка страницы, config, структура монолита.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

echo "== assemble-page =="
bash "$ROOT/scripts/assemble-page.sh"

python3 << 'PY'
from pathlib import Path

root = Path(".")
bom = b"\xef\xbb\xbf"
index = (root / "index.html").read_bytes()
template = (root / "src/CHarness1C/Templates/Страница/Ext/Template.txt").read_bytes()
if index.startswith(bom) or template.startswith(bom):
    raise SystemExit("FAIL: assembled artifacts must be UTF-8 without BOM")
if index != template:
    raise SystemExit("FAIL: index.html != Страница/Ext/Template.txt")

text = index.decode("utf-8")
for needle in (
    "<!DOCTYPE html>",
    "<style>",
    "<body>",
    "window.__HARNESS_DISK",
    "marked v15",
    "SESSION_INDEX_KEY",
    "</html>",
):
    if needle not in text:
        raise SystemExit(f"FAIL: missing marker {needle!r}")

cfg = root / "workspace" / "config.json"
if not cfg.is_file():
    raise SystemExit("FAIL: workspace/config.json missing")
cfg.read_text(encoding="utf-8")

parts_dir = root / "src/CHarness1C/Templates/СтраницаЧасти"
required = [
    "shell.head.html",
    "styles.css.html",
    "markup.body.html",
    "scripts.vendor.html",
    "data.disk.js.html",
    "scripts.app.html",
    "shell.tail.html",
]
for name in required:
    p = parts_dir / name
    if not p.is_file():
        raise SystemExit(f"FAIL: missing part {p}")
    if p.read_bytes().startswith(bom):
        raise SystemExit(f"FAIL: part has BOM: {p}")

print("OK: assemble parity, parts, workspace/config.json")
PY

echo "== verify_harness: OK =="
