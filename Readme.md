# GitHub Dev Intelligence

## Overview

This repository provides an MCP server that exposes several GitHub-related tools (trending repositories, repo details, weekly hot skills, search, developer profile) implemented in `src/server.py`. The server uses `fastmcp` for MCP decorators and `httpx` for async HTTP calls to the GitHub API.

## Important files

1. `src/server.py` — MCP server and tool implementations.
2. `tests/run_local.py` — small script to call the async tool functions directly (recommended for quick testing).

## Requirements

1. Windows OS (instructions use PowerShell/cmd).
2. Python 3.8+ (use the interpreter you configure in your IDE).
3. Packages: `httpx`, `fastmcp`.

## Setup (create and use a venv)

1. Create a venv in the project root:
   ```powershell
   python -m venv .venv
   ```
2. Activate the venv:
```powershell
    .\.venv\Scripts\activate
```
3. Install dependencies:
```powershell
    pip install httpx fastmcp
```
## Running the server
1. Run the server:
```powershell
    python src/server.py
```
##Quick local test (recommended)
1. Ensure the venv is activated and packages are installed.
2. Run the test script:
```powershell
python tests\run_local.py
```
This script imports the async tool functions from src/server.py and calls:
* hot_skills_this_week()
* trending_repos(language="python")
* developer_profile(username="torvalds")

If these return JSON, the HTTP calls and tool functions work.

You can also install MCP-Inspector and run it using below command to test the tools:
``` powershell
npm install -g @modelcontextprotocol/inspector
```
```powershell
mcp-inspector --url http://localhost:8000/mcp
```
![img.png](img.png)

To use via Claude Desktop, add below config to claude_desktop_config.json:
```json
{
  "mcpServers": {
    "github-intel": {
      "command": "python",
      "args": [
        "-u",
        "C:/Users/sreea/OneDrive/Documents/idea_workspace/github-intel-mcp/src/server.py"
      ],
      "env": {
        "PYTHONUNBUFFERED": "1"
      }
    }
  }
}
```
run server on stdio mode like below
mcp.run(transport="stdio")

![img_1.png](img_1.png)
