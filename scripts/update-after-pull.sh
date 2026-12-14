#!/usr/bin/env bash
# После git pull: подтянуть main и при наличии Designer пересобрать EPF.
# Склейка HTML для 1С — в рантайме (ТекстСтраницыЧата / СтрСоединить), не здесь.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

echo "== 1CHarness: обновление после pull =="
git pull origin main

# Browser/stub only — optional; product page is assembled inside 1C.
if command -v python3 >/dev/null; then
  python3 "$ROOT/scripts/build-index-html.py" || true
fi

if compgen -G '/opt/1cv8t/x86_64/*/1cv8t' > /dev/null; then
  echo "Rebuilding 1CHarness.epf via Designer (multi TextDocument makets)..."
  if bash "$ROOT/scripts/build-epf.sh"; then
    echo "EPF rebuilt: $ROOT/epf/1CHarness.epf"
  else
    echo "WARN: EPF build failed (see /tmp/1charness-epf-build.log)."
    echo "      Load src/CHarness1C.xml in Designer on a machine with a build base."
  fi
else
  echo "1C Designer not found — skip EPF build; use Designer to load src/CHarness1C.xml."
fi

cat << 'NOTE'

Готово в репозитории. В 1С на вашей машине:
  1. Закройте форму обработки (лучше выйти из сеанса с открытым 1СХарнесс).
  2. Откройте заново epf/1CHarness.epf (собранный Designer) из этого каталога.
  3. Ключ LLM: Настройки → Подключение или llm-api-key.local в runtime workspace
     (папка AppData / выбранная при онбординге; /workspace/ в git не хранится).
  4. Рабочая область — локальный каталог пользователя после распаковки из EPF,
     не дерево workspace/ в репозитории.

Страница чата: макеты СтраницаКаркас/Стили/Разметка/Данные/Скрипт + МостКлейка;
склейка — ТекстСтраницыЧата() через СтрСоединить / ПолучитьМакет.

NOTE
