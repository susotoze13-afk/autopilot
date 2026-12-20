"""Состояние прогона Autopilot: state.js, манифест, таски, этапы.

Агент не правит .autopilot/state.js руками. Каждое событие прогона — вызов CLI.
Здесь живут чтение/запись состояния, разбор manifest.md и тасок, гейты G1–G4.
"""

from __future__ import annotations

import datetime as dt
import glob
import json
import os
import re
import subprocess
from pathlib import Path

BEGIN, END = "/*STATE-BEGIN*/", "/*STATE-END*/"
BEATS_KEPT = 2000
LOG_KEPT = 300
QUOTE_MAX = 240
WAIT_KINDS = ("briefing", "spec", "plan", "action", "stop")
# Команды, которые значат «работа пошла дальше»: ожидание пользователя ими закрывается,
# даже если `answered` забыли.
MOVES_ON = {"stage", "ticket", "tickets", "check-plan", "coverage", "blind",
            "tests", "finish", "reopen"}
ORDER = ["preflight", "manifest", "briefing", "spec", "plan", "build", "review", "final"]
# Этап, чей результат лежит на диске, пройден — даже если его забыли отметить.
ARTIFACT = {"manifest": "manifest.md", "spec": "spec.md", "plan": "tickets/*.md"}
TICKET_STATUSES = {"start": "in-progress", "review": "review", "repair": "repair",
                   "done": "done", "fail": "failed", "retry": "in-progress",
                   "reset": "pending"}
LISTS = {"concerns", "additions", "report", "debt.placeholders",
         "debt.assumptions", "debt.emptyEnv"}
STATUS_KEY = {"done": "done", "in-ticket": "inTicket", "in-spec": "inSpec",
              "placeholder": "placeholder", "deferred": "deferred", "dropped": "dropped"}
ROW_ID = re.compile(r"^[RGD]\d+[a-z]?$")
PIPE = re.compile(r"(?<!\\)\|")          # «\|» внутри цитаты — не граница колонки
FIELD = re.compile(r"^\*\*([^*:]+):?\*\*:?\s*(.*)$")


class AutopilotError(Exception):
    """Ошибка команды: CLI печатает «ошибка: …» и возвращает код 1."""


def die(msg):
    raise AutopilotError(msg)


def now():
    return dt.datetime.now().astimezone().replace(microsecond=0).isoformat()


def project_root(root=None) -> Path:
    """Корень проекта: явный аргумент, AUTOPILOT_TEST_DIR или текущая директория."""
    if root is not None:
        return Path(root).expanduser().resolve()
    env = os.environ.get("AUTOPILOT_TEST_DIR")
    if env:
        p = Path(env).expanduser().resolve()
        if p.name == ".autopilot":
            p = p.parent
        return p
    return Path.cwd().resolve()


class State(dict):
    """Состояние прогона (содержимое state.js) плюс пути проекта."""

    def __init__(self, data=None, root=None):
        super().__init__(data or {})
        self.root = project_root(root)
        self.autopilot_dir = self.root / ".autopilot"

    @property
    def state_file(self) -> Path:
        return self.autopilot_dir / "state.js"

    @property
    def page_file(self) -> Path:
        return self.autopilot_dir / "dashboard.html"

    @property
    def readme_file(self) -> Path:
        return self.autopilot_dir / "README.md"

    @property
    def pid_file(self) -> Path:
        return self.autopilot_dir / "serve.pid"

    @property
    def log_file(self) -> Path:
        return self.autopilot_dir / "serve.log"

    @property
    def run_dir(self) -> Path:
        d = self.get("dir")
        return self.autopilot_dir / d if d else self.autopilot_dir

    def save(self) -> None:
        save(self)


def load(root=None):
    """Прочитать .autopilot/state.js. None — если прогона ещё нет."""
    root = project_root(root)
    path = root / ".autopilot" / "state.js"
    try:
        raw = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return None
    first = raw.split("\n", 1)[0]
    body = raw.split("=", 1)[1] if "=" in first else raw
    try:
        data = json.loads(body.strip().rstrip(";"))
    except json.JSONDecodeError as e:
        die("state.js не разбирается (строка %d: %s) — перезапиши его командой init "
            "или поправь строку" % (e.lineno, e.msg))
    return State(data, root)


def save(state) -> None:
    """Записать state.js атомарно; rev растёт, чтобы дашборд перерисовался."""
    if not isinstance(state, State):
        state = State(state, getattr(state, "root", None))
    state["rev"] = (state.get("rev") or 0) + 1
    state.autopilot_dir.mkdir(parents=True, exist_ok=True)
    tmp = state.state_file.with_name("state.js.tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        f.write("window.STATE =\n" + json.dumps(state, ensure_ascii=False, indent=2) + "\n")
    os.replace(tmp, state.state_file)


def beat(state):
    """Журнал пульса: каждое событие оставляет метку рабочего времени."""
    beats = state.setdefault("beats", [])
    if state["updatedAt"] not in beats:
        beats.append(state["updatedAt"])
    del beats[:-BEATS_KEPT]


def log(state, event, **kw):
    """Лента событий для дашборда."""
    entry = {"t": state["updatedAt"], "k": event}
    entry.update({k: v for k, v in kw.items() if v not in (None, "", [])})
    state.setdefault("log", []).append(entry)
    del state["log"][:-LOG_KEPT]


def set_gate(state, g, ok, **kw):
    """Гейт решается событием, которое его проверяет: G1 спецификация, G2 coverage,
    G3 check-plan, G4 blind. Повторная проверка перезаписывает."""
    rec = {"ok": bool(ok), "at": state["updatedAt"]}
    rec.update({k: v for k, v in kw.items() if v is not None})
    state.setdefault("gates", {})[g] = rec
    log(state, "gate", g=g, ok=bool(ok), **kw)


def close_wait(state):
    """Ожидание пользователя кончилось: интервал уходит в waits."""
    w = state.get("waiting")
    if not w:
        return
    state.setdefault("waits", []).append({"kind": w.get("kind"), "from": w.get("since"),
                                          "to": state["updatedAt"]})
    state["waiting"] = None
    log(state, "answered", kind=w.get("kind"))


def fresh_state(a):
    t = now()
    return {
        "version": 2,
        "slug": a["slug"], "dir": "%s-%s--wip" % (t[:10], a["slug"]),
        "title": a.get("title") or a["slug"],
        "mode": a.get("mode") or "semi", "depth": a.get("depth") or "normal",
        "tier": None, "briefFile": a.get("brief-file"),
        "memoryFile": a.get("memory-file") or "AGENTS.md",
        "memoryOwner": a.get("memory-owner") or "autopilot",
        "skillDir": a.get("skill-dir"), "baseCommit": None,
        "startedAt": t, "updatedAt": t, "finishedAt": None,
        "stages": [{"id": "preflight", "status": "active", "startedAt": t}]
                  + [{"id": s, "status": "pending"} for s in ORDER[1:]],
        "requirements": {"total": 0, "done": 0, "inTicket": 0, "inSpec": 0,
                         "placeholder": 0, "deferred": 0, "dropped": 0},
        "tickets": [], "tests": None,
        "debt": {"placeholders": [], "assumptions": [], "emptyEnv": []},
        "additions": [], "coverage": None, "concerns": [], "blind": None, "beats": [t],
        "rev": 0, "waiting": None, "waits": [], "log": [], "reqList": [], "gates": {},
        "result": None,
    }


# ── манифест и таски ────────────────────────────────────────────────────────

def cells_of(line):
    return PIPE.split(line.strip().strip("|"))


def plain(cell):
    """Ячейка манифеста как текст для страницы: без разметки, «\\|» — обратно в «|»."""
    t = re.sub(r"\*+|`", "", cell.replace("\\|", "|")).strip()
    return t if len(t) <= QUOTE_MAX else t[:QUOTE_MAX - 1].rstrip() + "…"


def manifest_table(state):
    """Строки manifest.md: ID, цитата, статус, основание."""
    try:
        text = (state.run_dir / "manifest.md").read_text(encoding="utf-8")
    except OSError:
        return None
    rows = []
    for line in text.splitlines():
        raw = cells_of(line)
        cells = [c.strip().strip("`*") for c in raw]
        if len(cells) >= 3 and ROW_ID.match(cells[0]):
            rows.append({"id": cells[0], "text": plain(raw[1]) if len(raw) > 1 else "",
                         "status": cells[2].split()[0].lower() if cells[2] else "open",
                         "why": plain(raw[3]) if len(raw) > 3 else ""})
    return rows


def manifest_rows(state):
    """[(id, status)] из таблицы manifest.md."""
    rows = manifest_table(state)
    return None if rows is None else [(r["id"], r["status"]) for r in rows]


def manifest_routing(state):
    """Раздел ## Product-Engineering routing из manifest.md или None."""
    try:
        text = (state.run_dir / "manifest.md").read_text(encoding="utf-8")
    except OSError:
        return None
    in_section = False
    items = []
    for line in text.splitlines():
        if line.startswith("## "):
            if in_section:
                break
            if line.strip() == "## Product-Engineering routing":
                in_section = True
                continue
        if in_section:
            stripped = line.strip()
            if stripped.startswith("- "):
                items.append(stripped[2:].strip())
            elif stripped:
                items.append(stripped)
    if not items:
        return None
    out = {"items": items}
    for it in items:
        if ":" in it:
            k, v = it.split(":", 1)
            out[k.strip().lower().replace(" ", "_")] = v.strip().strip("`")
    return out


def recount(state):
    table = manifest_table(state)
    if table is None:
        return
    state["reqList"] = [
        dict({"id": r["id"], "text": r["text"], "status": r["status"]},
             **({"why": r["why"]} if r["status"] in ("placeholder", "deferred", "dropped")
                and r["why"] not in ("", "—", "-") else {}))
        for r in table if not r["id"].startswith("D")
    ]
    rows = [(r["id"], r["status"]) for r in table]
    rows = [(i, st) for i, st in rows if not i.startswith("D")]
    r = {"total": len(rows), "done": 0, "inTicket": 0, "inSpec": 0,
         "placeholder": 0, "deferred": 0, "dropped": 0}
    for _, st in rows:
        if st in STATUS_KEY:
            r[STATUS_KEY[st]] += 1
    state["requirements"] = r
    routing = manifest_routing(state)
    if routing:
        state["peRouting"] = routing
    else:
        state.pop("peRouting", None)


def manifest_update(state, changes):
    """Переписывает статус и «Где» у строк манифеста: {id: (статус, где)}."""
    path = state.run_dir / "manifest.md"
    try:
        lines = path.read_text(encoding="utf-8").split("\n")
    except OSError:
        return []
    touched = []
    for n, line in enumerate(lines):
        if not line.lstrip().startswith("|"):
            continue
        cells = cells_of(line)
        rid = cells[0].strip().strip("`*") if cells else ""
        if rid not in changes or len(cells) < 3:
            continue
        status, where = changes[rid]
        cells[2] = " %s " % status
        if where and len(cells) >= 5:
            cur = cells[4].strip()
            cells[4] = " %s " % (where if cur in ("", "—", "-") else
                                 cur if where in cur else "%s → %s" % (cur, where))
        lines[n] = "|" + "|".join(cells) + "|"
        touched.append(rid)
    if touched:
        path.write_text("\n".join(lines), encoding="utf-8")
    return touched


def parse_ticket(path):
    text = Path(path).read_text(encoding="utf-8")
    base = Path(path).name
    tid = re.match(r"(\w+?)[-_.]", base)
    tid = tid.group(1) if tid else base[:2]
    title = ""
    f = {}
    for line in text.splitlines():
        s = line.strip()
        if not title and s.startswith("# "):
            title = re.sub(r"^#\s*\w+\s*[—–-]\s*", "", s).strip() or s[2:]
        m = FIELD.match(s)
        if m:
            f[m.group(1).strip().lower()] = m.group(2).strip()

    def ids(v):
        return [x for x in re.findall(r"[A-Za-z]*\d+[a-z]?(?:\.\d+)?", v or "")]

    def get(*names):
        for n in names:
            if n in f:
                return f[n]
        return ""

    wave = re.search(r"\d+", get("волна", "wave"))
    return {
        "id": tid, "title": title,
        "requirements": ids(get("требования", "requirements")),
        "blockedBy": [x.zfill(2) for x in re.findall(r"\d+", get("зависит от", "blocked by"))],
        "wave": int(wave.group()) if wave else None,
        "zone": re.findall(r"`([^`]+)`", get("зона", "zone")),
        "review": get("ревью", "review") or None,
        "model": get("модель", "model") or None,
    }


def publish_tickets(state):
    files = sorted(glob.glob(str(state.run_dir / "tickets" / "*.md")))
    if not files:
        return "в %s/tickets/ нет файлов" % state.get("dir")
    old = {t["id"]: t for t in state.get("tickets") or []}
    out = []
    for p in files:
        t = parse_ticket(p)
        prev = old.get(t["id"], {})
        for k in ("status", "startedAt", "finishedAt", "retries", "repairs",
                  "repairFindings", "tests", "commit", "concerns"):
            if k in prev:
                t[k] = prev[k]
        t.setdefault("status", "pending")
        t.setdefault("retries", 0)
        t.setdefault("repairs", 0)
        out.append(t)
    state["tickets"] = out
    rows = dict(manifest_rows(state) or [])
    where = {}
    for t in out:
        for r in {x.split(".")[0] for x in t["requirements"]}:
            where.setdefault(r, []).append("T" + t["id"])
    moved = manifest_update(state, {r: ("in-ticket", ", ".join(w)) for r, w in where.items()
                                    if rows.get(r) == "in-spec"})
    return "тасков опубликовано: %d%s" % (
        len(out), (" · в манифесте in-ticket: %d" % len(moved)) if moved else "")


def check_plan(state):
    """G3 механически: каждое живое требование — в таске, каждый таск — от требования,
    у каждого таска зона и волна, в одной волне зоны не пересекаются."""
    problems = []
    rows = manifest_rows(state) or []
    publish_tickets(state)
    tickets = state.get("tickets") or []
    named = {r for t in tickets for r in t["requirements"]}
    base = {r.split(".")[0] for r in named}
    for rid, st in rows:
        if st in ("in-spec", "in-ticket", "placeholder") and not rid.startswith("D") \
                and rid not in base:
            problems.append("требование %s (%s) не попало ни в один таск" % (rid, st))
    known = {rid for rid, _ in rows}
    ids = {t["id"] for t in tickets}
    for t in tickets:
        own = [r for r in t["requirements"] if r.split(".")[0][:1] in "RGD"]
        if not t["requirements"]:
            problems.append("таск %s ни к чему не привязан — работа, которую никто не заказывал"
                            % t["id"])
        for r in own:
            if r.split(".")[0] not in known:
                problems.append("таск %s ссылается на %s, которого нет в манифесте"
                                % (t["id"], r))
        if not t["zone"]:
            problems.append("у таска %s нет зоны" % t["id"])
        if t["wave"] is None:
            problems.append("у таска %s нет волны" % t["id"])
        for b in t["blockedBy"]:
            if b not in ids:
                problems.append("таск %s зависит от несуществующего %s" % (t["id"], b))
    wave_of = {t["id"]: t["wave"] for t in tickets}
    for t in tickets:
        need = 1 + max([wave_of.get(b) or 0 for b in t["blockedBy"]] or [0])
        if t["wave"] is not None and t["wave"] < need:
            problems.append("таск %s в волне %s, но его зависимости позволяют не раньше %d"
                            % (t["id"], t["wave"], need))
    for i, a in enumerate(tickets):
        for b in tickets[i + 1:]:
            if a["wave"] is None or a["wave"] != b["wave"]:
                continue
            for za in a["zone"]:
                for zb in b["zone"]:
                    x, y = za.rstrip("/") + "/", zb.rstrip("/") + "/"
                    if x.startswith(y) or y.startswith(x):
                        problems.append("таски %s и %s в одной волне пишут в %s"
                                        % (a["id"], b["id"],
                                           za if len(za) >= len(zb) else zb))
    return problems


# ── этапы ───────────────────────────────────────────────────────────────────

def stage(state, sid):
    for s in state.get("stages") or []:
        if s.get("id") == sid:
            return s
    s = {"id": sid, "status": "pending"}
    state.setdefault("stages", []).append(s)
    return s


def close_passed(state):
    """Инвариант: раньше открытого этапа не бывает другого открытого. Прошлый
    закрывается временем открытия ближайшего следующего. Этап, который прогон
    проскочил, не отметив, закрывается, если его файл лежит на диске."""
    rank = {v: i for i, v in enumerate(ORDER)}
    stages = [s for s in state.get("stages") or [] if s.get("id") in rank]
    live = [s for s in stages if s.get("status") == "active"]
    closed = []
    for s in live:
        later = sorted(o["startedAt"] for o in live
                       if rank[o["id"]] > rank[s["id"]] and o.get("startedAt"))
        if later:
            s["status"], s["finishedAt"] = "done", later[0]
            closed.append("%s закрыт (%s)" % (s["id"], later[0][11:19]))
    reached = [rank[s["id"]] for s in stages if s.get("status") in ("active", "done")]
    if not reached:
        return closed
    edge = max(reached)
    for s in stages:
        art = ARTIFACT.get(s["id"])
        if s.get("status") != "pending" or rank[s["id"]] >= edge or not art \
                or not state.get("dir"):
            continue
        if glob.glob(str(state.run_dir / art)):
            nxt = [o["startedAt"] for o in stages
                   if rank[o["id"]] > rank[s["id"]] and o.get("startedAt")]
            when = min(nxt) if nxt else state.get("updatedAt")
            s["status"], s["startedAt"], s["finishedAt"] = "done", s.get("startedAt") or when, when
            closed.append("%s отмечен пройденным по файлу %s" % (s["id"], art))
    return closed


def audit(state):
    out = []
    rank = {v: i for i, v in enumerate(ORDER)}
    stages = state.get("stages") or []
    live = [rank[s["id"]] for s in stages if s.get("status") == "active" and s.get("id") in rank]
    if live:
        for s in stages:
            if s.get("status") == "pending" and rank.get(s.get("id"), 99) < max(live):
                out.append("этап %s пропущен в учёте: был — `stage %s done`, не было — "
                           "`stage %s skip --note причина`. Это бухгалтерия, не расследуй"
                           % ((s["id"],) * 3))
    return out


# ── реестр прогонов (.autopilot/README.md) и .gitignore ────────────────────

README_TEXT = """# Как читать эту папку

- `dashboard.html` — открывается сам в начале сборки; можно и двойным кликом.
  Этапы, прогресс, время, что осталось. Обновляется сам, пока сборка идёт.
  `index.html` рядом — тот же файл под другим именем, открывать его не нужно.
- `<дата>-<проект>/` — папка одной сборки. Дата — день, когда сборка началась.
  Суффикс `--wip` значит «ещё делается»; когда сборка сдана, он снимается. Внутри:
  - `<дата>-brief.md` — твоя задача слово в слово и «Дополнения» — всё, что ты сказал позже.
  - `manifest.md` — список требований и что с каждым стало.
  - `spec.md` — спецификация. `tickets/` — таски, на которые разбита сборка.
- `PROGRESS.md` — что осталось после последней сборки: не доделано, известные баги,
  о чём договорились. Мелкие правки без автопилота дописываются сюда же.

Если сборка прервалась — скажи агенту «продолжи автопилот», он поднимет состояние отсюда.

## Прогоны

| Начат | Папка | Статус | Итог |
|---|---|---|---|
"""


def register_row(state, status, result):
    d = state.get("dir") or ""
    base = re.sub(r"--wip$", "", d)
    path = state.readme_file
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        text = README_TEXT
    if "## Прогоны" not in text:
        text = text.rstrip("\n") + "\n\n## Прогоны\n\n| Начат | Папка | Статус | Итог |\n|---|---|---|---|\n"
    row = "| %s | `%s` | %s | %s |" % (d[:10], d, status, result or "—")
    lines = text.splitlines()
    hit = [i for i, l in enumerate(lines)
           if l.startswith("|") and ("`%s`" % base in l or "`%s--wip`" % base in l)]
    if hit:
        lines[hit[-1]] = row
    else:
        lines.append(row)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def git_mv(state, src, dst):
    try:
        ok = subprocess.run(["git", "-C", str(state.autopilot_dir), "mv", src, dst],
                            capture_output=True).returncode == 0
    except OSError:
        ok = False
    if ok:
        return True
    try:
        os.rename(state.autopilot_dir / src, state.autopilot_dir / dst)
        return True
    except OSError:
        return False


def ensure_gitignore(root=None):
    root = project_root(root)
    g = root / ".gitignore"
    try:
        text = g.read_text(encoding="utf-8")
    except OSError:
        text = ""
    if re.search(r"^\.autopilot/serve\.\*", text, re.M):
        return False
    with open(g, "a", encoding="utf-8", newline="\n") as f:
        f.write(("" if not text or text.endswith("\n") else "\n") + ".autopilot/serve.*\n")
    return True
