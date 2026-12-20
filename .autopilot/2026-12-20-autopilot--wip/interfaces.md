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
