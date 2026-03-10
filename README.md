# browser-handle

Local research tools for coding agents (Codex CLI, Roo Code, etc.) with an MCP server and persistent Playwright browser session.

## What it does

This project provides an interactive, human-like research toolkit:

1. Search
2. Inspect results
3. Open promising pages
4. Extract key information
5. Save evidence
6. Refine and continue

It is intentionally designed for **interactive research**, not bulk scraping.

## Toolkit tools

Exposed via MCP:

- `search_web(query, top_k=5)`
- `open_url(url)`
- `open_search_result(index)`
- `extract_main_text(max_chars=4000)`
- `list_links()`
- `follow_link(text)`
- `save_evidence(note, source_url)`
- `search_confluence(query, top_k=5)`

### Confluence search

Set `CONFLUENCE_HOST`, then call `search_confluence`:

```powershell
$env:CONFLUENCE_HOST = "https://wiki.example.com"
```

The tool opens:

`https://<confluence-host>/dosearchsite.action?queryString=<query>`

Authentication is not handled by code; existing browser cookies/session are used.

## Research state

State is persisted to `research_state.json`:

```json
{
  "goal": "",
  "searched_queries": [],
  "visited_urls": [],
  "evidence": [],
  "notes": []
}
```

## Windows usage

1) Setup

```powershell
powershell -ExecutionPolicy Bypass -File scripts/setup_windows.ps1
```

2) Run MCP server

```powershell
powershell -ExecutionPolicy Bypass -File scripts/run_mcp_server.ps1
```

3) Connect your coding agent (Codex CLI / Roo Code) to the MCP server process.

## Direct server run

```bash
python -m browser_handle.mcp.server
```
