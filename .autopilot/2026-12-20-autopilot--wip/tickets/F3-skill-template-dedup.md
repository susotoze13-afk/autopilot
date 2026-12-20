# F3 — Один dashboard-template.html в установленном навыке

**Требования:** R02, R03
**Зависит от:** —
**Зона:** `autopilot/install.py` · `tests/`
**Волна:** 6
**Ревью:** да — ремонт ветки
**Модель:** сильная

## Что должно заработать

`ap install-skill` копирует `dashboard-template.html` в установленный навык только туда, где его ищет `phases/0-instruments.md`, — в `phases/dashboard-template.html`. Корневая копия `dashboard-template.html` в установленной папке навыка не появляется, поэтому `find ... -name dashboard-template.html | head -1` всегда даёт путь с `/phases/` и `skillDir` вычисляется верно.

## Из брифа, дословно

> «другие продакты могли себе устанавливать и использоваить этот набор агентсчких скиллов»

## Разделы спецификации

Решение §3–4, interfaces.md «Формат навыка».

## Критерии приёмки

- [ ] `install_skill` не копирует корневой `autopilot/data/dashboard-template.html` в `<target>/dashboard-template.html`
- [ ] `<target>/phases/dashboard-template.html` присутствует после установки
- [ ] Тест проверяет отсутствие корневой копии и наличие `phases/dashboard-template.html`
- [ ] `pytest -q` проходит
