# Local MCP server setup

Needs Python 3.11+ with SQLite FTS5 and Git.

```powershell
# Windows PowerShell
git clone https://github.com/shobhit-pixel/design-tune-kit-skills.git
cd design-tune-kit-skills
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

```sh
# macOS and Linux
git clone https://github.com/shobhit-pixel/design-tune-kit-skills.git
cd design-tune-kit-skills
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

Below, `PYTHON` is the absolute path to the virtual environment's Python and `SERVER` the absolute path to `run_server.py`.

| Client | Registration | Status |
|---|---|---|
| Claude Code | `claude mcp add --scope user --transport stdio design-tune-kit -- PYTHON SERVER` | Verified: tools called during real tasks |
| Codex | `codex mcp add design-tune-kit -- PYTHON SERVER` | Verified: tools called during real tasks |
| Gemini CLI | `gemini mcp add --scope user design-tune-kit PYTHON SERVER` | Documented, not tested |
| GitHub Copilot | entry in `~/.copilot/mcp-config.json` (below) | Documented, not tested |
| Cursor | follow Cursor's documentation for a local stdio server | Not verified |

```json
{"mcpServers": {"design-tune-kit": {"type": "stdio", "command": "PYTHON", "args": ["SERVER"], "tools": ["*"]}}}
```

Codex asks before running MCP tools. In non-interactive runs, `default_tools_approval_mode = "approve"` under `[mcp_servers.design-tune-kit]` in its configuration allows these read-only tools.

Installing from a wheel you built also works: the `design-tune-kit` command replaces `PYTHON SERVER`.

Verify by asking the agent to call `search_knowledge` for "reduced motion".

To let the server scan one project, add `--project-root /absolute/path/to/project` after `SERVER`. To remove the server, use your client's `mcp remove design-tune-kit` command or delete the entry, then delete the cloned folder.
