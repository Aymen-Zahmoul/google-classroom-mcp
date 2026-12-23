"""Command line: auth, serve, config, install, doctor."""
import argparse
import json
import os
import shutil
import sys
from pathlib import Path


def server_entry() -> dict:
    """Launch command with an absolute interpreter path, so GUI apps find it."""
    entry = {"command": sys.executable, "args": ["-m", "classroom_mcp", "serve"]}
    if os.environ.get("CLASSROOM_MCP_HOME"):
        entry["env"] = {"CLASSROOM_MCP_HOME": os.environ["CLASSROOM_MCP_HOME"]}
    return entry


def desktop_config_path() -> Path:
    if sys.platform == "win32":
        return Path(os.environ["APPDATA"]) / "Claude" / "claude_desktop_config.json"
    if sys.platform == "darwin":
        return Path.home() / "Library/Application Support/Claude/claude_desktop_config.json"
    return Path.home() / ".config/Claude/claude_desktop_config.json"


def install(path: Path) -> None:
    """Add this server to a config file without touching other entries."""
    data = {}
    if path.exists() and path.read_text(encoding="utf-8-sig").strip():
        data = json.loads(path.read_text(encoding="utf-8-sig"))
        shutil.copy(path, path.with_name(path.name + ".bak"))
    data.setdefault("mcpServers", {})["classroom"] = server_entry()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")


def main(argv=None) -> None:
    p = argparse.ArgumentParser(prog="classroom-mcp")
    sub = p.add_subparsers(dest="cmd")
    sub.add_parser("auth", help="log in with Google")
    s = sub.add_parser("serve", help="start the server (default)")
    s.add_argument("--http", action="store_true", help="Streamable HTTP on 127.0.0.1 only")
    s.add_argument("--port", type=int, default=8000)
    sub.add_parser("config", help="print the JSON block for any MCP client")
    sub.add_parser("install", help="add the server to Claude Desktop")
    sub.add_parser("doctor", help="check the setup")
    a = p.parse_args(argv)

    if a.cmd == "config":
        print(json.dumps({"mcpServers": {"classroom": server_entry()}}, indent=2))
    elif a.cmd == "install":
        path = desktop_config_path()
        install(path)
        print(f"Added to {path}\nQuit Claude Desktop completely, then reopen it.")
    elif a.cmd == "auth":
        from . import auth
        try:
            auth.login()
        except RuntimeError as e:
            sys.exit(str(e))
        print("Login OK")
    elif a.cmd == "doctor":
        from . import auth
        try:
            auth.service().courses().list(studentId="me", pageSize=1).execute()
        except Exception as e:
            sys.exit(f"Problem: {e}")
        print("OK: logged in and Classroom API reachable")
    else:
        from .server import mcp
        if getattr(a, "http", False):
            mcp.run("streamable-http", host="127.0.0.1", port=a.port)
        else:
            mcp.run()
