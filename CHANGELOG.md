# Changelog

Все заметные изменения проекта Autopilot. Формат основан на [Keep a Changelog](https://keepachangelog.com/ru/1.1.0/), версии — по [Semantic Versioning](https://semver.org/).

## [2.1.0] — 2026-12-20

Первая публичная публикация репозитория [susotoze13-afk/autopilot](https://github.com/susotoze13-afk/autopilot).

### Добавлено

- Python-пакет `autopilot` (`pyproject.toml`, PEP 621) с установкой из GitHub командой `pip install git+https://github.com/susotoze13-afk/autopilot.git` и для разработки — `pip install -e .`.
- CLI `ap` (алиас `autopilot` и запуск `python -m autopilot`): `init`, `stage`, `ticket`, `tickets`, `check-plan`, `set`, `add`, `coverage`, `blind`, `tests`, `ask`, `answered`, `finish`, `reopen`, `commits`, `sync`, `install-skill`.
- Команда `ap install-skill [--global]` — копирует агентский навык в `.agents/skills/autopilot` проекта или в `~/.agents/skills/autopilot`, после чего в чате доступен навык `/autopilot`.
- Состав навыка: `SKILL.md`, `phases/`, `prompts/`, `tools/`, шаблон дашборда `.autopilot/dashboard.html`.
- Документация: `README.md` (обзор, установка, быстрый старт, решение проблем) и `docs/USAGE.md` (подробное использование, команды `ap`, структура `.autopilot/`).
- Лицензия MIT (`LICENSE`).
- Скрипты публикации и проверки: `scripts/publish.ps1` и `scripts/verify-publish.ps1`.
