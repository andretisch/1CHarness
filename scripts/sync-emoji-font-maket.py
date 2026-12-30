#!/usr/bin/env python3
"""Copy web/fonts/noto-color-emoji.woff2 into EPF binary maket ШрифтEmoji."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "web" / "fonts" / "noto-color-emoji.woff2"
DST = ROOT / "src" / "CHarness1C" / "Templates" / "ШрифтEmoji" / "Ext" / "Template.bin"


def main() -> None:
    if not SRC.is_file():
        raise SystemExit(f"missing bundled emoji font: {SRC}")
    data = SRC.read_bytes()
    if len(data) < 100_000:
        raise SystemExit(f"emoji font too small ({len(data)} bytes): {SRC}")
    DST.parent.mkdir(parents=True, exist_ok=True)
    DST.write_bytes(data)
    print(f"OK: {DST.relative_to(ROOT)} <= {SRC.name} ({len(data)} bytes)")


if __name__ == "__main__":
    main()