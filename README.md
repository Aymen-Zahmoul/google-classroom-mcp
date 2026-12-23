# Google Classroom MCP Server

Ask your AI assistant about your classes: *"What is due this week?"*, *"Summarize the last database lecture."*

An [MCP](https://modelcontextprotocol.io) server that gives Claude (and other MCP clients) **read-only** access to Google Classroom. Built for students.

## Tools
| Tool | What it does |
|---|---|
| `classroom_list_courses` | Your active courses |
| `classroom_list_coursework` | Assignments, due dates, status, grades |
| `classroom_upcoming_deadlines` | Work not handed in, due soon, all courses |
| `classroom_list_materials` | Teacher's materials |
| `classroom_list_announcements` | Latest announcements |
| `classroom_read_file` | Text of PDF, DOCX, PPTX, Google Docs/Slides/Sheets and code files |

## Install (about 10 minutes)
You need Python 3.10+ and Git.

### 1. Get the code
Windows (PowerShell):
```powershell
git clone https://github.com/Aymen-Zahmoul/google-classroom-mcp.git
cd google-classroom-mcp
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install .
```
macOS / Linux:
```bash
git clone https://github.com/YOUR_USERNAME/google-classroom-mcp.git
cd google-classroom-mcp
python3 -m venv .venv
source .venv/bin/activate
pip install .
```

### 2. Create your Google credentials
1. Open the [Google Cloud console](https://console.cloud.google.com) and create a project.
2. Enable **Google Classroom API** and **Google Drive API**.
3. Open **Google Auth Platform**, choose audience **External**, add your school address under **Test users**.
4. Under **Clients**, create a client of type **Desktop app** and download the JSON.
5. Save it as `credentials.json` in the `.classroom-mcp` folder of your home directory
   (`C:\Users\you\.classroom-mcp\` or `~/.classroom-mcp/`). Create the folder if needed.

### 3. Log in and check
```bash
classroom-mcp auth
classroom-mcp doctor
```

### 4. Connect your assistant
Run these with the virtual environment active. Keep the project folder where it is.

**Claude Desktop** (automatic, keeps your other servers, makes a backup):
```bash
classroom-mcp install
```
Quit the app completely and reopen it. If the server does not appear (some Windows installs use another folder), open **Settings > Developer > Edit Config** and paste the output of `classroom-mcp config`.

**Claude Code**
```bash
# macOS / Linux
claude mcp add --scope user classroom -- "$(which classroom-mcp)" serve
```
```powershell
# Windows
claude mcp add --scope user classroom -- "$((Get-Command classroom-mcp).Source)" serve
```

**Other clients**: run `classroom-mcp config` and use the printed block.

| Client | Where it goes |
|---|---|
| Cursor | `~/.cursor/mcp.json` |
| Gemini CLI | `~/.gemini/settings.json` |
| VS Code | `.vscode/mcp.json`: rename `mcpServers` to `servers` and add `"type": "stdio"` |
| Codex CLI | `~/.codex/config.toml`: a `[mcp_servers.classroom]` table with the same `command` and `args` |
| Local HTTP clients | `classroom-mcp serve --http`, then connect to `http://127.0.0.1:8000/mcp` |

Web and mobile chat apps cannot reach a server on your computer. That needs hosting with its own authentication, which this project does not include. The HTTP mode has **no authentication**: do not expose it through a tunnel or proxy.

## Try it
- "What do I have to hand in this week?"
- "Open the latest material in my database course and quiz me on it."

## Troubleshooting
| Problem | Fix |
|---|---|
| `Access blocked` at login | Your school restricts third-party apps. Ask the Workspace admin. |
| `Login expired` | Google test apps expire after 7 days. Run `classroom-mcp auth`. |
| HTTP 403 | Enable both APIs (step 2). |
| `classroom-mcp` not found | Activate the virtual environment. |
| PowerShell refuses to activate | `Set-ExecutionPolicy -Scope Process RemoteSigned` |
| Scanned PDF has no text | Attach the saved file to the chat. |

## Privacy and security
- Nothing is edited or submitted in Classroom or Drive.
- The `drive.readonly` scope can read **all** your Drive files, not only class files.
- Secrets and downloaded copies stay in `~/.classroom-mcp`. Never commit or share them.
- What the assistant reads is sent to your AI provider.
- Course content could contain text aimed at the AI. Keep tool approvals on.

## Development
```bash
pip install -e ".[dev]"
pytest
```

## License
MIT
