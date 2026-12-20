import json
import types
from pathlib import Path

from autopilot.server import write_snapshot
from autopilot.state import BEGIN, END, State

PACKAGED_AP = Path(__file__).resolve().parents[1] / "autopilot" / "data" / "tools" / "ap.py"


def _load_packaged_ap():
    module = types.ModuleType("packaged_ap")
    module.__file__ = str(PACKAGED_AP)
    exec(compile(PACKAGED_AP.read_text(encoding="utf-8"), str(PACKAGED_AP), "exec"),
         module.__dict__)
    return module


def _read_payload(page: str):
    start = page.index(BEGIN) + len(BEGIN)
    end = page.index(END, start)
    body = page[start:end]
    assert body.startswith("window.STATE=")
    assert body.endswith(";")
    return body, json.loads(body[len("window.STATE="):-1])


def test_write_snapshot_with_markers_keeps_single_marker_pair_and_valid_json(tmp_path):
    state = State({"slug": "demo", "log": [
        {"k": "note", "text": "первая /*STATE-END*/ строка"},
        {"k": "note", "text": "вторая /*STATE-BEGIN*/ строка"},
    ]}, root=tmp_path)

    for rev in range(3):
        state["rev"] = rev
        state["updatedAt"] = "t%d" % rev
        assert write_snapshot(state) == "дашборд обновлён"
        page = state.page_file.read_text(encoding="utf-8")
        assert page.count(BEGIN) == 1
        assert page.count(END) == 1
        _, parsed = _read_payload(page)
        assert parsed["log"] == state["log"]
        assert parsed["rev"] == rev


def test_write_snapshot_escapes_html_delimiters(tmp_path):
    title = "заголовок <!-- комментарий --> и </script> & > <b>"
    state = State({"slug": "demo", "title": title}, root=tmp_path)

    assert write_snapshot(state) == "дашборд обновлён"
    page = state.page_file.read_text(encoding="utf-8")
    assert page.count(BEGIN) == 1
    assert page.count(END) == 1
    body, parsed = _read_payload(page)
    assert parsed["title"] == title
    assert "<!--" not in body
    assert "</" not in body
    assert "<" not in body
    assert ">" not in body


def test_packaged_ap_write_snapshot_escapes_markers_and_html(tmp_path):
    ap = _load_packaged_ap()
    page = tmp_path / "dashboard.html"
    page.write_text(
        "<!doctype html><script>/*STATE-BEGIN*/window.STATE=null;/*STATE-END*/</script>",
        encoding="utf-8",
    )
    ap.PAGE = str(page)
    state = {"slug": "demo", "log": [
        {"k": "note", "text": "первая /*STATE-END*/ строка"},
        {"k": "note", "text": "вторая /*STATE-BEGIN*/ строка"},
        {"k": "note", "text": "заголовок <!-- комментарий --> и </script> & <b>"},
    ]}

    for rev in range(3):
        state["rev"] = rev
        assert ap.write_snapshot(state) == "дашборд обновлён"
        text = page.read_text(encoding="utf-8")
        assert text.count(ap.BEGIN) == 1
        assert text.count(ap.END) == 1
        body, parsed = _read_payload(text)
        assert parsed == state
        assert "<!--" not in body
        assert "</" not in body
        assert "<" not in body


