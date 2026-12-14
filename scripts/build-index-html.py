#!/usr/bin/env python3
"""Optional: build browser/stub index.html from the same TextDocument maket files.

Product page assembly for 1C is BSL (СтрСоединить + ПолучитьМакет), not this script.
Use only for local browser/dev without the platform. Works with Python on Windows.
UTF-8 without BOM; concatenation only — no BOM-strip helpers.
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATES = ROOT / "src" / "CHarness1C" / "Templates"
INDEX = ROOT / "index.html"

# Same order as ТекстСтраницыЧата() (without МостКлейка).
MAKETS = (
    "СтраницаКаркас",
    "СтраницаСтили",
    "СтраницаРазметка",
    "СтраницаДанные",
    "СтраницаСкрипт",
)

BOM = b"\xef\xbb\xbf"


def main() -> None:
    chunks: list[bytes] = []
    for name in MAKETS:
        path = TEMPLATES / name / "Ext" / "Template.txt"
        if not path.is_file():
            raise SystemExit(f"missing maket: {path}")
        raw = path.read_bytes()
        if raw.startswith(BOM):
            raise SystemExit(f"maket has UTF-8 BOM (store without BOM): {path}")
        chunks.append(raw)

    body = b"".join(chunks)
    INDEX.write_bytes(body)
    print(f"Wrote {INDEX.relative_to(ROOT)} ({len(body)} bytes, UTF-8 no BOM)")
    print("from makets:", ", ".join(MAKETS))
    print("Note: 1C runtime glue is ТекстСтраницыЧата() — this file is browser/dev only.")


if __name__ == "__main__":
    main()
