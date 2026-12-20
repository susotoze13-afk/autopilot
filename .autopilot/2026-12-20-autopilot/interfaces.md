# Границы, решённые в спецификации

## Модули

| Модуль | Владеет | Скрывает | Выставляет наружу |
|---|---|---|---|
| `autopilot.cli` | парсинг аргументов, команды `init`, `stage`, `ticket`, … | формат state.js | `main(argv) → int` |
| `autopilot.state` | чтение/запись `state.js`, `manifest.md`, тасок | пути в `.autopilot/` | `State`, `load()`, `save()` |
| `autopilot.server` | дашборд, http.server, `serve.pid` | порт, процессы | `serve()`, `stop()` |
| `autopilot.install` | копирование навыка в `.agents/skills/autopilot` | пути к данным пакета | `install_skill(target, global_)` |
| `autopilot.packaging` | шаблоны навыка, копирование в проект | пути к файлам навыка | `install_skill(target)` |

## Формат навыка

| Часть | Описание |
|---|---|
| `SKILL.md` | frontmatter с именем, описанием, списком файлов |
| `phases/*.md` | правила фаз оркестратора |
| `prompts/*.md` | промпты для субагентов |
| `tools/ap.py` | CLI/state/dashboard (копируется в `.autopilot/` проекта) |
| `tools/*.py` | вспомогательные скрипты |

## Тестовые швы

- `autopilot.state` можно инициализировать во временной директории.
- CLI тестируется через `subprocess` с `AUTOPILOT_TEST_DIR`.
- `http.server` не запускается в тестах; проверяем только генерацию `dashboard.html`.
- `install_skill` тестируется на временной директории.

## Правила проекта

- **Стек:** Python 3.11+ (совместимость с уже используемым 3.13), стандартная библиотека; тесты на `pytest`.
- **Установка:** `pip install -e .` из корня репозитория.
- **Проверка:** `pytest -q` (одна команда для тестов).
- **Запуск CLI:** `python -m autopilot <команда>` или `ap <команда>` после установки.
- **Данные пакета:** `autopilot/data/SKILL.md`, `autopilot/data/phases/`, `autopilot/data/prompts/`, `autopilot/data/tools/`, `autopilot/data/dashboard-template.html`.
- **Не трогать:** `.autopilot/state.js` руками (только через `ap.py`), чужие файлы вне зоны таска.
- **Секреты:** никогда не коммитить `.env`; токены не запрашивать и не писать в файлы.
- **Windows:** в путях использовать `pathlib`; не полагаться на bash-конструкции.

## Что построено (T01)

- `autopilot.cli.main(argv=None) -> int`; console scripts `autopilot` и `ap`.
- `autopilot.state`: `State` (`.root`, `.autopilot_dir`, `.run_dir`, `.state_file`, `.page_file`, `.readme_file`, `.pid_file`, `.log_file`, `.save()`), `load(root=None)`, `save(state)`, `project_root()`, `ensure_gitignore()`, `AutopilotError`.
- `autopilot.server`: `serve(state)`, `stop(root=None)`, `stop_now(root=None)`, `stop_later(state)`, `write_snapshot(state)`, `copy_dashboard(state)`, `check_update(state)`.
- `autopilot.ap`: `cmd_init(root, opt)`, `cmd_stage`, `cmd_ticket`, `cmd_set`, `cmd_add`, `cmd_numbers`, `cmd_ask`, `cmd_finish`, `cmd_reopen`, `cmd_commits`, `main`.
- Env `AUTOPILOT_TEST_DIR` задаёт корень проекта и отключает HTTP-сервер.
- Файлы: `.autopilot/state.js`, `.autopilot/dashboard.html`, `.autopilot/README.md`, `AGENTS.md` с маркерами `autopilot:start/end`, `CLAUDE.md` = `@AGENTS.md`, строка `.autopilot/serve.*` в `.gitignore`.

## Что построено (T02)

- `autopilot.install.install_skill(target=None, global_=False) -> list[str]` — копирует `SKILL.md`, `phases/`, `prompts/`, `tools/`, `dashboard-template.html`; пропускает `__pycache__` и `*.pyc`; при отсутствии данных бросает `AutopilotError`.

## Что построено (T04)

- `scripts/publish.ps1 [-Repo susotoze13-afk/autopilot] [-Description ...] [-Branch main] [-Remote origin] -> exit 0|1`.
- `scripts/verify-publish.ps1 [-Repo ...] [-Branch main] [-Python python] -> exit 0|1`.
- `CHANGELOG.md` — запись 2.1.0 / 2026-12-20.

## Что построено (F1)

- `write_snapshot(state)` в `autopilot/server.py` и `autopilot/data/tools/ap.py`: payload экранирует `<`, `>`, `&` в `\uXXXX` и `/` в `\/`; END ищется после BEGIN; добавлена приватная `_snapshot_payload(state)`. Сигнатура и возвращаемые строки не изменились.

## Что построено (F2)

- `parse_args(argv) -> (pos, opt, multi)`; `VALUE_OPTS` в `autopilot/cli.py` и `autopilot/data/tools/ap.py`; флаги без значения не потребляют следующий токен, флаги со значением принимают `--flag=value` или следующий токен.
- `ap init` создаёт `.autopilot/ap.py`, `dashboard.html`, `index.html` (копия, не symlink).
- `State["skillDir"] is None` у ручного `ap init` — маркер подготовленного прогона для `phases/0-preflight.md`, `0-instruments.md`, `0-resume.md`.
- `REPO`/`REMOTE_SKILL` в инструменте указывают на `susotoze13-afk/autopilot`; сообщение обновления предлагает `ap install-skill --global`.
- Быстрый старт в README/USAGE: `/autopilot` запускает прогон сам, ручной `ap init` — подготовленный прогон.

## Что построено (F3)

- `install_skill(target=None, global_=False) -> list[str]` без изменений; корневой `dashboard-template.html` не копируется, `phases/dashboard-template.html` копируется.
