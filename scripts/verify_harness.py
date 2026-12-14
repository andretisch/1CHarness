#!/usr/bin/env python3
"""Quick harness checks: makets present, optional index rebuild, config."""
from __future__ import annotations

import json
import re
import runpy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BOM = b"\xef\xbb\xbf"
MAKETS = (
    "СтраницаКаркас",
    "СтраницаСтили",
    "СтраницаРазметка",
    "СтраницаДанные",
    "СтраницаСкрипт",
    "МостКлейка",
)


def main() -> None:
    templates = ROOT / "src" / "CHarness1C" / "Templates"
    for name in MAKETS:
        path = templates / name / "Ext" / "Template.txt"
        if not path.is_file():
            raise SystemExit(f"FAIL: missing maket {path}")
        raw = path.read_bytes()
        if raw.startswith(BOM):
            raise SystemExit(f"FAIL: maket has BOM: {path}")
        xml = templates / f"{name}.xml"
        if not xml.is_file():
            raise SystemExit(f"FAIL: missing metadata {xml}")

    cfg = ROOT / "workspace" / "config.json"
    if not cfg.is_file():
        raise SystemExit("FAIL: workspace/config.json missing")
    cfg_text = cfg.read_text(encoding="utf-8-sig")
    # Sample config only: refuse committed real keys (e.g. GPTunnel shds-…).
    if '"apiKey"' in cfg_text:
        data = json.loads(cfg_text)
        key = str((data.get("connection") or {}).get("apiKey") or "").strip()
        if key and not re.fullmatch(r"(YOUR_API_KEY|<.*>|xxx+|…+|\*+)", key, re.I):
            raise SystemExit(
                "FAIL: workspace/config.json must keep apiKey empty (sample only); "
                "put real keys in llm-api-key.local or UI settings"
            )

    # Optional browser index from the same makets (not the 1C product path).
    runpy.run_path(str(ROOT / "scripts" / "build-index-html.py"), run_name="__main__")
    index = (ROOT / "index.html").read_bytes()
    if index.startswith(BOM):
        raise SystemExit("FAIL: index.html must be UTF-8 without BOM")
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

    bsl = (ROOT / "src/CHarness1C/Forms/Form/Ext/Form/Module.bsl").read_text(encoding="utf-8")
    for needle in (
        'ПолучитьМакет("СтраницаКаркас")',
        'ПолучитьМакет("СтраницаСтили")',
        'ПолучитьМакет("СтраницаРазметка")',
        'ПолучитьМакет("СтраницаДанные")',
        'ПолучитьМакет("СтраницаСкрипт")',
        'ПолучитьМакет("МостКлейка")',
        "СтрСоединить(Части",
    ):
        if needle not in bsl:
            raise SystemExit(f"FAIL: BSL glue missing {needle!r}")

    print("OK: TextDocument makets, BSL СтрСоединить glue, index (browser-only), config")


if __name__ == "__main__":
    main()
    sys.exit(0)
