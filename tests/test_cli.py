from datetime import date
from pathlib import Path

from conftest import read_state


def test_help_lists_commands(run_ap, tmp_path):
    result = run_ap("--help")
    assert result.returncode == 0, result.stdout + result.stderr
    for name in ("init", "stage", "ticket", "tickets", "check-plan", "set",
                 "add", "coverage", "blind", "tests", "ask", "answered",
                 "finish", "reopen", "commits", "install-skill"):
        assert name in result.stdout, name


def test_command_help_explains_install_skill(run_ap, tmp_path):
    result = run_ap("install-skill", "--help")
    assert result.returncode == 0, result.stdout + result.stderr
    assert "навык" in result.stdout.lower()
    assert "--global" in result.stdout


def test_version_responds(run_ap, tmp_path):
    result = run_ap("--version")
    assert result.returncode == 0, result.stdout + result.stderr
    assert "autopilot" in result.stdout.lower()
    assert any(ch.isdigit() for ch in result.stdout)


def test_init_in_empty_directory(tmp_path, run_ap):
    result = run_ap("init", "--slug", "demo", "--title", "Демо", "--no-serve")
    assert result.returncode == 0, result.stdout + result.stderr

    state_file = tmp_path / ".autopilot" / "state.js"
    assert state_file.exists()
    state = read_state(tmp_path)
    assert state["slug"] == "demo"
    assert state["title"] == "Демо"
    assert state["dir"] == f"{date.today().isoformat()}-demo--wip"
    run_dir = tmp_path / ".autopilot" / state["dir"]
    assert (run_dir / "tickets").is_dir()
    assert (tmp_path / ".autopilot" / "dashboard.html").exists()
    assert (tmp_path / ".autopilot" / "README.md").exists()

    dashboard = (tmp_path / ".autopilot" / "dashboard.html").read_text(encoding="utf-8")
    assert "/*STATE-BEGIN*/" in dashboard and "/*STATE-END*/" in dashboard
    assert '"slug": "demo"' in dashboard

    agents = (tmp_path / "AGENTS.md").read_text(encoding="utf-8")
    assert "<!-- autopilot:start -->" in agents
    assert "<!-- autopilot:end -->" in agents
    claude = (tmp_path / "CLAUDE.md").read_text(encoding="utf-8").strip()
    assert claude == "@AGENTS.md"
    assert state["memoryFile"] == "AGENTS.md"
    assert state["memoryOwner"] == "autopilot"

    gitignore = (tmp_path / ".gitignore").read_text(encoding="utf-8")
    assert ".autopilot/serve.*" in gitignore.splitlines()


def test_init_does_not_overwrite_user_files_without_markers(tmp_path, run_ap):
    agents_before = "# Мой проект\n\nТолько мои правила.\n"
    claude_before = "# Правила Claude\n\nНе трогать.\n"
    (tmp_path / "AGENTS.md").write_text(agents_before, encoding="utf-8")
    (tmp_path / "CLAUDE.md").write_text(claude_before, encoding="utf-8")
    (tmp_path / ".gitignore").write_text("node_modules/\n", encoding="utf-8")

    result = run_ap("init", "--slug", "demo", "--title", "Демо", "--no-serve")
    assert result.returncode == 0, result.stdout + result.stderr

    assert (tmp_path / "AGENTS.md").read_text(encoding="utf-8") == agents_before
    assert (tmp_path / "CLAUDE.md").read_text(encoding="utf-8") == claude_before
    state = read_state(tmp_path)
    assert state["memoryOwner"] == "user"
    assert state["memoryFile"] == "CLAUDE.md"
    gitignore = (tmp_path / ".gitignore").read_text(encoding="utf-8")
    assert "node_modules/" in gitignore
    assert ".autopilot/serve.*" in gitignore.splitlines()


def test_init_keeps_text_outside_markers(tmp_path, run_ap):
    (tmp_path / "AGENTS.md").write_text(
        "Моё вступление\n\n<!-- autopilot:start -->\nстарое\n<!-- autopilot:end -->\n\nМой хвост\n",
        encoding="utf-8",
    )
    result = run_ap("init", "--slug", "demo", "--title", "Демо", "--no-serve")
    assert result.returncode == 0, result.stdout + result.stderr
    text = (tmp_path / "AGENTS.md").read_text(encoding="utf-8")
    assert "Моё вступление" in text
    assert "Мой хвост" in text
    assert text.count("<!-- autopilot:start -->") == 1
    state = read_state(tmp_path)
    assert state["memoryFile"] == "AGENTS.md"
    assert state["memoryOwner"] == "autopilot"


def test_init_refuses_second_run_while_active(tmp_path, run_ap):
    first = run_ap("init", "--slug", "demo", "--title", "Демо", "--no-serve")
    assert first.returncode == 0, first.stdout + first.stderr
    second = run_ap("init", "--slug", "other", "--title", "Другое", "--no-serve")
    assert second.returncode != 0
    assert "прогон" in (second.stdout + second.stderr).lower()
    assert read_state(tmp_path)["slug"] == "demo"


def test_unknown_command_fails(project, run_ap):
    result = run_ap("nope")
    assert result.returncode != 0
    assert "неизвестная команда" in (result.stdout + result.stderr)
