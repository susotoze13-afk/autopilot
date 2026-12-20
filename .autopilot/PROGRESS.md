<!-- autopilot:progress -->
# Autopilot — что осталось

Последняя сборка: `.autopilot/2026-12-20-autopilot/` — публичный репозиторий `https://github.com/susotoze13-afk/autopilot` с пакетом, CLI, навыком, документацией и лицензией MIT.

## Договорились — не пересматривать

- Публичный репозиторий `susotoze13-afk/autopilot` — R01.
- Установка через `pip install git+https://github.com/susotoze13-afk/autopilot.git` и `pip install -e .` — R02.
- Лицензия MIT — R06i.

## Не доделано

—

## Известные баги

- `tests/test_state_module.py:14` — проверка роста `rev` тавтологична: тест проходит даже без роста `rev`.
- `autopilot/cli.py:12`, `autopilot/ap.py:13-20` — неиспользуемые импорты в модулях фундамента.
- `tests/test_install.py` — не покрыт отказ `install_skill` при отсутствии данных пакета.
- `scripts/verify-publish.ps1` — проверяет editable-установку, а не `pip install git+https://`; package-data в wheel не проверяется.
- Повторная установка навыка поверх старой версии не удаляет оставшуюся корневую копию `dashboard-template.html` (чистые установки исправлены в F3).

## Правки без автопилота

<!-- дата — что — почему; пишет обычная сессия, следующая сборка разбирает -->
