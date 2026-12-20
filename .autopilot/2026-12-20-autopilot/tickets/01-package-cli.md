# 01 — Каркас Python-пакета и CLI

**Требования:** R02, R02.1, R03, R03.1
**Зависит от:** —
**Зона:** `autopilot/` · `tests/` · `pyproject.toml`
**Волна:** 1
**Ревью:** да — фундамент
**Модель:** сильная

## Что должно заработать

Пакет `autopilot` устанавливается через `pip install -e .` и предоставляет команды `autopilot` и `ap`. В пустом проекте `ap init --slug demo --title "Демо"` создаёт `.autopilot/`, `state.js`, `.gitignore`, `AGENTS.md`, `CLAUDE.md`, папку прогона с `tickets/` и дашборд; повторные команды `stage`, `ticket`, `tickets`, `check-plan`, `add`, `coverage`, `ask`, `finish` работают как в существующем `ap.py`.

## Из брифа, дословно

> «другие продакты могли себе устанавливать»
> «использоваить этот набор агентсчких скиллов»

## Разделы спецификации

Истории 3–6, Решения по реализации §1–3, §6; interfaces.md «Правила проекта».

## Критерии приёмки

- [ ] `pyproject.toml` описывает пакет `autopilot` с точками входа `autopilot` и `ap`
- [ ] `pip install -e .` проходит без ошибок в чистом окружении
- [ ] `python -m autopilot --help` и `ap --help` печатают список команд
- [ ] `ap init --slug demo --title "Демо"` в пустой временной директории создаёт `.autopilot/state.js`, папку прогона и `AGENTS.md` + `CLAUDE.md`
- [ ] `ap init` не перезаписывает пользовательские `AGENTS.md`/`CLAUDE.md` без маркеров
- [ ] `ap stage manifest start`, `ap set tier=T2`, `ap add debt.assumptions "…"`, `ap finish --result "…"` обновляют `state.js`
- [ ] `pytest -q` проходит и содержит тесты на init, stage, add, finish
- [ ] `.autopilot/serve.*` добавляется в `.gitignore`
