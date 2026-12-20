import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_pyproject_declares_package_and_entry_points():
    data = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    project = data["project"]
    assert project["name"] == "autopilot"
    assert project["requires-python"] >= ">=3.11"
    scripts = project["scripts"]
    assert scripts["autopilot"] == "autopilot.cli:main"
    assert scripts["ap"] == "autopilot.cli:main"
    assert data["build-system"]["build-backend"] == "setuptools.build_meta"
