<!-- autopilot:start -->
# Autopilot

Python-пакет с CLI (`ap`/`autopilot`) и агентский навык `/autopilot` для продуктовой сборки от брифа до работающего проекта в одном диалоге; ставится в проект пользователя и ведёт там прогон в `.autopilot/`.

Устройство и конвенции: `docs/architecture.md`.

## Команды

| Команда | Что делает |
|---------|------------|
| `pip install git+https://github.com/susotoze13-afk/autopilot.git` | Установить пакет из GitHub |
| `pip install -e .` | Editable-установка из клона репозитория |
| `ap --version` | Показать версию (`autopilot 2.1.0`); без `ap` — `python -m autopilot --version` |
| `ap --help` | Справка по командам; также `python -m autopilot --help` |
| `ap install-skill` | Скопировать навык в `.agents/skills/autopilot` текущего проекта |
| `ap install-skill --global` | Скопировать навык в `~/.agents/skills/autopilot` |
| `ap init --slug demo-app --title "Демо проект"` | Создать прогон в текущем проекте (обновляет память, дашборд, `.gitignore`, реестр) |
| `python .autopilot/ap.py <команда>` | Инструмент прогона в проекте пользователя: `stage`, `ticket`, `tickets`, `check-plan`, `coverage`, `blind`, `add`, `ask`, `finish` и др. |
| `pytest -q` | Запустить тесты (40 passed) |

## Где что

- `autopilot/cli.py` — разбор аргументов (`parse_args`, `VALUE_OPTS`), справка, команды, точки входа `ap`/`autopilot`/`python -m autopilot`.
- `autopilot/ap.py` — реализация команд прогона в пакете (`cmd_init`, `cmd_stage`, `cmd_ticket`, `cmd_finish`, …), запись блоков памяти в `AGENTS.md`/`CLAUDE.md`.
- `autopilot/state.py` — `State`, `load`/`save` для `.autopilot/state.js`, разбор `manifest.md` и `tickets/*.md`, этапы, гейты G1–G4, реестр `.autopilot/README.md`, `.gitignore`.
- `autopilot/server.py` — шаблон дашборда, снимок состояния в `dashboard.html`/`index.html`, локальный `http.server` и `serve.pid`, проверка обновления навыка.
- `autopilot/install.py` — `install_skill()`: копирует `autopilot/data/` в `.agents/skills/autopilot` проекта или глобально.
- `autopilot/data/SKILL.md`, `phases/`, `prompts/` — текст навыка и правила фаз; `data/tools/ap.py` — автономная копия CLI, которую `init` кладёт в `.autopilot/ap.py` проекта; `data/dashboard-template.html` и `data/phases/dashboard-template.html` — шаблон дашборда.
- `tests/` — pytest; `tests/conftest.py` даёт фикстуры `run_ap` (subprocess `python -m autopilot`) и `project` (временный проект после `init`).
- `scripts/publish.ps1`, `scripts/verify-publish.ps1` — публикация в GitHub и проверка свежего клона/установки.
- `docs/USAGE.md` — руководство пользователя; `docs/architecture.md` — архитектура; `docs/adr/` — принятые решения; `CONTEXT.md` — глоссарий; `CHANGELOG.md` — история версий.
- `.autopilot/` — собственный прогон репозитория; `state.js` и дашборд руками не править.

## Подводные камни

- Две реализации инструмента: пакетная (`autopilot/ap.py` + `state.py` + `server.py`) и автономная `autopilot/data/tools/ap.py` (уезжает в `.autopilot/ap.py` проекта); правки логики и `parse_args`/`VALUE_OPTS` синхронизировать в обеих.
- Новый флаг со значением добавлять в `VALUE_OPTS` в `autopilot/cli.py` и `autopilot/data/tools/ap.py`, иначе он станет булевым и не съест значение; булевы флаги следующий позиционный аргумент не потребляют.
- `install_skill` намеренно пропускает корневой `data/dashboard-template.html` и копирует только `phases/dashboard-template.html`; иначе `0-instruments.md` неверно вычисляет `skillDir`.
- Новые файлы в `autopilot/data/` нужно добавлять в `[tool.setuptools.package-data]` в `pyproject.toml`, иначе после `pip install` их не будет в пакете.
- `.autopilot/state.js` пишется только через `ap`/`ap.py`; `save()` атомарный и увеличивает `rev`; снимок в дашборде между `/*STATE-BEGIN*/` и `/*STATE-END*/` экранирует `< > & /`.
- `AUTOPILOT_TEST_DIR` задаёт корень проекта и отключает HTTP-сервер; `AUTOPILOT_NO_SERVE` отключает сервер, `CI`/`SSH_CONNECTION` — тоже; `AUTOPILOT_NO_UPDATE_CHECK=1` выключает проверку обновлений.
- `init` отказывается начинать новый прогон при незакрытом старом (нужен `--force`), а `state.js` завершённого прогона переносит в папку прогона.
- Существующие `AGENTS.md`/`CLAUDE.md` без маркеров `<!-- autopilot:start -->`/`<!-- autopilot:end -->` не перезаписываются; вне маркеров текст владельца сохраняется.
- `docs/USAGE.md` и `README.md` проверяются тестами (`test_docs_quick_start_runs_skill_before_init`, `test_skill_phases_have_no_foreign_references`) — правка быстрого старта или фаз может потребовать правки тестов.
- Windows: только `pathlib`, без bash-конструкций; CLI переключает stdout/stderr на UTF-8; `index.html` — копия, не symlink.

## Окружение

- `AUTOPILOT_TEST_DIR` — корень проекта для CLI; отключает HTTP-сервер (тестовый шов).
- `AUTOPILOT_NO_SERVE` — не поднимать дашборд-сервер.
- `AUTOPILOT_NO_UPDATE_CHECK` — не проверять обновление навыка на GitHub (`1` выключает).
- Также читаются стандартные `CI` и `SSH_CONNECTION` — при них сервер не запускается.

---

## Как здесь работает Autopilot

Сборка ведётся навыком `/autopilot`. Требования, спецификация и таски — в `.autopilot/`.
Прогресс — `.autopilot/dashboard.html`. Требование из `manifest.md` может снять
только пользователь. Прерванную сборку продолжает «продолжи автопилот».

### Правка без автопилота

Мелкий баг или доводка после сборки — обычная сессия, без прогона.

Сначала прочитай:
1. `.autopilot/PROGRESS.md` — что не доделано, известные баги, о чём договорились с пользователем.
2. Что правили после последней сборки — первая строка таблицы в «История git».
3. Только если правка их касается: почему сделано так — `docs/adr/`; что значат слова — `CONTEXT.md`;
   что именно просили — `manifest.md` в папке сборки (указана в начале `PROGRESS.md`).

После правки:
- коммит — по правилам из «История git»;
- строка в «Правки без автопилота» в `PROGRESS.md`: дата — что — почему;
- починенный пункт из «Не доделано» или «Известные баги» — удали;
- договорились с пользователем о том, что следующая сборка не должна пересматривать, —
  строка в «Договорились», его словами.

### История git

Целиком не читай — бери срез под вопрос:

| Вопрос | Команда |
|---|---|
| что правили после последней сборки | `git log --oneline "$(git log -1 --format=%h --grep='^Autopilot: сборка сдана')"..HEAD -- . ':(exclude).autopilot'` |
| всё, что делали ради требования | `git log --oneline --grep="R02"` |
| история файла | `git log --oneline -10 -- <файл>` |
| когда появился или исчез код | `git log --oneline -S "<фрагмент>"` |
| почему строка такая | `git blame -L <с>,<по> <файл>`, затем `git show <sha>` |
| что внутри коммита | `git show --stat <sha>` |

Срез длиннее ~30 коммитов — отдай его субагенту и возьми выжимку в десять строк.

Коммит: заголовок — что (`fix: даты в одном формате`), тело — почему, трейлер
`--trailer "Requirements: R02"`, если правка касается требования из `manifest.md`.
Заголовок `Autopilot: сборка сдана` пишет только автопилот — по нему находят последнюю сборку.
<!-- autopilot:end -->
