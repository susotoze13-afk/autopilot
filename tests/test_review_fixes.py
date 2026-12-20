import os
import re
import types
from pathlib import Path

from conftest import read_state

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "autopilot" / "data"
PACKAGED_AP = DATA / "tools" / "ap.py"


def _load_packaged_ap():
    module = types.ModuleType("packaged_ap")
    module.__file__ = str(PACKAGED_AP)
    exec(compile(PACKAGED_AP.read_text(encoding="utf-8"), str(PACKAGED_AP), "exec"),
         module.__dict__)
    return module


class _FakeResponse:
    def __init__(self, body):
        self._body = body.encode("utf-8")

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def read(self, n=-1):
        return self._body if n < 0 else self._body[:n]


def _skill(path, version="1.0.0"):
    path.mkdir(parents=True, exist_ok=True)
    (path / "SKILL.md").write_text(
        "---\nname: autopilot\nversion: %s\n---\n" % version, encoding="utf-8"
    )
    return path


def test_init_creates_ap_py_and_index_html_copy(tmp_path, run_ap):
    result = run_ap("init", "--slug", "demo", "--title", "Демо", "--no-serve")
    assert result.returncode == 0, result.stdout + result.stderr

    autopilot_dir = tmp_path / ".autopilot"
    tool = autopilot_dir / "ap.py"
    assert tool.is_file()
    assert tool.read_bytes() == PACKAGED_AP.read_bytes()

    dashboard = autopilot_dir / "dashboard.html"
    index = autopilot_dir / "index.html"
    assert dashboard.is_file()
    assert index.is_file()
    assert not index.is_symlink()
    assert index.read_bytes() == dashboard.read_bytes()
    assert "/*STATE-BEGIN*/" in index.read_text(encoding="utf-8")


def test_no_serve_flag_does_not_eat_init_command(tmp_path, run_ap):
    result = run_ap("--no-serve", "init", "--slug", "demo", "--title", "Демо")
    assert result.returncode == 0, result.stdout + result.stderr
    assert read_state(tmp_path)["slug"] == "demo"


def test_note_value_starting_with_dashes_is_preserved(project, run_ap):
    result = run_ap("stage", "briefing", "skip", "--note", "-- пустой адрес проходит")
    assert result.returncode == 0, result.stdout + result.stderr
    stages = {s["id"]: s for s in read_state(project)["stages"]}
    assert stages["briefing"]["status"] == "skipped"
    assert stages["briefing"]["note"] == "-- пустой адрес проходит"


def test_note_without_value_is_not_a_valid_reason(project, run_ap):
    bad = run_ap("stage", "briefing", "skip", "--note")
    assert bad.returncode != 0
    stages = {s["id"]: s for s in read_state(project)["stages"]}
    assert stages["briefing"]["status"] != "skipped"


def test_parse_args_value_flags_and_equals_form():
    from autopilot.cli import parse_args

    pos, opt, multi = parse_args(
        ["--no-serve", "init", "--slug", "demo", "--title=Демо"]
    )
    assert pos == ["init"]
    assert opt["no-serve"] is True
    assert opt["slug"] == "demo"
    assert opt["title"] == "Демо"

    pos, opt, multi = parse_args(
        ["ticket", "02", "repair", "--note=-- пустой адрес проходит"]
    )
    assert pos == ["ticket", "02", "repair"]
    assert opt["note"] == "-- пустой адрес проходит"

    pos, opt, multi = parse_args(["coverage", "--item", "-- странная находка", "--item", "вторая"])
    assert pos == ["coverage"]
    assert multi["item"] == ["-- странная находка", "вторая"]

    _, opt, _ = parse_args(["stage", "briefing", "skip", "--note"])
    assert not opt.get("note")


def test_update_check_points_to_own_repo_and_ap_install_skill(tmp_path, monkeypatch):
    ap = _load_packaged_ap()
    assert ap.REPO == "susotoze13-afk/autopilot"
    assert ap.REMOTE_SKILL == (
        "https://raw.githubusercontent.com/susotoze13-afk/autopilot/main/"
        "autopilot/data/SKILL.md"
    )

    from autopilot import server

    assert server.REPO == "susotoze13-afk/autopilot"
    assert server.REMOTE_SKILL == ap.REMOTE_SKILL

    local = _skill(tmp_path / "project" / ".agents" / "skills" / "autopilot", "1.0.0")
    remote_skill = _skill(tmp_path / "remote", "2.0.0")
    monkeypatch.delenv("AUTOPILOT_NO_UPDATE_CHECK", raising=False)
    monkeypatch.setattr(ap.urllib.request, "urlopen",
                        lambda url, timeout=3: _FakeResponse(
                            (remote_skill / "SKILL.md").read_text(encoding="utf-8")))
    monkeypatch.setattr(ap.os.path, "expanduser", lambda p: str(tmp_path / "home"))

    note = ap.check_update({"skillDir": str(local)})
    assert note is not None
    assert "ap install-skill" in note
    assert "npx" not in note
    assert "github.com/susotoze13-afk/autopilot/blob/main/CHANGELOG.md" in note

    monkeypatch.setattr(server.urllib.request, "urlopen",
                        lambda url, timeout=3: _FakeResponse(
                            (remote_skill / "SKILL.md").read_text(encoding="utf-8")))
    monkeypatch.setattr(server.os.path, "expanduser", lambda p: str(tmp_path / "home"))
    global_dir = _skill(tmp_path / "home" / ".agents" / "skills" / "autopilot", "1.0.0")
    server_note = server.check_update({"skillDir": str(global_dir)})
    assert server_note is not None
    assert "ap install-skill --global" in server_note
    assert "npx" not in server_note


def test_docs_quick_start_runs_skill_before_init(tmp_path):
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    quick = readme.split("## Быстрый старт", 1)[1].split("\n## ", 1)[0]
    assert "ap install-skill" in quick
    assert "/autopilot" in quick
    assert quick.index("ap install-skill") < quick.index("/autopilot")
    assert "ap init" not in quick

    usage = (ROOT / "docs" / "USAGE.md").read_text(encoding="utf-8")
    first = usage.split("## Первый прогон", 1)[1].split("\n## ", 1)[0]
    assert "/autopilot" in first
    assert "ap init" not in first


def test_skill_phases_have_no_foreign_references():
    modes = (DATA / "phases" / "0-modes.md").read_text(encoding="utf-8")
    assert "npx skills update autopilot" not in modes
    assert "ap install-skill" in modes

    review = (DATA / "phases" / "6-review.md").read_text(encoding="utf-8")
    assert "docs/autopilot/design.md" not in review

    preflight = (DATA / "phases" / "0-preflight.md").read_text(encoding="utf-8")
    assert "run prepared by `ap init`" in preflight
    instruments = (DATA / "phases" / "0-instruments.md").read_text(encoding="utf-8")
    assert "skillDir" in instruments
    assert "do not call `init` again" in instruments or "do not run `init`" in instruments
