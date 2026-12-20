from conftest import read_state


def run_dir(project):
    state = read_state(project)
    return project / ".autopilot" / state["dir"]


def write_manifest(project, rows):
    lines = [
        "# Манифест требований",
        "",
        "| ID | Из брифа (дословно) | Статус | Основание | Где |",
        "|----|---------------------|--------|-----------|-----|",
    ]
    for rid, status in rows:
        lines.append(f"| {rid} | «требование {rid}» | {status} | — | — |")
    (run_dir(project) / "manifest.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def test_stage_start_closes_previous_stage(project, run_ap):
    result = run_ap("stage", "manifest", "start")
    assert result.returncode == 0, result.stdout + result.stderr
    state = read_state(project)
    stages = {s["id"]: s for s in state["stages"]}
    assert stages["manifest"]["status"] == "active"
    assert stages["preflight"]["status"] == "done"


def test_stage_skip_requires_note(project, run_ap):
    bad = run_ap("stage", "briefing", "skip")
    assert bad.returncode != 0
    good = run_ap("stage", "briefing", "skip", "--note", "полный автомат")
    assert good.returncode == 0, good.stdout + good.stderr
    stages = {s["id"]: s for s in read_state(project)["stages"]}
    assert stages["briefing"]["status"] == "skipped"
    assert stages["briefing"]["note"] == "полный автомат"


def test_set_updates_scalar_fields(project, run_ap):
    result = run_ap("set", "tier=T2", "baseCommit=a1b2c3d")
    assert result.returncode == 0, result.stdout + result.stderr
    state = read_state(project)
    assert state["tier"] == "T2"
    assert state["baseCommit"] == "a1b2c3d"
    dashboard = (project / ".autopilot" / "dashboard.html").read_text(encoding="utf-8")
    assert '"tier": "T2"' in dashboard


def test_add_debt_assumptions_and_concerns(project, run_ap):
    result = run_ap("add", "debt.assumptions", "первое допущение", "второе допущение")
    assert result.returncode == 0, result.stdout + result.stderr
    run_ap("add", "debt.assumptions", "первое допущение")
    run_ap("add", "concerns", "src/app.py:10 — два формата даты")
    state = read_state(project)
    assert state["debt"]["assumptions"] == ["первое допущение", "второе допущение"]
    assert state["concerns"] == ["src/app.py:10 — два формата даты"]


def test_add_rejects_unknown_list(project, run_ap):
    result = run_ap("add", "unknown", "x")
    assert result.returncode != 0


def test_finish_closes_run_and_renames_folder(project, run_ap):
    result = run_ap("finish", "--result", "Бот принимает заявки")
    assert result.returncode == 0, result.stdout + result.stderr
    state = read_state(project)
    assert state["finishedAt"]
    assert state["result"] == "Бот принимает заявки"
    assert not state["dir"].endswith("--wip")
    assert (project / ".autopilot" / state["dir"]).is_dir()
    assert state["stages"][-1]["status"] in ("done", "skipped")


def test_tickets_publish_and_done_closes_requirement(project, run_ap):
    write_manifest(project, [("R01", "in-spec"), ("R02", "in-spec")])
    (run_dir(project) / "tickets" / "01-core.md").write_text(
        "# 01 — Ядро\n\n"
        "**Требования:** R01\n"
        "**Зависит от:** —\n"
        "**Зона:** `autopilot/`\n"
        "**Волна:** 1\n"
        "**Ревью:** нет\n"
        "**Модель:** обычная\n",
        encoding="utf-8",
    )
    result = run_ap("tickets")
    assert result.returncode == 0, result.stdout + result.stderr
    state = read_state(project)
    assert [t["id"] for t in state["tickets"]] == ["01"]
    assert state["tickets"][0]["requirements"] == ["R01"]
    manifest = (run_dir(project) / "manifest.md").read_text(encoding="utf-8")
    assert "| R01 | «требование R01» | in-ticket |" in manifest

    started = run_ap("ticket", "01", "start")
    assert started.returncode == 0, started.stdout + started.stderr
    assert read_state(project)["tickets"][0]["status"] == "in-progress"

    done = run_ap("ticket", "01", "done", "--tests", "5/0", "--commit", "abcdef1234567")
    assert done.returncode == 0, done.stdout + done.stderr
    state = read_state(project)
    tk = state["tickets"][0]
    assert tk["status"] == "done"
    assert tk["tests"] == {"passed": 5, "failed": 0}
    assert tk["commit"] == "abcdef123456"
    assert state["tests"] == {"passed": 5, "failed": 0}
    manifest = (run_dir(project) / "manifest.md").read_text(encoding="utf-8")
    assert "| R01 | «требование R01» | done |" in manifest
    assert "| R02 | «требование R02» | in-spec |" in manifest


def test_check_plan_passes_and_fails(project, run_ap):
    write_manifest(project, [("R01", "in-spec")])
    (run_dir(project) / "tickets" / "01-core.md").write_text(
        "# 01 — Ядро\n\n"
        "**Требования:** R01\n"
        "**Зависит от:** —\n"
        "**Зона:** `autopilot/`\n"
        "**Волна:** 1\n",
        encoding="utf-8",
    )
    ok = run_ap("check-plan")
    assert ok.returncode == 0, ok.stdout + ok.stderr
    state = read_state(project)
    assert state["gates"]["G3"]["ok"] is True

    (run_dir(project) / "tickets" / "02-cli.md").write_text(
        "# 02 — CLI\n\n"
        "**Требования:** R02\n"
        "**Зависит от:** —\n"
        "**Зона:** `autopilot/cli/`\n"
        "**Волна:** 1\n",
        encoding="utf-8",
    )
    bad = run_ap("check-plan")
    assert bad.returncode == 0
    state = read_state(project)
    assert state["gates"]["G3"]["ok"] is False
    assert "!" in bad.stdout


def test_coverage_and_blind_gates(project, run_ap):
    cov = run_ap("coverage", "found=2", "fixed=1", "deferred=1", "--item", "R07 — отложено")
    assert cov.returncode == 0, cov.stdout + cov.stderr
    state = read_state(project)
    assert state["coverage"] == {"found": 2, "fixed": 1, "deferred": 1,
                                 "items": ["R07 — отложено"]}
    assert state["gates"]["G2"]["ok"] is True

    blind = run_ap("blind", "checked=12", "matched=11", "--mismatch", "R07 — статус не виден")
    assert blind.returncode == 0, blind.stdout + blind.stderr
    state = read_state(project)
    assert state["blind"]["mismatches"] == ["R07 — статус не виден"]
    assert state["gates"]["G4"]["ok"] is False

    good = run_ap("blind", "checked=12", "matched=12")
    assert good.returncode == 0, good.stdout + good.stderr
    assert read_state(project)["gates"]["G4"]["ok"] is True


def test_tests_command_stores_last_run(project, run_ap):
    result = run_ap("tests", "34/1")
    assert result.returncode == 0, result.stdout + result.stderr
    assert read_state(project)["tests"] == {"passed": 34, "failed": 1}
    bad = run_ap("tests", "много")
    assert bad.returncode != 0


def test_ask_and_answered_closes_wait(project, run_ap):
    asked = run_ap("ask", "briefing", "--note", "три вопроса в чате")
    assert asked.returncode == 0, asked.stdout + asked.stderr
    state = read_state(project)
    assert state["waiting"]["kind"] == "briefing"
    assert state["waiting"]["note"] == "три вопроса в чате"

    answered = run_ap("answered")
    assert answered.returncode == 0, answered.stdout + answered.stderr
    state = read_state(project)
    assert state["waiting"] is None
    assert state["waits"][-1]["kind"] == "briefing"


def test_reopen_returns_run_to_work(project, run_ap):
    run_ap("finish", "--result", "Готово")
    result = run_ap("reopen")
    assert result.returncode == 0, result.stdout + result.stderr
    state = read_state(project)
    assert state["finishedAt"] is None
    assert state["result"] is None
    assert state["dir"].endswith("--wip")
    stages = {s["id"]: s for s in state["stages"]}
    assert stages["manifest"]["status"] == "active"


def test_commits_command_exists(project, run_ap):
    result = run_ap("commits")
    assert result.returncode == 0, result.stdout + result.stderr
    assert "коммиты" in result.stdout
