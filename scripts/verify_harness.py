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
BINARY_MAKETS = ("ШрифтEmoji",)


def main() -> None:
    runpy.run_path(str(ROOT / "scripts" / "sync-emoji-font-maket.py"), run_name="__main__")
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
    for name in BINARY_MAKETS:
        path = templates / name / "Ext" / "Template.bin"
        xml = templates / f"{name}.xml"
        if not path.is_file():
            raise SystemExit(f"FAIL: missing binary maket {path}")
        if path.stat().st_size < 100_000:
            raise SystemExit(f"FAIL: binary maket too small: {path}")
        if not xml.is_file():
            raise SystemExit(f"FAIL: missing metadata {xml}")
    font_web = ROOT / "web" / "fonts" / "noto-color-emoji.woff2"
    if not font_web.is_file():
        raise SystemExit(f"FAIL: missing bundled font {font_web}")

    # Seed lives in EPF maket СтраницаДанные (__HARNESS_DISK), not in git workspace/.
    disk_maket = templates / "СтраницаДанные" / "Ext" / "Template.txt"
    disk_text = disk_maket.read_text(encoding="utf-8")
    m = re.search(r"window\.__HARNESS_DISK\s*=\s*(\{.*\})", disk_text, re.S)
    if not m:
        raise SystemExit("FAIL: СтраницаДанные missing window.__HARNESS_DISK seed")
    disk = json.loads(m.group(1))
    required_seed = (
        "config.json",
        "manifest.json",
        "agents/default.md",
        "agents/data-explorer.md",
        "skills/query.md",
        "skills/config-map.md",
        "data/sample.txt",
        "sessions/.gitkeep",
    )
    for key in required_seed:
        if key not in disk:
            raise SystemExit(f"FAIL: __HARNESS_DISK missing seed path {key!r}")
    seed_cfg = json.loads(disk["config.json"])
    seed_key = str((seed_cfg.get("connection") or {}).get("apiKey") or "").strip()
    if seed_key and not re.fullmatch(r"(YOUR_API_KEY|<.*>|xxx+|…+|\*+)", seed_key, re.I):
        raise SystemExit(
            "FAIL: __HARNESS_DISK config.json must keep apiKey empty (seed only)"
        )
    manifest = json.loads(disk["manifest.json"])
    if not isinstance(manifest, list) or set(required_seed) - set(manifest):
        raise SystemExit("FAIL: __HARNESS_DISK manifest.json must list all seed paths")

    script_maket = (
        templates / "СтраницаСкрипт" / "Ext" / "Template.txt"
    ).read_text(encoding="utf-8")
    for needle in (
        "async function materializeEmbeddedDiskIfNeeded",
        'invoke1cTool("fs_write"',
        "await materializeEmbeddedDiskIfNeeded()",
    ):
        if needle not in script_maket:
            raise SystemExit(f"FAIL: СтраницаСкрипт missing materialize hook {needle!r}")
    glue_maket = (templates / "МостКлейка" / "Ext" / "Template.txt").read_text(
        encoding="utf-8"
    )
    if "function materializeDiskEs5" not in glue_maket:
        raise SystemExit("FAIL: МостКлейка missing materializeDiskEs5 fallback")
    if "function ensureDefaultSessionSidebar" not in glue_maket:
        raise SystemExit(
            "FAIL: МостКлейка missing ensureDefaultSessionSidebar "
            "(guards triple «Новый диалог» from bootFirstRun retries)"
        )
    if 'addSessionToSidebar("Новый диалог",true)' in glue_maket:
        raise SystemExit(
            "FAIL: МостКлейка must not append default «Новый диалог» with append=true "
            "(bootFirstRun retries would create three entries)"
        )
    if "function hookHeaderMenuEs5" not in glue_maket:
        raise SystemExit(
            "FAIL: МостКлейка missing hookHeaderMenuEs5 "
            "(1C Windows WebKit cannot run the modern header menu script)"
        )
    if "Array.prototype.at" not in glue_maket:
        raise SystemExit("FAIL: МостКлейка missing Array.prototype.at polyfill for WebKit 605")
    script_text = (
        templates / "СтраницаСкрипт" / "Ext" / "Template.txt"
    ).read_text(encoding="utf-8")
    if "?." in script_text:
        raise SystemExit(
            "FAIL: СтраницаСкрипт still contains optional chaining; "
            "1C Windows WebKit 605 raises SyntaxError and drops the page script"
        )

    for name, body in (("СтраницаСкрипт", script_text), ("МостКлейка", glue_maket)):
        if re.search(r"(?:^|[^\w$.]|window\.)(?:confirm|alert|prompt)\s*\(", body, re.M):
            raise SystemExit(
                f"FAIL: {name} uses a native confirm/alert/prompt; "
                "1C embedded WebKit can hide it behind the form"
            )
    for name, body in (("СтраницаСкрипт", script_text), ("МостКлейка", glue_maket)):
        if 'id="onboardingCustomBase"' not in body:
            raise SystemExit(f"FAIL: {name} wizard missing onboardingCustomBase URL field")
    if script_text.count('setSendButtonMode("stop")') != 1 or "function beginComposerTurn" not in script_text:
        raise SystemExit("FAIL: busy composer state must be entered only through beginComposerTurn")
    if "function showSessionDialog" not in script_text:
        raise SystemExit("FAIL: СтраницаСкрипт missing in-page showSessionDialog")
    for needle in (
        'fn("list_metadata"',
        "buildDiscoveredVerifiedMap",
        "async function collectMapProbeCandidates",
        "function compareMapProbeCandidates",
        "runConfigMapAlgorithmicBuild",
        "handleMapRebuild",
    ):
        if needle not in script_text:
            raise SystemExit(f"FAIL: СтраницаСкрипт missing map discovery hook {needle!r}")
    layout_maket = (templates / "СтраницаРазметка" / "Ext" / "Template.txt").read_text(
        encoding="utf-8"
    )
    for needle in ("headerRebuildMapBtn", "rebuildConfigMapBtn"):
        if needle not in layout_maket:
            raise SystemExit(f"FAIL: СтраницаРазметка missing map rebuild control {needle!r}")
    styles_maket = (templates / "СтраницаСтили" / "Ext" / "Template.txt").read_text(
        encoding="utf-8"
    )
    if "--harness-emoji-fonts" not in styles_maket or "Segoe UI Emoji" not in styles_maket:
        raise SystemExit("FAIL: СтраницаСтили missing emoji font stack")
    if "Harness Bundled Emoji" not in styles_maket:
        raise SystemExit("FAIL: СтраницаСтили missing bundled emoji face name")
    if 'url("web/fonts/noto-color-emoji.woff2")' not in styles_maket:
        raise SystemExit("FAIL: СтраницаСтили missing @font-face url for bundled emoji")
    if "Harness Color Emoji" in styles_maket:
        raise SystemExit(
            "FAIL: remove legacy Harness Color Emoji local() @font-face (WebKit 605 bug)"
        )
    if "function harnessNormalizeUnicode" not in script_text:
        raise SystemExit("FAIL: СтраницаСкрипт missing harnessNormalizeUnicode")
    for needle in (
        "function harnessShouldUsePlainBubble",
        "function harnessFormatPlainBubbleHtml",
        "function harnessSplitGraphemeUnits",
        "function harnessIsEmojiListBody",
        "function harnessEscapeTextWithEmojiSpans",
        "kb-chat-plain",
        "kb-chat-plain--emoji",
        "harness-plain-emoji-font",
        "function harnessCountPictographic",
        "function harnessSyncEmojiBubbleBodyClass",
        "kb-emoji-glyph",
        "harness-bundled-emoji",
    ):
        if needle.startswith("function "):
            if needle not in script_text:
                raise SystemExit(f"FAIL: СтраницаСкрипт missing {needle}")
        elif needle not in styles_maket:
            raise SystemExit(f"FAIL: СтраницаСтили missing {needle!r}")
    if "function harnessNormalizeUnicodeEs5" not in glue_maket:
        raise SystemExit("FAIL: МостКлейка missing harnessNormalizeUnicodeEs5")
    emoji_probe = "👍🙂📦"
    roundtrip = json.loads(json.dumps({"text": emoji_probe}, ensure_ascii=False))
    if roundtrip["text"] != emoji_probe:
        raise SystemExit("FAIL: emoji JSON round-trip broken")

    # Optional local runtime workspace (gitignored): refuse accidental secrets in tree.
    local_cfg = ROOT / "workspace" / "config.json"
    if local_cfg.is_file():
        cfg_text = local_cfg.read_text(encoding="utf-8-sig")
        if '"apiKey"' in cfg_text:
            data = json.loads(cfg_text)
            key = str((data.get("connection") or {}).get("apiKey") or "").strip()
            if key and not re.fullmatch(r"(YOUR_API_KEY|<.*>|xxx+|…+|\*+)", key, re.I):
                raise SystemExit(
                    "FAIL: local workspace/config.json has a real apiKey; "
                    "keep secrets out of the tree (UI settings or llm-api-key.local)"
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
        'ПолучитьМакет(ИмяМакета)',
        'ТекстМакетаСтраницы(Обработка, "СтраницаКаркас")',
        'ТекстМакетаСтраницы(Обработка, "СтраницаСтили")',
        'ТекстМакетаСтраницы(Обработка, "СтраницаРазметка")',
        'ТекстМакетаСтраницы(Обработка, "СтраницаДанные")',
        'ТекстМакетаСтраницы(Обработка, "СтраницаСкрипт")',
        'ТекстМакетаСтраницы(Обработка, "МостКлейка")',
        "ТекстМакетаUTF8ПослеANSI",
        "КодировкаТекста.ANSI",
        "ПолучитьСтрокуИзДвоичныхДанных",
        "СтрСоединить(Части",
        'МаркерКодировки = "<meta charset=""UTF-8"">"',
        "МаркерСборки = \"<!-- harness-page-build:\"",
        "ИдентификаторСборкиСтраницыHarness",
        "web/.harness-page-build",
        "ПрочитатьМеткуСборкиСтраницыВWeb",
        "КодировкаТекста.UTF8, Истина",
        "ДвоичныеДанныеШрифтаEmojiНаСервере",
        "РазмерШрифтаEmojiНаСервере",
        "ЗаписатьВебШрифтEmojiЕслиНужно",
        'ПолучитьМакет("ШрифтEmoji")',
    ):
        if needle not in bsl:
            raise SystemExit(f"FAIL: BSL glue missing {needle!r}")
    if 'СтрЗаменить(Текст, "<head>", "<head>" + Клейка)' in bsl:
        raise SystemExit("FAIL: glue must not be inserted before charset")
    if "ПеречислитьМетаданные" not in bsl or 'Имя = "list_metadata"' not in bsl:
        raise SystemExit("FAIL: BSL missing list_metadata / ПеречислитьМетаданные")

    karkas = (templates / "СтраницаКаркас" / "Ext" / "Template.txt").read_text(
        encoding="utf-8"
    )
    glue = (templates / "МостКлейка" / "Ext" / "Template.txt").read_text(encoding="utf-8")
    marker = '<meta charset="UTF-8">'
    if marker not in karkas:
        raise SystemExit("FAIL: СтраницаКаркас missing charset meta")
    glued_head = karkas.replace(marker, marker + glue, 1)
    charset_at = glued_head.lower().find("charset")
    if charset_at < 0 or charset_at >= 1024:
        raise SystemExit(
            f"FAIL: charset must stay in the first 1024 bytes after glue, got {charset_at}"
        )

    fixture = ROOT / "scripts" / "fixtures" / "s-1798465985406.json"
    if not fixture.is_file():
        raise SystemExit(
            f"FAIL: missing emoji session fixture {fixture} "
            "(numbered list repro for Windows WebKit)"
        )
    emoji_smoke = ROOT / "scripts" / "emoji_render_smoke.mjs"
    if emoji_smoke.is_file():
        import subprocess

        proc = subprocess.run(
            ["node", str(emoji_smoke)],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        if proc.returncode != 0:
            detail = (proc.stderr or proc.stdout or "").strip()
            raise SystemExit(f"FAIL: emoji_render_smoke.mjs\n{detail}")
        if "OK: emoji_render_smoke" not in (proc.stdout or ""):
            raise SystemExit("FAIL: emoji_render_smoke.mjs did not report OK")

    print(
        "OK: TextDocument makets, BSL СтрСоединить glue, "
        "index (browser-only), __HARNESS_DISK seed + client materialize hooks"
    )


if __name__ == "__main__":
    main()
    sys.exit(0)
