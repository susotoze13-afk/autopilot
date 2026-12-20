from autopilot import state as state_mod


def test_state_load_save_roundtrip(project):
    loaded = state_mod.load(project)
    assert isinstance(loaded, state_mod.State)
    assert loaded["slug"] == "demo"
    assert loaded.root == project
    assert loaded.run_dir.is_dir()
    loaded["tier"] = "T2"
    state_mod.save(loaded)
    again = state_mod.load(project)
    assert again["tier"] == "T2"
    assert again["rev"] > loaded["rev"] - 1


def test_state_load_missing_returns_none(tmp_path):
    assert state_mod.load(tmp_path) is None
