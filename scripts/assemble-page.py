#!/usr/bin/env python3
"""Assemble chat page monolith from СтраницаЧасти/ → index.html + Страница Template.

UTF-8 without BOM. Concatenation only — no BOM-strip helpers.
Join order matches the current monolith: vendor scripts, then __HARNESS_DISK, then app.
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PARTS_DIR = ROOT / "src" / "CHarness1C" / "Templates" / "СтраницаЧасти"
INDEX = ROOT / "index.html"
TEMPLATE = ROOT / "src" / "CHarness1C" / "Templates" / "Страница" / "Ext" / "Template.txt"

# Same order as today's index.html body (data before app; vendor before data).
PARTS = (
    "shell.head.html",
    "styles.css.html",
    "markup.body.html",
    "scripts.vendor.html",
    "data.disk.js.html",
    "scripts.app.html",
    "shell.tail.html",
)

BOM = b"\xef\xbb\xbf"


def main() -> None:
    chunks: list[bytes] = []
    for name in PARTS:
        path = PARTS_DIR / name
        if not path.is_file():
            raise SystemExit(f"missing part: {path}")
        raw = path.read_bytes()
        if raw.startswith(BOM):
            raise SystemExit(f"part has UTF-8 BOM (store without BOM): {path}")
        chunks.append(raw)

    body = b"".join(chunks)
    INDEX.write_bytes(body)
    TEMPLATE.parent.mkdir(parents=True, exist_ok=True)
    TEMPLATE.write_bytes(body)
    rel = lambda p: p.relative_to(ROOT)
    print(f"Assembled {len(body)} bytes (UTF-8, no BOM)")
    print(f"  → {rel(INDEX)}")
    print(f"  → {rel(TEMPLATE)}")
    print("parts:", ", ".join(PARTS))


if __name__ == "__main__":
    main()
