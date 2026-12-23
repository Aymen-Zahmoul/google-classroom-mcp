"""Google OAuth. Secrets live in a per-user folder, never in the repository."""
import os
from pathlib import Path

from google.auth.exceptions import RefreshError
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

_S = "https://www.googleapis.com/auth/"
SCOPES = [_S + s for s in (
    "classroom.courses.readonly",
    "classroom.coursework.me.readonly",
    "classroom.announcements.readonly",
    "classroom.courseworkmaterials.readonly",
    "drive.readonly",
)]


def home() -> Path:
    path = Path(os.environ.get("CLASSROOM_MCP_HOME") or Path.home() / ".classroom-mcp")
    path.mkdir(parents=True, exist_ok=True)
    return path


def _save(creds: Credentials) -> None:
    token = home() / "token.json"
    fd = os.open(token, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(creds.to_json())


def login() -> None:
    secret = home() / "credentials.json"
    if not secret.exists():
        raise RuntimeError(f"Put your OAuth client file at {secret} (see README, step 2).")
    creds = InstalledAppFlow.from_client_secrets_file(str(secret), SCOPES).run_local_server(port=0)
    _save(creds)


def credentials() -> Credentials:
    token = home() / "token.json"
    if not token.exists():
        raise RuntimeError("Not logged in. Run: classroom-mcp auth")
    creds = Credentials.from_authorized_user_file(str(token), SCOPES)
    if creds.valid:
        return creds
    try:
        creds.refresh(Request())
    except RefreshError as e:
        raise RuntimeError("Login expired. Run: classroom-mcp auth") from e
    _save(creds)
    return creds


def service(name: str = "classroom", version: str = "v1"):
    return build(name, version, credentials=credentials(), cache_discovery=False)
