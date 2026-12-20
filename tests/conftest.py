import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def read_state(project: Path) -> dict:
    raw = (project / ".autopilot" / "state.js").read_text(encoding="utf-8")
    body = raw.split("=", 1)[1] if "=" in raw.split("\n", 1)[0] else raw
    return json.loads(body.strip().rstrip(";"))


@pytest.fixture
def run_ap(tmp_path):
    def _run(*args, project=None, env_extra=None):
        root = Path(project) if project else tmp_path
        env = os.environ.copy()
        env["PYTHONPATH"] = str(ROOT) + os.pathsep + env.get("PYTHONPATH", "")
        env["AUTOPILOT_TEST_DIR"] = str(root)
        env["AUTOPILOT_NO_UPDATE_CHECK"] = "1"
        env["PYTHONUTF8"] = "1"
        env.pop("CI", None)
        env.pop("SSH_CONNECTION", None)
        if env_extra:
            env.update(env_extra)
        return subprocess.run(
            [sys.executable, "-m", "autopilot", *args],
            cwd=root,
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=60,
        )

    return _run


@pytest.fixture
def project(tmp_path, run_ap):
    result = run_ap("init", "--slug", "demo", "--title", "Демо", "--no-serve")
    assert result.returncode == 0, result.stdout + result.stderr
    return tmp_path
