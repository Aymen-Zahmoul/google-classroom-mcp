import asyncio
import io
import json
import zipfile
from datetime import datetime, timedelta, timezone

from classroom_mcp import cli, server
from classroom_mcp.extract import to_text

DOCX = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


def test_tools_are_registered():
    names = {t.name for t in asyncio.run(server.mcp.list_tools())}
    assert names == {"classroom_list_courses", "classroom_list_coursework",
                     "classroom_upcoming_deadlines", "classroom_list_materials",
                     "classroom_list_announcements", "classroom_read_file"}


def test_docx_text():
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("word/document.xml", '<d xmlns:w="urn:w"><w:p><w:t>Hello</w:t></w:p></d>')
    assert to_text(buf.getvalue(), DOCX, "a.docx") == "Hello"


def test_code_and_unknown_files():
    assert to_text(b"SELECT 1;", "application/octet-stream", "q.sql") == "SELECT 1;"
    assert to_text(b"\x00", "application/octet-stream", "a.bin") is None


def test_install_keeps_other_servers(tmp_path):
    cfg = tmp_path / "c.json"
    cfg.write_text(json.dumps({"mcpServers": {"other": {"command": "x"}}, "theme": "dark"}))
    cli.install(cfg)
    data = json.loads(cfg.read_text())
    assert set(data["mcpServers"]) == {"other", "classroom"} and data["theme"] == "dark"


def test_deadlines_filter(monkeypatch):
    soon = (datetime.now(timezone.utc) + timedelta(days=2)).isoformat()
    work = [{"due_utc": soon, "my_state": "CREATED", "title": "todo"},
            {"due_utc": soon, "my_state": "TURNED_IN", "title": "done"},
            {"due_utc": None, "my_state": "CREATED", "title": "no date"}]
    monkeypatch.setattr(server, "_service", lambda: None)
    monkeypatch.setattr(server, "_courses", lambda api: [{"id": "1", "name": "DB"}])
    monkeypatch.setattr(server, "_coursework", lambda api, cid: work)
    assert [w["title"] for w in server.classroom_upcoming_deadlines()] == ["todo"]


def test_safe_name():
    assert "/" not in server._safe_name("abc", "../../evil") and "\\" not in server._safe_name("a", "..\\x")
