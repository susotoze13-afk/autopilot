# Архитектура Autopilot

## Назначение

Python-пакет `autopilot` (CLI `ap` / `autopilot` / `python -m autopilot`) и агентский навык `/autopilot` в `autopilot/data/`. Пакет ведёт состояние прогона в `.autopilot/` проекта пользователя и собирает для него дашборд; навык задаёт фазы оркестратора и промпты субагентам.

## Модули и границы

| Модуль | Владеет | Скрывает | Наружу |
|---|---|---|---|
| `autopilot/cli.py` | разбор аргументов, команды, справка, версия | формат `state.js` | `main(argv=None) -> int`, `parse_args(argv)`, `VALUE_OPTS` |
| `autopilot/ap.py` | выполнение команд прогона (`cmd_init`, `cmd_stage`, `cmd_ticket`, `cmd_add`, `cmd_numbers`, `cmd_ask`, `cmd_finish`, `cmd_reopen`, `cmd_commits`), запись памяти проекта | детали `state`/`server` | эти `cmd_*`, `tests_pair`, `detect_memory`, `setup_memory` |
| `autopilot/state.py` | чтение/запись `.autopilot/state.js`, разбор `manifest.md` и `tickets/*.md`, этапы, гейты, реестр `.autopilot/README.md`, `.gitignore` | пути внутри `.autopilot/` | `State`, `load()`, `save()`, `project_root()`, `fresh_state()`, `recount()`, `publish_tickets()`, `check_plan()`, `audit()`, `close_passed()`, `AutopilotError`, `die()` |
| `autopilot/server.py` | `dashboard.html`/`index.html`, встроенный `http.server` на `127.0.0.1`, `serve.pid`/`serve.log`, проверка обновления | порт, PID, процессы | `serve()`, `stop()`, `stop_now()`, `stop_later()`, `write_snapshot()`, `copy_dashboard()`, `check_update()` |
| `autopilot/install.py` | копирование `autopilot/data/` в `.agents/skills/autopilot` | пути к данным пакета | `install_skill(target=None, global_=False)` |
| `autopilot/data/tools/ap.py` | автономный stdlib-инструмент, который `init` копирует в `.autopilot/ap.py` проекта | — | CLI проекта; дублирует логику команд, состояния и дашборда |

## Поток данных

1. `ap install-skill [--global]` копирует `autopilot/data/SKILL.md`, `phases/`, `prompts/`, `tools/`, `phases/dashboard-template.html` в `.agents/skills/autopilot` (или `~/.agents/skills/autopilot`); корневой `data/dashboard-template.html` не копируется.
2. Агент вызывает установленный навык `/autopilot`; фаза `phases/0-instruments.md` кладёт `tools/ap.py` в `.autopilot/ap.py`.
3. `ap init` (или `python .autopilot/ap.py init`) создаёт `.autopilot/state.js`, папку прогона `<дата>-<slug>--wip/` с `tickets/`, копирует `dashboard.html` и `index.html`, `ap.py`, при необходимости создаёт или обновляет `AGENTS.md` между маркерами `<!-- autopilot:start/end -->` и `CLAUDE.md` = `@AGENTS.md`, дописывает `.autopilot/serve.*` в `.gitignore`, строку в `.autopilot/README.md`.
4. Каждое событие прогона — вызов `ap <команда>`: `cli.main` загружает `State`, обновляет `updatedAt` и `beats`, меняет поля, пересчитывает требования из `manifest.md`, закрывает пройденные этапы, пишет `state.js` атомарно (`os.replace`, растёт `rev`).
5. `write_snapshot` встраивает JSON состояния между `/*STATE-BEGIN*/` и `/*STATE-END*/` в `dashboard.html` и его копию `index.html`; `serve` поднимает `python -m http.server --directory .autopilot` на локальном порту, дашборд опрашивает `state.js`.
6. `ap finish` снимает суффикс `--wip` с папки прогона (через `git mv`, иначе `os.rename`), закрывает этапы, пишет итог в реестр и гасит сервер через `stop_later`.
7. `ap install-skill` и `ap init` — единственные команды без существующего `state.js`; остальные требуют `state.js`, иначе ошибка «начни с `ap init`».

## Формат навыка (`autopilot/data/`)

| Часть | Назначение |
|---|---|
| `SKILL.md` | frontmatter с `name`, `description`, `metadata.version`; маршрутизация по фазам |
| `phases/*.md` | правила фаз оркестратора; читаются по одной при входе в фазу |
| `prompts/*.md` | `executor.md`, `review.md` — контракты субагентов |
| `tools/ap.py` | автономная копия CLI для `.autopilot/` проекта |
| `dashboard-template.html`, `phases/dashboard-template.html` | две одинаковые копии шаблона дашборда; в навык ставится только `phases/`-копия, по ней `0-instruments.md` вычисляет `skillDir` |

## Тестовые швы

- `autopilot.state` и `install_skill` вызываются на временной директории (`tmp_path`).
- CLI тестируется через `subprocess` (`python -m autopilot`) с `AUTOPILOT_TEST_DIR`; фикстуры `run_ap` и `project` в `tests/conftest.py`.
- `AUTOPILOT_TEST_DIR` задаёт корень проекта и отключает HTTP-сервер и проверку обновлений в тестах (`AUTOPILOT_NO_UPDATE_CHECK=1`).
- Живой `http.server` тестами не запускается: проверяются `write_snapshot`, генерация `dashboard.html`, экранирование снимка.

## Конвенции

- **Стек:** Python 3.11+, только стандартная библиотека; тесты на `pytest`, запуск `pytest -q`.
- **Точки входа:** `[project.scripts]` в `pyproject.toml`: `autopilot` и `ap` → `autopilot.cli:main`; также `python -m autopilot`.
- **Данные пакета:** перечислены в `[tool.setuptools.package-data]`; новый файл или папка в `autopilot/data/` без записи там не попадёт в установку.
- **Один источник состояния:** `.autopilot/state.js` правится только через `ap`/`ap.py`, руками — никогда.
- **Флаги CLI:** `parse_args` в `autopilot/cli.py` и `autopilot/data/tools/ap.py`: флаги из `VALUE_OPTS` берут следующий токен (даже начинающийся с `--`) или `--flag=value`, остальные булевы и не съедают позиционный аргумент. Новый флаг со значением добавлять в `VALUE_OPTS` в обоих местах.
- **Две реализации инструмента:** `autopilot/ap.py` + `autopilot/state.py` + `autopilot/server.py` для пакетного CLI и `autopilot/data/tools/ap.py` для проекта; менять синхронно.
- **Безопасность снимка:** `write_snapshot` экранирует `<`, `>`, `&` в `\uXXXX` и `/` в `\/`; `END` ищется после `BEGIN`; пара маркеров в странице одна.
- **Память проекта:** чужой `AGENTS.md`/`CLAUDE.md` без маркеров не перезаписывается; `CLAUDE.md` создаётся только как указатель `@AGENTS.md`.
- **Windows:** пути через `pathlib`, никаких bash-конструкций; CLI переключает stdout/stderr на UTF-8; сервер на Windows запускается с `CREATE_NO_WINDOW`/`CREATE_NEW_PROCESS_GROUP`.
- **Секреты:** `.env` не коммитить; токены не запрашивать и не писать в файлы; `debt.emptyEnv` хранит только имена переменных.
- **Публикация:** `scripts/publish.ps1` и `scripts/verify-publish.ps1` проверяют репозиторий `susotoze13-afk/autopilot`; версия дублируется в `pyproject.toml` и `autopilot/data/SKILL.md`.
