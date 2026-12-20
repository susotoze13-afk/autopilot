# 02 — Установка агентского навыка

**Требования:** R02, R03
**Зависит от:** 01
**Зона:** `autopilot/install.py` · `autopilot/data/` · `tests/test_install.py`
**Волна:** 2
**Ревью:** нет
**Модель:** обычная

## Что должно заработать

Команда `ap install-skill` копирует `SKILL.md`, `phases/`, `prompts/`, `tools/`, `dashboard-template.html` из данных пакета в `.agents/skills/autopilot` текущего проекта; с флагом `--global` — в `~/.agents/skills/autopilot`. После этого агент в проекте видит навык `/autopilot`.

## Из брифа, дословно

> «другие продакты могли себе устанавливать и использоваить этот набор агентсчких скиллов»

## Разделы спецификации

Истории 3, 5, 8, Решения по реализации §3–4; interfaces.md «Формат навыка».

## Критерии приёмки

- [ ] `ap install-skill` в проекте создаёт `.agents/skills/autopilot/SKILL.md`, `phases/`, `prompts/`, `tools/`
- [ ] `ap install-skill --global` создаёт те же файлы в `~/.agents/skills/autopilot`
- [ ] повторная установка безопасна и обновляет файлы, не удаляя пользовательские
- [ ] `python -m autopilot install-skill --help` объясняет назначение команды
- [ ] тесты во временной директории проверяют локальную и глобальную установку (с подменой HOME)
- [ ] `pytest -q` проходит
