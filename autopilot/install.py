"""Установка агентского навыка Autopilot в проект или глобальную папку навыков.

Навык лежит рядом с пакетом в `autopilot/data/`: SKILL.md, phases/, prompts/,
tools/, dashboard-template.html. Копирование обновляет файлы навыка и не
удаляет пользовательские файлы из целевой папки.
"""

from __future__ import annotations

import shutil
from pathlib import Path

from .state import AutopilotError, project_root

DATA_DIR = Path(__file__).resolve().parent / "data"
SKIP_DIRS = {"__pycache__"}
# Корневая копия шаблона не нужна в установленном навыке: phases/0-instruments.md
# ищет phases/dashboard-template.html, а корневая ломает вычисление skillDir.
SKIP_ROOT_FILES = {"dashboard-template.html"}
REQUIRED = ("SKILL.md", "dashboard-template.html", "phases", "prompts", "tools")


def _copy_file(src: Path, dest: Path) -> int:
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dest)
    return 1


def _copy_tree(src: Path, dest: Path) -> int:
    copied = 0
    dest.mkdir(parents=True, exist_ok=True)
    for item in sorted(src.rglob("*")):
        rel = item.relative_to(src)
        if any(part in SKIP_DIRS for part in rel.parts):
            continue
        if item.is_file() and item.suffix != ".pyc":
            copied += _copy_file(item, dest / rel)
    return copied


def install_skill(target=None, global_=False):
    """Скопировать навык в target (по умолчанию `.agents/skills/autopilot`)."""
    if target is None:
        base = Path.home() if global_ else project_root()
        target = base / ".agents" / "skills" / "autopilot"
    target = Path(target).expanduser().resolve()

    src = Path(DATA_DIR)
    missing = [name for name in REQUIRED if not (src / name).exists()]
    if not src.is_dir() or missing:
        raise AutopilotError(
            "данные навыка не найдены в %s%s"
            % (src, (": нет " + ", ".join(missing)) if missing else "")
        )

    copied = 0
    for entry in sorted(src.iterdir()):
        if entry.name in SKIP_DIRS or entry.suffix == ".pyc":
            continue
        if entry.is_file() and entry.name in SKIP_ROOT_FILES:
            continue
        if entry.is_dir():
            copied += _copy_tree(entry, target / entry.name)
        elif entry.is_file():
            copied += _copy_file(entry, target / entry.name)

    where = "глобально" if global_ else "в проект"
    return [
        "навык установлен %s: %s" % (where, target),
        "файлов скопировано: %d" % copied,
    ]
