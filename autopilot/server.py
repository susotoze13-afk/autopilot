"""Дашборд, встроенный http.server и serve.pid для прогона Autopilot."""

from __future__ import annotations

import json
import os
import re
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

from .state import BEGIN, END, project_root

WIN = os.name == "nt"
REPO = "susotoze13-afk/autopilot"
REMOTE_SKILL = "https://raw.githubusercontent.com/%s/main/autopilot/data/SKILL.md" % REPO
STOP_DELAY = 12
_VER = re.compile(r"^\s*version:\s*[\"']?(\d+(?:\.\d+)*)", re.M)


def template_path() -> Path:
    return Path(__file__).resolve().parent / "data" / "dashboard-template.html"


def _write_page(path: Path, text: str) -> None:
    tmp = path.with_name(path.name + ".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(text)
    os.replace(tmp, path)


def copy_dashboard(state) -> bool:
    """Положить свежую копию шаблона дашборда в .autopilot/dashboard.html
    и такую же копию (не symlink) в .autopilot/index.html."""
    tpl = template_path()
    if not tpl.exists():
        return False
    state.autopilot_dir.mkdir(parents=True, exist_ok=True)
    text = tpl.read_text(encoding="utf-8")
    state.page_file.write_text(text, encoding="utf-8")
    _write_page(state.page_file.with_name("index.html"), text)
    return True


def _snapshot_payload(state):
    """JSON снимка без символов, способных сломать script/комментарий или маркеры."""
    raw = json.dumps(state, ensure_ascii=False)
    raw = raw.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    raw = raw.replace("/", "\\/")
    return "window.STATE=" + raw + ";"


def write_snapshot(state):
    """Вписать снимок state в dashboard.html между маркерами."""
    page_path = state.page_file
    try:
        page = page_path.read_text(encoding="utf-8")
    except FileNotFoundError:
        if not copy_dashboard(state):
            return "страницы нет — перекопируй dashboard.html из навыка"
        page = page_path.read_text(encoding="utf-8")
    i = page.find(BEGIN)
    j = page.find(END, i + len(BEGIN)) if i >= 0 else -1
    if i < 0 or j < 0:
        return "страница без маркеров снимка — перекопируй dashboard.html из навыка"
    payload = _snapshot_payload(state)
    new = page[: i + len(BEGIN)] + payload + page[j:]
    if new != page:
        _write_page(page_path, new)
    index_path = page_path.with_name("index.html")
    try:
        index_same = index_path.read_text(encoding="utf-8") == new
    except OSError:
        index_same = False
    if not index_same:
        _write_page(index_path, new)
    return "дашборд обновлён"


def _run(args):
    try:
        return subprocess.run(args, capture_output=True, text=True, timeout=10,
                              encoding="utf-8", errors="replace").stdout
    except (OSError, subprocess.SubprocessError):
        return ""


def _ps(script):
    return _run(["powershell", "-NoProfile", "-NonInteractive", "-Command", script])


def cmdline(pid):
    if WIN:
        return _ps("(Get-CimInstance Win32_Process -Filter 'ProcessId=%d').CommandLine"
                   % int(pid)).strip()
    return _run(["ps", "-p", str(pid), "-o", "command="]).strip()


def processes():
    out = []
    if WIN:
        text = _ps("Get-CimInstance Win32_Process -Filter \"Name LIKE 'python%'\" | "
                   "ForEach-Object { \"$($_.ProcessId)`t$($_.CommandLine)\" }")
        for line in text.splitlines():
            num, _, cmd = line.partition("\t")
            if num.strip().isdigit():
                out.append((int(num), cmd))
    else:
        for line in _run(["ps", "-Ao", "pid=,command="]).splitlines():
            num, _, cmd = line.strip().partition(" ")
            if num.isdigit():
                out.append((int(num), cmd))
    return out


def _norm(path):
    return os.path.normcase(os.path.normpath(str(path))).replace("\\", "/")


def is_ours(cmd, autopilot_dir):
    """Сервер этого проекта: `-m http.server` и ровно наш --directory."""
    pattern = re.compile(r"--directory\s+\"?" + re.escape(_norm(autopilot_dir)) + r"\"?(?=\s|$)")
    c = cmd.replace("\\", "/")
    c = c.lower() if WIN else c
    return bool(re.search(r"-m\s+http\.server\b", c)) and bool(pattern.search(c))


def kill(pid):
    try:
        os.kill(int(pid), 15)
    except (OSError, ValueError):
        pass


def _recorded(pidf):
    try:
        port, pid = Path(pidf).read_text(encoding="utf-8").split()
        return int(port), int(pid)
    except (OSError, ValueError):
        return None, None


def http_ok(port):
    try:
        with urllib.request.urlopen("http://127.0.0.1:%d/dashboard.html" % port,
                                    timeout=2) as r:
            return r.status == 200
    except (urllib.error.URLError, OSError, ValueError):
        return False


def free_port(prefer):
    for p in ([prefer] if prefer else []) + [0]:
        s = socket.socket()
        if not WIN:
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            s.bind(("127.0.0.1", p))
            return s.getsockname()[1]
        except OSError:
            continue
        finally:
            s.close()
    return None


def kill_orphans(autopilot_dir, keep=None):
    n = 0
    for pid, cmd in processes():
        if pid not in (keep, os.getpid()) and is_ours(cmd, autopilot_dir):
            kill(pid)
            n += 1
    return n


def _detached():
    if WIN:
        return {"creationflags": getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
                | getattr(subprocess, "CREATE_NO_WINDOW", 0)}
    return {"start_new_session": True}


def serve(state):
    port, pid = _recorded(state.pid_file)
    if state.get("finishedAt"):
        kill_orphans(state.autopilot_dir, keep=pid)
        return "прогон закрыт"
    if os.environ.get("AUTOPILOT_NO_SERVE") or os.environ.get("AUTOPILOT_TEST_DIR"):
        return "сервер не проверялся"
    if os.environ.get("SSH_CONNECTION") or os.environ.get("CI"):
        return "удалённая сессия — без сервера, дашборд: %s" % state.page_file
    if port and pid and http_ok(port) and is_ours(cmdline(pid), state.autopilot_dir):
        return "http://localhost:%d/dashboard.html" % port
    kill_orphans(state.autopilot_dir)
    port = free_port(port)
    if not port:
        return "порт не нашёлся — дашборд открывается файлом: %s" % state.page_file
    try:
        with open(state.log_file, "a", encoding="utf-8") as log:
            srv = subprocess.Popen(
                [sys.executable, "-m", "http.server", str(port),
                 "--bind", "127.0.0.1", "--directory", str(state.autopilot_dir)],
                stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                stderr=log, **_detached())
    except OSError as e:
        return "сервер не запустился (%s) — дашборд открывается файлом: %s" % (
            e, state.page_file)
    for _ in range(10):
        if http_ok(port):
            state.pid_file.write_text("%d %d\n" % (port, srv.pid), encoding="utf-8")
            return "сервер поднят: http://localhost:%d/dashboard.html" % port
        try:
            srv.wait(timeout=0.5)
            break
        except subprocess.TimeoutExpired:
            continue
    srv.terminate()
    return "сервер не ответил — дашборд открывается файлом: %s" % state.page_file


def stop_now(root=None):
    time.sleep(STOP_DELAY)
    root = project_root(root)
    a = root / ".autopilot"
    port, pid = _recorded(a / "serve.pid")
    if pid and is_ours(cmdline(pid), a):
        kill(pid)
    kill_orphans(a)
    for f in (a / "serve.pid", a / "serve.log"):
        try:
            f.unlink()
        except OSError:
            pass


def stop_later(state):
    """Гасит сервер через STOP_DELAY секунд из отдельного процесса: страница
    опрашивает state.js раз в 10 секунд и должна успеть забрать финал."""
    if os.environ.get("AUTOPILOT_NO_SERVE") or os.environ.get("AUTOPILOT_TEST_DIR"):
        return "сервер не проверялся"
    subprocess.Popen([sys.executable, "-m", "autopilot", "--stop-now"],
                     cwd=str(state.root),
                     stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                     stderr=subprocess.DEVNULL, **_detached())
    return "сервер погаснет через %d с" % STOP_DELAY


def stop(root=None):
    """Остановить сервер проекта сейчас (публичный шов модуля)."""
    stop_now(root)


# ── версия навыка ───────────────────────────────────────────────────────────

def _version(text):
    m = _VER.search(text.split("\n---", 1)[0] if text.startswith("---") else "")
    return tuple(int(x) for x in m.group(1).split(".")) if m else None


def check_update(state):
    """Строка, если на GitHub навык новее. Без сети — молчит.
    AUTOPILOT_NO_UPDATE_CHECK=1 выключает."""
    if os.environ.get("AUTOPILOT_NO_UPDATE_CHECK"):
        return None
    skill = state.get("skillDir") or ""
    try:
        local = _version((Path(skill) / "SKILL.md").read_text(encoding="utf-8"))
    except OSError:
        return None
    try:
        with urllib.request.urlopen(REMOTE_SKILL, timeout=3) as r:
            remote = _version(r.read(65536).decode("utf-8", "replace"))
    except (urllib.error.URLError, OSError, ValueError):
        return None
    if not remote or (local and remote <= local):
        return None
    home = _norm(os.path.expanduser("~"))
    flag = " --global" if _norm(skill).startswith(home + "/.") else ""
    v = lambda t: ".".join(map(str, t))
    return ("вышла версия Autopilot %s (у тебя %s): ap install-skill%s · "
            "что нового — github.com/%s/blob/main/CHANGELOG.md"
            % (v(remote), v(local) if local else "без номера", flag, REPO))
