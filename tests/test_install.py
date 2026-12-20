from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "autopilot" / "data"


def test_install_skill_local_copies_skill_files(run_ap, tmp_path):
    result = run_ap("install-skill")
    assert result.returncode == 0, result.stdout + result.stderr

    dest = tmp_path / ".agents" / "skills" / "autopilot"
    assert (dest / "SKILL.md").read_text(encoding="utf-8") == (
        DATA / "SKILL.md"
    ).read_text(encoding="utf-8")
    assert str(dest) in result.stdout

    for sub in ("phases", "prompts", "tools"):
        assert (dest / sub).is_dir(), sub
        assert any((dest / sub).iterdir()), sub
    assert (dest / "phases" / "0-router.md").is_file()
    assert (dest / "prompts" / "executor.md").is_file()
    assert (dest / "tools" / "ap.py").is_file()
    assert (dest / "dashboard-template.html").read_bytes() == (
        DATA / "dashboard-template.html"
    ).read_bytes()
    assert not list(dest.rglob("__pycache__"))
    assert not list(dest.rglob("*.pyc"))


def test_install_skill_global_uses_home(run_ap, tmp_path):
    fake_home = tmp_path / "home"
    fake_home.mkdir()
    project = tmp_path / "project"
    project.mkdir()

    result = run_ap(
        "install-skill",
        "--global",
        project=project,
        env_extra={
            "HOME": str(fake_home),
            "USERPROFILE": str(fake_home),
        },
    )
    assert result.returncode == 0, result.stdout + result.stderr

    dest = fake_home / ".agents" / "skills" / "autopilot"
    assert (dest / "SKILL.md").read_text(encoding="utf-8") == (
        DATA / "SKILL.md"
    ).read_text(encoding="utf-8")
    assert (dest / "phases" / "0-router.md").is_file()
    assert (dest / "prompts" / "executor.md").is_file()
    assert (dest / "tools" / "ap.py").is_file()
    assert (dest / "dashboard-template.html").is_file()
    assert not (project / ".agents").exists()


def test_reinstall_updates_files_and_keeps_user_files(run_ap, tmp_path):
    dest = tmp_path / ".agents" / "skills" / "autopilot"
    (dest / "phases").mkdir(parents=True)
    (dest / "SKILL.md").write_text("старая версия", encoding="utf-8")
    (dest / "my-notes.md").write_text("мои заметки", encoding="utf-8")
    (dest / "phases" / "my-phase.md").write_text("моя фаза", encoding="utf-8")

    result = run_ap("install-skill")
    assert result.returncode == 0, result.stdout + result.stderr

    assert (dest / "SKILL.md").read_text(encoding="utf-8") == (
        DATA / "SKILL.md"
    ).read_text(encoding="utf-8")
    assert (dest / "phases" / "0-router.md").is_file()
    assert (dest / "my-notes.md").read_text(encoding="utf-8") == "мои заметки"
    assert (dest / "phases" / "my-phase.md").read_text(encoding="utf-8") == "моя фаза"

    again = run_ap("install-skill")
    assert again.returncode == 0, again.stdout + again.stderr
    assert (dest / "my-notes.md").read_text(encoding="utf-8") == "мои заметки"
    assert (dest / "phases" / "my-phase.md").read_text(encoding="utf-8") == "моя фаза"


def test_install_skill_function_accepts_target(tmp_path):
    from autopilot.install import install_skill

    target = tmp_path / "custom" / "autopilot"
    result = install_skill(target)

    assert (target / "SKILL.md").is_file()
    assert (target / "phases" / "3-spec.md").is_file()
    assert (target / "prompts" / "review.md").is_file()
    assert (target / "tools" / "ap.py").is_file()
    assert (target / "dashboard-template.html").is_file()
    assert result
