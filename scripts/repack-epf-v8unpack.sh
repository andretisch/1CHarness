#!/usr/bin/env bash
# LEGACY / LIMITED: v8unpack cannot reliably pack multiple TextDocument makets
# (already failed for Страница + МостКлейка — glue was inlined as a workaround).
#
# Product path: load src/CHarness1C.xml in 1C:Designer (scripts/build-epf.sh) so all
# TextDocument makets (СтраницаКаркас/Стили/Разметка/Данные/Скрипт + МостКлейка) ship
# in the EPF. Runtime glue is ТекстСтраницыЧата() via СтрСоединить — not this script.
#
# This script refuses to pretend bash/v8unpack is the template system.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"

cat <<'MSG' >&2
repack-epf-v8unpack.sh: refused.

Multi-maket page split requires Designer packing (scripts/build-epf.sh /
LoadExternalDataProcessorOrReportFromFiles on src/CHarness1C.xml).

v8unpack historically breaks >1 TextDocument template; do not use it to
"assemble" the chat page. 1C owns join: ПолучитьМакет + СтрСоединить in
ТекстСтраницыЧата(), plus МостКлейка after <head>.
MSG
exit 1
