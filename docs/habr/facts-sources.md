# Утверждения статьи ↔ источники

Использовать при вычитке: каждое сильное утверждение должно иметь опору здесь.

## Окружение и процесс

| Утверждение | Источник |
|-------------|----------|
| Runtime workspace (config, sessions, agents) не в git; seed в макетах EPF | [`README.md`](../../README.md), [`AGENTS.md`](../../AGENTS.md) |
| LLM — прямой XHR из страницы; ключ в UI / `llm-api-key.local` | [`README.md`](../../README.md), [`AGENTS.md`](../../AGENTS.md) |
| Сборка EPF предпочтительно через Designer / `scripts/build-epf.sh` | [`docs/page-makets.md`](../page-makets.md), [`scripts/build-epf.sh`](../../scripts/build-epf.sh) |
| `v8unpack` нестабилен для нескольких TextDocument-макетов | [`docs/page-makets.md`](../page-makets.md) |
| Опциональный `index.html` — только dev/stub, не продуктовый путь | [`AGENTS.md`](../../AGENTS.md), [`docs/page-makets.md`](../page-makets.md) |
| На VM: нативный Linux `1cv8t` под `/opt/1cv8t` | [`.cursor/env/install.sh`](../../.cursor/env/install.sh), снимки `docs/habr/screenshots/` |
| УНФ `bases/unf-karkas` gitignored, восстанавливается из публичного `.dt` | [`.gitignore`](../../.gitignore), проектный архив `internal/epf-unf-clean-install-smoke.md` (Agent Store) |

## UI, макеты, кодировка

| Утверждение | Источник |
|-------------|----------|
| Склейка страницы: `ПолучитьМакет` × 5 + `СтрСоединить`, `МостКлейка` после `<meta charset="UTF-8">` | [`docs/page-makets.md`](../page-makets.md), `ТекстСтраницыЧата()` в [`Module.bsl`](../../src/CHarness1C/Forms/Form/Ext/Form/Module.bsl) |
| Charset должен оставаться в первых 1024 байтах | [`docs/page-makets.md`](../page-makets.md) |
| Клиент пишет `harness-chat.html` UTF-8 с BOM для `file://` на Windows | [`docs/page-makets.md`](../page-makets.md), BSL запись страницы в `Module.bsl` |
| `ТекстМакетаUTF8ПослеANSI` для макетов на ANSI-локали Windows | [`docs/page-makets.md`](../page-makets.md), `Module.bsl` |
| Макеты UTF-8 без BOM | [`docs/page-makets.md`](../page-makets.md) |

## Мост JS ↔ 1С

| Утверждение | Источник |
|-------------|----------|
| Скрытые поля outbound/ack/signal, опрос `ОпросМоста` | [`Module.bsl`](../../src/CHarness1C/Forms/Form/Ext/Form/Module.bsl) |
| Очередь `__harnessOutQ`, пакеты с `id`, `harnessEnqueueBridgePacket` | [`МостКлейка/Template.txt`](../../src/CHarness1C/Templates/МостКлейка/Ext/Template.txt) |
| Multithreaded bridge, client-only workspace I/O, map metadata fix, `ПЕРВЫЕ` в запросе | [PR #28](https://github.com/andretisch/1CHarness/pull/28) (merged 2025-12-28) |
| In-page диалоги вместо `confirm`/`prompt` (WebKit z-order) | PR #28 body, [`verify_harness.py`](../../scripts/verify_harness.py) guard |
| Полифиллы `queueMicrotask`, `trimEnd`, `Array.at` для WebKit 1С | [`МостКлейка/Template.txt`](../../src/CHarness1C/Templates/МостКлейка/Ext/Template.txt), PR #28 |

## Продукт и UX

| Утверждение | Источник |
|-------------|----------|
| Enter — отправка, Shift+Enter — новая строка (в UI чата) | [`README.md`](../../README.md) |
| Список моделей GPTunnel с `/v1/models`, не свободный ввод | Черновик §6, UI настроек — [`docs/images/settings-connection.png`](../images/settings-connection.png) |
| Смоук: новый чат → tool (calc) → удаление | [`docs/habr-harness-bez-1c-draft.md`](../habr-harness-bez-1c-draft.md) §7 |
| Графики в чате | [`README.md`](../../README.md), [`docs/images/charts-grid-light.png`](../images/charts-grid-light.png) |

## Инцидент безопасности

| Утверждение | Источник |
|-------------|----------|
| Живой `apiKey` в tracked `workspace/config.json` на публичном `main` ~месяц | [`docs/habr-harness-bez-1c-draft.md`](../habr-harness-bez-1c-draft.md) §9, git history |
| Scrub на HEAD: [PR #16](https://github.com/andretisch/1CHarness/pull/16) | Draft §9, [`verify_harness.py`](../../scripts/verify_harness.py) (пустой apiKey в seed) |
| Tracked `/workspace/` убран; seed `СтраницаДанные` / `__HARNESS_DISK` | [`AGENTS.md`](../../AGENTS.md), [`verify_harness.sh`](../../scripts/verify_harness.sh) |

## Wine и Windows

| Утверждение | Источник |
|-------------|----------|
| Wine — отдельный контур для учебного Windows-клиента, не замена Linux | [`docs/habr-harness-bez-1c-draft.md`](../habr-harness-bez-1c-draft.md) §1, PR #28 test plan (Wine thick/thin) |
| Linux smoke не заменяет WinCairo-поведение | Draft §2, §3 |

## Скриншоты в `docs/habr/screenshots/`

| Утверждение | Источник |
|-------------|----------|
| Мастер первого запуска, два предупреждения безопасности | Файлы PNG от 2025-12-28, `scripts/epf-thick-qa-empty-ib.py` / computerUse на VM |
| Не УНФ: пустая ИБ `bases/empty-ib` | [`screenshots/captions.md`](screenshots/captions.md), [`README.md`](README.md) в этой папке |

## Нарратив без жёсткой привязки к одному коммиту

| Утверждение | Источник |
|-------------|----------|
| «~два месяца» разработки с облачными агентами | Формулировка автора; репо создан 2025-10-22 ([GitHub](https://github.com/andretisch/1CHarness)) — не выдавать за точную метрику без уточнения |
| Карта/emoji: агент правит код, человек проверяет на Windows | Паттерн из PR #28 (map build), диалоговый архив проекта (Agent Store `docs/dialog-archive.md`) |