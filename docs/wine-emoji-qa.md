# Emoji QA под Wine + Windows-клиент 1С

Контур, где воспроизводился tofu и кеш шрифта: **не** нативный Windows и **не** Linux `1cv8t`, а **Wine + учебный Windows `1cv8t.exe`** (WebKit внутри поля HTML).

## Что проверяем

После открытия EPF и появления чата на диске в каталоге страницы (`…/1CHarness/`, рядом с `harness-chat.html`):

| Артефакт | Ожидание |
|----------|----------|
| `web/fonts/noto-color-emoji.woff2` | ~**1 999 420** байт (≈2 MiB), не «пустой» заглушка |
| `web/.harness-page-build` | одна строка: **`20251230-emoji-woff2-v1`** (см. `ИдентификаторСборкиСтраницыHarness()` в `Module.bsl`) |
| `harness-chat.html` | комментарий `<!-- harness-page-build:20251230-emoji-woff2-v1 -->` и в CSS `@font-face` с `url("web/fonts/noto-color-emoji.woff2")` |

Путь к каталогу страницы в типичном Wine-прогоне (зависит от uuid ИБ):

`$WINEPREFIX/drive_c/users/<user>/AppData/Local/1C/1cv8/<uuid>/.../1CHarness/`

Лог формы (подсказка с `file:///…/harness-chat.html`):

`$WINEPREFIX/drive_c/users/<user>/AppData/Roaming/1CHarness/1c-harness-form.log`

Рабочая область агента (config, сессии) — отдельно:

`$WINEPREFIX/drive_c/users/<user>/AppData/Roaming/1CHarness/`

## Подготовка стенда (Андрей / локально)

1. **Wine** 9+ (`wine64`, `wine32`), `WINEARCH=win64`.
2. **Префикс:** `WINEPREFIX=/path/to/1CHarness/.wine-1c-v8` (в git не коммитится).
3. **Windows-учебная платформа** — отдельный дистрибутив (не Linux `.run`). Установка в префикс: VC++ redist quiet + `msiexec /i "1CEnterprise 8 (training).msi" /qn`. Бинарник толстого клиента:  
   `…/1cv8t/<версия>/bin/1cv8t.exe`
4. **ИБ:** файловая, например `C:\bases\harness-empty` (`CREATEINFOBASE File=…`).
5. **EPF:** собрать с ветки PR:  
   `HARNESS_BUILD_BASE=/tmp/ib HARNESS_BUILD_USER="" bash scripts/build-epf.sh`  
   → `epf/1CHarness.epf`

## Запуск EPF под Wine

```bash
export DISPLAY=:1 WINEARCH=win64
export WINEPREFIX="/path/to/1CHarness/.wine-1c-v8"
BIN="$WINEPREFIX/drive_c/Program Files (x86)/1cv8t/8.3.27.2490/bin"
# версию в пути подставить по факту установки

wine "$BIN/1cv8t.exe" ENTERPRISE /F"C:\\bases\\harness-empty" \
  /Execute"Z:\\path\\to\\1CHarness\\epf\\1CHarness.epf" \
  /Lru /WA- /DisableStartupDialogs
```

- Подтвердить **два** предупреждения безопасности (часто в окне «Конфигурация»: «Нет» → «Да»).
- Дождаться отрисовки поля HTML (сайдбар «Диалоги», поле ввода).
- Визуально: эмодзи в списке диалогов / plain-text пузырях — **цветные глифы**, не □ (tofu).

## Автоматическая проверка файлов (без VNC)

Из корня репозитория:

```bash
bash scripts/wine_epf_emoji_check.sh
```

Скрипт ищет каталоги `1CHarness` с `harness-chat.html` под `$WINEPREFIX` и сверяет размер шрифта и build id. Если Wine/префикс/клиент отсутствуют — **exit 0** с пометкой `SKIP` (не ломает CI).

Опции:

- `WINEPREFIX` — префикс (по умолчанию `./.wine-1c-v8`)
- `HARNESS_EXPECT_BUILD=20251230-emoji-woff2-v1`
- `HARNESS_EXPECT_FONT_BYTES=1999420`

## Почему относительный URL в CSS

`harness-chat.html` лежит в `…/1CHarness/harness-chat.html`. В макете `СтраницаСтили`:

```css
src: url("web/fonts/noto-color-emoji.woff2") format("woff2");
```

Разрешается как `…/1CHarness/web/fonts/noto-color-emoji.woff2` при загрузке `file://` — тот же каталог, куда 1С пишет woff2 в `ЗаписатьВебШрифтEmojiЕслиНужно`.

## Что планируем в CI

1. Job **optional** `wine-emoji-check` на агенте с закешированным `.wine-1c-v8` + Windows MSI (секреты/артефакты вне git).
2. Шаги: `verify_harness.sh` → `build-epf.sh` → headless/Xvfb ENTERPRISE (xdotool на security) → `wine_epf_emoji_check.sh`.
3. Пока префикса нет — job только `verify_harness.sh` + скрипт в режиме SKIP.

## Очистка кеша (если после обновления EPF всё ещё tofu)

Удалить в каталоге страницы `web/fonts/`, `web/.harness-page-build`, `harness-chat.html` (или весь `…/1CHarness/` под uuid) и снова открыть EPF. На сборках после `1b97f7d` повторная запись шрифта должна происходить при несовпадении build id или размера.