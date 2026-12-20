"""CLI Autopilot: `autopilot` / `ap` / `python -m autopilot`."""

from __future__ import annotations

import sys
from pathlib import Path

from . import __version__
from .ap import (cmd_add, cmd_ask, cmd_commits, cmd_finish, cmd_init, cmd_numbers,
                 cmd_reopen, cmd_set, cmd_stage, cmd_ticket, tests_pair)
from .server import check_update, serve, stop_later, stop_now, write_snapshot
from .state import (AutopilotError, MOVES_ON, State, audit, beat, check_plan,
                    close_passed, close_wait, die, load, log, now, project_root,
                    publish_tickets, recount, save, set_gate)

COMMANDS = [
    ("init", "начать прогон: ap init --slug <slug> --title \"…\" [--mode semi|full|interview|manual] [--depth normal|strict|deep] [--force]"),
    ("stage", "ap stage <id> [start|done|skip|fail] [--note \"причина\"] — перейти к этапу"),
    ("ticket", "ap ticket <id…> start|review|repair|done|fail|retry|reset [--tests N/M] [--commit SHA] [--note …]"),
    ("tickets", "опубликовать таски из <папка прогона>/tickets/*.md"),
    ("check-plan", "гейт G3: трасса манифест ↔ таски"),
    ("set", "ap set key=value — скалярные поля состояния, например tier=T2"),
    ("add", "ap add concerns|additions|report|debt.placeholders|debt.assumptions|debt.emptyEnv \"текст\""),
    ("coverage", "гейт G2: ap coverage found=N fixed=N deferred=N [--item \"…\"]"),
    ("blind", "гейт G4: ap blind checked=N matched=N [--mismatch \"…\"]"),
    ("tests", "последний полный прогон: ap tests ПРОШЛО/УПАЛО"),
    ("ask", "ap ask briefing|spec|plan|action|stop --note \"что ждём\" — ждём пользователя"),
    ("answered", "ответ пользователя получен"),
    ("finish", "сдать прогон: ap finish --result \"одна строка, что теперь есть\""),
    ("reopen", "вернуть сданный прогон в работу"),
    ("commits", "проверить, что коммиты сданных тасков ещё в истории"),
    ("sync", "синхронизировать дашборд и состояние (или просто `ap`)"),
    ("install-skill", "установить агентский навык в .agents/skills/autopilot; с --global — в ~/.agents/skills/autopilot"),
]

HELP_MAIN = """Autopilot — прогон product-разработки от брифа до работающего проекта.

Использование: ap <команда> [аргументы] [--no-serve] [--stop]
               python -m autopilot <команда> …

Флаги: --no-serve (не поднимать дашборд-сервер), --stop (погасить сервер),
       --check-update (сверить версию навыка), --version, --help.

Команды:
"""

HELP_EXTRA = {
    "init": (
        "ap init --slug <slug> --title \"…\" [--mode …] [--depth …] "
        "[--memory-file AGENTS.md] [--memory-owner autopilot] [--force] [--no-serve]\n"
        "Создаёт .autopilot/state.js, ap.py, папку прогона с tickets/, dashboard.html, "
        "index.html, AGENTS.md/CLAUDE.md при необходимости и строку .autopilot/serve.* в .gitignore.\n"
    ),
    "install-skill": (
        "ap install-skill [--global]\n"
        "Копирует агентский навык (SKILL.md, phases/, prompts/, tools/, "
        "dashboard-template.html) в .agents/skills/autopilot текущего проекта.\n"
        "С --global — в ~/.agents/skills/autopilot. После установки в проекте "
        "доступен навык /autopilot.\n"
    ),
}


def _reconfigure():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass


VALUE_OPTS = {
    "note", "slug", "title", "mode", "depth", "memory-file", "memory-owner",
    "skill-dir", "tests", "commit", "result", "placeholder", "brief-file",
    "repo", "branch", "remote", "description", "python", "item", "mismatch",
}


def parse_args(argv):
    """Флаги со значением берут следующий токен (даже начинающийся с --) или
    `--flag=value`; остальные флаги булевы и следующий позиционный не съедают."""
    pos, opt, multi = [], {}, {}
    i = 0
    while i < len(argv):
        a = argv[i]
        if a.startswith("--") and a != "--":
            raw = a[2:]
            if "=" in raw:
                key, val = raw.split("=", 1)
                if key in VALUE_OPTS:
                    opt[key] = val
                    multi.setdefault(key, []).append(val)
                else:
                    opt[key] = True
                i += 1
                continue
            key = raw
            if key in VALUE_OPTS:
                if i + 1 < len(argv):
                    val = argv[i + 1]
                    opt[key] = val
                    multi.setdefault(key, []).append(val)
                    i += 2
                else:
                    opt[key] = None
                    i += 1
                continue
            opt[key] = True
            i += 1
            continue
        pos.append(a)
        i += 1
    return pos, opt, multi


def help_text(command=""):
    if command in HELP_EXTRA:
        return "Использование: " + HELP_EXTRA[command]
    lines = [HELP_MAIN.rstrip("\n")]
    for name, desc in COMMANDS:
        lines.append("  %-13s %s" % (name, desc))
    return "\n".join(lines) + "\n"


def _install_skill(opt):
    try:
        from .install import install_skill
    except ModuleNotFoundError as e:
        if e.name in ("autopilot.install", "install"):
            die("команда install-skill недоступна: модуль autopilot.install не установлен")
        raise
    global_ = bool(opt.get("global"))
    if global_:
        target = Path.home() / ".agents" / "skills" / "autopilot"
    else:
        target = project_root() / ".agents" / "skills" / "autopilot"
    result = install_skill(target, global_)
    if result is None:
        return ["навык установлен: %s" % target]
    if isinstance(result, str):
        return [result]
    return list(result)


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    _reconfigure()
    if "--version" in argv:
        print("autopilot %s" % __version__)
        return 0
    argv = ["--help" if a == "-h" else a for a in argv]
    if "--stop-now" in argv:
        stop_now(project_root())
        return 0
    pos, opt, multi = parse_args(argv)
    if opt.get("help"):
        print(help_text(pos[0] if pos else ""), end="")
        return 0
    cmd = pos[0] if pos else ""
    notes = []
    try:
        if cmd == "install-skill":
            notes = _install_skill(opt)
            for line in notes:
                print("  " + (line if line.startswith("!") else "· " + line))
            return 0
        if cmd == "init":
            state, notes = cmd_init(project_root(), opt)
        else:
            root = project_root()
            state = load(root)
            if state is None:
                die("state.js ещё нет — начни с `ap init`")
            rest = pos[1:]
            if cmd not in ("", "sync", "commits"):
                # Время события ставится до команды: ей самой и ленте нужна одна метка.
                state["updatedAt"] = now()
                beat(state)
            if cmd in MOVES_ON:
                close_wait(state)
            if cmd == "stage":
                cmd_stage(state, rest, opt)
            elif cmd == "ticket":
                cmd_ticket(state, rest, opt)
            elif cmd == "tickets":
                notes.append(publish_tickets(state))
                log(state, "tickets", n=len(state.get("tickets") or []))
            elif cmd == "check-plan":
                problems = check_plan(state)
                notes += ["! " + p for p in problems] or ["G3: трасса сходится"]
                set_gate(state, "G3", not problems, problems=len(problems))
            elif cmd == "set":
                cmd_set(state, rest)
                if any(p.startswith("tier=") for p in rest):
                    log(state, "tier", v=state.get("tier"))
            elif cmd == "add":
                cmd_add(state, rest)
            elif cmd in ("coverage", "blind"):
                cmd_numbers(state, cmd, rest, multi)
            elif cmd == "tests":
                state["tests"] = tests_pair(rest[0] if rest else "")
                log(state, "tests", **state["tests"])
            elif cmd == "ask":
                cmd_ask(state, rest, opt)
            elif cmd == "answered":
                close_wait(state)
            elif cmd == "finish":
                notes = cmd_finish(state, opt)
            elif cmd == "reopen":
                cmd_reopen(state)
            elif cmd == "commits":
                notes = cmd_commits(state)
            elif cmd not in ("", "sync"):
                die("неизвестная команда %s — список по `ap --help`" % cmd)
        recount(state)
        notes = close_passed(state) + notes
        save(state)
        snap = write_snapshot(state)
        if cmd == "finish" or opt.get("stop"):
            srv = stop_later(state)
        elif opt.get("no-serve"):
            srv = "сервер не проверялся"
        else:
            srv = serve(state)
        r = state.get("requirements") or {}
        print("%s · %s · требований %s, готово %s"
              % (snap, srv, r.get("total", 0), r.get("done", 0)))
        for line in notes:
            print("  " + (line if line.startswith("!") else "· " + line))
        for line in audit(state)[:5]:
            print("  ! " + line)
        if opt.get("check-update"):
            note = check_update(state)
            if note:
                print("  ↑ " + note)
        return 0
    except AutopilotError as e:
        print("ошибка: " + str(e))
        return 1
    except SystemExit as e:
        return int(e.code or 0)
