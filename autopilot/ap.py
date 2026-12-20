"""Команды прогона Autopilot: init, stage, ticket, add, coverage, finish и др.

Адаптированная под пакет версия исходного tools/ap.py: логика состояния и
дашборда живёт в autopilot.state и autopilot.server, а этот модуль выполняет
команды и остаётся совместимой точкой входа (`python -m autopilot.ap`).
"""

from __future__ import annotations

import re
import shutil
import subprocess
from pathlib import Path

from .server import (check_update, copy_dashboard, serve, stop_later, stop_now,
                     write_snapshot)
from .state import (LISTS, MOVES_ON, ORDER, TICKET_STATUSES, WAIT_KINDS, State,
                    audit, beat, check_plan, close_passed, close_wait, die,
                    ensure_gitignore, fresh_state, git_mv, load, log,
                    manifest_rows, manifest_update, now, project_root,
                    publish_tickets, recount, register_row, save, set_gate,
                    stage)

MARK_START = "<!-- autopilot:start -->"
MARK_END = "<!-- autopilot:end -->"


# ── память проекта (AGENTS.md / CLAUDE.md) ──────────────────────────────────

def agents_block(title, slug):
    return f"""{MARK_START}
# {title}

Проект `{slug}`. Память проекта ведёт Autopilot.

## Команды

| Команда | Что делает |
|---------|------------|
| `<установка>` | Установить зависимости |
| `<запуск>` | Запустить локально |
| `<проверка>` | Тесты, типы и линтер одной командой |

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
{MARK_END}"""


def _read(path):
    try:
        return path.read_text(encoding="utf-8")
    except OSError:
        return None


def detect_memory(root):
    """Какой файл памяти ведёт прогон: (имя, владелец) по правилам фазы 0-memory."""
    agents = root / "AGENTS.md"
    claude = root / "CLAUDE.md"
    a = _read(agents)
    c = _read(claude)
    pointer = c is not None and c.strip() == "@AGENTS.md"
    if a is not None and MARK_START in a:
        return "AGENTS.md", "autopilot"
    if c is not None and not pointer and MARK_START in c:
        return "CLAUDE.md", "autopilot"
    if c is not None and not pointer:
        return "CLAUDE.md", "user"
    if a is not None:
        return "AGENTS.md", "user"
    return "AGENTS.md", "autopilot"


def setup_memory(root, title, slug, opt, notes):
    """Создать или обновить память проекта, никогда не перезаписывая чужой файл
    без маркеров. Возвращает (memoryFile, memoryOwner)."""
    detected_file, detected_owner = detect_memory(root)
    mf = opt.get("memory-file") if isinstance(opt.get("memory-file"), str) else None
    owner = opt.get("memory-owner") if isinstance(opt.get("memory-owner"), str) else None
    mf = mf if mf in ("AGENTS.md", "CLAUDE.md") else detected_file
    owner = owner if owner in ("autopilot", "user") else detected_owner
    target = root / mf
    block = agents_block(title, slug)
    if owner == "autopilot":
        existing = _read(target)
        if existing is None:
            target.write_text(block + "\n", encoding="utf-8")
        elif MARK_START not in existing or MARK_END not in existing:
            owner = "user"
            notes.append("память проекта — %s: файл без маркеров, не трогаю" % mf)
        else:
            i, j = existing.find(MARK_START), existing.find(MARK_END)
            if j < i:
                owner = "user"
                notes.append("память проекта — %s: маркеры не в порядке, не трогаю" % mf)
            else:
                new = existing[:i] + block + existing[j + len(MARK_END):]
                if new != existing:
                    target.write_text(new, encoding="utf-8")
    else:
        notes.append("память проекта — %s: твой файл, не трогаю" % mf)
    if mf == "AGENTS.md" and not (root / "CLAUDE.md").exists():
        (root / "CLAUDE.md").write_text("@AGENTS.md\n", encoding="utf-8")
    notes.append("память проекта: %s" % mf)
    return mf, owner


# ── разбор значений ─────────────────────────────────────────────────────────

def tests_pair(v):
    m = re.match(r"^\s*(\d+)\s*(?:/\s*(\d+))?\s*$", str(v))
    if not m:
        die("тесты пишутся как ПРОШЛО/УПАЛО, например 34/0")
    return {"passed": int(m.group(1)), "failed": int(m.group(2) or 0)}


# ── команды ─────────────────────────────────────────────────────────────────

def cmd_init(root, opt):
    root = project_root(root)
    if not opt.get("slug"):
        die("init требует --slug")
    old = load(root)
    notes = []
    if old and not old.get("finishedAt") and not opt.get("force"):
        die("идёт прогон %s — это продолжение, а не новый прогон (или --force)"
            % old.get("dir"))
    if old and old.get("dir") and (root / ".autopilot" / old["dir"]).is_dir():
        dst = "%s/state.js" % old["dir"]
        if git_mv(old, "state.js", dst):
            notes.append("прошлый прогон убран в архив: .autopilot/%s" % dst)
    state = State(fresh_state(opt), root)
    mf, owner = setup_memory(root, state["title"], state["slug"], opt, notes)
    state["memoryFile"] = mf
    state["memoryOwner"] = owner
    log(state, "init")
    (state.run_dir / "tickets").mkdir(parents=True, exist_ok=True)
    if not copy_dashboard(state):
        notes.append("! шаблон дашборда не найден в пакете — dashboard.html не создан")
    tool_src = Path(__file__).resolve().parent / "data" / "tools" / "ap.py"
    try:
        shutil.copyfile(tool_src, state.autopilot_dir / "ap.py")
    except OSError:
        notes.append("! не смог скопировать ap.py в .autopilot/")
    save(state)
    write_snapshot(state)
    ensure_gitignore(root)
    register_row(state, "в работе", None)
    notes.append("папка прогона: .autopilot/%s" % state["dir"])
    return state, notes


def cmd_stage(state, pos, opt):
    if not pos:
        die("stage <id> [done|skip|fail] [--note …]")
    sid, action = pos[0], (pos[1] if len(pos) > 1 else "start")
    if sid not in ORDER:
        die("этапы: " + ", ".join(ORDER))
    s = stage(state, sid)
    t = now()
    if action == "start":
        s["status"] = "active"
        s.setdefault("startedAt", t)
        s.pop("finishedAt", None)
    elif action == "done":
        s["status"] = "done"
        s.setdefault("startedAt", t)
        s["finishedAt"] = t
    elif action in ("skip", "fail"):
        if not opt.get("note"):
            die("%s требует --note с причиной" % action)
        s["status"] = "skipped" if action == "skip" else "failed"
        s.setdefault("startedAt", t)
        s["finishedAt"] = t
    else:
        die("действие этапа: start | done | skip | fail")
    if isinstance(opt.get("note"), str):
        s["note"] = opt["note"]
    if sid == "spec" and action in ("start", "done"):
        from .state import manifest_table
        rows = [r for r in manifest_table(state) or [] if not r["id"].startswith("D")]
        if rows:
            n = sum(1 for r in rows if r["status"] == "open")
            set_gate(state, "G1", n == 0, open=n, total=len(rows))
    log(state, "stage", id=sid, act=action,
        note=opt["note"] if action in ("skip", "fail")
        and isinstance(opt.get("note"), str) else None)


def close_requirements(state, tk, opt, t):
    """Требование закрыто, когда закрыты все таски, где оно названо. --placeholder R05
    помечает его заглушкой вместо done."""
    ph = set(re.findall(r"[RGD]\d+[a-z]?", str(opt.get("placeholder") or "")))
    rows = dict(manifest_rows(state) or [])
    tickets = state.get("tickets") or []
    changes = {}
    for r in {x.split(".")[0] for x in tk.get("requirements", [])}:
        if rows.get(r) not in ("in-ticket", "in-spec", "open"):
            continue
        holders = [x for x in tickets
                   if r in {y.split(".")[0] for y in x.get("requirements", [])}]
        if all(x is tk or x.get("status") == "done" for x in holders):
            changes[r] = ("placeholder" if r in ph else "done",
                          (opt.get("commit")[:7]
                           if isinstance(opt.get("commit"), str) else None))
    manifest_update(state, changes)


def cmd_ticket(state, pos, opt):
    acts = [p for p in pos if p in TICKET_STATUSES]
    ids = [p for p in pos if p not in TICKET_STATUSES]
    if len(acts) != 1 or not ids:
        die("ticket <id…> start|review|repair|done|fail|retry|reset")
    act = acts[0]
    known = {t["id"]: t for t in state.get("tickets") or []}
    t = now()
    for i in ids:
        tk = known.get(i)
        if tk is None:
            die("таска %s нет — сначала `ap tickets`" % i)
        tk["status"] = TICKET_STATUSES[act]
        if act == "start":
            tk.setdefault("startedAt", t)
            tk.pop("finishedAt", None)
        elif act == "retry":
            tk["retries"] = tk.get("retries", 0) + 1
            tk["startedAt"] = tk.get("startedAt") or t
        elif act == "repair":
            tk["repairs"] = tk.get("repairs", 0) + 1
            if isinstance(opt.get("note"), str):
                tk.setdefault("repairFindings", []).append(opt["note"])
        elif act in ("done", "fail"):
            tk.setdefault("startedAt", t)
            tk["finishedAt"] = t
            if act == "fail" and isinstance(opt.get("note"), str):
                tk.setdefault("concerns", []).append(opt["note"])
        elif act == "reset":
            for k in ("startedAt", "finishedAt"):
                tk.pop(k, None)
        if act == "done":
            close_requirements(state, tk, opt, t)
        if opt.get("tests"):
            tk["tests"] = tests_pair(opt["tests"])
            state["tests"] = tk["tests"]
        if isinstance(opt.get("commit"), str):
            tk["commit"] = opt["commit"][:12]
    log(state, "ticket", ids=ids, act=act,
        tests=tests_pair(opt["tests"]) if opt.get("tests") else None,
        note=opt["note"] if act in ("repair", "fail")
        and isinstance(opt.get("note"), str) else None)


def cmd_set(state, pos):
    for p in pos:
        k, _, v = p.partition("=")
        if not _ or k in ("stages", "tickets", "requirements"):
            die("set key=value (скалярные поля верхнего уровня)")
        state[k] = None if v in ("", "null") else v


def cmd_add(state, pos):
    if len(pos) < 2 or pos[0] not in LISTS:
        die("add <%s> \"текст\"" % "|".join(sorted(LISTS)))
    key, vals = pos[0], pos[1:]
    if key.startswith("debt."):
        tgt = state.setdefault("debt", {}).setdefault(key[5:], [])
    else:
        tgt = state.setdefault(key, [])
    fresh = [v for v in vals if v not in tgt]
    tgt.extend(dict.fromkeys(fresh))
    if fresh:
        log(state, "add", key=key, n=len(fresh))


def cmd_numbers(state, name, pos, multi):
    d = {}
    for p in pos:
        k, _, v = p.partition("=")
        d[k] = int(v) if v.isdigit() else v
    if name == "blind":
        d["mismatches"] = multi.get("mismatch", [])
        state[name] = d
        set_gate(state, "G4", not d["mismatches"], checked=d.get("checked"),
                 matched=d.get("matched"))
    else:
        d["items"] = multi.get("item", [])
        state[name] = d
        num = lambda k: d.get(k) if isinstance(d.get(k), int) else 0
        set_gate(state, "G2", num("found") <= num("fixed") + num("deferred"),
                 found=num("found"), fixed=num("fixed"), deferred=num("deferred"))


def cmd_ask(state, pos, opt):
    """Сборка ждёт пользователя: раунд брифинга, ручной гейт, вопрос перед необратимым."""
    kind = pos[0] if pos else ""
    if kind not in WAIT_KINDS:
        die("ask <%s> --note \"что ждём, одной строкой\"" % "|".join(WAIT_KINDS))
    w = state.get("waiting")
    if w and w.get("kind") != kind:
        close_wait(state)
        w = None
    note = opt.get("note") if isinstance(opt.get("note"), str) else None
    state["waiting"] = {"kind": kind, "since": w["since"] if w else state["updatedAt"],
                        "note": note}
    log(state, "ask", kind=kind, note=note)


def cmd_finish(state, opt):
    t = now()
    notes = []
    for s in state.get("stages") or []:
        if s.get("status") in ("active", "pending") and s.get("id") == "final":
            s["status"], s["finishedAt"] = "done", t
            s.setdefault("startedAt", t)
        elif s.get("status") == "active":
            s["status"], s["finishedAt"] = "done", t
        elif s.get("status") == "pending":
            s["status"], s["note"], s["finishedAt"] = "skipped", s.get("note") or "не понадобился", t
    for tk in state.get("tickets") or []:
        if tk.get("status") in ("in-progress", "review", "repair", "pending"):
            notes.append("! таск %s закрыт незавершённым (%s)" % (tk["id"], tk["status"]))
    d = state.get("dir") or ""
    if d.endswith("--wip"):
        new = d[: -len("--wip")]
        if (state.autopilot_dir / new).exists():
            notes.append("! папка %s уже есть — оставляю %s" % (new, d))
        elif git_mv(state, d, new):
            state["dir"] = new
            notes.append("папка прогона: .autopilot/%s" % new)
        else:
            notes.append("! не смог переименовать %s — оставляю как есть" % d)
    state["finishedAt"] = t
    state["result"] = opt.get("result") if isinstance(opt.get("result"), str) else None
    register_row(state, "сдан", state["result"])
    log(state, "finish", result=state["result"])
    return notes


def cmd_reopen(state):
    """Второй бриф в сданном прогоне: фазы 1–8 идут заново, прежние таски остаются."""
    d = state.get("dir") or ""
    if not d.endswith("--wip") and git_mv(state, d, d + "--wip"):
        state["dir"] = d + "--wip"
    state["finishedAt"] = None
    state["blind"] = None
    for s in state.get("stages") or []:
        if s.get("id") != "preflight":
            for k in ("startedAt", "finishedAt", "note"):
                s.pop(k, None)
            s["status"] = "pending"
    stage(state, "manifest").update(status="active", startedAt=now())
    state["result"] = None
    state["gates"] = {}
    register_row(state, "в работе", None)
    log(state, "reopen")


def cmd_commits(state):
    """Возобновление верит state.js, а история могла уйти из-под него: reset, rebase,
    другая ветка. Сданный таск, чьего коммита нет в HEAD, — строка «!»."""
    notes = []
    for tk in state.get("tickets") or []:
        c = tk.get("commit")
        if tk.get("status") != "done" or not c:
            continue
        try:
            r = subprocess.run(["git", "-C", str(state.root), "merge-base",
                                "--is-ancestor", c, "HEAD"], capture_output=True)
        except OSError:
            r = None
        if r is None or r.returncode:
            notes.append("! таск %s: коммита %s нет в истории — `ap ticket %s reset`"
                         % (tk["id"], c, tk["id"]))
    return notes or ["коммиты сданных тасков на месте"]


def main(argv=None):
    from .cli import main as cli_main
    return cli_main(argv)


if __name__ == "__main__":
    raise SystemExit(main())
